"""Direct-IP gateway API authentication, validation and idempotent delivery."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Module1_v2'))
sys.path.insert(0, str(ROOT / 'Module0_v2'))
from gateway_api import GatewayApi
from patient_common import event, utc_now
from patient_gateway import PatientGateway
from transport import DirectIpTransport, TransportUnavailable

SOURCE, DEST = '0013A200408DF0F0', '0013A200408DF0CE'
TOKEN = 'local-test-gateway-token'
DEVICE = 'AMAR-M1-PROTO-001'


class FakeReceiver:
    def __init__(self):
        self.config = dict(sender_address=SOURCE, receiver_address=DEST)
        self.stop = threading.Event()
        self.lock = threading.Lock()
        self.latest = None
        self.state = dict(snapshots_received=0)


class FakeBackend:
    def __init__(self, config=None):
        self.config = config or {}
        self.uploaded = []

    def upload(self, item):
        self.uploaded.append(item)

    def upload_patient(self, record):
        pass

    def upload_image(self, job):
        pass

    def patients(self):
        return []


def submission(request_id=None):
    now = utc_now()
    started = (datetime.now(timezone.utc) - timedelta(seconds=10)).isoformat()
    patient = dict(patient_id=str(uuid.uuid4()), name='Prototype Patient', age=34,
                   sex='Female', created_at=now, age_recorded_at=now, device_id=DEVICE)
    session = str(uuid.uuid4())
    item = event('patient_submit', SOURCE, 99, 1, request_id=request_id,
                 device_id=DEVICE, patient=patient, monitoring_session_id=session,
                 started_at=started)
    item['reading'] = dict(
        sender_id=SOURCE, session_id=item['session_id'], sequence=1, timestamp=now,
        captured_at=now, patient_id=patient['patient_id'],
        monitoring_session_id=session, device_id=DEVICE,
        reading_id=item['request_id'], sensors={}, waveforms={})
    return item


class GatewayApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)
        self.receiver = FakeReceiver()
        self.receiver.gateway = PatientGateway(
            self.receiver, lambda *args, **kwargs: None, storage=self.path,
            backend_factory=FakeBackend)
        self.api = None

    def tearDown(self):
        if self.api is not None:
            self.api.stop()
        self.receiver.gateway.store.db.close()
        self.temp.cleanup()

    def start(self, token=TOKEN, allowed=(SOURCE,)):
        self.api = GatewayApi(self.receiver, dict(
            enabled=True, bind_host='127.0.0.1', port=0, token=token,
            allowed_senders=list(allowed)))
        self.assertTrue(self.api.start())
        return self.api

    def transport(self, token=TOKEN):
        port = self.api.port
        base = f'http://127.0.0.1:{port}/api/gateway/v1'
        config = dict(transports=dict(direct_ip=dict(
            enabled=True, priority=2, url=base + '/message',
            health_url=base + '/health', token=token, timeout_seconds=2)))
        return DirectIpTransport(lambda: config, threading.Event())

    def test_api_is_disabled_by_default(self):
        api = GatewayApi(self.receiver, None)
        self.assertFalse(api.enabled)
        self.assertEqual(api.status()['state'], 'disabled')
        self.assertFalse(api.start())

    def test_health_and_message_require_the_configured_token(self):
        api = self.start()
        url = f'http://127.0.0.1:{api.port}/api/gateway/v1/health'
        with self.assertRaises(urllib.error.HTTPError) as missing:
            urllib.request.urlopen(url, timeout=2)
        self.assertEqual(missing.exception.code, 401)
        missing.exception.close()
        bad = DirectIpTransport(lambda: dict(transports=dict(direct_ip=dict(
            enabled=True, url=url.rsplit('/health', 1)[0] + '/message',
            health_url=url, token='wrong', timeout_seconds=2))), threading.Event())
        with self.assertRaises(TransportUnavailable):
            bad.connect()

    def test_direct_ip_delivery_persists_once_with_device_id(self):
        api = self.start()
        transport = self.transport()
        transport.connect()
        self.assertTrue(transport.connected)
        message = submission()
        first = transport.send(message)
        self.assertEqual(len(first), 1)
        self.assertEqual(first[0]['message_type'], 'submission_ack')
        self.assertEqual(first[0]['state'], 'pending')
        # A retry after an ACK loss carries the same event ID and is idempotent.
        second = transport.send(message)
        self.assertEqual(second[0]['request_id'], message['request_id'])
        self.assertEqual(second[0]['state'], 'pending')
        self.assertEqual(api.requests, 3)  # health check plus two accepted messages
        self.assertEqual(api.rejected, 0)
        self.assertEqual(self.receiver.gateway.store.counts()['pending'], 1)
        patient = self.receiver.gateway.store.patient(message['patient']['patient_id'])
        self.assertEqual(patient['device_id'], DEVICE)
        saved = self.receiver.gateway.store.pending(('pending',), 1)[0]
        self.assertEqual(saved['device_id'], DEVICE)
        self.assertEqual(saved['reading']['device_id'], DEVICE)

    def test_api_rejects_unlisted_sender_and_mismatched_device_identity(self):
        api = self.start(allowed=('0013A20000000001',))
        transport = self.transport()
        transport.connect()
        with self.assertRaises(TransportUnavailable) as denied:
            transport.send(submission())
        self.assertIn('403', str(denied.exception))
        api.stop()
        self.api = self.start()
        transport = self.transport()
        transport.connect()
        wrong = submission()
        wrong['reading']['device_id'] = SOURCE
        with self.assertRaises(TransportUnavailable) as rejected:
            transport.send(wrong)
        self.assertIn('400', str(rejected.exception))
        self.assertEqual(self.receiver.gateway.store.counts().get('pending', 0), 0)


if __name__ == '__main__':
    unittest.main()
