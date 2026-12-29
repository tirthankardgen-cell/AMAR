"""Authenticated direct-IP gateway API for Module 1 over the private VPN path.

The adapter only authenticates transport requests and hands each v3 event to
PatientGateway.accept(), the same validation, durable store, idempotency and
cloud-sync path used by the Zigbee receiver.  Disabled by default until the
Module 0 WireGuard endpoint and token file are provisioned.
"""
import hmac
import json
import logging
import ssl
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from patient_common import validate_event

DEFAULTS = dict(
    enabled=False,
    bind_host='10.88.0.1',
    port=8788,
    token_file=None,
    token=None,
    allowed_senders=[],
    tls_cert=None,
    tls_key=None,
    max_body_bytes=300000,
)


def normalize_config(raw):
    config = dict(DEFAULTS)
    if isinstance(raw, dict):
        config.update(raw)
    if not isinstance(config['enabled'], bool):
        raise ValueError('gateway_api.enabled must be true or false')
    if not isinstance(config['bind_host'], str) or not config['bind_host']:
        raise ValueError('gateway_api.bind_host is required')
    port = config['port']
    if isinstance(port, bool) or not isinstance(port, int) or not 0 <= port <= 65535:
        raise ValueError('gateway_api.port must be 0..65535')
    body = config['max_body_bytes']
    if isinstance(body, bool) or not isinstance(body, int) or not 1024 <= body <= 2 * 1024 * 1024:
        raise ValueError('gateway_api.max_body_bytes is invalid')
    senders = config['allowed_senders']
    if not isinstance(senders, list) or len(senders) > 100:
        raise ValueError('gateway_api.allowed_senders must be a list')
    normalized = []
    for value in senders:
        if not isinstance(value, str) or len(value) != 16:
            raise ValueError('gateway_api.allowed_senders entries must be 16-digit radio addresses')
        try:
            int(value, 16)
        except ValueError:
            raise ValueError('gateway_api.allowed_senders entries must be hexadecimal')
        normalized.append(value.upper())
    config['allowed_senders'] = normalized
    cert, key = config['tls_cert'], config['tls_key']
    if bool(cert) != bool(key):
        raise ValueError('gateway_api.tls_cert and tls_key must be configured together')
    for name in ('tls_cert', 'tls_key', 'token_file'):
        if config[name] is not None and not isinstance(config[name], str):
            raise ValueError(f'gateway_api.{name} must be a path or null')
    if config['token'] is not None and not isinstance(config['token'], str):
        raise ValueError('gateway_api.token must be a string when supplied directly')
    return config


def load_token(config):
    token = config.get('token')
    if not token and config.get('token_file'):
        try:
            token = Path(config['token_file']).read_text().strip()
        except OSError:
            raise ValueError('Gateway API token file is unavailable')
    if not isinstance(token, str) or not token.strip():
        raise ValueError('Gateway API token is not configured')
    return token.strip()


def handler_for_api(receiver, api):
    class Handler(BaseHTTPRequestHandler):
        timeout = 15

        def log_message(self, *args):
            pass

        def _send(self, status, payload):
            data = json.dumps(payload, allow_nan=False, separators=(',', ':')).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def _authorized(self):
            header = self.headers.get('Authorization', '')
            if not header.startswith('Bearer '):
                return False
            return hmac.compare_digest(header[7:].strip().encode('utf-8'), api.token.encode('utf-8'))

        def do_GET(self):
            path = self.path.split('?', 1)[0]
            if path != '/api/gateway/v1/health':
                self._send(404, {'ok': False, 'error': 'Unknown endpoint'})
                return
            if not self._authorized():
                self._send(401, {'ok': False, 'error': 'Unauthorized'})
                return
            status = receiver.gateway.status()
            api.record(True, 'health')
            self._send(200, {
                'ok': True,
                'service': 'amar-gateway',
                'api_version': 1,
                'queue': status.get('queue', {}),
                'directory_seq': status.get('directory_seq', 0),
                'pending_patients': status.get('pending_patients', 0),
            })

        def do_POST(self):
            path = self.path.split('?', 1)[0]
            if path != '/api/gateway/v1/message':
                self._send(404, {'ok': False, 'error': 'Unknown endpoint'})
                return
            if not self._authorized():
                self._send(401, {'ok': False, 'error': 'Unauthorized'})
                return
            try:
                length = int(self.headers.get('Content-Length', ''))
            except (TypeError, ValueError):
                self._send(400, {'ok': False, 'error': 'Content-Length required'})
                return
            if not 0 < length <= api.max_body_bytes:
                self._send(413 if length > api.max_body_bytes else 400,
                           {'ok': False, 'error': 'Invalid request size'})
                return
            raw = self.rfile.read(length)
            try:
                def reject_constant(value):
                    raise ValueError('Non-finite JSON')
                body = json.loads(raw.decode('utf-8'), parse_constant=reject_constant)
            except (ValueError, UnicodeDecodeError, RecursionError):
                self._send(400, {'ok': False, 'error': 'Invalid JSON'})
                return
            if not isinstance(body, dict) or not isinstance(body.get('message'), dict):
                self._send(400, {'ok': False, 'error': 'Message object required'})
                return
            message = body['message']
            sender = message.get('sender_id')
            if not isinstance(sender, str):
                self._send(400, {'ok': False, 'error': 'Missing sender address'})
                return
            if api.allowed_senders and sender.upper() not in api.allowed_senders:
                api.record(False, message)
                self._send(403, {'ok': False, 'error': 'Device is not authorized'})
                return
            session = message.get('session_id')
            try:
                if not isinstance(session, str):
                    raise ValueError('Invalid session header')
                validate_event(message, sender, int(session, 16), message.get('sequence'))
                response = receiver.gateway.request_response(message)
            except (ValueError, TypeError, KeyError, OverflowError) as exc:
                api.record(False, message)
                self._send(400, {'ok': False, 'error': str(exc)[:200]})
                return
            except Exception:
                logging.exception('Gateway API request failed')
                api.record(False, message)
                self._send(500, {'ok': False, 'error': 'Gateway error'})
                return
            if response is None:
                api.record(False, message)
                self._send(422, {'ok': False, 'error': 'No response for message type'})
                return
            api.record(True, message)
            self._send(200, {'ok': True, 'response': response})
    return Handler


class GatewayApi:
    def __init__(self, receiver, raw_config=None):
        self.receiver = receiver
        self.config = dict(DEFAULTS)
        self.enabled = False
        self.state = 'disabled'
        self.last_error = None
        self.token = None
        self.allowed_senders = []
        self.max_body_bytes = DEFAULTS['max_body_bytes']
        self.bind_host = DEFAULTS['bind_host']
        self.port = DEFAULTS['port']
        self.server = None
        self.thread = None
        self.lock = threading.Lock()
        self.requests = 0
        self.rejected = 0
        self.last_request = None
        try:
            self.config = normalize_config(raw_config)
            self.enabled = self.config['enabled']
            self.bind_host = self.config['bind_host']
            self.port = self.config['port']
            self.allowed_senders = self.config['allowed_senders']
            self.max_body_bytes = self.config['max_body_bytes']
            if self.enabled:
                self.token = load_token(self.config)
                self.state = 'ready'
        except ValueError as exc:
            if isinstance(raw_config, dict) and raw_config.get('enabled'):
                self.enabled = True
                self.state = 'error'
                self.last_error = str(exc)[:200]
                logging.error('Gateway API disabled: %s', self.last_error)
            else:
                self.enabled = False
                self.state = 'disabled'
                self.last_error = str(exc)[:200]

    def record(self, accepted, message):
        with self.lock:
            if accepted:
                self.requests += 1
            else:
                self.rejected += 1
            # Only the kind is retained, never patient payloads or text.
            self.last_request = message if isinstance(message, str) else str(message.get('message_type', ''))[:40]

    def start(self):
        if not self.enabled or self.state != 'ready':
            return False
        try:
            server = ThreadingHTTPServer((self.bind_host, self.port), handler_for_api(self.receiver, self))
            server.daemon_threads = True
            if self.config.get('tls_cert'):
                context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                context.load_cert_chain(self.config['tls_cert'], self.config['tls_key'])
                server.socket = context.wrap_socket(server.socket, server_side=True)
            self.server = server
            self.port = server.server_address[1]
            self.thread = threading.Thread(target=server.serve_forever, name='gateway-api', daemon=True)
            self.thread.start()
            self.state = 'listening'
            logging.info('Gateway direct-IP API listening on %s:%s', self.bind_host, self.port)
            return True
        except Exception as exc:
            self.state = 'error'
            self.last_error = f'{type(exc).__name__}: {str(exc)[:160]}'
            logging.warning('Gateway direct-IP API did not start: %s', self.last_error)
            return False

    def stop(self):
        server, thread = self.server, self.thread
        self.server = self.thread = None
        if server is not None:
            try:
                server.shutdown()
                server.server_close()
            except Exception:
                pass
        if thread is not None:
            thread.join(5)
        if self.enabled and self.state == 'listening':
            self.state = 'stopped'

    def status(self):
        with self.lock:
            return dict(enabled=bool(self.enabled), state=self.state,
                        bind_host=self.bind_host if self.enabled else None,
                        port=self.port if self.enabled else None,
                        last_error=self.last_error, requests=self.requests,
                        rejected=self.rejected, last_request=self.last_request)
