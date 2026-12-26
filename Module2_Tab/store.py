"""Private, crash-recoverable tab records. The main unit owns patient and session IDs."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import socket
import sqlite3
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

SEXES = ("Female", "Male", "Other", "Prefer not to say")
STAGES = ("local", "draft", "pending", "gateway", "uploaded")
CLOCK_SYNC = "clock_sync"
CLOCK_CORRECTION_SECONDS = 1.0
CLOCK_AUTHORITY = -2147483648
OPERATOR = dict.fromkeys(
    (
        "operator_id",
        "operator_name",
        "operator_role",
        "operator_auth_method",
        "operator_login_at",
        "operator_session_id",
    )
)


def uid():
    return str(uuid.uuid4())


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _parse_time(value):
    parsed = value if isinstance(value, datetime) else datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("Time must include a timezone")
    return parsed.astimezone(timezone.utc)


def _shift_time(value, delta_ms):
    """Move a tab-written ISO timestamp by a measured clock delta."""
    if not isinstance(value, str) or not value or not delta_ms:
        return value
    try:
        shifted = _parse_time(value) + timedelta(milliseconds=delta_ms)
    except (TypeError, ValueError):
        return value
    fraction = value.split(".", 1)[1] if "." in value else ""
    digits = len(fraction.split("+", 1)[0].split("-", 1)[0].split("Z", 1)[0])
    if 0 < digits <= 3:
        return shifted.isoformat(timespec="milliseconds")
    if digits:
        return shifted.isoformat(timespec="microseconds")
    return shifted.isoformat()


def _shift_payload(data, delta_ms):
    if not isinstance(data, dict):
        return data
    shifted = dict(data)
    for key in ("captured_at", "started_at", "ended_at", "observed_at"):
        if key in shifted:
            shifted[key] = _shift_time(shifted[key], delta_ms)
    return shifted


def _tab_clock_event(kind, data):
    """Older tab events from Module 1 sensor readings already used Module 1 time."""
    if (
        kind == "input"
        and not data.get("skipped")
        and data.get("captured_at")
        and data.get("source")
    ):
        return False
    return True


def pack(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def validate_profile(name, age, sex, mobile=""):
    name, mobile = name.strip(), mobile.strip()
    if not 1 <= len(name) <= 80 or any(ord(c) < 32 for c in name):
        raise ValueError("Enter a full name (1–80 characters).")
    if not str(age).isdecimal() or not 0 <= int(age) <= 130:
        raise ValueError("Enter an age from 0 to 130.")
    if sex not in SEXES:
        raise ValueError("Choose a sex.")
    if mobile and not re.fullmatch(r"\+?[0-9]{7,15}", mobile):
        raise ValueError("Enter 7–15 phone digits or leave the field empty.")
    profile = dict(name=name, age=int(age), sex=sex)
    if mobile:
        profile["mobile_number"] = mobile
    return profile


class Store:
    def __init__(self, directory):
        self.root = Path(directory)
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.media = self.root / "originals"
        self.media.mkdir(exist_ok=True, mode=0o700)
        self.lock = threading.RLock()
        self.db = sqlite3.connect(
            self.root / "tab.sqlite3", check_same_thread=False, timeout=3
        )
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS patients(id TEXT PRIMARY KEY, data TEXT NOT NULL, search TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, patient TEXT NOT NULL REFERENCES patients(id),
                started TEXT NOT NULL, ended TEXT, phase TEXT NOT NULL, released INTEGER NOT NULL DEFAULT 0,
                fixed TEXT, draft TEXT NOT NULL DEFAULT '{}', clock_ms INTEGER);
            CREATE UNIQUE INDEX IF NOT EXISTS one_encounter ON sessions((1)) WHERE phase IN ('active','saved');
            CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY, session TEXT NOT NULL REFERENCES sessions(id),
                kind TEXT NOT NULL, at TEXT NOT NULL, data TEXT NOT NULL, file TEXT, stage TEXT NOT NULL DEFAULT 'local',
                detail TEXT NOT NULL DEFAULT '', receipt_at TEXT, original_state TEXT, withdrawn INTEGER NOT NULL DEFAULT 0,
                clock_ms INTEGER);
            CREATE INDEX IF NOT EXISTS events_session ON events(session,at);
            CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, op TEXT NOT NULL, request TEXT NOT NULL,
                file TEXT, done INTEGER NOT NULL DEFAULT 0, attempts INTEGER NOT NULL DEFAULT 0,
                due REAL NOT NULL DEFAULT 0, error TEXT, reply TEXT);
            CREATE INDEX IF NOT EXISTS jobs_due ON jobs(done,due);
            CREATE TABLE IF NOT EXISTS receipts(event TEXT NOT NULL, stage TEXT NOT NULL, observed TEXT NOT NULL,
                PRIMARY KEY(event,stage));
            CREATE TABLE IF NOT EXISTS results(id TEXT PRIMARY KEY, session TEXT NOT NULL REFERENCES sessions(id),
                at TEXT NOT NULL, data TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS discarded_files(path TEXT PRIMARY KEY);
            CREATE TABLE IF NOT EXISTS remote_history(patient TEXT PRIMARY KEY, submission TEXT NOT NULL,
                session TEXT, kind TEXT NOT NULL, captured TEXT NOT NULL, data TEXT NOT NULL);
        """)
        for table in ("sessions", "events"):
            if "clock_ms" not in {
                row[1] for row in self.db.execute(f"PRAGMA table_info({table})")
            }:
                self.db.execute(
                    f"ALTER TABLE {table} ADD COLUMN clock_ms INTEGER"
                )
        saved = self.get(CLOCK_SYNC, {}) or {}
        try:
            offset = saved.get("offset_s")
            if offset is None:
                offset = float(saved.get("offset_ms", 0)) / 1000.0
            self.clock_offset = float(offset)
        except (TypeError, ValueError):
            self.clock_offset = 0.0
        self._inflight = set()
        if os.name == "posix":
            self.root.chmod(0o700)
            (self.root / "tab.sqlite3").chmod(0o600)
        self.clean_discarded_files()

    @contextmanager
    def transaction(self):
        with self.lock, self.db:
            yield

    def rows(self, sql, args=()):
        with self.lock:
            return [dict(row) for row in self.db.execute(sql, args)]

    def clock_ms(self):
        return round(self.clock_offset * 1000)

    def begin_job(self, key):
        with self.lock:
            self._inflight.add(key)

    def finish_job(self, key):
        with self.lock:
            self._inflight.discard(key)

    def now(self):
        """Authority-aligned tab time, offset from Module 1 when measured."""
        if not self.clock_offset:
            return now()
        return (
            datetime.now(timezone.utc) + timedelta(seconds=self.clock_offset)
        ).isoformat(timespec="milliseconds")

    def get(self, key, default=None):
        row = self.rows("SELECT v FROM kv WHERE k=?", (key,))
        return json.loads(row[0]["v"]) if row else default

    def _put(self, key, value):
        self.db.execute("INSERT OR REPLACE INTO kv VALUES(?,?)", (key, pack(value)))

    def put(self, key, value):
        with self.transaction():
            self._put(key, value)

    def _cache(self, p):
        key = p["patient_id"]
        old = self.patient(key)
        if old and old.get("profile_revision", 0) > p.get("profile_revision", 0):
            return
        edit = self.db.execute(
            "SELECT request FROM jobs WHERE op='edit_patient' AND done=0 "
            "AND json_extract(request,'$.patient_id')=? ORDER BY rowid DESC LIMIT 1",
            (key,),
        ).fetchone()
        if edit:
            change = json.loads(edit[0])
            p = dict(p, **{k: change[k] for k in ("name", "age", "sex")})
            p.pop("mobile_number", None)
            if change.get("mobile_number"):
                p["mobile_number"] = change["mobile_number"]
        terms = " ".join(
            str(p.get(k) or "") for k in ("name", "patient_id", "patient_code")
        ).casefold()
        self.db.execute(
            "INSERT INTO patients VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data,search=excluded.search",
            (key, pack(p), terms),
        )

    def cache(self, patients):
        with self.transaction():
            for patient in patients:
                self._cache(patient)

    def prune(self, keep):
        """Drop cached patients the main unit no longer lists.

        The directory is read a page at a time, so a complete sweep is the only
        reliable statement that a registration is gone. Local drafts and
        patients still referenced by a visit keep their cached profile for
        history, but are hidden from the selectable directory.
        """
        keep = set(keep)
        with self.transaction():
            for row in self.rows("SELECT id,data FROM patients"):
                key = row["id"]
                if key in keep or key.startswith("draft-"):
                    continue
                self.db.execute("DELETE FROM remote_history WHERE patient=?", (key,))
                if self.db.execute(
                    "SELECT 1 FROM sessions WHERE patient=? LIMIT 1", (key,)
                ).fetchone():
                    data = json.loads(row["data"])
                    if not data.get("main_deleted"):
                        data["main_deleted"] = True
                        self.db.execute(
                            "UPDATE patients SET data=? WHERE id=?",
                            (pack(data), key),
                        )
                    continue
                self.db.execute("DELETE FROM patients WHERE id=?", (key,))

    def patients(self, search="", offset=0):
        rows = self.rows(
            "SELECT data FROM patients WHERE instr(search,?)>0 "
            "AND coalesce(json_extract(data,'$.main_deleted'),0)=0 "
            "ORDER BY search LIMIT 12 OFFSET ?",
            (search.strip().casefold(), offset),
        )
        return [json.loads(row["data"]) for row in rows]

    def count_patients(self, search=""):
        row = self.db.execute(
            "SELECT COUNT(*) FROM patients WHERE instr(search,?)>0 "
            "AND coalesce(json_extract(data,'$.main_deleted'),0)=0",
            (search.strip().casefold(),),
        ).fetchone()
        return row[0] if row else 0

    def patient(self, key):
        row = self.rows("SELECT data FROM patients WHERE id=?", (key,))
        return json.loads(row[0]["data"]) if row else None

    def current(self):
        rows = self.rows("SELECT * FROM sessions WHERE phase IN ('active','saved')")
        return rows[0] if rows else None

    def _job(self, req, file=None):
        self.db.execute(
            "INSERT INTO jobs(id,op,request,file) VALUES(?,?,?,?)",
            (req["id"], req["op"], pack(req), file),
        )
        return req["id"]

    def register(self, profile, portrait=None):
        with self.transaction():
            key = self._job(dict(op="register", id=uid(), **profile))
            local = "draft-" + key
            self._cache(dict(profile, patient_id=local, provisional=True))
            if portrait:
                self._put("portrait_job:" + key, portrait)
                self._put("portrait:" + local, portrait)
            self._put("registration_form", {})
            return local

    def edit_patient(self, key, name, age, sex, mobile, portrait=None):
        profile = validate_profile(name, age, sex, mobile)
        with self.transaction():
            key = self.get("resolved:" + key, key)
            patient = self.patient(key)
            if not patient:
                raise ValueError("Select a saved patient.")
            self._job(dict(op="edit_patient", id=uid(), patient_id=key, **profile))
            if portrait:
                # Portrait copies stay tab-local; the main unit's edit_patient
                # request keeps its existing profile-only fields.
                self._put("portrait:" + key, portrait)
                if key.startswith("draft-"):
                    register_job = key[len("draft-") :]
                    if self.job(register_job):
                        self._put("portrait_job:" + register_job, portrait)
            self._cache(patient)
            return key

    def open(self, patient_id, consent):
        with self.transaction():
            if self.current() or not self.patient(patient_id):
                raise ValueError(
                    "Finish the open encounter and select a saved patient."
                )
            key, start = uid(), self.now()
            draft = dict(
                consent=bool(consent), provisional=True, original_patient_ref=patient_id
            )
            self.db.execute(
                "INSERT INTO sessions(id,patient,started,phase,draft,clock_ms) VALUES(?,?,?,'active',?,?)",
                (key, patient_id, start, pack(draft), self.clock_ms()),
            )
            if not patient_id.startswith("draft-"):
                self._job(
                    dict(
                        op="open",
                        id=key,
                        patient_id=patient_id,
                        expect_idle=True,
                        requested_started_at=start,
                    )
                )
            return key

    def job(self, key):
        rows = self.rows("SELECT * FROM jobs WHERE id=?", (key,))
        return rows[0] if rows else None

    def next_job(self, bulk):
        rows = self.rows(
            "SELECT * FROM jobs j WHERE done=0 AND due<=? AND (file IS NOT NULL)=? "
            "AND (op!='edit_patient' OR (json_extract(request,'$.patient_id') NOT LIKE 'draft-%' "
            "AND NOT EXISTS (SELECT 1 FROM jobs e WHERE e.op='edit_patient' AND e.done=0 "
            "AND e.rowid<j.rowid AND json_extract(e.request,'$.patient_id')=json_extract(j.request,'$.patient_id')))) "
            "ORDER BY (op='discard') DESC,rowid LIMIT 1",
            (time.time(), int(bulk)),
        )
        return rows[0] if rows else None

    def retry(self, key, error):
        text = str(error)[:180]
        permanent = "select a registered patient" in text.casefold()
        removed = False
        with self.transaction():
            if permanent:
                job = self.job(key)
                self.db.execute(
                    "UPDATE jobs SET attempts=attempts+1,error=?,done=-2 WHERE id=?",
                    (text, key),
                )
                if job:
                    req = json.loads(job["request"])
                    if req.get("op") == "open":
                        sid = req.get("id") or key
                        self.db.execute(
                            "UPDATE sessions SET phase='closed',ended=coalesce(ended,?) "
                            "WHERE id=? AND phase IN ('active','saved') AND released=0 "
                            "AND json_extract(draft,'$.provisional')=1",
                            (self.now(), sid),
                        )
                    elif req.get("op") == "discard":
                        sid = req.get("session_id")
                        if sid:
                            self._remove_encounter(sid)
                            removed = True
            else:
                self.db.execute(
                    "UPDATE jobs SET attempts=attempts+1,error=?,due=?+min(60,2*(1<<min(attempts,5))) WHERE id=?",
                    (text, time.time(), key),
                )
        if removed:
            self.clean_discarded_files()

    def wake(self):
        with self.transaction():
            self.db.execute("UPDATE jobs SET due=0 WHERE done=0")

    def _ack(self, key, receipt):
        stage = receipt.get("state")
        if stage not in (*STAGES, "rejected"):
            return
        old = self.db.execute("SELECT stage FROM events WHERE id=?", (key,)).fetchone()
        if not old or (
            old[0] in ("gateway", "uploaded")
            and stage not in STAGES[STAGES.index(old[0]) :]
        ):
            return
        at = self.now()
        self.db.execute(
            "INSERT OR IGNORE INTO receipts VALUES(?,?,?)", (key, stage, at)
        )
        self.db.execute(
            "UPDATE events SET stage=?,detail=?,receipt_at=?,original_state=coalesce(?,original_state) WHERE id=?",
            (
                stage,
                str(receipt.get("detail", ""))[:200],
                at,
                receipt.get("media_gateway"),
                key,
            ),
        )

    def receipt(self, key, receipt):
        with self.transaction():
            self._ack(key, receipt)

    def _send(self, event):
        # Deterministic command ID survives a tab restart or lost reply.
        key = str(uuid.uuid5(uuid.UUID(event), "release"))
        if not self.job(key):
            self._job(dict(op="send", id=key, submission_id=event))

    def _capture_ready(self, session, at):
        draft = session["draft"]
        if isinstance(draft, str):
            draft = json.loads(draft)
        if session["phase"] == "deleting" or draft.get("provisional"):
            return False
        return _parse_time(at) >= _parse_time(draft["authority_started_at"])

    def _queue_capture(self, session_id, event):
        if self.job(event["id"]):
            return
        rows = self.rows("SELECT * FROM sessions WHERE id=?", (session_id,))
        if not rows or not self._capture_ready(rows[0], event["at"]):
            return
        ctx = rows[0]
        self._job(
            dict(
                op="capture",
                id=event["id"],
                session_id=session_id,
                patient_id=ctx["patient"],
                captured_at=event["at"],
                kind=event["kind"],
                data=event["data"],
            ),
            event.get("file"),
        )

    def complete(self, job, reply):
        req = json.loads(job["request"])
        op, key = req["op"], req["id"]
        with self.transaction():
            current_job = self.job(key)
            if not current_job or current_job["done"]:
                return
            if op == "register":
                local, actual = "draft-" + key, reply["patient_id"]
                self.db.execute(
                    "UPDATE jobs SET request=json_set(request,'$.patient_id',?) WHERE op='edit_patient' "
                    "AND done=0 AND json_extract(request,'$.patient_id')=?", (actual, local)
                )
                self._cache(reply)
                self.db.execute(
                    "UPDATE sessions SET patient=? WHERE patient=?", (actual, local)
                )
                self.db.execute("DELETE FROM patients WHERE id=?", (local,))
                self._put("resolved:" + local, actual)
                portrait = self.get("portrait_job:" + key)
                if portrait:
                    self._put("portrait:" + actual, portrait)
                ctx = self.current()
                if (
                    ctx
                    and ctx["patient"] == actual
                    and ctx["phase"] == "active"
                    and not self.job(ctx["id"])
                ):
                    self._job(
                        dict(
                            op="open",
                            id=ctx["id"],
                            patient_id=actual,
                            expect_idle=True,
                            requested_started_at=ctx["started"],
                        )
                    )
            elif op == "edit_patient":
                if reply.get("patient_id") != req["patient_id"]:
                    raise ValueError("Unexpected patient acknowledgement.")
            elif op == "discard":
                if reply.get("session_id") != req["session_id"] or type(reply.get("discarded")) is not bool:
                    raise ValueError("Unexpected encounter acknowledgement.")
                sid = req["session_id"]
                if reply["discarded"]:
                    self._remove_encounter(sid)
                else:
                    # Another client already released data. Keep this visit in history.
                    self.db.execute("UPDATE sessions SET phase='closed',ended=coalesce(ended,?) WHERE id=?", (self.now(), sid))
                    self.db.execute("UPDATE jobs SET done=0 WHERE done=-1 AND " + self._session_jobs, (sid, sid))
            elif op == "open":
                if (
                    reply.get("patient_id") != req["patient_id"]
                    or reply.get("session_id") != key
                ):
                    raise ValueError(
                        "Main unit returned a different patient or session."
                    )
                ctx = self.rows("SELECT * FROM sessions WHERE id=?", (key,))[0]
                draft = json.loads(ctx["draft"])
                draft.update(
                    provisional=False, authority_started_at=reply["started_at"]
                )
                self.db.execute(
                    "UPDATE sessions SET draft=? WHERE id=?", (pack(draft), key)
                )
                for e in self.events(key):
                    self._queue_capture(key, e)
                if ctx["phase"] == "closed":
                    self._job(
                        dict(
                            op="close",
                            id=uid(),
                            patient_id=ctx["patient"],
                            session_id=key,
                        )
                    )
            elif op in ("capture", "send"):
                target = key if op == "capture" else req["submission_id"]
                if reply.get("submission_id") != target:
                    raise ValueError("Unexpected submission acknowledgement.")
                self._ack(target, reply)
                released = self.db.execute(
                    "SELECT s.released FROM sessions s JOIN events e ON e.session=s.id "
                    "WHERE e.id=? AND e.withdrawn=0",
                    (target,),
                ).fetchone()
                if op == "capture" and released and released[0]:
                    self._send(target)
            self.db.execute(
                "UPDATE jobs SET done=1,reply=?,error=NULL WHERE id=?",
                (pack(reply), key),
            )
            if op == "edit_patient":
                self._cache(reply)
        if op == "discard":
            self.clean_discarded_files()

    # Send jobs only contain a submission ID. Every capture/open/close has the session in its request or ID.
    _session_jobs = """op IN ('open','close','capture','send') AND
        (coalesce(json_extract(request,'$.session_id'),id)=? OR
         json_extract(request,'$.submission_id') IN (SELECT id FROM events WHERE session=?))"""

    def discard(self, sid):
        with self.transaction():
            rows = self.rows("SELECT * FROM sessions WHERE id=?", (sid,))
            if not rows or rows[0]["phase"] == "deleting":
                return
            ctx = rows[0]
            released = self.db.execute(
                "SELECT 1 FROM events WHERE session=? AND stage NOT IN ('local','draft') LIMIT 1", (sid,)
            ).fetchone()
            if ctx["phase"] not in ("active", "saved") or ctx["released"] or released:
                raise ValueError("Only an unreleased encounter can be deleted.")
            if not self.job(sid) and json.loads(ctx["draft"]).get("provisional"):
                self._remove_encounter(sid)
            else:
                self.db.execute("UPDATE jobs SET done=-1 WHERE done=0 AND " + self._session_jobs, (sid, sid))
                self.db.execute("UPDATE sessions SET phase='deleting' WHERE id=?", (sid,))
                self._job(dict(op="discard", id=uid(), session_id=sid, patient_id=ctx["patient"]))
        self.clean_discarded_files()

    def _remove_encounter(self, sid):
        self.db.execute("INSERT OR IGNORE INTO discarded_files SELECT file FROM events "
                        "WHERE session=? AND file IS NOT NULL", (sid,))
        journal = self.get("audio_chunk")
        if journal and journal["session"] == sid:
            self.db.execute("INSERT OR IGNORE INTO discarded_files VALUES(?)", (journal["path"],))
            self._put("audio_chunk", None)
        self.db.execute("DELETE FROM jobs WHERE " + self._session_jobs, (sid, sid))
        self.db.execute("DELETE FROM receipts WHERE event IN (SELECT id FROM events WHERE session=?)", (sid,))
        for table in ("results", "events"):
            self.db.execute(f"DELETE FROM {table} WHERE session=?", (sid,))
        self.db.execute("DELETE FROM sessions WHERE id=?", (sid,))

    def clean_discarded_files(self):
        with self.transaction():
            for row in self.rows("SELECT path FROM discarded_files"):
                path = Path(row["path"])
                if path.parent.resolve() == self.media.resolve():
                    try:
                        path.unlink(missing_ok=True)
                    except OSError:
                        continue
                self.db.execute("DELETE FROM discarded_files WHERE path=?", (str(path),))

    def draft(self, session, **changes):
        with self.transaction():
            current = self.current()
            if not current or current["id"] != session or current["phase"] != "active":
                raise ValueError("This encounter is no longer open.")
            values = json.loads(current["draft"])
            values.update(changes)
            self.db.execute(
                "UPDATE sessions SET draft=? WHERE id=?", (pack(values), session)
            )
            return values

    def space(self, extra=0):
        if shutil.disk_usage(self.root).free < 32 * 1024 * 1024 + extra:
            raise ValueError(
                "Storage low. Keep existing records and ask for maintenance."
            )
        if (
            extra
            and sum(p.stat().st_size for p in self.media.iterdir() if p.is_file())
            + extra
            > 512 * 1024 * 1024
        ):
            raise ValueError(
                "Media storage full. Save the encounter and contact maintenance."
            )

    def _event(self, ctx, kind, data, at, key, file=None, tab_clock=True, clock_ms=None):
        draft = json.loads(ctx["draft"])
        payload = dict(
            data,
            device_id=socket.gethostname(),
            operator_id=None,
            capture_session_ref=ctx["id"],
            capture_patient_ref=draft.get("original_patient_ref", ctx["patient"]),
        )
        req = dict(
            op="capture",
            id=key,
            session_id=ctx["id"],
            patient_id=ctx["patient"],
            captured_at=at,
            kind=kind,
            data=payload,
        )
        if (
            len(pack(req).encode()) > 15100
            or len(json.dumps(payload, separators=(",", ":")).encode()) > 12000
        ):
            raise ValueError("Capture is too large. Use a shorter note or clip.")
        stamp_clock = self.clock_ms() if tab_clock else CLOCK_AUTHORITY
        if tab_clock and clock_ms is not None:
            stamp_clock = int(clock_ms)
        self.db.execute(
            "INSERT INTO events(id,session,kind,at,data,file,clock_ms) VALUES(?,?,?,?,?,?,?)",
            (
                key,
                ctx["id"],
                kind,
                at,
                pack(payload),
                file,
                stamp_clock,
            ),
        )
        if not draft.get("provisional") and self._capture_ready(
            dict(draft=draft, phase=ctx["phase"]), at
        ):
            self._job(req, file)
        return key

    def event(
        self,
        session,
        kind,
        data,
        at=None,
        file=None,
        key=None,
        tab_clock=True,
        clock_ms=None,
    ):
        with self.transaction():
            ctx = self.current()
            if not ctx or ctx["id"] != session or ctx["phase"] != "active":
                raise ValueError("Capture belongs to a different or closed encounter.")
            self.space()
            return self._event(
                ctx,
                kind,
                data,
                at or self.now(),
                key or uid(),
                file,
                tab_clock=tab_clock,
                clock_ms=clock_ms,
            )

    def events(self, session):
        rows = self.rows(
            "SELECT * FROM events WHERE session=? AND withdrawn=0 ORDER BY at,rowid",
            (session,),
        )
        for row in rows:
            row["data"] = json.loads(row["data"])
        return rows

    def cache_results(self, session, page):
        with self.transaction():
            if not self.db.execute("SELECT 1 FROM sessions WHERE id=? AND phase!='deleting'", (session,)).fetchone():
                return
            for item in page:
                if item.get("kind") not in ("care", "transcript") or self.job(
                    item["submission_id"]
                ):
                    continue
                self.db.execute(
                    "INSERT OR IGNORE INTO results VALUES(?,?,?,?)",
                    (item["submission_id"], session, item["captured_at"], pack(item)),
                )

    def results(self, session):
        return [
            json.loads(row["data"])
            for row in self.rows(
                "SELECT data FROM results WHERE session=? ORDER BY at", (session,)
            )
        ]

    def cache_remote_history(self, patient, items):
        """Keep only the patient's latest cloud history entry for the profile page.

        Module 1 serves one newest row per patient; this store keeps the same
        single entry so the screen never renders a whole cloud history. A late
        older answer does not replace a newer cached entry.
        """
        newest = max(items, key=lambda item: item["captured_at"]) if items else None
        if not newest:
            return
        with self.transaction():
            row = self.db.execute(
                "SELECT captured FROM remote_history WHERE patient=?", (patient,)
            ).fetchone()
            if row and row["captured"] > newest["captured_at"]:
                return
            self.db.execute("DELETE FROM remote_history WHERE patient=?", (patient,))
            self.db.execute(
                "INSERT OR REPLACE INTO remote_history VALUES(?,?,?,?,?,?)",
                (
                    patient,
                    newest["submission_id"],
                    newest.get("session_id"),
                    newest["kind"],
                    newest["captured_at"],
                    pack(newest.get("data") or {}),
                ),
            )

    def remote_history(self, patient):
        for row in self.rows(
            "SELECT submission AS submission_id, session AS session_id, kind, "
            "captured AS captured_at, data FROM remote_history WHERE patient=?",
            (patient,),
        ):
            return dict(row, data=json.loads(row["data"]))
        return None

    def finalize(self, session, statuses):
        with self.transaction():
            ctx = self.current()
            if not ctx or ctx["id"] != session:
                raise ValueError("Select the current encounter.")
            if ctx["phase"] == "saved":
                return ctx["fixed"]
            self.space()
            stamp, key = self.now(), uid()
            draft = json.loads(ctx["draft"])
            data = dict(
                record_type="encounter_review",
                text="Encounter review",
                quality="Operator reviewed",
                started_at=ctx["started"],
                ended_at=stamp,
                measurements=statuses,
                language=draft.get("language", "en"),
                **OPERATOR,
            )
            self._event(ctx, "input", data, stamp, key)
            self.db.execute(
                "UPDATE sessions SET phase='saved',ended=?,fixed=? WHERE id=?",
                (stamp, key, session),
            )
            return key

    def again(self, session):
        with self.transaction():
            ctx = self.current()
            if (
                not ctx
                or ctx["id"] != session
                or ctx["released"]
                or ctx["phase"] != "saved"
            ):
                raise ValueError("Only an unreleased encounter can be reopened.")
            self.db.execute("UPDATE events SET withdrawn=1 WHERE id=?", (ctx["fixed"],))
            self.db.execute(
                "UPDATE sessions SET phase='active',ended=NULL,fixed=NULL WHERE id=?",
                (session,),
            )

    def release(self, session=None):
        with self.transaction():
            clause, args = (" AND id=?", (session,)) if session else ("", ())
            self.db.execute(
                "UPDATE sessions SET released=1 WHERE phase IN ('saved','closed')"
                + clause,
                args,
            )
            for row in self.db.execute(
                "SELECT e.id FROM events e JOIN sessions s ON s.id=e.session WHERE s.released=1 "
                "AND e.withdrawn=0 AND e.stage IN ('draft','rejected')"
            ):
                self._send(row[0])

    def close(self, session):
        with self.transaction():
            ctx = self.current()
            if not ctx or ctx["id"] != session or ctx["phase"] != "saved":
                raise ValueError("Review and save this encounter first.")
            if not json.loads(ctx["draft"]).get("provisional"):
                self._job(
                    dict(
                        op="close",
                        id=uid(),
                        patient_id=ctx["patient"],
                        session_id=session,
                    )
                )
            self.db.execute("UPDATE sessions SET phase='closed' WHERE id=?", (session,))

    def delivery(self, session):
        events = self.events(session)
        stages = [e["stage"] for e in events]
        if "rejected" in stages:
            return "rejected"
        return min(stages, key=STAGES.index) if stages else "local"

    def sync_clock(self, authority_time, local_before=None, local_after=None):
        """Measure Module 1's clock and correct unacknowledged tab timestamps.

        Module 2 has no RTC. When it connects with a skewed clock, timestamps
        recorded locally (including an active encounter, its pending jobs and
        an in-progress audio chunk) are shifted by the measured delay before
        capture jobs are reconsidered, so they stop failing the Module 1
        session-time check.
        """
        try:
            authority = _parse_time(authority_time)
        except (TypeError, ValueError):
            return dict(changed=False, offset_ms=self.clock_ms())
        try:
            before = (
                _parse_time(local_before)
                if local_before is not None
                else datetime.now(timezone.utc)
            )
            after = (
                _parse_time(local_after)
                if local_after is not None
                else datetime.now(timezone.utc)
            )
        except (TypeError, ValueError):
            before = after = datetime.now(timezone.utc)
        if after < before:
            before, after = after, before
        local_mid = before + (after - before) / 2
        measured_ms = round((authority - local_mid).total_seconds() * 1000)
        with self.transaction():
            old_ms = self.clock_ms()
            changed = abs(measured_ms - old_ms) >= round(
                CLOCK_CORRECTION_SECONDS * 1000
            )
            # Ignore sub-second jitter in the measured offset, but still scan
            # for records left at an older offset (for example a capture that
            # was in flight during the previous correction).
            target_ms = measured_ms if changed else old_ms
            session_ids = []
            for row in self.rows(
                "SELECT id FROM sessions WHERE released=0 AND "
                "(clock_ms IS NULL OR clock_ms != ?) AND "
                "(phase IN ('active','saved') OR EXISTS("
                "SELECT 1 FROM events e WHERE e.session=sessions.id AND e.stage='local'))",
                (target_ms,),
            ):
                if row["id"] not in self._inflight:
                    session_ids.append(row["id"])
            for sid in session_ids:
                rows = self.rows("SELECT * FROM sessions WHERE id=?", (sid,))
                if not rows:
                    continue
                row = rows[0]
                if sid in self._inflight:
                    continue
                legacy = row["clock_ms"] is None
                delta = target_ms if legacy else target_ms - row["clock_ms"]
                if delta == 0 and not legacy:
                    continue
                started = _shift_time(row["started"], delta)
                ended = _shift_time(row["ended"], delta)
                self.db.execute(
                    "UPDATE sessions SET started=?,ended=?,clock_ms=? WHERE id=?",
                    (started, ended, target_ms, sid),
                )
            event_ids = []
            for row in self.rows(
                "SELECT id FROM events WHERE stage='local' AND "
                "(clock_ms IS NULL OR (clock_ms != ? AND clock_ms != ?))",
                (target_ms, CLOCK_AUTHORITY),
            ):
                if row["id"] not in self._inflight:
                    event_ids.append(row["id"])
            for eid in event_ids:
                rows = self.rows("SELECT * FROM events WHERE id=?", (eid,))
                if not rows:
                    continue
                row = rows[0]
                if (
                    row["stage"] != "local"
                    or row["clock_ms"] == CLOCK_AUTHORITY
                    or eid in self._inflight
                ):
                    continue
                data = json.loads(row["data"])
                legacy = row["clock_ms"] is None
                if legacy and not _tab_clock_event(row["kind"], data):
                    self.db.execute(
                        "UPDATE events SET clock_ms=? WHERE id=?",
                        (CLOCK_AUTHORITY, eid),
                    )
                    continue
                job = self.job(eid)
                if job:
                    if job["op"] != "capture" or job["done"]:
                        continue
                    error = (job["error"] or "").lower()
                    # A capture accepted by Module 1 whose reply was lost is
                    # replayed by digest. Changing its request would be
                    # rejected as reusing an event ID with different content.
                    if job["attempts"] > 0 and "outside session" not in error:
                        continue
                delta = target_ms if legacy else target_ms - row["clock_ms"]
                if delta == 0:
                    if legacy:
                        self.db.execute(
                            "UPDATE events SET clock_ms=? WHERE id=?",
                            (target_ms, eid),
                        )
                    continue
                new_at = _shift_time(row["at"], delta)
                new_data = _shift_payload(data, delta)
                self.db.execute(
                    "UPDATE events SET at=?,data=?,clock_ms=? WHERE id=?",
                    (new_at, pack(new_data), target_ms, eid),
                )
                sessions = self.rows(
                    "SELECT * FROM sessions WHERE id=?", (row["session"],)
                )
                ready = bool(sessions) and self._capture_ready(
                    sessions[0], new_at
                )
                if job:
                    if ready:
                        req = json.loads(job["request"])
                        req["captured_at"] = new_at
                        req["data"] = new_data
                        if job["attempts"] > 0:
                            self.db.execute(
                                "UPDATE jobs SET request=?,due=0,error=NULL,attempts=0 "
                                "WHERE id=? AND done=0",
                                (pack(req), eid),
                            )
                        else:
                            self.db.execute(
                                "UPDATE jobs SET request=? WHERE id=? AND done=0",
                                (pack(req), eid),
                            )
                    else:
                        self.db.execute(
                            "DELETE FROM jobs WHERE id=? AND done=0", (eid,)
                        )
                elif ready and sessions:
                    ctx = sessions[0]
                    self._job(
                        dict(
                            op="capture",
                            id=eid,
                            session_id=row["session"],
                            patient_id=ctx["patient"],
                            captured_at=new_at,
                            kind=row["kind"],
                            data=new_data,
                        ),
                        row["file"],
                    )
            journal = self.get("audio_chunk")
            if journal and journal.get("clock_ms") != target_ms:
                used = journal.get("clock_ms") or 0
                delta = target_ms - used
                self._put(
                    "audio_chunk",
                    dict(
                        journal,
                        at=_shift_time(journal.get("at"), delta),
                        clock_ms=target_ms,
                    ),
                )
            if changed:
                self.clock_offset = target_ms / 1000.0
                self._put(
                    CLOCK_SYNC,
                    dict(
                        offset_s=self.clock_offset,
                        offset_ms=target_ms,
                        authority_at=authority.isoformat(),
                        local_at=local_mid.isoformat(),
                        synced_at=authority.isoformat(),
                    ),
                )
        return dict(
            changed=changed,
            offset_ms=self.clock_ms(),
            previous_offset_ms=old_ms,
            measured_offset_ms=measured_ms,
        )

    def file_meta(self, path, content_type):
        path = Path(path)
        with path.open("rb") as src:
            digest = hashlib.file_digest(src, "sha256").hexdigest()
        return dict(size=path.stat().st_size, sha256=digest, content_type=content_type)
