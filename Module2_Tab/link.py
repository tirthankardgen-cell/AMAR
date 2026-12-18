"""Bounded, certificate-verified Module 1 requests. Bulk traffic has its own worker."""

from datetime import datetime, timezone
import json
import logging
import os
from pathlib import Path
import shutil
import socket
import ssl
import threading
import time

from store import pack


class MainUnit:
    def __init__(self, directory):
        self.directory = Path(directory)

    def call(self, request, file=None):
        config = {}
        path = self.directory / "connection.json"
        if path.exists():
            config = json.loads(path.read_text())
        crt, token = self.directory / "tab.crt", self.directory / "tab.token"
        if not crt.is_file() or not token.is_file():
            raise ConnectionError("Pair the main unit in maintenance.")
        context = ssl.create_default_context(cafile=str(crt))
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        header = pack(dict(request, token=token.read_text().strip())).encode() + b"\n"
        if len(header) > 16384:
            raise ValueError("Request exceeds the main unit limit.")
        host = config.get("host", "10.73.1.1")
        # A tab can sit on Module 1's access point or on the service network, so
        # try each configured address before giving up. The first that accepts a
        # connection wins; TLS and the pairing token still authorise the request.
        candidates = [host] + [
            item for item in config.get("hosts", []) if item and item != host
        ]
        last_error = None
        sock = None
        for candidate in candidates:
            try:
                sock = socket.create_connection(
                    (candidate, int(config.get("port", 8741))), timeout=2
                )
                break
            except OSError as exc:
                last_error = exc
        if sock is None:
            addr = config.get("bluetooth_address")
            if not addr or file or not hasattr(socket, "AF_BLUETOOTH"):
                raise last_error
            sock = socket.socket(
                socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM
            )
            try:
                sock.settimeout(3)
                sock.connect((addr, 7))
            except BaseException:
                sock.close()
                raise
        with (
            sock,
            context.wrap_socket(
                sock, server_hostname=config.get("server_name", "module1")
            ) as peer,
        ):
            peer.settimeout(16 if request.get("op") == "scale" else 8 if file else 4)
            with peer.makefile("rwb") as stream:
                stream.write(header)
                stream.flush()
                reply = self._read(stream)
                if file and reply.get("ready"):
                    if reply["size"] != os.path.getsize(file):
                        raise ValueError("Original media size has changed.")
                    with open(file, "rb") as source:
                        shutil.copyfileobj(source, stream, 65536)
                    stream.flush()
                    reply = self._read(stream)
                if not reply.get("ok"):
                    raise ValueError(
                        reply.get("error", "Main unit declined the request.")
                    )
                return reply["result"]

    @staticmethod
    def _read(stream):
        line = stream.readline(524289)
        if not line.endswith(b"\n") or len(line) > 524288:
            raise ConnectionError("Incomplete main-unit response.")
        return json.loads(line)


class Workers:
    def __init__(self, store, client):
        self.store, self.client = store, client
        self.stop = threading.Event()
        self.signal = threading.Event()
        self.live, self.observed, self.failure = {}, 0, "Connecting"
        self.seen = None
        self.page = 0
        self.receipt_offset = 0
        self.history_session, self.history_offset = None, 0
        self.profile_patient = None
        self.remote_at = time.monotonic() + 5
        self.remote_cursor = 0
        self.clock_synced = False
        self.clock_cloud_synced = False
        self.seen = None
        self.sweep = set()
        self.swept = None
        self.threads = []

    @property
    def connected(self):
        return self.observed > 0 and time.monotonic() - self.observed <= 5

    def start(self):
        for name, target in (
            ("status", self.poll),
            ("commands", lambda: self.process(False)),
            ("originals", lambda: self.process(True)),
            ("directory", self.background),
        ):
            thread = threading.Thread(target=target, name=name, daemon=True)
            thread.start()
            self.threads.append(thread)

    def refresh(self):
        self.store.wake()
        self.signal.set()

    def poll(self):
        while not self.stop.is_set():
            try:
                before = datetime.now(timezone.utc)
                snapshot = self.client.call({"op": "live"})
                after = datetime.now(timezone.utc)
                if isinstance(snapshot, dict) and snapshot.get("time"):
                    authority_synced = bool(snapshot.get("time_cloud_synced", True))
                    # Align once per connection, and once more if Module 1
                    # later replaces its local fallback with cloud time.
                    if not self.clock_synced or (
                        authority_synced and not self.clock_cloud_synced
                    ):
                        try:
                            self.store.sync_clock(snapshot["time"], before, after)
                            self.clock_synced = True
                            self.clock_cloud_synced = authority_synced
                        except Exception:
                            logging.exception("Module 2 clock synchronization deferred")
                self.live, self.observed, self.failure, self.seen = (
                    snapshot,
                    time.monotonic(),
                    "",
                    self.store.now(),
                )
            except (OSError, ValueError, KeyError) as exc:
                self.failure = str(exc)[:150]
                self.observed = 0
                self.clock_synced = False
                self.clock_cloud_synced = False
            self.signal.wait(0.8 if self.connected else 3)
            self.signal.clear()

    def process(self, bulk):
        while not self.stop.is_set():
            job = self.store.next_job(bulk) if self.connected else None
            if not job:
                self.stop.wait(0.35 if self.connected else 1)
                continue
            req = json.loads(job["request"])
            self.store.begin_job(job["id"])
            try:
                if req["op"] == "open":
                    current = self.client.call({"op": "live"}).get("session")
                    if current and current["session_id"] != req["id"]:
                        raise ValueError(
                            "Another session is open on the main unit. Finish it before starting this one."
                        )
                result = self.client.call(req, job["file"])
                self.store.complete(job, result)
            except (ValueError, OSError, KeyError) as exc:
                self.store.retry(job["id"], str(exc))
            except Exception:
                logging.exception("Tab job deferred")
                self.store.retry(job["id"], "Local processing needs attention.")
            finally:
                self.store.finish_job(job["id"])

    def background(self):
        while not self.stop.wait(2):
            if not self.connected:
                continue
            try:
                patients = self.client.call({"op": "patients", "offset": self.page})
                self.store.cache(patients)
                self.sweep.update(p["patient_id"] for p in patients)
                if len(patients) == 10:
                    self.page = self.page + len(patients)
                else:
                    # A deletion mid-sweep shifts offsets and can omit a valid
                    # patient. Prune only after two consecutive sweeps agree.
                    if self.sweep == self.swept:
                        self.store.prune(self.sweep)
                    self.swept = self.sweep
                    self.page, self.sweep = 0, set()
                if self.profile_patient and time.monotonic() >= self.remote_at:
                    self.remote_at = time.monotonic() + 5
                    items = self.client.call(
                        dict(op="history_remote", patient_id=self.profile_patient)
                    )
                    self.store.cache_remote_history(self.profile_patient, items)
                elif not self.profile_patient and time.monotonic() >= self.remote_at:
                    self.remote_at = time.monotonic() + 2
                    patients = self.store.rows(
                        "SELECT id FROM patients WHERE coalesce(json_extract(data,'$.main_deleted'),0)=0 "
                        "ORDER BY id"
                    )
                    if patients:
                        target = patients[self.remote_cursor % len(patients)]["id"]
                        self.remote_cursor += 1
                        items = self.client.call(
                            dict(op="history_remote", patient_id=target)
                        )
                        self.store.cache_remote_history(target, items)
                ctx = self.store.current()
                if ctx and not json.loads(ctx["draft"]).get("provisional"):
                    sid = ctx["id"]
                    if sid != self.history_session:
                        self.history_session, self.history_offset = sid, 0
                    page = self.client.call(
                        dict(
                            op="history",
                            patient_id=ctx["patient"],
                            session_id=sid,
                            offset=self.history_offset,
                        )
                    )
                    self.store.cache_results(sid, page)
                    self.history_offset = (
                        self.history_offset + 20 if len(page) == 20 else 0
                    )
                rows = self.store.rows(
                    "SELECT id FROM events WHERE withdrawn=0 AND "
                    "(stage IN ('draft','pending','gateway') OR "
                    "(stage='uploaded' AND file IS NOT NULL AND coalesce(original_state,'')!='saved_by_gateway')) "
                    "ORDER BY rowid LIMIT 4 OFFSET ?",
                    (self.receipt_offset,),
                )
                for row in rows:
                    self.store.receipt(
                        row["id"],
                        self.client.call(dict(op="receipt", submission_id=row["id"])),
                    )
                self.receipt_offset = self.receipt_offset + 4 if len(rows) == 4 else 0
            except (OSError, ValueError, KeyError):
                self.stop.wait(1)
