"""Direct-IP gateway API authentication, validation and idempotent delivery."""
from datetime import datetime, timedelta, timezone
import math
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
from patient_common import derive_vitals, event, utc_now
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


def synthetic_wave(kind):
    count = 1000 if kind == 'ecg' else 200
    intervals = [.78, .82, .79, .84, .76, .81, .80, .83, .77, .80, .82, .78, .81]
    beats = [-8.6]
    index = 0
    while beats[-1] < 0.2:
        beats.append(beats[-1] + intervals[index % len(intervals)])
        index += 1
    times, values = [], []
    for sample in range(count):
        t = -8000 + sample * 8000 / (count - 1)
        value = 0.0
        if kind == 'pulse':
            beat = next((item for item in reversed(beats) if t / 1000 >= item), None)
            if beat is not None:
                phase = (t / 1000 - beat) / .8
                if 0 <= phase <= 1:
                    value = math.sin(phase * 2 * math.pi) + .22 * math.sin(phase * 4 * math.pi)
        else:
            for beat in beats:
                distance = t / 1000 - beat
                if abs(distance) > .35:
                    continue
                value += (1.3 * math.exp(-((distance / .014) ** 2))
                          - .28 * math.exp(-(((distance - .03) / .025) ** 2))
                          + .2 * math.exp(-(((distance - .24) / .08) ** 2)))
        times.append(t)
        values.append(value)
    return dict(time_offset_ms=times, values=values, clear=False)


class DerivedVitalsTests(unittest.TestCase):
    def reading(self):
        return dict(
            module3=dict(weight=dict(value=68, unit='kg'), height=dict(value=1700, unit='mm')),
            sensors=dict(ecg=dict(values=dict(heart_rate_bpm=75, quality_percent=90)),
                         pulse=dict(values=dict(heart_rate_bpm=76, quality_percent=94))),
            waveforms=dict(ecg=synthetic_wave('ecg'), pulse=synthetic_wave('pulse')),
        )

    def test_derived_values_match_the_website_fixture(self):
        self.assertEqual(derive_vitals(self.reading()), dict(
            schema_version=2, formula_version=2, bmi_kg_m2=23.53, bsa_m2=1.79,
            pulse_interval_ms=789,
            hrv_rmssd_ms=46.9, hrv_sdnn_ms=24.7, hrv_mean_rate_bpm=74.8,
            hrv_source='ecg', hrv_intervals=9, stress_score=33,
            stress_category='Low', hrv_window_seconds=8,
        ))

    def test_pulse_fallback_and_quality_and_unit_guards(self):
        pulse_only = self.reading()
        pulse_only['ecg_enabled'] = False
        pulse_only['sensors']['pulse']['values']['heart_rate_bpm'] = 75
        derived = derive_vitals(pulse_only)
        self.assertEqual(derived['hrv_source'], 'pulse')
        self.assertEqual(derived['stress_category'], 'Low')
        low_quality = self.reading()
        low_quality['sensors']['ecg']['values']['quality_percent'] = 20
        del low_quality['sensors']['pulse']
        del low_quality['waveforms']['pulse']
        self.assertNotIn('hrv_source', derive_vitals(low_quality))
        no_inputs = self.reading()
        del no_inputs['module3']
        del no_inputs['waveforms']['ecg']
        del no_inputs['waveforms']['pulse']
        no_inputs['sensors']['pulse']['values']['heart_rate_bpm'] = None
        self.assertIsNone(derive_vitals(no_inputs))
        bad_units = self.reading()
        bad_units['module3']['weight']['unit'] = 'stone?'
        self.assertNotIn('bmi_kg_m2', derive_vitals(bad_units))
        cleared = self.reading()
        cleared['waveforms']['ecg']['clear'] = True
        cleared['waveforms']['pulse']['values'] = [0] * len(cleared['waveforms']['pulse']['values'])
        self.assertNotIn('hrv_source', derive_vitals(cleared))

    def test_cuff_and_optical_values_use_one_capture_and_valid_sources(self):
        reading = self.reading()
        pulse = reading['sensors']['pulse']
        pulse['captured_at'] = 10000
        bp = dict(status='ready', captured_at=10100, values=dict(systolic_mmhg=116, diastolic_mmhg=76))
        reading['module1'] = dict(bp=bp)
        result = derive_vitals(reading)
        self.assertEqual(result['pulse_pressure_mmhg'], 40)
        self.assertEqual(result['mean_arterial_pressure_mmhg'], 89.3)
        self.assertEqual(result['shock_index'], 0.66)
        bp['captured_at'] += 4000
        self.assertNotIn('shock_index', derive_vitals(reading))
        bp['captured_at'] = 10000
        pulse['values']['quality_percent'] = 0
        self.assertNotIn('pulse_interval_ms', derive_vitals(reading))
        self.assertNotIn('shock_index', derive_vitals(reading))
        self.assertIn('pulse_pressure_mmhg', derive_vitals(reading))
        reading['module3']['weight']['status'] = 'needs_calibration'
        self.assertNotIn('bmi_kg_m2', derive_vitals(reading))

    def test_only_explicit_pressure_units_and_complete_cuff_pairs(self):
        state = dict(values=dict(systolic=120, diastolic=80), unit='mmHg')
        reading = dict(module1=dict(blood_pressure=state))
        self.assertEqual(derive_vitals(reading)['mean_arterial_pressure_mmhg'], 93.3)
        for change in [dict(unit='hPa'), dict(unit=''), dict(status='stale'), dict(age_seconds=4),
                       dict(values=dict(systolic=80, diastolic=120)), dict(values=dict(systolic=100)),
                       dict(values=dict(systolic=120, diastolic=None))]:
            self.assertIsNone(derive_vitals(dict(sensors=dict(bp={**state, **change}))))
        self.assertIsNone(derive_vitals(dict(module1=dict(pressure=dict(values=dict(raw=201))),
                                              sensors=dict(bmp=dict(values=dict(pressure_hpa=990))))))


if __name__ == '__main__':
    unittest.main()
