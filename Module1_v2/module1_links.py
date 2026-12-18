"""Authenticated tab links and durable original audio/image delivery to the gateway."""
import hashlib
import hmac
import json
import logging
import os
from pathlib import Path
import re
import shutil
import socket
import sqlite3
import ssl
import subprocess
import tempfile
import threading
import time

from patient_common import identifier

MAX_HEADER = 16384
MAX_MEDIA = 16 * 1024 * 1024
INLINE_MEDIA = 4096
CHUNK = 65536
MEDIA_LIMIT = 512 * 1024 * 1024


def line(stream, value):
    stream.write(json.dumps(value, separators=(',', ':'), allow_nan=False).encode()+b'\n')
    stream.flush()


class Media:
    def __init__(self, directory, private, cfg):
        self.directory, self.private, self.cfg = Path(directory), Path(private), cfg
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.upload = threading.Lock()
        for part in self.directory.glob('.part-*'):
            part.unlink()

    @staticmethod
    def filename(key, data):
        identifier(key)
        if not isinstance(data, dict) or not isinstance(data.get('sha256'), str) or not re.fullmatch('[0-9a-f]{64}', data['sha256']):
            raise ValueError('Invalid media checksum')
        if type(data.get('size')) is not int or not 1 <= data['size'] <= MAX_MEDIA:
            raise ValueError('Invalid media size')
        return key+'-'+data['sha256']+'.blob'

    def require_file(self, key, data):
        dest = self.directory/self.filename(key, data)
        if not dest.is_file() or dest.stat().st_size != data['size']:
            raise ValueError('Upload the original media over Module 1 Wi-Fi')

    def recover(self, db):
        # A power cut after the rename but before the capture commit leaves an
        # unacknowledged file. The tab retains that event and retries it.
        for path in self.directory.glob('*.blob'):
            if (re.fullmatch(r'[0-9a-f-]{36}-[0-9a-f]{64}\.blob', path.name)
                    and not db.execute('SELECT 1 FROM m1_media WHERE name=?', (path.name,)).fetchone()):
                path.unlink()

    def receive(self, app, req, stream):
        key, data = req['id'], req['data']
        dest = self.directory/self.filename(key, data)
        if not self.upload.acquire(blocking=False):
            raise ValueError('Another media transfer is active; retry')
        part = None
        installed = False
        try:
            with app.lock, app.store.lock:
                app.context(req)
            size = data['size']
            used = sum(p.stat().st_size for p in self.directory.glob('*.blob'))
            if (not dest.exists() and used+size > MEDIA_LIMIT) or shutil.disk_usage(self.directory).free < size+16*1024*1024:
                raise ValueError('Media storage full')
            line(stream, {'ready':True, 'size':size})
            digest = hashlib.sha256()
            with tempfile.NamedTemporaryFile(dir=self.directory, prefix='.part-', delete=False) as out:
                part = Path(out.name)
                remaining, deadline = size, time.monotonic()+90
                while remaining:
                    if time.monotonic() > deadline:
                        raise ValueError('Media transfer expired')
                    buf = stream.read(min(CHUNK, remaining))
                    if not buf:
                        raise ValueError('Incomplete media body')
                    out.write(buf)
                    digest.update(buf)
                    remaining -= len(buf)
                out.flush()
                os.fsync(out.fileno())
            if digest.hexdigest() != data['sha256']:
                raise ValueError('Media checksum mismatch')
            if not dest.exists():
                os.replace(part, dest)
                installed = True
                if os.name == 'posix':
                    fd = os.open(self.directory, os.O_RDONLY | os.O_DIRECTORY)
                    try:
                        os.fsync(fd)
                    finally:
                        os.close(fd)
            return app.dispatch(req, 'wifi')
        except Exception:
            if installed:
                dest.unlink(missing_ok=True)
            raise
        finally:
            if part:
                part.unlink(missing_ok=True)
            self.upload.release()

    def _sftp(self, commands, timeout):
        # OpenSSH uses only the provisioned key and pinned gateway host key.
        subprocess.run(['sftp', '-q', '-b', '-', '-i', str(self.private/'media_ed25519'),
                        '-oBatchMode=yes','-oIdentitiesOnly=yes','-oStrictHostKeyChecking=yes',
                        '-oConnectTimeout=5','-oServerAliveInterval=5','-oServerAliveCountMax=2',
                        '-oUserKnownHostsFile='+str(self.private/'gateway_known_hosts'), self.cfg['gateway_sftp']],
                       input=commands.encode(), timeout=timeout, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def send_original(self, name, digest, destination):
        # The basename includes the event identity and hash. put -f asks the
        # gateway to fsync. Read back the final file before marking it saved.
        if not re.fullmatch(r'[a-z_][a-z0-9_-]*@[A-Za-z0-9][A-Za-z0-9.-]*', destination):
            raise ValueError('Invalid gateway SFTP destination')
        with tempfile.TemporaryDirectory(dir=self.directory) as directory:
            tmp = Path(directory)
            quoted = lambda path: '"' + str(path).replace('\\','\\\\').replace('"','\\"') + '"'
            # OpenSSH rename refuses an existing target, so a retry after an
            # uncommitted upload removes the settled name first. The leading
            # "-" keeps a missing file from failing the batch.
            # The inbox is group-writable but the gateway service user is only
            # a group member, so the finalized original must be group-readable
            # before Module 0 can upload it to Firebase Storage.
            commands = ('-mkdir originals\n' +
                        'put -f '+quoted(self.directory/name)+' originals/.'+name+'.part\n' +
                        'chmod 0640 originals/.'+name+'.part\n' +
                        '-rm originals/'+name+'\n' +
                        'rename originals/.'+name+'.part originals/'+name+'\n' +
                        'get originals/'+name+' '+quoted(tmp/'readback')+'\n')
            self._sftp(commands, 100)
            with (tmp/'readback').open('rb') as f:
                if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                    raise OSError('Gateway original checksum mismatch')

    def fetch_original(self, name, digest, size):
        """Pull one gateway/cloud original over the provisioned SFTP path."""
        dest = self.directory/name
        if dest.is_file() and dest.stat().st_size == size:
            return
        with tempfile.TemporaryDirectory(dir=self.directory) as directory:
            tmp = Path(directory)/'readback'
            quoted = lambda path: '"' + str(path).replace('\\','\\\\').replace('"','\\"') + '"'
            self._sftp('get originals/'+name+' '+quoted(tmp)+'\n', 100)
            if not tmp.is_file() or tmp.stat().st_size != size:
                raise OSError('Gateway original size mismatch')
            with tmp.open('rb') as f:
                if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                    raise OSError('Gateway original checksum mismatch')
            os.replace(tmp, dest)
            if os.name == 'posix':
                fd = os.open(self.directory, os.O_RDONLY | os.O_DIRECTORY)
                try:
                    os.fsync(fd)
                finally:
                    os.close(fd)

    def forward(self, app):
        last_row = 0
        while not app.acq.stop.is_set():
            with app.store.lock:
                row = app.db.execute("SELECT rowid,id,name,digest,size FROM m1_media WHERE state='pending' AND size>? "
                                     "ORDER BY (rowid<=?),rowid LIMIT 1", (INLINE_MEDIA, last_row)).fetchone()
                inbound = None if row else app.db.execute(
                    "SELECT rowid,id,name,digest,size FROM m1_media WHERE state='queued' ORDER BY rowid LIMIT 1").fetchone()
            paired = (self.private/'gateway_known_hosts').is_file()
            if row and paired:
                last_row, key, name, digest, size = row
                try:
                    self.send_original(name, digest, self.cfg['gateway_sftp'])
                    with app.store.transaction():
                        app.db.execute("UPDATE m1_media SET state='saved_by_gateway' WHERE id=?", (key,))
                    continue
                except (subprocess.SubprocessError, OSError, ValueError):
                    logging.warning('Gateway media unavailable; original remains queued')
            elif inbound and paired:
                last_row, key, name, digest, size = inbound
                try:
                    self.fetch_original(name, digest, size)
                    with app.store.transaction():
                        app.db.execute("UPDATE m1_media SET state='available' WHERE id=?", (key,))
                    continue
                except (subprocess.SubprocessError, OSError, ValueError):
                    logging.warning('Cloud original unavailable; retrying over the gateway link')
            app.acq.stop.wait(15)


class Links:
    def __init__(self, app, private, cfg):
        self.app, self.cfg = app, cfg
        self.token = (private/'tab.token').read_text().strip().encode('ascii')
        if len(self.token) < 32:
            raise ValueError('Tab pairing token is missing or too short')
        self.tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.tls.minimum_version = ssl.TLSVersion.TLSv1_2
        self.tls.load_cert_chain(private/'tab.crt', private/'tab.key')

    def request(self, stream, transport):
        raw = stream.readline(MAX_HEADER+1)
        if len(raw) > MAX_HEADER or not raw.endswith(b'\n'):
            raise ValueError('Invalid request length')
        def invalid_number(_):
            raise ValueError('Non-finite number in request')
        req = json.loads(raw, parse_constant=invalid_number)
        if not isinstance(req, dict):
            raise ValueError('JSON object required')
        token = req.pop('token', None)
        if not isinstance(token, str) or not hmac.compare_digest(token.encode(), self.token):
            raise ValueError('Tab authentication failed')
        if req.get('op') == 'capture' and req.get('kind') in ('image','audio'):
            if transport != 'wifi':
                raise ValueError('Original media requires Module 1 Wi-Fi')
            result = self.app.media.receive(self.app, req, stream)
        elif req.get('op') == 'download':
            if transport != 'wifi':
                raise ValueError('Original media requires Module 1 Wi-Fi')
            key = identifier(req.get('submission_id'))
            with self.app.store.lock:
                row = self.app.db.execute('SELECT name,digest,size FROM m1_media WHERE id=?', (key,)).fetchone()
            if not row:
                raise ValueError('Unknown original media')
            with (self.app.media.directory/row[0]).open('rb') as src:
                line(stream, dict(ok=True, sha256=row[1], size=row[2]))
                shutil.copyfileobj(src, stream, CHUNK)
                stream.flush()
            return
        else:
            result = self.app.dispatch(req, transport)
        line(stream, {'ok':True, 'result':result})

    def client(self, conn, slots, transport):
        try:
            conn.settimeout(8)
            with conn, self.tls.wrap_socket(conn, server_side=True) as tls, tls.makefile('rwb') as stream:
                try:
                    self.request(stream, transport)
                except (ValueError, KeyError, TypeError, RecursionError, OverflowError, sqlite3.Error, OSError) as exc:
                    line(stream, {'ok':False, 'error':str(exc)[:180]})
        except (OSError, ValueError):
            pass
        finally:
            conn.close()
            slots.release()

    def serve(self, transport):
        wifi = transport == 'wifi'
        slots = threading.BoundedSemaphore(5 if wifi else 3)
        while not self.app.acq.stop.is_set():
            try:
                if wifi:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                else:
                    sock = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
                with sock:
                    if wifi:
                        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                        sock.bind((self.cfg['tab_ip'], self.cfg['tab_port']))
                    else:
                        # Linux SOL_BLUETOOTH / BT_SECURITY_MEDIUM require link encryption.
                        sock.setsockopt(274, 4, bytes([2, 0]))
                        sock.bind((socket.BDADDR_ANY, self.cfg['rfcomm_channel']))
                    sock.listen(6)
                    sock.settimeout(1)
                    with self.app.lock:
                        self.app.last_links[transport] = 'listening'
                    while not self.app.acq.stop.is_set():
                        try:
                            conn, _ = sock.accept()
                        except TimeoutError:
                            continue
                        if not slots.acquire(blocking=False):
                            conn.close()
                            continue
                        threading.Thread(target=self.client, args=(conn,slots,transport), daemon=True).start()
            except OSError as exc:
                with self.app.lock:
                    self.app.last_links[transport] = 'waiting: '+str(exc)[:100]
                self.app.acq.stop.wait(2)

