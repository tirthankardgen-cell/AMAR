"""Module 1 bench substitutes. No radio, hardware access or patient database."""
import asyncio
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
import hashlib
import importlib.util
import io
import base64
import json
import os
from pathlib import Path
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
import uuid

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
with ExitStack() as stack:
    from types import ModuleType
    for name in ('smbus2', 'fcntl'):
        if importlib.util.find_spec(name) is None:
            sys.modules[name] = ModuleType(name)
            stack.callback(sys.modules.pop, name)
    import module1
    from module1_links import Links, Media
    from module1_sensors import Acquisition, gps_fix, NanoFrames, ScaleLink, ScaleStream, ScaleWifi, SCALE_PACKET
    from patient_common import Assembler, frames, utc_now


def uid():
    return str(uuid.uuid4())


class WiringConfigTests(unittest.TestCase):
    def test_zigbee_uses_gpio_uart4_and_direct_ip_is_disabled(self):
        config = module1.sensors_v2.zigbee_config()
        self.assertEqual(config['port'], '/dev/ttyAMA4')
        self.assertEqual(config['baud_rate'], 115200)
        self.assertFalse(config['transports']['direct_ip']['enabled'])

    def test_reserved_gsm_and_relocated_pins(self):
        cfg = json.loads((BASE/'module1_config.json').read_text())
        gsm = cfg['gsm']
        self.assertFalse(gsm['enabled'])
        self.assertEqual(gsm['port'], '/dev/ttyAMA2')
        self.assertEqual(gsm['baud_rate'], 115200)
        self.assertEqual((gsm['pwrkey_gpio'], gsm['dtr_gpio'], gsm['ri_gpio'], gsm['net_gpio']),
                         (23, 21, 20, 19))
        # Reserved LTE UART2 does not collide with active GPS, ECG or Zigbee UARTs.
        self.assertEqual({cfg['gps_port'], cfg['ecg_port'], gsm['port'],
                          module1.sensors_v2.zigbee_config()['port']},
                         {'/dev/ttyAMA0', '/dev/ttyAMA3', '/dev/ttyAMA2', '/dev/ttyAMA4'})
        self.assertEqual((cfg['pressure_input_gpio'], cfg['pressure_clock_gpio']), (27, 6))


class SensorTests(unittest.TestCase):
    def test_wifi_station_line_feeds_weight_height_and_status(self):
        stream = ScaleStream()
        first = ('w=12345 d=180 kg=72.400 weight=ready height_mm=1545 '
                 'height=ready t_w_ms=100 t_d_ms=100 seq=3')
        second = ('w=12345 d=180 kg=72.400 weight=ready height_mm=1545 '
                  'height=ready t_w_ms=600 t_d_ms=600 seq=4')
        stream.feed_line(first, 1, utc_now())
        stream.feed_line(second, 2, utc_now())
        info = stream.snapshot(2, 0)
        self.assertEqual((info['weight']['value'], info['height']['value']), (72.4, 1545))
        self.assertEqual(info['weight']['unit'], 'kg')
        self.assertEqual(info['height']['unit'], 'mm')

    def test_wifi_station_line_keeps_statuses_and_rejects_junk(self):
        stream = ScaleStream()
        line = ('w=NA d=NA kg=NA weight=needs_calibration height_mm=NA '
                'height=needs_mount t_w_ms=10 t_d_ms=10 seq=1')
        stream.feed_line(line, 1, utc_now())
        self.assertEqual(stream.latest['weight']['status'], 'needs_calibration')
        self.assertIsNone(stream.latest['weight']['value'])
        self.assertEqual(stream.latest['height']['status'], 'needs_mount')
        for junk in ('garbage', 'w=1 d=2 weight=ready height=ready',
                     'w=1 d=2 kg=heavy weight=ready height=ready t_w_ms=1 t_d_ms=1 seq=1'):
            with self.assertRaises(ValueError):
                stream.feed_line(junk, 2, utc_now())

    def test_wifi_link_delivers_telemetry_and_commands(self):
        acq = Acquisition({})
        threading.Thread(target=acq.station_net, daemon=True).start()
        self.assertTrue(acq.scale_wifi.ready.wait(5))
        with socket.create_connection(('127.0.0.1', acq.scale_wifi.port), timeout=5) as client:
            for ticks, seq in ((100, 1), (600, 2)):
                client.sendall(
                    ('w=12345 d=180 kg=72.400 weight=ready height_mm=1545 '
                     f'height=ready t_w_ms={ticks} t_d_ms={ticks} seq={seq}\n').encode())
            deadline = time.monotonic() + 5
            status = acq.station_status()
            while status['weight']['value'] != 72.4 and time.monotonic() < deadline:
                time.sleep(0.05)
                status = acq.station_status()
            self.assertTrue(status['online'])
            self.assertEqual(status['weight']['value'], 72.4)
            self.assertEqual(status['height']['value'], 1545)

            def answer():
                data = b''
                while not data.endswith(b'\n'):
                    chunk = client.recv(64)
                    if not chunk:
                        break
                    data += chunk
                client.sendall(b'{"ok":1,"detail":"info","info":{"tare":1}}\n')

            responder = threading.Thread(target=answer, daemon=True)
            responder.start()
            reply = acq.scale_command('INFO')
            responder.join(5)
            self.assertEqual((reply['ok'], reply['info']['tare']), (1, 1))

            with self.assertRaises(ValueError):
                acq.scale_command('DROP')

    def test_wifi_scale_server_releases_half_open_client(self):
        link = ScaleWifi()
        link.CLIENT_TIMEOUT = 0.25
        lines, joined = [], threading.Event()
        thread = threading.Thread(
            target=link.serve,
            args=('127.0.0.1', 0, lambda text: (lines.append(text), joined.set()), lambda: None),
            daemon=True,
        )
        thread.start()
        first = second = None
        try:
            self.assertTrue(link.ready.wait(2))
            first = socket.create_connection(('127.0.0.1', link.port), timeout=2)
            deadline = time.monotonic() + 2
            while link.client is None and time.monotonic() < deadline:
                time.sleep(0.01)
            self.assertIsNotNone(link.client)
            # Hold the first connection open without data, as a reset ESP32 does.
            second = socket.create_connection(('127.0.0.1', link.port), timeout=2)
            second.sendall(b'w=1 d=2 kg=72.400 weight=ready height_mm=1545 height=ready\n')
            self.assertTrue(joined.wait(2))
            self.assertEqual(lines, ['w=1 d=2 kg=72.400 weight=ready height_mm=1545 height=ready'])
        finally:
            for client in (first, second):
                if client is not None:
                    client.close()
            link.stop.set()
            thread.join(2)
        self.assertFalse(thread.is_alive())

    def test_ap_shutdown_kills_process_after_timeout(self):
        import module1_ap
        class Proc:
            def __init__(self):
                self.calls, self.killed = [], False
            def poll(self):
                return None
            def terminate(self):
                self.calls.append('terminate')
            def wait(self, timeout=None):
                self.calls.append(('wait', timeout))
                if not self.killed and timeout is not None:
                    raise subprocess.TimeoutExpired('fixture', timeout)
                return 0
            def kill(self):
                self.killed = True
                self.calls.append('kill')
        proc = Proc()
        module1_ap.stop_process(proc)
        self.assertEqual(proc.calls, ['terminate', ('wait', 4), 'kill', ('wait', None)])

    def test_nano_fragmentation_duplicate_resync_gap_and_lead_off(self):
        parser = NanoFrames()
        self.assertEqual(list(parser.feed(bytes([7, 0xff, 0xbe, 0x0c]))), [])
        self.assertEqual(list(parser.feed(bytes([3, 0xbf, 0x4c, 4, 0xbf, 0x4c, 4, 0x81, 0x0c, 5]))),
                         [(387, False, 0), (388, True, 0), (389, False, 1)])

    def test_independent_scale_clocks_reset_wrap_stale_and_binding(self):
        s = ScaleStream()
        def publish(seq, wt, ht, now, ws=6):
            s.feed(SCALE_PACKET.pack(1, ws, 6, 0, wt, ht, 12340, 1725, seq), now, utc_now())
        publish(65535, 0xffffff00, 1000, 1)
        self.assertIsNone(s.snapshot(1, 0)['weight']['value'])
        publish(0, 40, 1000, 2)
        self.assertEqual(s.snapshot(2, 0)['weight']['value'], 12.34)
        self.assertIsNone(s.snapshot(2, 0)['height']['value'])
        publish(2, 50, 1020, 3, ws=4)
        info = s.snapshot(3, 0)
        self.assertIsNone(info['weight']['value'])
        self.assertEqual((info['height']['value'], info['missed_notifications']), (1725, 1))
        publish(2, 60, 1020, 4)
        self.assertIsNone(s.snapshot(4, 0)['weight']['value'])
        self.assertIsNone(s.snapshot(4, 3.5)['height']['value'])
        self.assertIsNone(s.snapshot(7, 0)['height']['value'])
        publish(0, 1, 1, 8)
        self.assertIsNone(s.snapshot(8, 0)['height']['value'])

    def test_nmea_fix_and_checksum(self):
        sentence = '$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A'
        self.assertAlmostEqual(gps_fix(sentence)['latitude'], 48.1173)
        self.assertIsNone(gps_fix(sentence[:-2]+'00'))

    def test_scale_commands_are_validated_and_need_a_live_link(self):
        link = ScaleLink()
        for bad in ('', 'DROP', 'TARE 2', 'CAL', 'CAL two', 'MOUNT 1.5', 'CLEAR now'):
            with self.assertRaises(ValueError):
                link.command(bad)
        for good in ('TARE', 'cal 5.25', 'MOUNT 700', 'INFO', 'CLEAR'):
            with self.assertRaises(ValueError) as caught:
                link.command(good)
            self.assertIn('not connected', str(caught.exception))

    def test_scale_command_reply_is_delivered_once(self):
        async def scenario():
            link = ScaleLink()
            class Client:
                is_connected = True
                async def write_gatt_char(self, _uuid, data, response=True):
                    self.written = data
                    asyncio.get_running_loop().call_soon(
                        link.deliver, None, b'{"ok":1,"detail":"OK tare saved","info":{"tare":1}}')
            client = Client()
            link.attach(asyncio.get_running_loop(), client)
            return client, await link.send('TARE')
        client, reply = asyncio.run(scenario())
        self.assertEqual(client.written, b'TARE')
        self.assertEqual(reply['detail'], 'OK tare saved')
        self.assertEqual(reply['info']['tare'], 1)


class HubTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.cfg = json.loads((BASE/'module1_config.json').read_text())
        self.boot()
        self.addCleanup(lambda: self.app.store.db.close())

    def boot(self):
        acquisition = Acquisition(self.cfg)
        radio = module1.Module1Radio(acquisition, module1.sensors_v2.zigbee_config, module1.sensors_v2.zigbee_message, self.root)
        self.media = Media(self.root/'media', self.root, self.cfg)
        self.app = module1.Controller(acquisition, radio, self.media)
        radio.controller = self.app
        radio.focus_patient = lambda: (self.app.current() or {}).get('patient_id')
        self.links = Links.__new__(Links)
        self.links.app, self.links.token = self.app, b'local-test-key'

    def command(self, op, **kwargs):
        return self.app.dispatch(dict(op=op, id=uid(), **kwargs), 'wifi')

    def session(self):
        patient = self.command('register', name='Bench Fixture', age=30, sex='Other')
        session = self.command('open', patient_id=patient['patient_id'])
        return {k:session[k] for k in ('patient_id','session_id')}

    def test_scale_operation_reaches_the_station_link(self):
        calls = []
        self.app.acq.scale_command = lambda text: calls.append(text) or dict(
            ok=1, detail='OK', info={'tare': 1, 'cpk': 4123.5, 'mount': 700})
        reply = self.app.dispatch(dict(op='scale', command='TARE'), 'wifi')
        self.assertEqual(calls, ['TARE'])
        self.assertEqual(reply['scale']['info']['tare'], 1)
        live = self.app.dispatch(dict(op='live'), 'wifi')
        self.assertEqual(live['station']['online'], False)
        self.assertEqual(live['station']['weight']['status'], 'waiting_for_station')

    def test_live_reports_main_unit_utc_time(self):
        before = datetime.now(timezone.utc)
        live = self.app.dispatch(dict(op='live'), 'wifi')
        after = datetime.now(timezone.utc)
        stamp = datetime.fromisoformat(live['time'])
        self.assertEqual(stamp.utcoffset(), timedelta(0))
        self.assertLessEqual(before - timedelta(seconds=1), stamp)
        self.assertLessEqual(stamp, after + timedelta(seconds=1))

    def test_live_station_status_stays_json_serialisable(self):
        class Connected:
            # Older bleak returns a truthy wrapper, not a bool.
            is_connected = 1
        self.app.acq.scale_link.client = Connected()
        live = self.app.dispatch(dict(op='live'), 'wifi')
        self.assertIs(live['station']['online'], True)
        json.dumps(live)

    def test_cloud_time_persists_and_is_served_to_tab(self):
        future = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(hours=2)
        self.app.radio.save_cloud_time(future.isoformat(), cloud_synced=True)
        saved = self.app.store.setting('cloud_time')
        self.assertEqual((saved['time'], saved['cloud_synced']), (future.isoformat(), True))
        reply = self.command('time')
        self.assertIs(reply['cloud_synced'], True)
        self.assertLess(abs((datetime.fromisoformat(reply['time']) - future).total_seconds()), 2)
        live = self.app.dispatch(dict(op='live'), 'wifi')
        self.assertIs(live['time_cloud_synced'], True)
        self.assertLess(abs((datetime.fromisoformat(live['time']) - future).total_seconds()), 2)
        # A fallback response still aligns the clock but is not marked as
        # cloud-derived, so Module 1 keeps retrying for cloud time.
        self.app.radio.save_cloud_time(future.isoformat(), cloud_synced=False)
        self.assertIs(self.command('time')['cloud_synced'], False)
        self.app.store.db.close()
        self.boot()
        self.assertIs(self.app.radio.cloud_synced, False)
        self.assertLess(
            abs((datetime.fromisoformat(self.app.radio.clock_now()) - future).total_seconds()),
            2,
        )

    def test_discard_for_forgotten_patient_is_idempotent(self):
        patient = self.command('register', name='Forgotten Fixture', age=30, sex='Other')
        pid = patient['patient_id']
        sid = self.command('open', patient_id=pid)['session_id']
        self.app.radio.delete_patient(dict(patient_id=pid, deleted_at=utc_now(), revision=1))
        self.assertIsNone(self.app.store.patient(pid))
        request = dict(op='discard', id=uid(), patient_id=pid, session_id=sid)
        result = self.app.dispatch(request, 'wifi')
        self.assertEqual(result, dict(session_id=sid, discarded=True))
        self.assertEqual(self.app.dispatch(request, 'bluetooth'), result)
        # A fresh retry identifier for the same forgotten encounter also succeeds.
        self.assertEqual(self.command('discard', patient_id=pid, session_id=sid), result)
        self.assertIsNone(self.app.dispatch(dict(op='live'), 'wifi')['session'])
        with self.assertRaisesRegex(ValueError, 'Select a registered patient'):
            self.app.dispatch(dict(op='open', id=uid(), patient_id=pid), 'wifi')
        with self.assertRaisesRegex(ValueError, 'deleted'):
            self.app.dispatch(dict(op='open', id=sid, patient_id=pid), 'wifi')

    def test_tab_open_requires_idle_at_commit_and_replays_its_own_receipt(self):
        patient = self.command('register', name='Bench Fixture', age=30, sex='Other')
        request = dict(op='open', id=uid(), patient_id=patient['patient_id'], expect_idle=True)
        original = self.app.dispatch(request, 'wifi')
        self.assertEqual(self.app.dispatch(request, 'bluetooth'), original)
        with self.assertRaisesRegex(ValueError, 'Another session is open'):
            self.app.dispatch(dict(request, id=uid()), 'wifi')
        self.assertEqual(self.app.current(), original)

    def test_offline_session_switch_restart_and_dual_link_replay(self):
        a = self.session()
        stamp = utc_now()
        b = self.session()
        capture = dict(op='capture', id=uid(), **a, kind='temperature', captured_at=stamp,
                       data={'object_c':None, 'ambient_c':24.8, 'quality':'out_of_range'})
        reply = self.app.dispatch(capture, 'bluetooth')
        self.assertEqual(self.app.dispatch(capture, 'wifi'), reply)
        live = self.app.dispatch({'op':'live'}, 'wifi')
        self.assertEqual(live['session']['session_id'], b['session_id'])
        self.assertEqual(live['reading']['sensors']['mlx']['values'], {})
        with self.assertRaises(ValueError):
            self.app.dispatch(dict(capture, data={'object_c':36.7,'quality':'ok'}), 'wifi')
        with self.assertRaises(ValueError):
            self.command('record', **a)
        with self.assertRaises(ValueError):
            self.app.dispatch(dict(capture, id=uid(), **{'patient_id':b['patient_id']}), 'wifi')
        self.app.store.db.close()
        self.boot()
        self.assertEqual(self.app.dispatch(capture,'wifi'), reply)
        self.command('sync')
        message = self.app.store.pending()[0]
        assembler = Assembler(message['sender_id'])
        for frame in frames(message):
            decoded = assembler.feed(message['sender_id'], frame)
        self.assertEqual(decoded, message)
        reading = decoded['reading']
        self.assertEqual(reading['patient_id'], a['patient_id'])
        self.assertEqual(reading['module2']['captured_at'], stamp)
        self.assertIsNone(reading['sensors']['mlx']['values']['object_c'])
        self.assertEqual(reading['module3'], {})

    def test_edit_directory_preserves_registration_and_submission_envelopes(self):
        original = self.command('register', name='Old spelling', age=0, sex='Other', mobile_number='123456789', created_by='Registrar')
        pid = original['patient_id']
        sid = self.command('open', patient_id=pid)['session_id']
        edit = dict(op='edit_patient', id=uid(), patient_id=pid, name='Correct spelling', age=1, sex='Female')
        changed = self.app.dispatch(edit, 'wifi')
        self.assertEqual(self.app.dispatch(edit, 'bluetooth'), changed)
        self.assertEqual(changed['profile_revision'], 1)
        self.assertNotIn('mobile_number', changed)
        for field in ('created_by', 'created_at', 'patient_uuid', 'patient_id', 'patient_code'):
            self.assertEqual(changed[field], original[field])
        self.app.store.cache(original)
        self.assertEqual(self.app.dispatch(dict(op='patients',search='correct'), 'wifi'), [changed])
        self.assertEqual(self.app.dispatch(dict(op='patients',search='old spelling'), 'wifi'), [])
        live = self.app.dispatch(dict(op='live'), 'wifi')
        self.assertEqual((live['session']['session_id'], live['patient']), (sid, changed))
        self.command('record', session_id=sid, patient_id=pid)
        self.assertEqual(self.app.store.pending(('draft',))[0]['patient'], original)

    def test_registration_and_edit_queue_for_the_gateway_until_acknowledged(self):
        original = self.command('register', name='Sync Fixture', age=25, sex='Other')
        pid = original['patient_id']
        queued = self.app.store.pending_patients(8)
        self.assertEqual([item['patient_id'] for item in queued], [pid])
        self.assertEqual(queued[0]['profile_revision'], 0)
        self.command('edit_patient', patient_id=pid, name='Sync corrected', age=26, sex='Female')
        queued = self.app.store.pending_patients(8)
        self.assertEqual((queued[0]['name'], queued[0]['profile_revision']), ('Sync corrected', 1))
        # Registration envelopes stay as originally recorded on the device.
        self.assertEqual(self.app.store.patient(pid)['name'], 'Sync Fixture')
        self.assertEqual(self.app.dispatch({'op':'patients','search':'sync corrected'}, 'wifi')[0]['name'], 'Sync corrected')
        self.app.store.sync_ack(pid, 'synced')
        self.assertEqual(self.app.store.pending_patients(8), [])
        self.assertEqual(self.app.store.sync_counts(), {'synced': 1})

    def test_gateway_deletion_removes_the_patient_and_closes_the_encounter(self):
        original = self.command('register', name='Deletion Fixture', age=30, sex='Other')
        pid = original['patient_id']
        self.command('open', patient_id=pid)
        self.app.radio.delete_patient(dict(patient_id=pid, deleted_at=utc_now(), revision=1))
        self.assertIsNone(self.app.store.patient(pid))
        self.assertIsNone(self.app.current())
        self.assertEqual(self.app.store.pending_patients(8), [])
        self.assertEqual(self.command('patients', search='deletion fixture'), [])
        # A stale directory copy that arrives afterwards is ignored.
        late = dict(original, name='Late copy', profile_revision=2, updated_at=utc_now())
        self.assertEqual(self.app.apply_remote(late), 'stale')
        self.assertEqual(self.command('patients', search='late copy'), [])

    def test_gateway_correction_wins_only_when_its_revision_is_newer(self):
        original = self.command('register', name='Merge Fixture', age=25, sex='Other')
        pid = original['patient_id']
        newer = dict(original, name='Staff correction', profile_revision=1, updated_at=utc_now())
        self.assertEqual(self.app.apply_remote(newer), 'saved')
        self.assertEqual(self.app.dispatch({'op':'patients','search':'staff correction'}, 'wifi')[0]['name'], 'Staff correction')
        older = dict(original, name='Stale copy')
        self.assertEqual(self.app.apply_remote(older), 'stale')
        self.assertEqual(self.app.apply_remote(dict(newer)) , 'same')
        self.assertEqual(self.app.dispatch({'op':'patients','search':'stale copy'}, 'wifi'), [])

    def test_gateway_history_keeps_only_the_latest_capture(self):
        patient = self.command('register', name='History Fixture', age=25, sex='Other')
        pid = patient['patient_id']
        records = [dict(submission_id=uid(), session_id=uid(), kind='transcript',
                        captured_at='2026-12-15T05:00:00+00:00',
                        data=dict(text='সূত্র', quality='operator', original_base64='AAAA')),
                   dict(submission_id=uid(), session_id=uid(), kind='care',
                        captured_at='2026-12-15T06:00:00+00:00', data=dict(text='Fixture care'))]
        self.app.radio.remote_history(pid, dict(records=records, cursor=records[-1]['captured_at'], more=False))
        self.app.radio.remote_history(pid, dict(records=records, cursor=records[-1]['captured_at'], more=False))
        page = self.command('history_remote', patient_id=pid)
        self.assertEqual([item['kind'] for item in page], ['care'])
        self.assertEqual(page[0]['data']['text'], 'Fixture care')
        live = self.app.dispatch(dict(op='live'), 'wifi')
        self.assertEqual(live['sync']['history'], 1)
        older = [dict(submission_id=uid(), session_id=uid(), kind='note',
                      captured_at='2026-12-14T05:00:00+00:00', data=dict(text='Old note'))]
        self.app.radio.remote_history(pid, dict(records=older, cursor=older[-1]['captured_at'], more=False))
        self.assertEqual([item['kind'] for item in self.command('history_remote', patient_id=pid)], ['care'])

    def test_gateway_media_manifest_is_queued_once_for_sftp(self):
        patient = self.command('register', name='Media Fixture', age=25, sex='Other')
        pid = patient['patient_id']
        item = dict(id=uid(), file=uid()+'-'+'a'*64+'.blob', kind='image',
                    captured_at='2026-12-15T05:00:00+00:00', session_id=None,
                    size=4096, sha256='a'*64)
        self.app.radio.remote_media(pid, dict(items=[item], cursor=1, more=False, pending=0))
        self.app.radio.remote_media(pid, dict(items=[item], cursor=1, more=False, pending=0))
        self.assertEqual(self.app.db.execute("SELECT count(*) FROM m1_media WHERE direction='in'").fetchone()[0], 1)
        self.assertEqual(self.app.db.execute("SELECT state FROM m1_media WHERE id=?", (item['id'],)).fetchone()[0], 'queued')
        live = self.app.dispatch(dict(op='live'), 'wifi')
        self.assertEqual(live['sync']['media'], 0)
        self.app.db.execute("UPDATE m1_media SET state='available' WHERE id=?", (item['id'],))
        self.assertEqual(self.app.dispatch(dict(op='live'), 'wifi')['sync']['media'], 1)

    @unittest.skipUnless(Path('/usr/lib/openssh/sftp-server').is_file(), 'OpenSSH SFTP subsystem required')
    def test_gateway_original_is_fetched_verified_and_ignored_when_present(self):
        body = bytes(range(256))*64
        digest = hashlib.sha256(body).hexdigest()
        name = self.media.filename(uid(), {'size':len(body), 'sha256':digest})
        gateway = self.root/'gateway-sftp'
        (gateway/'originals').mkdir(parents=True)
        (gateway/'originals'/name).write_bytes(body)
        run = subprocess.run
        def local_subsystem(command, **kwargs):
            self.assertIn('-oStrictHostKeyChecking=yes', command)
            return run(['sftp', '-q', '-b', '-', '-D', '/usr/lib/openssh/sftp-server'], cwd=gateway, **kwargs)
        with patch.object(subprocess, 'run', side_effect=local_subsystem):
            self.media.fetch_original(name, digest, len(body))
            self.media.fetch_original(name, digest, len(body))
            wrong = 'b'*64
            missing = self.media.filename(uid(), {'size':len(body), 'sha256':wrong})
            # A missing remote file stays queued instead of claiming success.
            with self.assertRaises((OSError, subprocess.SubprocessError)):
                self.media.fetch_original(missing, wrong, len(body))
            # A remote file whose bytes do not match its manifest entry is rejected.
            corrupt_name = self.media.filename(uid(), {'size':len(body), 'sha256':wrong})
            (gateway/'originals'/corrupt_name).write_bytes(b'x'*len(body))
            with self.assertRaises(OSError):
                self.media.fetch_original(corrupt_name, wrong, len(body))
            self.assertFalse((self.media.directory/corrupt_name).exists())
        self.assertEqual((self.media.directory/name).read_bytes(), body)

    def test_discard_scopes_files_and_blocks_delayed_open_or_capture(self):
        ctx = self.session()
        image = b'fictional original'
        data = dict(content_type='image/jpeg', sha256=hashlib.sha256(image).hexdigest(), size=len(image), quality='Original')
        key = uid()
        path = self.media.directory / self.media.filename(key, data)
        path.write_bytes(image)
        capture = dict(op='capture', id=key, **ctx, kind='image', captured_at=utc_now(), data=data)
        self.app.dispatch(capture, 'wifi')
        request = dict(op='discard', id=uid(), **ctx)
        result = self.app.dispatch(request, 'wifi')
        self.assertTrue(result['discarded'])
        self.assertEqual(self.app.dispatch(request, 'wifi'), result)
        self.assertIsNone(self.app.current())
        self.assertFalse(path.exists())
        self.assertEqual(self.app.store.receipt(key)['state'], 'unknown')
        with self.assertRaisesRegex(ValueError, 'deleted'):
            self.app.dispatch(capture, 'wifi')
        sid = uid()
        self.command('discard', patient_id=ctx['patient_id'], session_id=sid)
        with self.assertRaisesRegex(ValueError, 'deleted'):
            self.app.dispatch(dict(op='open', id=sid, patient_id=ctx['patient_id']), 'wifi')
        other = self.session()
        recorded = self.command('record', **other)['submission_id']
        self.command('send', submission_id=recorded)
        self.assertFalse(self.command('discard', **other)['discarded'])
        self.assertEqual(self.app.store.receipt(recorded)['state'], 'pending')
        self.assertEqual(len(self.app.store.patients()), 2)

    def test_creator_session_operator_and_capture_override_survive_replay(self):
        patient = self.command('register', name='Fixture', age=31, sex='Other', created_by='Registrar')
        self.assertEqual(patient['created_by'], 'Registrar')
        session = self.command('open', patient_id=patient['patient_id'], operator='First operator')
        ctx = {k:session[k] for k in ('patient_id','session_id')}
        self.app.store.db.close()
        self.boot()
        self.assertEqual(self.app.current()['operator'], 'First operator')
        record = self.command('record', **ctx)
        capture = dict(op='capture', id=uid(), kind='note', captured_at=utc_now(), data={'text':'Fixture', 'quality':'entered'},
                       operator='Second operator', **ctx)
        self.assertEqual(self.app.dispatch(capture,'wifi'), self.app.dispatch(capture,'bluetooth'))
        for key, name in ((record['submission_id'],'First operator'),(capture['id'],'Second operator')):
            saved = self.app.dispatch({'op':'read','submission_id':key},'wifi')['record']
            self.assertEqual(saved['patient']['created_by'],'Registrar')
            self.assertEqual(saved['reading']['operator'],name)

    def test_register_and_reply_roll_back_together(self):
        self.app.db.execute("CREATE TRIGGER fail_reply BEFORE INSERT ON m1_commands BEGIN SELECT RAISE(ABORT,'test failure'); END")
        import sqlite3
        with self.assertRaises(sqlite3.IntegrityError):
            self.command('register', name='Bench', age=2, sex='Other')
        self.assertEqual(self.app.store.patients(), [])

    def test_media_stream_retries_and_explicit_release(self):
        ctx = self.session()
        body = b'example microphone bytes'
        data = dict(quality='bench', sha256=hashlib.sha256(body).hexdigest(), size=len(body),
                    stream_id=uid(), chunk_index=0, content_type='audio/wav')
        req = dict(op='capture', id=uid(), kind='audio', captured_at=utc_now(), data=data, **ctx)
        class Transfer(io.BytesIO):
            def write(self, value):
                return len(value)
        with self.assertRaises(ValueError):
            self.media.receive(self.app,req,Transfer(body[:-3]))
        self.assertEqual(list(self.media.directory.glob('*')), [])
        with self.assertRaises(ValueError):
            self.media.receive(self.app,req,Transfer(b'x'*len(body)))
        reply = self.media.receive(self.app,req,Transfer(body))
        self.assertEqual(self.media.receive(self.app,req,Transfer(body)), reply)
        self.assertEqual(self.command('receipt',submission_id=req['id'])['media_gateway'], 'draft')
        self.command('send', submission_id=req['id'])
        self.assertEqual(self.command('receipt',submission_id=req['id'])['media_gateway'], 'pending')
        self.assertEqual((self.media.directory/self.media.filename(req['id'],data)).read_bytes(), body)
        self.assertEqual(self.app.store.pending()[0]['reading']['module2']['data']['sha256'], data['sha256'])
        record = self.app.store.pending()[0]['reading']['module2']
        self.assertEqual(base64.b64decode(record['original_base64']), body)
        self.app.radio._received(dict(message_type='submission_ack',request_id=req['id'],state='pending'))
        self.assertEqual(self.command('receipt',submission_id=req['id'])['media_gateway'], 'saved_by_gateway')

    def test_same_wire_request_handler_on_both_links_and_authentication(self):
        req = dict(op='register', id=uid(), name='Wire Fixture', age=28, sex='Other', token='local-test-key')
        def exchange(transport):
            with ExitStack() as stack:
                server, peer = socket.socketpair()
                stack.enter_context(server)
                stack.enter_context(peer)
                client = stack.enter_context(peer.makefile('rwb'))
                stream = stack.enter_context(server.makefile('rwb'))
                client.write(json.dumps(req).encode()+b'\n')
                client.flush()
                self.links.request(stream,transport)
                return json.loads(client.readline())
        self.assertEqual(exchange('wifi'), exchange('bluetooth'))
        req['token'] = 'incorrect'
        with self.assertRaises(ValueError):
            exchange('wifi')

    @unittest.skipUnless(Path('/usr/lib/openssh/sftp-server').is_file(), 'OpenSSH SFTP subsystem required')
    def test_bulk_gateway_original_and_repeated_transfer(self):
        # Exercise the real SFTP batch, fsync, rename and readback against an
        # isolated local subsystem. Host authentication is exercised separately.
        body = bytes(range(256))*64
        digest = hashlib.sha256(body).hexdigest()
        name = self.media.filename(uid(), {'size':len(body), 'sha256':digest})
        (self.media.directory/name).write_bytes(body)
        gateway = self.root/'gateway-sftp'
        gateway.mkdir()
        run = subprocess.run
        def local_subsystem(command, **kwargs):
            self.assertIn('-oStrictHostKeyChecking=yes', command)
            return run(['sftp', '-q', '-b', '-', '-D', '/usr/lib/openssh/sftp-server'],
                       cwd=gateway, **kwargs)
        with patch.object(subprocess, 'run', side_effect=local_subsystem):
            for _ in range(2):
                self.media.send_original(name, digest, 'bench@gateway')
        final = gateway/'originals'/name
        self.assertEqual(final.read_bytes(), body)
        if os.name == 'posix':
            self.assertEqual(final.stat().st_mode & 0o077, 0o040)

    @unittest.skipUnless(shutil.which('openssl'), 'OpenSSL required for TLS fixture')
    def test_tls_upload_download_and_live_display(self):
        key = 'fixture-token-'*4
        (self.root/'tab.token').write_text(key)
        subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1',
                        '-subj','/CN=module1','-addext','subjectAltName=DNS:module1',
                        '-keyout',str(self.root/'tab.key'),'-out',str(self.root/'tab.crt')],
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True,timeout=10)
        links = Links(self.app, self.root, self.cfg)
        tls = ssl.create_default_context(cafile=str(self.root/'tab.crt'))
        def exchange(request, body=None):
            server, peer = socket.socketpair()
            slots = threading.BoundedSemaphore(1)
            slots.acquire()
            worker = threading.Thread(target=links.client, args=(server,slots,'wifi'))
            worker.start()
            try:
                with peer, tls.wrap_socket(peer,server_hostname='module1') as sock, sock.makefile('rwb') as stream:
                    stream.write(json.dumps(dict(request,token=key)).encode()+b'\n')
                    stream.flush()
                    if body is not None:
                        self.assertTrue(json.loads(stream.readline())['ready'])
                        stream.write(body)
                        stream.flush()
                    reply = json.loads(stream.readline())
                    self.assertTrue(reply['ok'], reply)
                    if request['op']=='download':
                        return stream.read(reply['size'])
                    return reply['result']
            finally:
                worker.join(3)
                self.assertFalse(worker.is_alive())
        ctx = self.session()
        body = bytes(range(256))*64
        event_id = uid()
        event = dict(op='capture',id=event_id,kind='image',captured_at=utc_now(),**ctx,
                     data=dict(size=len(body),sha256=hashlib.sha256(body).hexdigest(),quality='fixture',content_type='image/jpeg'))
        self.assertEqual(exchange(event,body)['state'], 'draft')
        self.assertEqual(exchange(dict(op='download',submission_id=event_id)),body)
        self.assertEqual(exchange(dict(op='live'))['latest_tab'][0]['submission_id'],event_id)
        self.command('send',submission_id=event_id)
        self.app.radio._received(dict(message_type='submission_ack',request_id=event_id,state='uploaded'))
        self.assertEqual(exchange(dict(op='receipt',submission_id=event_id))['media_gateway'], 'pending')

    def test_partial_clinical_captures_and_mobile_replay(self):
        patient = self.command('register', name='Report Fixture', age=31, sex='Other', mobile_number='+12025550143')
        ctx = self.command('open', patient_id=patient['patient_id'])
        session = {key:ctx[key] for key in ('patient_id', 'session_id')}
        for kind, payload in [('transcript', {'language':'bn', 'segments':[{'start_ms':0, 'end_ms':400, 'text':'বাংলা'}]}),
                              ('care', {'category':'treatment_not_done', 'text':'Fixture deferred'})]:
            capture = dict(op='capture', id=uid(), kind=kind, data=dict(payload, quality='operator'), captured_at=utc_now(), **session)
            first = self.app.dispatch(capture, 'wifi')
            self.assertEqual(first, self.app.dispatch(capture, 'bluetooth'))
        with self.assertRaises(ValueError):
            self.command('capture', kind='transcript', data={'segments':[], 'quality':'empty'}, captured_at=utc_now(), **session)
        self.command('sync')
        records = self.app.store.pending(limit=10)
        self.assertEqual(len(records), 2)
        for event in records:
            self.assertEqual(event['patient']['mobile_number'], '+12025550143')
            self.assertTrue(all(not sensor['values'] for sensor in event['reading']['sensors'].values()))
            self.assertEqual(event['reading']['module2']['event_id'], event['request_id'])

    def test_auto_record_worker_survives_unexpected_exception(self):
        self.session()
        class Stop:
            def __init__(self):
                self.calls = 0
                self.exiting = False
            def wait(self, timeout):
                self.calls += 1
                return self.exiting
            def is_set(self):
                return self.exiting
        stop = Stop()
        calls = []
        def snapshot(_sid):
            calls.append(1)
            if len(calls) > 1:
                stop.exiting = True
            raise RuntimeError('injected sensor failure')
        with patch.object(self.app.acq, 'stop', stop), \
                patch.object(self.app, 'snapshot', side_effect=snapshot), \
                patch.object(module1.logging, 'exception') as logged:
            thread = threading.Thread(target=self.app.auto_record, daemon=True)
            thread.start()
            thread.join(2)
        self.assertFalse(thread.is_alive())
        self.assertEqual(len(calls), 2)
        self.assertGreaterEqual(logged.call_count, 1)

    @unittest.skipUnless((BASE.parent/'Module0_v2'/'main.py').is_file(), 'Gateway source is separate on the Pi')
    def test_unchanged_gateway_durably_accepts_record_and_extension(self):
        sys.path.insert(0, str(BASE.parent/'Module0_v2'))
        from patient_gateway import PatientGateway
        spec = importlib.util.spec_from_file_location('module1_test_receiver', BASE.parent/'Module0_v2'/'main.py')
        receiver = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(receiver)
        ctx = self.session()
        self.command('capture',kind='note',captured_at=utc_now(),data=dict(quality='operator',text='Bench fixture'),**ctx)
        self.command('record', **ctx)
        self.command('sync')
        class Device:
            config = module1.sensors_v2.zigbee_config()
            lock = threading.Lock()
            latest = None
            state = {'snapshots_received':0}
        gw = PatientGateway(Device(), receiver.validate_message, storage=self.root)
        try:
            for item in self.app.store.pending(limit=10):
                gw.accept(item)
                ack = gw.responses.get_nowait()
                self.assertEqual(ack['state'], 'pending', ack)
                self.app.radio._received(ack)
                self.assertEqual(self.app.store.receipt(item['request_id'])['state'], 'gateway')
            self.assertEqual(gw.store.pending(limit=10)[0]['reading']['module2']['data']['text'],'Bench fixture')
        finally:
            gw.store.db.close()

if __name__ == '__main__':
    unittest.main()

