"""Prototype device identity and automatic dual-transport delivery contracts."""
from datetime import datetime, timedelta, timezone
import sys
from pathlib import Path
import tempfile
import threading
import unittest
import uuid

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from patient_common import event, utc_now, validate_event
from patient_sender import PatientSender
from transport import Transport, TransportManager, TransportUnavailable

SOURCE = '0013A200408DF0F0'
DEVICE = 'AMAR-M1-PROTO-001'


class FakeMonitor:
    def __init__(self):
        self.stop = threading.Event()
        self.lock = threading.RLock()


def patient():
    now = utc_now()
    return dict(patient_id=str(uuid.uuid4()), name='Prototype Patient', age=34,
                sex='Female', created_at=now, age_recorded_at=now)


class DeviceIdentityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)
        self.senders = []

    def tearDown(self):
        for sender in self.senders:
            sender.store.db.close()
        self.temp.cleanup()

    def sender(self, device=DEVICE):
        sender = PatientSender(FakeMonitor(),
                               lambda: dict(sender_address=SOURCE, device_id=device,
                                            transports=dict(
                                                zigbee=dict(enabled=True, priority=1),
                                                direct_ip=dict(enabled=False, priority=2))),
                               lambda *args: {}, self.path)
        self.senders.append(sender)
        return sender

    def test_device_id_is_stored_once_and_used_for_events_and_patients(self):
        first = self.sender()
        self.assertEqual(first.device_id, DEVICE)
        self.assertEqual(first.store.setting('device_id'), DEVICE)
        self.assertEqual(first.status()['device_id'], DEVICE)
        saved = first.create_patient('Prototype Patient', 34, 'Female')
        self.assertEqual(saved['device_id'], DEVICE)
        message = first._event('time_request')
        self.assertEqual(message['sender_id'], SOURCE)
        self.assertEqual(message['device_id'], DEVICE)
        # A later config edit does not silently split one field unit's history.
        second = self.sender('AMAR-M1-PROTO-999')
        self.assertEqual(second.device_id, DEVICE)
        self.assertEqual(second.status()['device_id'], DEVICE)

    def test_default_identity_falls_back_to_radio_address(self):
        sender = PatientSender(FakeMonitor(),
                               lambda: dict(sender_address=SOURCE),
                               lambda *args: {}, self.path)
        self.senders.append(sender)
        self.assertEqual(sender.device_id, SOURCE)

    def test_validation_keeps_radio_identity_and_device_identity_separate(self):
        item = patient()
        started = (datetime.now(timezone.utc) - timedelta(seconds=10)).isoformat()
        session = str(uuid.uuid4())
        message = event('patient_submit', SOURCE, 7, 1, device_id=DEVICE,
                        patient=item, monitoring_session_id=session, started_at=started)
        captured = utc_now()
        message['reading'] = dict(
            timestamp=captured, captured_at=captured, patient_id=item['patient_id'],
            monitoring_session_id=session, sender_id=SOURCE, session_id=message['session_id'],
            sequence=1, device_id=DEVICE, reading_id=message['request_id'])
        self.assertEqual(validate_event(message, SOURCE, 7, 1), message)
        mismatched = dict(message, reading=dict(message['reading'], device_id=SOURCE))
        with self.assertRaises(ValueError):
            validate_event(mismatched, SOURCE, 7, 1)
        # Existing records without the additive field still resolve to the sender.
        legacy = dict(message, device_id=SOURCE)
        legacy['reading'] = dict(message['reading'], device_id=SOURCE)
        self.assertEqual(validate_event(legacy, SOURCE, 7, 1), legacy)


class StubTransport(Transport):
    def __init__(self, name, priority, enabled=True):
        super().__init__(priority=priority, enabled=enabled)
        self.name = name
        self.attempts = []
        self.fail = None

    def connect(self):
        self.connected = True
        self.state = 'connected'

    def send(self, message):
        self.attempts.append(message['request_id'])
        if self.fail:
            raise TransportUnavailable(self.fail)
        return [dict(message_type='submission_ack', request_id=message['request_id'])]


class TransportSelectionTests(unittest.TestCase):
    def test_priority_fallback_reuses_event_id_and_recovers_primary(self):
        zigbee = StubTransport('zigbee', 1)
        direct = StubTransport('direct_ip', 2)
        manager = TransportManager(lambda: {}, threading.Event(), [zigbee, direct])
        manager.connect_due(now=0)
        self.assertEqual(manager.status()['active'], 'zigbee')
        message = dict(request_id=str(uuid.uuid4()), message_type='patient_submit')
        name, responses = manager.send(message, now=1)
        self.assertEqual(name, 'zigbee')
        self.assertEqual(responses[0]['request_id'], message['request_id'])
        zigbee.fail = 'radio packet failure'
        name, responses = manager.send(message, now=2)
        self.assertEqual(name, 'direct_ip')
        self.assertEqual(zigbee.attempts, [message['request_id'], message['request_id']])
        self.assertEqual(direct.attempts, [message['request_id']])
        self.assertEqual(responses[0]['request_id'], message['request_id'])
        self.assertFalse(zigbee.connected)
        self.assertEqual(manager.status()['active'], 'direct_ip')
        # After the failure cooldown the preferred radio is selected again.
        zigbee.fail = None
        manager.connect_due(now=max(100, zigbee.retry_at))
        self.assertTrue(zigbee.connected)
        self.assertEqual(manager.status()['active'], 'zigbee')
        name, _ = manager.send(message, prefer_other_of='zigbee', now=101)
        self.assertEqual(name, 'direct_ip')
        name, _ = manager.send(message, prefer_other_of='direct_ip', now=102)
        self.assertEqual(name, 'zigbee')

    def test_direct_ip_is_disabled_by_default(self):
        config = dict(transports=dict(
            zigbee=dict(enabled=True, priority=1),
            direct_ip=dict(enabled=False, priority=2)))
        manager = TransportManager(lambda: config, threading.Event())
        status = manager.status()
        self.assertEqual(status['active'], None)
        by_name = {item['name']: item for item in status['transports']}
        self.assertTrue(by_name['zigbee']['enabled'])
        self.assertFalse(by_name['direct_ip']['enabled'])
        self.assertEqual(by_name['direct_ip']['state'], 'disabled')


if __name__ == '__main__':
    unittest.main()
