"""Exercise the tab's durable workflows using only temporary, fictional data."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from instruments import Guide, measurement_text, unrecorded_reading
from link import Workers
from media import Audio
from store import Store, uid, validate_profile


class TabWorkflow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = Store(self.tmp.name)
        self.addCleanup(lambda: self.store.db.close())
        self.patient = validate_profile("Test Profile", 30, "Other")

    def reg(self):
        return self.store.register(self.patient)

    def test_process_loss_keeps_unfinished_visit(self):
        child = """from store import Store
import os,sys
s=Store(sys.argv[1])
patient=s.register(dict(name='Fictional restart check',age=35,sex='Other'))
session=s.open(patient,False)
s.event(session,'note',dict(text='Before interruption',quality='Operator entered'))
os._exit(19)
"""
        result = subprocess.run(
            [sys.executable, "-B", "-c", child, self.tmp.name],
            cwd=Path(__file__).resolve().parents[1],
            timeout=10,
        )
        self.assertEqual(result.returncode, 19)
        ctx = self.store.current()
        self.assertEqual(ctx["phase"], "active")
        self.assertEqual(
            self.store.events(ctx["id"])[0]["data"]["text"], "Before interruption"
        )

    def authority(self, draft, number=1):
        actual = dict(self.patient, patient_id=f"IMM-20261210-AABBCCDD-{number:05}")
        self.store.complete(self.store.job(draft[6:]), actual)
        return actual["patient_id"]

    def test_two_offline_patients_and_restart(self):
        a, b = self.reg(), self.reg()
        self.assertNotEqual(a, b)
        self.assertEqual(len(self.store.patients("PROFILE")), 2)
        sid = self.store.open(a, False)
        event = self.store.event(sid, "note", dict(text="Example", quality="Entered"))
        self.store.db.close()
        self.store = Store(self.tmp.name)
        self.assertEqual(self.store.current()["id"], sid)
        self.assertIsNone(self.store.job(event))
        identity = self.authority(a)
        self.assertEqual(self.store.current()["patient"], identity)
        self.assertEqual(self.store.events(sid)[0]["data"]["capture_patient_ref"], a)
        self.assertEqual(self.store.patient(b)["patient_id"], b)

    def test_authority_times_and_idempotent_delivery(self):
        a = self.reg()
        pid = self.authority(a)
        sid = self.store.open(pid, False)
        ctx = self.store.current()
        started = ctx["started"]
        self.store.complete(
            self.store.job(sid),
            dict(session_id=sid, patient_id=pid, started_at=started),
        )
        event = self.store.event(sid, "note", dict(text="Sample", quality="entered"))
        fixed = self.store.finalize(sid, {"bp": {"state": "Unavailable"}})
        self.assertEqual(self.store.finalize(sid, {}), fixed)
        self.store.release(sid)
        self.assertEqual(self.store.delivery(sid), "local")
        for eid in (event, fixed):
            job = self.store.job(eid)
            self.store.complete(job, dict(submission_id=eid, state="draft"))
            self.store.complete(job, dict(submission_id=eid, state="draft"))
            send = next(
                row
                for row in self.store.rows("SELECT * FROM jobs WHERE op='send'")
                if json.loads(row["request"])["submission_id"] == eid
            )
            self.store.complete(send, dict(submission_id=eid, state="pending"))
            self.store.receipt(eid, dict(state="gateway", detail="durable"))
        self.assertEqual(self.store.delivery(sid), "gateway")
        self.store.receipt(event, dict(state="uploaded"))
        self.assertEqual(self.store.delivery(sid), "gateway")
        self.store.receipt(fixed, dict(state="uploaded"))
        self.store.receipt(fixed, dict(state="pending"))
        self.assertEqual(self.store.delivery(sid), "uploaded")
        self.assertEqual(len(self.store.rows("SELECT id FROM jobs WHERE op='send'")), 2)

    def test_older_events_keep_capture_time(self):
        a = self.reg()
        sid = self.store.open(a, False)
        e = self.store.event(sid, "note", {"text": "Draft", "quality": "Entered"})
        original = self.store.events(sid)[0]["at"]
        pid = self.authority(a)
        later = (datetime.now(timezone.utc) + timedelta(seconds=1)).isoformat()
        self.store.complete(
            self.store.job(sid), dict(session_id=sid, patient_id=pid, started_at=later)
        )
        self.assertIsNone(self.store.job(e))
        self.assertEqual(self.store.events(sid)[0]["at"], original)

    def test_clock_behind_corrects_recorded_timestamps_and_requeues(self):
        raw = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(hours=18)
        authority_start = raw + timedelta(hours=18, seconds=30)
        authority_sync = raw + timedelta(hours=18, seconds=60)
        pid = self.authority(self.reg())
        with patch("store.now", return_value=raw.isoformat()):
            sid = self.store.open(pid, False)
        self.store.complete(
            self.store.job(sid),
            dict(
                session_id=sid,
                patient_id=pid,
                started_at=authority_start.isoformat(),
            ),
        )
        late = self.store.event(
            sid,
            "note",
            dict(text="Recorded after authority start", quality="Entered"),
            at=(raw + timedelta(seconds=40)).isoformat(),
        )
        older = self.store.event(
            sid,
            "note",
            dict(text="Recorded before authority start", quality="Entered"),
            at=(raw + timedelta(seconds=10)).isoformat(),
        )
        with patch("store.now", return_value=(raw + timedelta(seconds=50)).isoformat()):
            fixed = self.store.finalize(sid, {"bp": {"state": "Unavailable"}})
        chunk = uid()
        self.store.put(
            "audio_chunk",
            dict(
                id=chunk,
                path=str(self.store.media / (chunk + ".wav")),
                at=(raw + timedelta(seconds=45)).isoformat(),
                clock_ms=0,
                session=sid,
                stream=uid(),
                index=0,
                language="bn",
                gap=False,
            ),
        )
        result = self.store.sync_clock(
            authority_sync.isoformat(),
            (raw + timedelta(seconds=59.9)).isoformat(),
            (raw + timedelta(seconds=60.1)).isoformat(),
        )
        offset = timedelta(hours=18)
        self.assertTrue(result["changed"])
        self.assertEqual(self.store.clock_ms(), 18 * 60 * 60 * 1000)
        self.assertEqual(
            self.store.get("clock_sync")["offset_ms"], 18 * 60 * 60 * 1000
        )
        ctx = self.store.rows("SELECT * FROM sessions WHERE id=?", (sid,))[0]
        self.assertEqual(datetime.fromisoformat(ctx["started"]), raw + offset)
        events = {e["id"]: e for e in self.store.events(sid)}
        self.assertEqual(
            datetime.fromisoformat(events[late]["at"]),
            raw + offset + timedelta(seconds=40),
        )
        self.assertEqual(
            datetime.fromisoformat(events[older]["at"]),
            raw + offset + timedelta(seconds=10),
        )
        late_job = self.store.job(late)
        self.assertIsNotNone(late_job)
        self.assertEqual(
            json.loads(late_job["request"])["captured_at"], events[late]["at"]
        )
        self.assertIsNone(self.store.job(older))
        self.assertEqual(events[older]["stage"], "local")
        fixed_job = self.store.job(fixed)
        self.assertIsNotNone(fixed_job)
        fixed_data = events[fixed]["data"]
        self.assertEqual(
            datetime.fromisoformat(fixed_data["started_at"]), raw + offset
        )
        self.assertEqual(
            datetime.fromisoformat(fixed_data["ended_at"]),
            raw + offset + timedelta(seconds=50),
        )
        journal = self.store.get("audio_chunk")
        self.assertEqual(
            datetime.fromisoformat(journal["at"]),
            raw + offset + timedelta(seconds=45),
        )
        self.assertEqual(journal["clock_ms"], 18 * 60 * 60 * 1000)

    def test_clock_ahead_requeues_rejected_capture_without_changing_identity(self):
        raw = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(hours=1)
        actual = raw - timedelta(hours=1)
        authority_start = actual + timedelta(seconds=10)
        pid = self.authority(self.reg())
        with patch("store.now", return_value=raw.isoformat()):
            sid = self.store.open(pid, False)
        self.store.complete(
            self.store.job(sid),
            dict(
                session_id=sid,
                patient_id=pid,
                started_at=authority_start.isoformat(),
            ),
        )
        with patch("store.now", return_value=(raw + timedelta(seconds=20)).isoformat()):
            event = self.store.event(
                sid, "note", dict(text="Ahead clock", quality="Entered")
            )
        job = self.store.job(event)
        self.assertIsNotNone(job)
        self.store.retry(job["id"], "Capture time outside session")
        result = self.store.sync_clock(
            (actual + timedelta(seconds=30)).isoformat(),
            (raw + timedelta(seconds=29.9)).isoformat(),
            (raw + timedelta(seconds=30.1)).isoformat(),
        )
        self.assertTrue(result["changed"])
        self.assertEqual(self.store.clock_ms(), -60 * 60 * 1000)
        ctx = self.store.rows("SELECT * FROM sessions WHERE id=?", (sid,))[0]
        self.assertEqual(datetime.fromisoformat(ctx["started"]), actual)
        row = self.store.events(sid)[0]
        self.assertEqual(row["id"], event)
        self.assertEqual(
            datetime.fromisoformat(row["at"]),
            actual + timedelta(seconds=20),
        )
        updated = self.store.job(event)
        self.assertEqual(updated["id"], event)
        self.assertEqual(updated["op"], "capture")
        self.assertEqual(updated["done"], 0)
        self.assertEqual(updated["attempts"], 0)
        self.assertIsNone(updated["error"])
        self.assertEqual(
            json.loads(updated["request"])["captured_at"], row["at"]
        )

    def test_clock_correction_survives_restart_with_persisted_offset(self):
        raw = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(hours=18)
        authority_start = raw + timedelta(hours=17, seconds=30)
        pid = self.authority(self.reg())
        with patch("store.now", return_value=raw.isoformat()):
            sid = self.store.open(pid, False)
        self.store.complete(
            self.store.job(sid),
            dict(
                session_id=sid,
                patient_id=pid,
                started_at=authority_start.isoformat(),
            ),
        )
        event = self.store.event(
            sid,
            "note",
            dict(text="Recorded while behind", quality="Entered"),
            at=(raw + timedelta(seconds=10)).isoformat(),
        )
        self.store.sync_clock(
            (raw + timedelta(hours=17)).isoformat(),
            raw.isoformat(),
            raw.isoformat(),
        )
        self.assertEqual(self.store.clock_ms(), 17 * 60 * 60 * 1000)
        self.assertIsNone(self.store.job(event))
        self.store.db.close()
        self.store = Store(self.tmp.name)
        self.assertEqual(self.store.clock_ms(), 17 * 60 * 60 * 1000)
        result = self.store.sync_clock(
            (raw + timedelta(hours=18)).isoformat(),
            raw.isoformat(),
            raw.isoformat(),
        )
        self.assertTrue(result["changed"])
        self.assertEqual(self.store.clock_ms(), 18 * 60 * 60 * 1000)
        ctx = self.store.rows("SELECT * FROM sessions WHERE id=?", (sid,))[0]
        self.assertEqual(datetime.fromisoformat(ctx["started"]), raw + timedelta(hours=18))
        row = self.store.events(sid)[0]
        self.assertEqual(
            datetime.fromisoformat(row["at"]),
            raw + timedelta(hours=18, seconds=10),
        )
        job = self.store.job(event)
        self.assertIsNotNone(job)
        self.assertEqual(
            json.loads(job["request"])["captured_at"], row["at"]
        )

    def test_inflight_capture_is_corrected_on_next_sync(self):
        raw = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(hours=18)
        authority_start = raw + timedelta(hours=17, seconds=30)
        pid = self.authority(self.reg())
        with patch("store.now", return_value=raw.isoformat()):
            sid = self.store.open(pid, False)
        self.store.complete(
            self.store.job(sid),
            dict(
                session_id=sid,
                patient_id=pid,
                started_at=authority_start.isoformat(),
            ),
        )
        event = self.store.event(
            sid,
            "note",
            dict(text="In flight during sync", quality="Entered"),
            at=(raw + timedelta(seconds=10)).isoformat(),
        )
        self.store.begin_job(event)
        first = self.store.sync_clock(
            (raw + timedelta(hours=18)).isoformat(),
            raw.isoformat(),
            raw.isoformat(),
        )
        self.assertTrue(first["changed"])
        self.assertEqual(
            datetime.fromisoformat(self.store.events(sid)[0]["at"]),
            raw + timedelta(seconds=10),
        )
        self.store.finish_job(event)
        second = self.store.sync_clock(
            (raw + timedelta(hours=18)).isoformat(),
            raw.isoformat(),
            raw.isoformat(),
        )
        self.assertFalse(second["changed"])
        row = self.store.events(sid)[0]
        self.assertEqual(
            datetime.fromisoformat(row["at"]),
            raw + timedelta(hours=18, seconds=10),
        )
        job = self.store.job(event)
        self.assertIsNotNone(job)
        self.assertEqual(json.loads(job["request"])["captured_at"], row["at"])

    def test_legacy_measurement_time_is_not_shifted_with_tab_clock(self):
        raw = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(hours=18)
        actual = raw + timedelta(hours=18)
        pid = self.authority(self.reg())
        with patch("store.now", return_value=raw.isoformat()):
            sid = self.store.open(pid, False)
        self.store.complete(
            self.store.job(sid),
            dict(
                session_id=sid,
                patient_id=pid,
                started_at=(actual - timedelta(seconds=5)).isoformat(),
            ),
        )
        legacy = self.store.event(
            sid,
            "note",
            dict(text="Legacy tab clock", quality="Entered"),
            at=(raw + timedelta(seconds=10)).isoformat(),
        )
        measured = self.store.event(
            sid,
            "input",
            dict(
                test="hr",
                value=72,
                source="MAX30102",
                captured_at=actual.isoformat(),
                quality="good",
            ),
            at=actual.isoformat(),
            tab_clock=False,
        )
        with self.store.transaction():
            self.store.db.execute(
                "UPDATE events SET clock_ms=NULL WHERE id IN (?,?)",
                (legacy, measured),
            )
        self.store.sync_clock(
            (actual + timedelta(seconds=20)).isoformat(),
            (raw + timedelta(seconds=19.9)).isoformat(),
            (raw + timedelta(seconds=20.1)).isoformat(),
        )
        rows = {e["id"]: e for e in self.store.events(sid)}
        self.assertEqual(
            datetime.fromisoformat(rows[legacy]["at"]),
            actual + timedelta(seconds=10),
        )
        self.assertIsNotNone(self.store.job(legacy))
        self.assertEqual(datetime.fromisoformat(rows[measured]["at"]), actual)
        self.assertEqual(
            json.loads(self.store.job(measured)["request"])["captured_at"],
            actual.isoformat(),
        )

    def test_worker_poll_applies_module1_time(self):
        class OnePoll:
            def __init__(self):
                self.calls = 0

            def is_set(self):
                self.calls += 1
                return self.calls > 1

            def wait(self, timeout):
                return True

        class Client:
            def call(self, request, file=None):
                self.requests.append(request)
                return {
                    "session": None,
                    "time": (
                        datetime.now(timezone.utc) + timedelta(seconds=30)
                    ).isoformat(),
                }

            def __init__(self):
                self.requests = []

        client = Client()
        workers = Workers(self.store, client)
        workers.stop = OnePoll()
        workers.signal.set()
        workers.poll()
        self.assertEqual(client.requests, [{"op": "live"}])
        self.assertAlmostEqual(self.store.clock_ms(), 30000, delta=5000)
        self.assertIn("time", workers.live)

    def test_worker_poll_syncs_once_per_connection_and_resyncs_after_reconnect(self):
        class Signal:
            def wait(self, timeout):
                return True
            def clear(self):
                pass
        class Stop:
            def __init__(self, runs):
                self.runs = runs
            def is_set(self):
                if self.runs <= 0:
                    return True
                self.runs -= 1
                return False
        class Client:
            def __init__(self, replies):
                self.replies = list(replies)
                self.requests = []
            def call(self, request, file=None):
                self.requests.append(request)
                reply = self.replies.pop(0)
                if isinstance(reply, Exception):
                    raise reply
                return dict(session=None, **reply)

        base = datetime.now(timezone.utc).replace(microsecond=0)
        aligned = dict(
            time=(base + timedelta(seconds=30)).isoformat(),
            time_cloud_synced=True,
        )
        client = Client(
            [
                aligned,
                aligned,
                OSError("main unit offline"),
                dict(
                    time=(base + timedelta(seconds=60)).isoformat(),
                    time_cloud_synced=True,
                ),
            ]
        )
        workers = Workers(self.store, client)
        workers.signal = Signal()
        sync = self.store.sync_clock
        with patch.object(self.store, "sync_clock", wraps=sync) as mocked:
            workers.stop = Stop(2)
            workers.poll()
            self.assertEqual(mocked.call_count, 1)
            self.assertTrue(workers.clock_synced)
            workers.stop = Stop(1)
            workers.poll()
            self.assertFalse(workers.clock_synced)
            workers.stop = Stop(1)
            workers.poll()
            self.assertEqual(mocked.call_count, 2)
            self.assertTrue(workers.clock_synced)
        self.assertAlmostEqual(self.store.clock_ms(), 60000, delta=5000)
        self.assertEqual(len(client.requests), 4)

    def test_worker_poll_resyncs_when_fallback_becomes_cloud_time(self):
        class Signal:
            def wait(self, timeout):
                return True
            def clear(self):
                pass
        class Stop:
            def __init__(self, runs):
                self.runs = runs
            def is_set(self):
                if self.runs <= 0:
                    return True
                self.runs -= 1
                return False
        class Client:
            def __init__(self, replies):
                self.replies = list(replies)
            def call(self, request, file=None):
                return dict(session=None, **self.replies.pop(0))

        base = datetime.now(timezone.utc).replace(microsecond=0)
        fallback = dict(
            time=(base + timedelta(seconds=30)).isoformat(),
            time_cloud_synced=False,
        )
        cloud = dict(
            time=(base + timedelta(seconds=90)).isoformat(),
            time_cloud_synced=True,
        )
        workers = Workers(self.store, Client([fallback, fallback, cloud, cloud]))
        workers.signal = Signal()
        sync = self.store.sync_clock
        with patch.object(self.store, "sync_clock", wraps=sync) as mocked:
            workers.stop = Stop(4)
            workers.poll()
        self.assertEqual(mocked.call_count, 2)
        self.assertTrue(workers.clock_synced)
        self.assertTrue(workers.clock_cloud_synced)
        self.assertAlmostEqual(self.store.clock_ms(), 90000, delta=5000)

    def test_persisted_clock_offset_keeps_time_when_main_unit_is_offline(self):
        raw = datetime.now(timezone.utc).replace(microsecond=0)
        self.store.sync_clock(
            (raw + timedelta(hours=3)).isoformat(), raw.isoformat(), raw.isoformat()
        )
        self.store.db.close()
        self.store = Store(self.tmp.name)
        self.assertAlmostEqual(
            (
                datetime.fromisoformat(self.store.now())
                - datetime.now(timezone.utc)
            ).total_seconds(),
            3 * 3600,
            delta=5,
        )

    def test_retakes_preserve_originals_and_context(self):
        sid = self.store.open(self.reg(), False)
        self.store.event(
            sid,
            "input",
            dict(test="bp", text="Skipped", skipped=True, quality="Skipped"),
        )
        first = self.store.finalize(sid, {})
        self.store.again(sid)
        second = self.store.finalize(sid, {})
        self.assertNotEqual(first, second)
        self.assertEqual(len(self.store.events(sid)), 2)
        self.store.release(sid)
        self.store.close(sid)
        another = self.store.open(self.reg(), False)
        with self.assertRaises(ValueError):
            self.store.event(sid, "note", dict(quality="good", text="Late"))
        self.assertNotEqual(another, sid)
        self.assertEqual(len(self.store.events(another)), 0)

    def test_quality_requires_distinct_fresh_samples_and_safety_approval(self):
        start = datetime.now(timezone.utc)
        ctx = {
            "id": uid(),
            "patient": "Test",
            "started": (start - timedelta(seconds=10)).isoformat(),
        }
        guide = Guide("hr", {})

        def sample(n, val, quality=82):
            stamp = (start + timedelta(seconds=n)).isoformat()
            live = dict(
                session=dict(session_id=ctx["id"], patient_id="Test"),
                reading=dict(
                    sensors=dict(
                        pulse=dict(
                            captured_at=stamp,
                            status="Good signal",
                            values=dict(quality_percent=quality, heart_rate_bpm=val),
                        )
                    )
                ),
            )
            with patch(
                "instruments.age",
                side_effect=lambda s: (
                    datetime.fromisoformat(stamp) - datetime.fromisoformat(s)
                ).total_seconds(),
            ):
                return guide.sample(ctx, live, True, {})

        for n in range(3):
            self.assertNotEqual(sample(n, 75)[0], "Reading stable")
        self.assertEqual(sample(3, 75)[0], "Reading stable")
        self.assertIsNone(sample(4, 180, 5)[1])
        for k in ("bp", "ecg", "weight", "height"):
            self.assertIsNone(Guide(k, {}).sample(ctx, {}, False, {})[1])

    def test_invalid_profile_and_session_rejection(self):
        for name, age, sex, mobile in (
            ("", 1, "Other", ""),
            ("A", 131, "Male", ""),
            ("A", 0, "", ""),
            ("A", 10, "Other", "abc"),
        ):
            with self.assertRaises(ValueError):
                validate_profile(name, age, sex, mobile)
        sid = self.store.open(self.reg(), False)
        with self.assertRaises(ValueError):
            self.store.open(self.reg(), True)
        self.assertEqual(self.store.current()["id"], sid)

    def test_offline_edits_survive_registration_retries_and_stale_directory(self):
        local = self.reg()
        sid = self.store.open(local, False)
        self.store.edit_patient(local, "First correction", 0, "Female", "+123456789")
        self.store.edit_patient(local, "Second correction", 12, "Male", "")
        self.assertEqual(self.store.next_job(False)["op"], "register")
        pid = self.authority(local)
        self.assertEqual(self.store.current()["id"], sid)
        self.assertEqual(self.store.patients("second")[0]["patient_id"], pid)
        jobs = self.store.rows("SELECT * FROM jobs WHERE op='edit_patient' ORDER BY rowid")
        self.store.retry(jobs[0]["id"], "Offline")
        self.assertNotEqual(self.store.next_job(False)["id"], jobs[1]["id"])
        original = dict(self.patient, patient_id=pid, created_by="Example operator")
        first = dict(original, name="First correction", age=0, sex="Female", mobile_number="+123456789", profile_revision=1)
        second = dict(original, name="Second correction", age=12, sex="Male", profile_revision=2)
        self.store.complete(jobs[0], first)
        self.assertNotIn("mobile_number", self.store.patient(pid))
        self.store.complete(jobs[1], second)
        self.store.cache([first, original])
        self.store.complete(jobs[0], first)
        self.assertEqual(self.store.patient(pid), second)
        self.assertEqual(self.store.edit_patient(local, "After resolution", 12, "Male", ""), pid)

    def test_edit_patient_portrait_updates_local_copy_and_keeps_authority_request(self):
        portrait = dict(
            id=uid(),
            path=str(Path(self.tmp.name) / "portrait.jpg"),
            at="2026-12-26T10:00:00+05:30",
        )
        draft = self.reg()
        self.assertIsNone(self.store.get("portrait:" + draft))
        self.assertEqual(
            self.store.edit_patient(
                draft, "Portrait draft", 31, "Female", "+123456789", portrait=portrait
            ),
            draft,
        )
        self.assertEqual(self.store.get("portrait:" + draft), portrait)
        self.assertEqual(self.store.count_patients("portrait"), 1)
        register_job = draft[len("draft-") :]
        self.assertEqual(self.store.get("portrait_job:" + register_job), portrait)
        request = json.loads(
            self.store.rows(
                "SELECT request FROM jobs WHERE op='edit_patient' ORDER BY rowid DESC LIMIT 1"
            )[0]["request"]
        )
        self.assertEqual(
            set(request),
            {"op", "id", "patient_id", "name", "age", "sex", "mobile_number"},
        )
        pid = self.authority(draft)
        self.assertEqual(self.store.get("portrait:" + pid), portrait)
        replacement = dict(
            portrait,
            id=uid(),
            path=str(Path(self.tmp.name) / "replacement.jpg"),
        )
        self.assertEqual(
            self.store.edit_patient(
                pid, "Portrait updated", 32, "Female", "", portrait=replacement
            ),
            pid,
        )
        self.assertEqual(self.store.get("portrait:" + pid), replacement)
        # Saving other details without a new portrait keeps the existing portrait.
        self.store.edit_patient(pid, "Name only", 32, "Female", "")
        self.assertEqual(self.store.get("portrait:" + pid), replacement)
        self.assertEqual(self.store.count_patients("portrait"), 0)
        self.assertEqual(self.store.count_patients("name only"), 1)
        with self.assertRaises(ValueError):
            self.store.edit_patient("draft-missing", "No patient", 30, "Other", "")

    def test_edit_before_registration_completion_preserves_portrait_override(self):
        initial = dict(
            id=uid(),
            path=str(Path(self.tmp.name) / "initial.jpg"),
            at="2026-12-26T10:00:00+05:30",
        )
        override = dict(
            id=uid(),
            path=str(Path(self.tmp.name) / "override.jpg"),
            at="2026-12-26T10:01:00+05:30",
        )
        draft = self.store.register(self.patient, initial)
        self.assertEqual(self.store.get("portrait:" + draft), initial)
        self.assertEqual(
            self.store.edit_patient(
                draft, "Portrait override", 30, "Other", "", portrait=override
            ),
            draft,
        )
        pid = self.authority(draft)
        self.assertEqual(self.store.get("portrait:" + pid), override)
        self.assertEqual(self.store.count_patients("override"), 1)

    def test_discard_waits_for_authority_and_ignores_late_capture(self):
        pid = self.authority(self.reg())
        sid = self.store.open(pid, False)
        self.store.complete(self.store.job(sid), dict(patient_id=pid, session_id=sid, started_at=self.store.current()["started"]))
        path = self.store.media / "fixture.jpg"
        path.write_bytes(b"fixture")
        event = self.store.event(sid, "image", dict(quality="Original"), file=str(path))
        inflight = self.store.job(event)
        chunk = self.store.media / "interrupted.wav"
        chunk.write_bytes(b"unfinished audio" * 8)
        self.store.put("audio_chunk", dict(session=sid, id=uid(), path=str(chunk)))
        self.store.discard(sid)
        Audio(self.store, "default").recover()
        self.assertTrue(chunk.is_file())
        self.store.discard(sid)
        discard = self.store.next_job(False)
        self.assertEqual(discard["op"], "discard")
        self.assertIsNone(self.store.next_job(True))
        other = self.store.open(pid, False)
        self.store.complete(inflight, dict(submission_id=event, state="draft"))
        self.store.complete(discard, dict(session_id=sid, discarded=True))
        self.store.complete(inflight, {})
        self.store.cache_results(sid, [{"kind":"care","submission_id":uid()}])
        self.assertFalse(path.exists())
        self.assertFalse(chunk.exists())
        self.assertIsNone(self.store.get("audio_chunk"))
        self.assertFalse(self.store.events(sid))
        self.assertIsNone(self.store.job(event))
        self.assertEqual(self.store.current()["id"], other)
        self.assertIsNotNone(self.store.patient(pid))

    def test_only_the_latest_cloud_history_entry_is_kept(self):
        pid = self.reg()
        older = dict(submission_id=uid(), session_id=uid(), kind="care",
                     captured_at="2026-12-15T05:00:00+00:00", data=dict(text="Earlier care"))
        newer = dict(submission_id=uid(), session_id=uid(), kind="note",
                     captured_at="2026-12-15T06:00:00+00:00", data=dict(text="Latest note"))
        self.store.cache_remote_history(pid, [older, newer])
        self.assertEqual(self.store.remote_history(pid)["submission_id"], newer["submission_id"])
        self.assertEqual(self.store.remote_history(pid)["data"]["text"], "Latest note")
        self.store.cache_remote_history(pid, [older])
        self.assertEqual(self.store.remote_history(pid)["submission_id"], newer["submission_id"])
        self.store.cache_remote_history(pid, [])
        self.assertEqual(self.store.remote_history(pid)["submission_id"], newer["submission_id"])

    def test_each_stable_reading_is_recorded_once(self):
        reading = dict(captured_at="2026-12-15T06:00:00+00:00", value=36.4)
        self.assertIs(unrecorded_reading(reading, None), reading)
        self.assertIsNone(unrecorded_reading(reading, reading["captured_at"]))
        later = dict(reading, captured_at="2026-12-15T06:00:05+00:00", value=36.5)
        self.assertIs(unrecorded_reading(later, reading["captured_at"]), later)
        self.assertIsNone(unrecorded_reading(None, None))

    def test_directory_sweep_drops_patients_removed_on_the_main_unit(self):
        draft = self.reg()
        kept = dict(self.patient, patient_id="IMM-20261215-00001", profile_revision=0)
        gone = dict(
            self.patient,
            patient_id="IMM-20261215-00002",
            name="Removed patient",
            profile_revision=0,
        )
        self.store.cache([kept, gone])
        self.store.cache_remote_history(
            gone["patient_id"],
            [
                dict(
                    submission_id=uid(),
                    session_id=uid(),
                    kind="note",
                    captured_at="2026-12-15T06:00:00+00:00",
                    data=dict(text="Example"),
                )
            ],
        )
        self.store.open(kept["patient_id"], False)
        self.store.prune({kept["patient_id"]})
        self.assertIsNotNone(self.store.patient(kept["patient_id"]))
        self.assertIsNone(self.store.patient(gone["patient_id"]))
        self.assertIsNone(self.store.remote_history(gone["patient_id"]))
        # A registration still waiting for its identifier must survive a sweep.
        self.assertIsNotNone(self.store.patient(draft))

    def test_directory_prune_preserves_encounter_history_for_deleted_patient(self):
        local = self.reg()
        pid = self.authority(local)
        sid = self.store.open(pid, False)
        self.store.complete(
            self.store.job(sid),
            dict(session_id=sid, patient_id=pid, started_at=self.store.current()["started"]),
        )
        self.store.event(sid, "note", dict(text="Legacy visit", quality="Entered"))
        self.store.cache_remote_history(
            pid,
            [
                dict(
                    submission_id=uid(),
                    session_id=uid(),
                    kind="note",
                    captured_at="2026-12-15T06:00:00+00:00",
                    data=dict(text="Old cloud entry"),
                )
            ],
        )
        self.store.prune(set())
        cached = self.store.patient(pid)
        self.assertIsNotNone(cached)
        self.assertIs(cached.get("main_deleted"), True)
        self.assertEqual(self.store.patients(), [])
        self.assertEqual(self.store.current()["id"], sid)
        self.assertEqual(len(self.store.events(sid)), 1)
        self.assertIsNone(self.store.remote_history(pid))

    def test_permanent_deleted_patient_jobs_terminate_and_clean_up(self):
        local = self.reg()
        pid = self.authority(local)
        sid = self.store.open(pid, False)
        self.store.retry(sid, "Select a registered patient")
        self.assertEqual(self.store.job(sid)["done"], -2)
        self.assertIsNone(self.store.current())
        phase = self.store.rows("SELECT phase FROM sessions WHERE id=?", (sid,))[0]
        self.assertEqual(phase["phase"], "closed")

        local2 = self.reg()
        pid2 = self.authority(local2, 2)
        sid2 = self.store.open(pid2, False)
        self.store.complete(
            self.store.job(sid2),
            dict(session_id=sid2, patient_id=pid2, started_at=self.store.current()["started"]),
        )
        path = self.store.media / "discard-fixture.jpg"
        path.write_bytes(b"fixture")
        self.store.event(sid2, "image", dict(quality="Original"), file=str(path))
        self.store.discard(sid2)
        discard = next(
            row
            for row in self.store.rows("SELECT * FROM jobs WHERE op='discard'")
            if json.loads(row["request"])["session_id"] == sid2
        )
        self.store.retry(discard["id"], "Select a registered patient")
        self.assertEqual(self.store.job(discard["id"])["done"], -2)
        self.assertIsNone(self.store.job(sid2))
        self.assertEqual(
            self.store.rows("SELECT 1 FROM sessions WHERE id=?", (sid2,)), []
        )
        self.assertFalse(path.exists())

        local3 = self.reg()
        pid3 = self.authority(local3, 3)
        sid3 = self.store.open(pid3, False)
        self.store.retry(sid3, "Main unit offline")
        retried = self.store.job(sid3)
        self.assertEqual(retried["done"], 0)
        self.assertEqual(retried["attempts"], 1)
        self.assertGreater(retried["due"], time.time())

    def test_background_polls_remote_history_for_directory_patients(self):
        kept = [
            dict(
                self.patient,
                patient_id=f"IMM-20261215-0000{n}",
                name=f"Patient {n}",
                profile_revision=0,
            )
            for n in (1, 2)
        ]
        self.store.cache(kept)

        class Stop:
            def __init__(self, runs):
                self.runs = runs
            def wait(self, timeout):
                if self.runs <= 0:
                    return True
                self.runs -= 1
                return False
            def is_set(self):
                return self.runs <= 0

        class Client:
            def __init__(self):
                self.calls = []
            def call(self, request, file=None):
                self.calls.append(request)
                if request["op"] == "patients":
                    return kept
                if request["op"] == "history_remote":
                    pid = request["patient_id"]
                    return [
                        dict(
                            submission_id=uid(),
                            session_id=uid(),
                            kind="note",
                            captured_at="2026-12-18T06:00:00+00:00",
                            data=dict(text="Cloud note for " + pid),
                        )
                    ]
                raise AssertionError(request)

        client = Client()
        workers = Workers(self.store, client)
        start = time.monotonic()
        workers.observed = start
        workers.remote_at = 0
        workers.stop = Stop(2)
        ticks = iter(range(1, 100))
        with patch("link.time.monotonic", side_effect=lambda: start + next(ticks)):
            workers.background()
        history_calls = [
            call for call in client.calls if call["op"] == "history_remote"
        ]
        self.assertEqual(
            [call["patient_id"] for call in history_calls],
            [kept[0]["patient_id"], kept[1]["patient_id"]],
        )
        for item in kept:
            self.assertEqual(
                self.store.remote_history(item["patient_id"])["data"]["text"],
                "Cloud note for " + item["patient_id"],
            )

    def test_directory_prune_requires_two_matching_complete_sweeps(self):
        kept = dict(self.patient, patient_id="IMM-20261215-00001", profile_revision=0)
        removed = dict(
            self.patient,
            patient_id="IMM-20261215-00003",
            name="Removed patient",
            profile_revision=0,
        )
        self.store.cache([kept, removed])
        observations = []

        class ScriptedStop:
            def __init__(self, runs):
                self.runs = runs
            def wait(self, timeout):
                if self.runs <= 0:
                    return True
                self.runs -= 1
                return False
            def is_set(self):
                return self.runs <= 0

        class Client:
            def call(self, request, file=None):
                self.assert_calls.append(request)
                observations.append(self.store.patient(removed["patient_id"]) is not None)
                return [kept]

        client = Client()
        client.store = self.store
        client.assert_calls = []
        workers = Workers(self.store, client)
        workers.observed = time.monotonic()
        workers.stop = ScriptedStop(3)
        workers.background()
        # The first complete sweep learns the directory; only the second
        # matching sweep may prune a patient missed by a shifting offset.
        self.assertEqual(observations, [True, True, False])
        self.assertIsNone(self.store.patient(removed["patient_id"]))
        self.assertIsNotNone(self.store.patient(kept["patient_id"]))
        self.assertEqual(
            [request["op"] for request in client.assert_calls],
            ["patients", "patients", "patients"],
        )

    def test_resume_waits_for_flushing_audio_chunk(self):
        class StoreStub:
            def space(self, _size):
                pass

        class OldThread:
            def __init__(self, releases):
                self.alive, self.releases, self.joined = True, releases, 0
            def is_alive(self):
                return self.alive
            def join(self, timeout=None):
                self.joined += 1
                if self.releases:
                    self.alive = False

        class NewThread:
            def __init__(self, target=None, args=(), daemon=None):
                self.started = False
            def start(self):
                self.started = True

        class Proc:
            def poll(self):
                return 0

        session = {"id": "session-1", "phase": "active"}
        audio = Audio(StoreStub(), "default")
        audio.state, audio.session, audio.stream, audio.index = "paused", session["id"], "stream-1", 2
        old = OldThread(True)
        audio.thread = old
        created = []
        def make_thread(*args, **kwargs):
            thread = NewThread(*args, **kwargs)
            created.append(thread)
            return thread
        with patch("media.capture_device", return_value="device"), \
                patch("media.subprocess.Popen", return_value=Proc()), \
                patch("media.threading.Thread", side_effect=make_thread):
            audio.start(session, "en", True)
        self.assertEqual(old.joined, 1)
        self.assertEqual(audio.state, "recording")
        self.assertEqual((audio.stream, audio.index), ("stream-1", 2))
        self.assertEqual(len(created), 1)
        self.assertTrue(created[0].started)

        stuck = Audio(StoreStub(), "default")
        stuck.state, stuck.session = "paused", session["id"]
        stuck_thread = OldThread(False)
        stuck.thread = stuck_thread
        with self.assertRaisesRegex(ValueError, "still saving"):
            stuck.start(session, "en", True)
        self.assertEqual(stuck_thread.joined, 1)
        self.assertEqual(stuck.state, "paused")

    def test_local_discard_and_already_released_history(self):
        local = self.reg()
        sid = self.store.open(local, False)
        self.store.discard(sid)
        pid = self.authority(local)
        self.assertIsNone(self.store.job(sid))
        sid = self.store.open(pid, False)
        self.store.event(sid, "note", {"text":"Example", "quality":"Original"})
        self.store.discard(sid)
        self.store.complete(self.store.next_job(False), dict(session_id=sid, discarded=False))
        self.assertEqual(self.store.rows("SELECT phase FROM sessions WHERE id=?", (sid,))[0]["phase"], "closed")
        self.assertEqual(len(self.store.events(sid)), 1)
        with self.assertRaises(ValueError):
            self.store.discard(sid)


class ScaleStationTests(unittest.TestCase):
    def test_height_is_shown_in_centimetres_inches_and_feet(self):
        self.assertEqual(
            measurement_text("height", 1705, "mm"),
            "170.5 cm  ·  67.1 in  ·  5 ft 7.1 in",
        )
        self.assertEqual(measurement_text("height", 160, "cm"), "160.0 cm  ·  63.0 in  ·  5 ft 3.0 in")
        self.assertEqual(measurement_text("weight", 72.4, "kg"), "72.4 kg")
        self.assertEqual(measurement_text("height", None, "cm"), "\u2014")
        self.assertEqual(measurement_text("temp", 37.0, "\u00b0C"), "98.6 \u00b0F")

    def test_gate_names_the_station_state_to_clear(self):
        offline = Guide("weight", {})
        self.assertIn("offline", offline.gate("weight", {"station": {"online": False}}).lower())
        tare = Guide("weight", {}).gate(
            "weight", {"station": {"online": True, "weight": {"status": "needs_tare"}}}
        )
        self.assertIn("Tare", tare)
        calibration = Guide("height", {}).gate(
            "height", {"station": {"online": True, "height": {"status": "needs_mount"}}}
        )
        self.assertIn("height reference", calibration)
        ready = Guide("weight", {}).gate(
            "weight", {"station": {"online": True, "weight": {"status": "ready"}}}
        )
        self.assertIn("approval", ready)

    def test_approved_calibrated_station_supplies_a_weight_reading(self):
        now = datetime.now(timezone.utc)
        ctx = {
            "id": uid(),
            "patient": "Test",
            "started": (now - timedelta(seconds=20)).isoformat(),
        }
        stamp = (now - timedelta(seconds=1)).isoformat()
        live = dict(
            session=dict(session_id=ctx["id"], patient_id="Test"),
            reading=dict(
                module3=dict(
                    weight=dict(value=72.4, unit="kg", status="ready", observed_at=stamp)
                )
            ),
        )
        guide = Guide("weight", {"weight": True})
        with patch(
            "instruments.age",
            side_effect=lambda s: (
                datetime.now(timezone.utc) - datetime.fromisoformat(s)
            ).total_seconds()
            if s
            else float("inf"),
        ):
            status, data = guide.sample(ctx, live, True, {})
        self.assertIsNotNone(data)
        self.assertEqual(data["value"], 72.4)
        self.assertEqual(data["unit"], "kg")
        self.assertEqual(data["source"], "Module 3 load cells")

    def test_a_skewed_main_unit_clock_does_not_stale_a_fresh_reading(self):
        now = datetime.now(timezone.utc)
        ctx = {
            "id": uid(),
            "patient": "Test",
            "started": (now - timedelta(seconds=20)).isoformat(),
        }
        # Module 1 writes the sample time with its own clock. The reply was just
        # received, so freshness must follow the receipt time, not the skew.
        stamp = (now - timedelta(minutes=89)).isoformat()
        live = dict(
            session=dict(session_id=ctx["id"], patient_id="Test"),
            reading=dict(
                module3=dict(
                    weight=dict(value=72.4, unit="kg", status="ready", observed_at=stamp)
                )
            ),
        )
        status, data = Guide("weight", {"weight": True}).sample(
            ctx, live, True, {}, now.isoformat()
        )
        self.assertIsNotNone(data, status)
        self.assertEqual(data["value"], 72.4)
        self.assertEqual(data["captured_at"], stamp)

    def test_unapproved_station_does_not_report_a_reading(self):
        now = datetime.now(timezone.utc)
        ctx = {
            "id": uid(),
            "patient": "Test",
            "started": (now - timedelta(seconds=20)).isoformat(),
        }
        live = dict(
            session=dict(session_id=ctx["id"], patient_id="Test"),
            station=dict(online=True, weight=dict(status="needs_tare", value=None)),
            reading=dict(
                module3=dict(
                    weight=dict(
                        value=72.4, unit="kg", status="ready",
                        observed_at=(now - timedelta(seconds=1)).isoformat(),
                    )
                )
            ),
        )
        status, data = Guide("weight", {}).sample(ctx, live, True, {})
        self.assertIsNone(data)
        self.assertIn("Tare", status)


if __name__ == "__main__":
    unittest.main()
