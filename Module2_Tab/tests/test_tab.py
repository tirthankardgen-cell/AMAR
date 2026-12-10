"""Exercise the tab's durable workflows using only temporary, fictional data."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from instruments import Guide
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


if __name__ == "__main__":
    unittest.main()
