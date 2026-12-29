"""Delivery adapters and automatic transport selection for Module 1 -> Module 0.

The outbox and v3 event identity stay in patient_common/patient_sender.  This
module only establishes connections, sends one event, and returns responses.
Zigbee is the default preferred path.  The direct IP adapter (Module 0 API over
the private WireGuard tunnel) is additive and disabled until configured.
"""
import json
import logging
import ssl
import time
import urllib.error
import urllib.request
from pathlib import Path

from patient_common import Assembler, frames

MAX_RESPONSE = 300000


class TransportUnavailable(Exception):
    """No enabled transport accepted the event; the outbox keeps it pending."""


class Transport:
    name = 'transport'
    default_priority = 10
    retry_base = 3.0

    def __init__(self, priority=None, enabled=False):
        self.priority = self.default_priority if priority is None else priority
        self.enabled = enabled
        self.connected = False
        self.state = 'disabled' if not enabled else 'disconnected'
        self.last_error = None
        self.last_success_at = None
        self.last_attempt_at = None
        self.retry_at = 0.0
        self.connect_failures = 0
        self.sent = 0
        self.failed = 0

    def refresh(self):
        """Reload settings from the component configuration."""

    def connect(self):
        raise NotImplementedError

    def close(self):
        pass

    def poll(self):
        return []

    def send(self, message):
        raise NotImplementedError

    def mark_failure(self, exc, now):
        self.failed += 1
        self.connected = False
        self.state = 'error' if self.enabled else 'disabled'
        self.last_error = f'{type(exc).__name__}: {str(exc)[:200]}'
        self.retry_at = now + min(30.0, self.retry_base * (2 ** min(self.connect_failures, 4)))
        self.close()

    def status(self):
        now = time.time()
        return dict(
            name=self.name,
            enabled=bool(self.enabled),
            connected=bool(self.connected),
            state=self.state if self.enabled else 'disabled',
            priority=self.priority,
            last_error=self.last_error,
            last_success_age_seconds=(None if self.last_success_at is None
                                      else round(max(0.0, now - self.last_success_at), 1)),
            retry_in_seconds=round(max(0.0, self.retry_at - time.monotonic()), 1)
            if self.enabled and not self.connected else 0.0,
            sent=self.sent,
            failed=self.failed,
        )


class ZigbeeTransport(Transport):
    name = 'zigbee'
    default_priority = 1

    def __init__(self, config_loader, stop):
        super().__init__(enabled=True)
        self.config_loader = config_loader
        self.stop = stop
        self.device = None
        self.remote = None
        self.assembler = None
        self.config = None
        self.refresh()

    def refresh(self):
        try:
            config = self.config_loader()
        except Exception as exc:
            self.enabled = False
            self.state = 'error'
            self.last_error = f'Invalid Zigbee configuration: {type(exc).__name__}'
            return
        settings = {}
        transports = config.get('transports')
        if isinstance(transports, dict) and isinstance(transports.get('zigbee'), dict):
            settings = transports['zigbee']
        self.enabled = bool(settings.get('enabled', True))
        priority = settings.get('priority', self.default_priority)
        self.priority = priority if isinstance(priority, int) and not isinstance(priority, bool) else self.default_priority
        if not self.enabled and self.connected:
            self.close()
        if not self.enabled and self.state != 'error':
            self.state = 'disabled'

    def connect(self):
        if not self.enabled:
            raise TransportUnavailable('Zigbee transport disabled')
        from digi.xbee.devices import XBeeDevice, RemoteXBeeDevice
        from digi.xbee.models.address import XBee64BitAddress
        config = self.config_loader()
        device = None
        try:
            device = XBeeDevice(config['port'], config['baud_rate'])
            device.set_sync_ops_timeout(2)
            device.serial_port.write_timeout = 2
            device.open()
            if str(device.get_64bit_addr()) != config['sender_address']:
                raise RuntimeError('Unexpected Module 1 radio identity')
            if int.from_bytes(device.get_parameter('AI'), 'big') != 0:
                raise RuntimeError('Module 1 radio has not joined Zigbee network')
            self.remote = RemoteXBeeDevice(
                device, XBee64BitAddress.from_hex_string(config['receiver_address']))
            self.device = device
            self.config = config
            self.assembler = Assembler(config['receiver_address'])
            self.connected = True
            self.state = 'connected'
            self.last_error = None
            self.connect_failures = 0
        except Exception:
            if device is not None:
                try:
                    device.close()
                except Exception:
                    pass
            self.device = self.remote = self.assembler = None
            raise

    def close(self):
        device, self.device, self.remote, self.assembler = self.device, None, None, None
        self.connected = False
        if device is not None:
            try:
                device.close()
            except Exception:
                logging.warning('Could not close Module 1 radio')
        if self.enabled and self.state == 'connected':
            self.state = 'disconnected'

    def poll(self):
        if not self.connected or self.device is None:
            return []
        received = self.device.read_data()
        messages = []
        if received:
            value = self.assembler.feed(
                str(received.remote_device.get_64bit_addr()), bytes(received.data))
            if value:
                messages.append(value)
        if not self.device.is_open() or not self.device._packet_listener.is_running():
            raise OSError('Module 1 radio listener stopped')
        return messages

    def send(self, message):
        if not self.connected or self.device is None or self.remote is None:
            raise TransportUnavailable('Zigbee transport is not connected')
        config = self.config or self.config_loader()
        for part in frames(message, config['max_packet_bytes']):
            if self.stop.is_set():
                break
            self.device.send_data(self.remote, part)
        return []


class DirectIpTransport(Transport):
    """Authenticated HTTPS/HTTP delivery to Module 0's gateway API.

    In deployment the endpoint is Module 0's private WireGuard address and the
    bearer token is stored in a protected file.  Disabled unless configured.
    """

    name = 'direct_ip'
    default_priority = 2
    retry_base = 5.0

    def __init__(self, config_loader, stop):
        super().__init__(enabled=False)
        self.config_loader = config_loader
        self.stop = stop
        self.url = None
        self.health_url = None
        self.token = None
        self.token_file = None
        self.timeout = 5.0
        self.ca_file = None
        self.refresh()

    def refresh(self):
        try:
            config = self.config_loader()
        except Exception:
            # A broken radio config must not hide a previously valid IP route.
            return
        transports = config.get('transports')
        raw = transports.get('direct_ip') if isinstance(transports, dict) else None
        if not isinstance(raw, dict):
            raw = {}
        self.enabled = bool(raw.get('enabled', False))
        priority = raw.get('priority', self.default_priority)
        self.priority = priority if isinstance(priority, int) and not isinstance(priority, bool) else self.default_priority
        self.url = raw.get('url') or 'https://10.88.0.1:8788/api/gateway/v1/message'
        self.health_url = raw.get('health_url') or self.url.rsplit('/message', 1)[0] + '/health'
        self.token = raw.get('token')
        self.token_file = raw.get('token_file')
        timeout = raw.get('timeout_seconds', 5)
        self.timeout = float(timeout) if isinstance(timeout, (int, float)) and not isinstance(timeout, bool) else 5.0
        self.ca_file = raw.get('ca_file')
        if not self.enabled and self.connected:
            self.close()
        if not self.enabled:
            self.state = 'disabled'

    def _auth_token(self):
        token = self.token
        if not token and self.token_file:
            try:
                token = Path(self.token_file).read_text().strip()
            except OSError:
                raise TransportUnavailable('Gateway API token file is unavailable')
        if not isinstance(token, str) or not token.strip():
            raise TransportUnavailable('Gateway API token is not configured')
        return token.strip()

    def _request(self, method, url, payload=None):
        headers = {
            'Authorization': 'Bearer ' + self._auth_token(),
            'Accept': 'application/json',
            'User-Agent': 'AMAR-Module1/1',
        }
        data = None
        if payload is not None:
            data = json.dumps(payload, separators=(',', ':'), allow_nan=False).encode('utf-8')
            headers['Content-Type'] = 'application/json'
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        context = None
        if url.startswith('https://'):
            context = ssl.create_default_context(cafile=self.ca_file or None)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout, context=context) as response:
                raw = response.read(MAX_RESPONSE + 1)
                if len(raw) > MAX_RESPONSE:
                    raise TransportUnavailable('Gateway API response too large')
                body = json.loads(raw.decode('utf-8'))
        except urllib.error.HTTPError as exc:
            try:
                exc.read(512)
            except Exception:
                pass
            finally:
                exc.close()
            raise TransportUnavailable(f'Gateway API HTTP {exc.code}')
        except TransportUnavailable:
            raise
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            raise TransportUnavailable(f'Gateway API unavailable: {type(exc).__name__}')
        if not isinstance(body, dict):
            raise TransportUnavailable('Gateway API returned an invalid response')
        return body

    def connect(self):
        if not self.enabled:
            raise TransportUnavailable('Direct IP transport disabled')
        if not isinstance(self.url, str) or not self.url.startswith(('http://', 'https://')):
            raise TransportUnavailable('Invalid gateway API URL')
        body = self._request('GET', self.health_url)
        if body.get('ok') is not True:
            raise TransportUnavailable('Gateway health check failed')
        self.connected = True
        self.state = 'connected'
        self.last_error = None
        self.connect_failures = 0

    def send(self, message):
        if not self.connected:
            raise TransportUnavailable('Direct IP transport is not connected')
        body = self._request('POST', self.url, {'message': message})
        if body.get('ok') is not True:
            detail = body.get('error')
            raise TransportUnavailable('Gateway API rejected event'
                                       + (f': {str(detail)[:160]}' if detail else ''))
        response = body.get('response')
        if response is None:
            return []
        if not isinstance(response, dict) or not isinstance(response.get('message_type'), str):
            raise TransportUnavailable('Gateway API returned an invalid event response')
        return [response]


class TransportManager:
    """Deterministic priority ordering with failure cooldown and fallback."""

    def __init__(self, config_loader, stop, transports=None):
        self.config_loader = config_loader
        self.stop = stop
        self.transports = list(transports) if transports is not None else [
            ZigbeeTransport(config_loader, stop),
            DirectIpTransport(config_loader, stop),
        ]
        self._log_at = {}
        self._refreshed_at = None

    def refresh(self, now=None, force=False):
        """Reload transport settings at most every two seconds."""
        now = time.monotonic() if now is None else now
        if not force and self._refreshed_at is not None and now - self._refreshed_at < 2.0:
            return
        self._refreshed_at = now
        for transport in self.transports:
            try:
                transport.refresh()
            except Exception:
                logging.exception('Could not refresh transport settings')

    def ordered(self):
        return sorted((t for t in self.transports if t.enabled),
                      key=lambda t: (t.priority, t.name))

    def any_connected(self):
        return any(t.enabled and t.connected for t in self.transports)

    def active(self):
        for transport in self.ordered():
            if transport.connected:
                return transport
        return None

    def _log_failure(self, transport, exc, now):
        previous = self._log_at.get(transport.name)
        if previous is None or now >= previous[0] + 300 or str(exc) != previous[1]:
            logging.warning('%s transport: %s: %s', transport.name, type(exc).__name__, exc)
            self._log_at[transport.name] = (now, str(exc))

    def connect_due(self, now=None):
        now = time.monotonic() if now is None else now
        self.refresh(now)
        for transport in self.ordered():
            if transport.connected or now < transport.retry_at:
                continue
            transport.last_attempt_at = now
            try:
                transport.connect()
            except Exception as exc:
                transport.connect_failures += 1
                transport.mark_failure(exc, now)
                self._log_failure(transport, exc, now)

    def poll(self, now=None):
        now = time.monotonic() if now is None else now
        messages = []
        for transport in list(self.transports):
            if not (transport.enabled and transport.connected):
                continue
            try:
                messages.extend(transport.poll() or [])
            except Exception as exc:
                transport.connect_failures += 1
                transport.mark_failure(exc, now)
                self._log_failure(transport, exc, now)
        return messages

    def send(self, message, prefer_other_of=None, now=None):
        """Deliver one event through the first healthy transport that accepts it.

        If prefer_other_of names the transport that already carried unacknowledged
        attempts, it is tried last so an application-level ACK loss falls over to
        the other path while preserving the event ID.
        """
        now = time.monotonic() if now is None else now
        candidates = [t for t in self.ordered() if t.connected]
        if prefer_other_of:
            candidates.sort(key=lambda t: (t.name == prefer_other_of, t.priority, t.name))
        if not candidates:
            raise TransportUnavailable('No transport connected')
        errors = []
        for transport in candidates:
            try:
                responses = transport.send(message) or []
            except Exception as exc:
                transport.connect_failures += 1
                transport.mark_failure(exc, now)
                self._log_failure(transport, exc, now)
                errors.append(f'{transport.name}: {str(exc)[:160]}')
                continue
            transport.sent += 1
            transport.last_success_at = time.time()
            transport.last_error = None
            return transport.name, responses
        raise TransportUnavailable('All transports failed: ' + '; '.join(errors))

    def close(self):
        for transport in self.transports:
            try:
                transport.close()
            except Exception:
                pass

    def status(self):
        ordered = sorted(self.transports, key=lambda t: (0 if t.enabled else 1, t.priority, t.name))
        active = self.active()
        return dict(
            active=active.name if active else None,
            connected=bool(active),
            transports=[t.status() for t in ordered],
        )
