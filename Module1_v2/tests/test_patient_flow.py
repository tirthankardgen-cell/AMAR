"""Cross-role contracts: immutable patient capture, durability, ACK, outage recovery."""
import copy
import base64
import hashlib
from datetime import datetime, timedelta, timezone
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
import uuid

ROOT = Path(__file__).resolve().parents[2]
GATEWAY = ROOT/'Module0_v2'
sys.path.insert(0,str(GATEWAY))
sys.path.insert(0,str(ROOT/'Module1_v2'))
from patient_common import Store, Assembler, frames, event, profile, utc_now
from patient_sender import PatientSender
try:
    # The Module 1 v2 deployment tree has no sibling gateway source, so these
    # cross-module contracts only run where both components are checked out.
    from patient_gateway import FirestoreBackend, PatientGateway
    from patient_images import image_job, original
    spec = importlib.util.spec_from_file_location('receiver_app',GATEWAY/'main.py')
    receiver_app = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(receiver_app)
    GATEWAY_SOURCE = True
except (ImportError, FileNotFoundError):
    GATEWAY_SOURCE = False

SOURCE, DEST = '0013A200408DF0F0','0013A200408DF0CE'

def patient(name='Same Name'):
    return dict(patient_id=str(uuid.uuid4()),name=name,age=32,sex='Female',created_at=utc_now(),age_recorded_at=utc_now())

def reading(source, session, sequence):
    return dict(schema_version=1,message_type='sensor_snapshot',sender_id=source,session_id=f'{session:08x}',
                sequence=sequence,timestamp=utc_now(),ecg_enabled=True,units={'heart_rate_bpm':'bpm'},
                sensors={n:dict(status='Live',age_seconds=0,values={'heart_rate_bpm':72 if n=='pulse' else None}) for n in receiver_app.SENSORS},
                waveforms={n:dict(status='Unavailable',unit='mV at ADC' if n=='ecg' else 'relative IR counts',time_offset_ms=[],values=[]) for n in ('pulse','ecg')})

def submission(p=None, seq=1):
    p = p or patient()
    session_id = str(uuid.uuid4())
    item = event('patient_submit',SOURCE,99,seq,patient=p,monitoring_session_id=session_id,
                 started_at=(datetime.now(timezone.utc)-timedelta(seconds=10)).isoformat())
    item['reading'] = reading(SOURCE,99,seq)
    item['reading'].update(patient_id=p['patient_id'],monitoring_session_id=session_id,device_id=SOURCE,captured_at=item['reading']['timestamp'])
    return item

class FakeMonitor:
    def __init__(self):
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.pulse_trace,self.ecg_trace = [],[]
        self.samples = 0
        self.ecg_enabled = True
    def snapshot(self,traces=False):
        self.samples += 1
        return dict(timestamp=utc_now(),ecg_enabled=self.ecg_enabled,sensors={n:dict(status='Live',age_seconds=0,values={'test':self.samples}) for n in receiver_app.SENSORS},pulse_trace=list(self.pulse_trace),ecg_trace=list(self.ecg_trace))

def builder(snapshot,source,session,sequence,mono):
    value = reading(source,session,sequence)
    value['timestamp'] = snapshot['timestamp']
    value['sensors'] = snapshot['sensors']
    value['ecg_enabled'] = snapshot['ecg_enabled']
    return value

class FakeReceiver:
    def __init__(self):
        self.config = dict(sender_address=SOURCE,receiver_address=DEST)
        self.stop = threading.Event()
        self.lock = threading.Lock()
        self.latest = None
        self.state = dict(snapshots_received=0)

@unittest.skipUnless(GATEWAY_SOURCE, 'The gateway source is not present beside this component')
class PatientTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)
        self.stores = []
    def tearDown(self):
        for store in self.stores:
            store.db.close()
        self.temp.cleanup()
    def store(self,limit=500):
        value = Store(self.path/'cache.sqlite3',limit)
        self.stores.append(value)
        return value
    def gateway(self,**kwargs):
        value = PatientGateway(FakeReceiver(),receiver_app.validate_message,storage=self.path,**kwargs)
        self.stores.append(value.store)
        return value
    def sender(self):
        monitor = FakeMonitor()
        sender = PatientSender(monitor,lambda:dict(sender_address=SOURCE),builder,self.path)
        self.stores.append(sender.store)
        return sender

    @unittest.skipUnless(os.environ.get('FIRESTORE_EMULATOR_HOST') == '127.0.0.1:8085', 'Local Firestore emulator required')
    def test_partial_gateway_upload_and_replay_in_firestore(self):
        from google.auth.credentials import AnonymousCredentials
        from google.cloud.firestore import Client
        backend = FirestoreBackend.__new__(FirestoreBackend)
        backend.db = Client(project='demo-immortals', credentials=AnonymousCredentials())
        backend.timeout = 8
        self.addCleanup(backend.db.close)
        demo = dict(patient('Synthetic encounter'), mobile_number='+12025550143', created_by='Fixture registrar')
        gw = self.gateway()
        case = submission(demo)
        reading = case['reading']
        reading['operator'] = 'Vitals operator'
        reading['module1'] = {'gps':{'status':'fix','age_seconds':0,'values':{'latitude':0,'longitude':-1}}}
        reading['sensors'] = {'pulse':reading['sensors']['pulse']}
        del reading['waveforms']
        gw.accept(case)
        self.assertEqual(gw.store.receipt(case['request_id'])['state'], 'pending')
        backend.upload(dict(case, received_at=utc_now()))
        ref = backend.db.collection('patients').document(demo['patient_id'])
        self.assertEqual(ref.get().to_dict()['mobile_number'], demo['mobile_number'])
        saved = ref.collection('readings').document(case['request_id']).get().to_dict()
        self.assertEqual(list(saved['sensors']), ['pulse'])
        self.assertEqual(saved['operator'], 'Vitals operator')
        self.assertEqual(ref.get().to_dict()['created_by'], 'Fixture registrar')
        self.assertEqual(saved['module1']['gps']['values']['latitude'], 0)
        self.assertNotIn('waveforms', saved)
        for kind, data, collection in [('transcript', {'segments':[{'start_ms':0,'end_ms':400,'text':'বাংলা हिन्दी'}],'language':'bn,hi'}, 'transcripts'),
                                       ('care', {'category':'ai_suggestion','text':'Fixture only','review_status':'unreviewed','source_refs':[case['request_id']]}, 'care_events')]:
            entry = submission(demo)
            capture = entry['reading']
            capture['operator'] = kind + ' operator'
            del capture['sensors'], capture['waveforms']
            capture['module2'] = dict(kind=kind, data=data, event_id=entry['request_id'], captured_at=capture['timestamp'])
            gw.accept(entry)
            self.assertEqual(gw.store.receipt(entry['request_id'])['state'], 'pending')
            event_ref = ref.collection(collection).document(entry['request_id'])
            backend.upload(dict(entry, received_at=utc_now()))
            before = event_ref.get().to_dict()
            self.assertEqual(before['operator'], kind + ' operator')
            backend.upload(dict(entry, received_at=utc_now()))
            self.assertEqual(event_ref.get().to_dict(), before)
            self.assertEqual(before['monitoring_session_id'], entry['monitoring_session_id'])
            self.assertEqual(before['patient_id'], demo['patient_id'])
            self.assertEqual(before['captured_at'], capture['timestamp'])
            self.assertEqual(ref.collection('monitoring').document('latest').get().to_dict(), saved)
            self.assertFalse(ref.collection('readings').document(entry['request_id']).get().exists)
            self.assertTrue(ref.collection('sessions').document(entry['monitoring_session_id']).get().exists)

    def test_patient_ids_sequence_persist_and_duplicate_names_search(self):
        store = self.store()
        first = store.create_patient('Same Name',32,'Female',SOURCE)
        second = store.create_patient('Same Name',32,'Female',SOURCE)
        self.assertNotEqual(first['patient_id'],second['patient_id'])
        self.assertTrue(first['patient_code'].endswith('-00001'))
        self.assertTrue(second['patient_code'].endswith('-00002'))
        reopened = self.store()
        third = reopened.create_patient('Another',45,'Male',SOURCE)
        self.assertTrue(third['patient_code'].endswith('-00003'))
        self.assertEqual(len(reopened.patients('same name')),2)
        self.assertEqual(reopened.patients(second['patient_code'])[0]['patient_id'],second['patient_id'])

    def test_directory_cursor_survives_a_removed_row(self):
        store = self.store()
        store.create_patient('Kept',20,'Other',SOURCE)
        removed = store.create_patient('Removed',21,'Other',SOURCE)
        high = store.dir_cursor()
        # An operator cleanup removes the newest row and the process restarts.
        store.db.execute('DELETE FROM patients WHERE id=?',(removed['patient_id'],))
        store.db.commit()
        reopened = self.store()
        after = reopened.create_patient('After cleanup',22,'Other',SOURCE)
        records,_,cursor,_ = reopened.dir_changes(high,10)
        self.assertEqual([record['patient_id'] for record in records],[after['patient_id']])
        self.assertGreater(cursor,high)

    def test_invalid_form_does_not_consume_id(self):
        store = self.store()
        for name,age,sex in [('',30,'Male'),('Name',131,'Female'),('Name',True,'Other'),('Name',22,'')]:
            with self.assertRaises(ValueError):
                store.create_patient(name,age,sex,SOURCE)
        self.assertTrue(store.create_patient('Valid',0,'Other',SOURCE)['patient_code'].endswith('-00001'))

    def test_complete_fragmented_v3_repeat_reacks_corruption_and_wrong_radio(self):
        item = submission()
        parts = frames(item)
        assembler = Assembler(SOURCE)
        result = None
        for part in reversed(parts):
            result = assembler.feed(SOURCE,part) or result
        self.assertEqual(result,item)
        for part in parts:
            result = assembler.feed(SOURCE,part)
        self.assertEqual(result,item)  # A lost ACK must allow a fresh application ACK.
        self.assertIsNone(Assembler(DEST).feed(SOURCE,parts[0]))
        bad = list(parts);bad[-1]=bad[-1][:-1]+bytes([bad[-1][-1]^1])
        assembler = Assembler(SOURCE)
        for part in bad:
            self.assertIsNone(assembler.feed(SOURCE,part))

    def test_preview_immutable_and_late_queue_keeps_original_patient(self):
        sender = self.sender()
        p,q = sender.create_patient('First',30,'Male'),sender.create_patient('Second',40,'Female')
        sender.select(p)
        preview = sender.prepare_submission()
        saved = copy.deepcopy(preview)
        sender.submit(preview)
        sender.monitor.snapshot()
        sender.select(q)
        self.assertEqual(sender.store.pending()[0],saved)
        self.assertEqual(sender.store.pending()[0]['reading']['patient_id'],p['patient_id'])
        with self.assertRaises(ValueError):
            sender.submit(preview)

    def test_no_patient_no_submit_and_selection_never_enqueues(self):
        sender = self.sender()
        with self.assertRaises(ValueError):
            sender.prepare_submission()
        sender.select(sender.create_patient('Patient',20,'Other'))
        self.assertEqual(sender.store.pending(),[])
        self.assertEqual(sender.patient_snapshot()['sensors']['pulse']['values'],{})

    def test_record_is_durable_draft_and_only_send_releases_to_radio(self):
        sender = self.sender()
        p=sender.create_patient('Recorded',22,'Other')
        self.assertEqual(p['patient_id'],p['patient_code'])
        sender.select(p)
        saved=sender.record()
        self.assertEqual(sender.store.pending(),[])
        self.assertEqual(sender.store.receipt(saved['request_id'])['state'],'draft')
        sender.end_session()
        sender.submit(saved)
        self.assertEqual(sender.store.pending()[0],saved)

    def test_sync_all_retains_each_patient_and_cancel_only_discards_draft(self):
        sender=self.sender()
        records=[]
        for name in ('First','Second'):
            sender.select(sender.create_patient(name,30,'Male'))
            records.append(sender.record())
        discard=records.pop()
        sender.store.discard_draft(discard['request_id'])
        self.assertEqual(sender.store.receipt(discard['request_id'])['state'],'unknown')
        sender.select(sender.create_patient('Third',40,'Female'))
        records.append(sender.record())
        ids=sender.sync_all()
        self.assertEqual(set(ids),{r['request_id'] for r in records})
        sender.store.discard_draft(records[0]['request_id'])
        pending=sender.store.pending(limit=10)
        self.assertEqual(len(pending),2)
        self.assertEqual({r['reading']['patient_id'] for r in pending},{r['patient']['patient_id'] for r in records})

    def test_auto_record_requires_stable_complete_and_qualified_readings(self):
        sender=self.sender()
        states={'pulse':dict(heart_rate_bpm=75.,spo2_percent=98.,quality_percent=90),
                'mlx':dict(object_c=32.,ambient_c=28.),'dht':dict(temperature_c=28.,humidity_percent=60.),
                'bmp':dict(temperature_c=30.,pressure_hpa=1012.),'ecg':dict(voltage_v=1.2,heart_rate_bpm=76.,quality_percent=80)}
        def snapshot(now):
            return dict(sensors={n:dict(values=copy.deepcopy(v)) for n,v in states.items()},
                        pulse_trace=[(now-i*.04,10) for i in range(25)][::-1],
                        ecg_trace=[(now-i*.008,1.2) for i in range(100)][::-1])
        for now,expected in [(100,False),(101,False),(103.1,True)]:
            with patch.object(sender,'patient_snapshot',return_value=snapshot(now)),patch('patient_sender.time.monotonic',return_value=now):
                self.assertEqual(sender.readiness()[0],expected)
        states['ecg']['quality_percent']=0
        with patch.object(sender,'patient_snapshot',return_value=snapshot(104)),patch('patient_sender.time.monotonic',return_value=104):
            self.assertFalse(sender.readiness()[0])
        self.assertEqual(sender.stable_values,[])

    def test_ecg_disabled_does_not_block_stable_other_sensors(self):
        sender=self.sender()
        states={'pulse':dict(heart_rate_bpm=75.,spo2_percent=98.,quality_percent=90),
                'mlx':dict(object_c=32.,ambient_c=28.),'dht':dict(temperature_c=28.,humidity_percent=60.),
                'bmp':dict(temperature_c=30.,pressure_hpa=1012.),'ecg':{}}
        for now,expected in [(100,False),(103.1,True)]:
            snapshot=dict(ecg_enabled=False,sensors={n:dict(values=copy.deepcopy(v)) for n,v in states.items()},
                          pulse_trace=[(now-i*.04,10) for i in range(25)][::-1],ecg_trace=[])
            with patch.object(sender,'patient_snapshot',return_value=snapshot),patch('patient_sender.time.monotonic',return_value=now):
                ready,missing=sender.readiness()
                self.assertEqual(ready,expected)
                self.assertFalse(any('ECG' in reason or 'ecg' in reason for reason in missing))
        snapshot['ecg_enabled']=True
        with patch.object(sender,'patient_snapshot',return_value=snapshot),patch('patient_sender.time.monotonic',return_value=104):
            self.assertFalse(sender.readiness()[0])

    def test_ecg_toggle_persists_and_disabled_record_is_gateway_compatible(self):
        sender=self.sender()
        sender.select(sender.create_patient('Patient',20,'Other'))
        sender.monitor.ecg_trace=[(time.monotonic(),1.2)]
        sender.set_ecg_available(False)
        self.assertFalse(sender.monitor.ecg_enabled)
        self.assertEqual(sender.monitor.ecg_trace,[])
        import json
        self.assertFalse(json.loads((self.path/'settings.json').read_text())['ecg_enabled'])
        record=sender.record()
        self.assertFalse(record['reading']['ecg_enabled'])
        self.assertEqual(record['reading']['sensors']['ecg']['values'],{})
        self.assertEqual(record['reading']['waveforms']['ecg']['values'],[])
        self.assertTrue(record['reading']['sensors']['bmp']['values'])
        gateway=self.gateway();gateway.accept(record)
        self.assertEqual(gateway.responses.get_nowait()['state'],'pending')
        sender.set_ecg_available(True)
        self.assertTrue(sender.monitor.ecg_enabled)

    def test_gateway_restart_restores_recorded_context_and_never_marks_it_live(self):
        store=Store(self.path/'gateway_data.sqlite3');self.stores.append(store)
        item=submission();item['reading']['recording_mode']='submitted_snapshot'
        store.enqueue(item);store.set_state(item['request_id'],'uploaded')
        receiver=receiver_app.Receiver(dict(receiver_app.DEFAULTS),storage=self.path)
        self.stores.append(receiver.gateway.store)
        current=receiver.snapshot()
        self.assertEqual(current['receiver']['state'],'stale')
        self.assertEqual(current['recorded_snapshot']['patient_id'],item['patient']['patient_id'])
        self.assertEqual(current['snapshot']['sensors']['pulse']['values'],{})

    def test_gateway_ack_means_durable_idempotent_save(self):
        gateway = self.gateway()
        item = submission()
        gateway.accept(item)
        self.assertEqual(gateway.responses.get_nowait()['state'],'pending')
        gateway.accept(item)
        self.assertEqual(gateway.store.counts(),{'pending':1})
        reopened = Store(self.path/'gateway_data.sqlite3')
        self.stores.append(reopened)
        self.assertEqual(reopened.pending()[0],item)
        changed = copy.deepcopy(item);changed['reading']['sensors']['pulse']['values']['heart_rate_bpm']=999
        gateway.accept(changed)
        gateway.responses.get_nowait()
        self.assertEqual(gateway.responses.get_nowait()['state'],'rejected')

    def test_gateway_rejects_mismatched_patient_and_full_queue_without_loss(self):
        gateway = self.gateway(config={'max_pending_records':1})
        item = submission();gateway.accept(item)
        gateway.responses.get_nowait()
        gateway.accept(submission())
        self.assertEqual(gateway.responses.get_nowait()['state'],'rejected')
        self.assertEqual(gateway.store.pending()[0],item)
        self.assertEqual(gateway.status()['unsaved_count'],1)

    def test_offline_cloud_worker_does_not_block_accept_and_recovers(self):
        online = threading.Event()
        uploaded = []
        class Backend:
            def __init__(self,config):pass
            def patients(self):return []
            def upload(self,item):
                if not online.is_set():raise OSError('Offline')
                uploaded.append(item)
        gateway = self.gateway(backend_factory=Backend)
        worker = threading.Thread(target=gateway.cloud_worker)
        worker.start()
        try:
            start = time.monotonic()
            item = submission();gateway.accept(item)
            self.assertLess(time.monotonic()-start,.5)
            time.sleep(.1)
            self.assertEqual(gateway.store.receipt(item['request_id'])['state'],'pending')
            online.set()
            deadline = time.monotonic()+4
            while not uploaded and time.monotonic()<deadline:time.sleep(.02)
            self.assertEqual(len(uploaded),1)
            self.assertEqual(uploaded[0]['reading']['patient_id'],item['patient']['patient_id'])
            self.assertEqual(gateway.store.receipt(item['request_id'])['state'],'uploaded')
        finally:
            gateway.receiver.stop.set();worker.join(3)

    def test_status_does_not_downgrade_uploaded_after_delayed_ack(self):
        sender = self.sender()
        sender.select(sender.create_patient('Patient',20,'Other'))
        item = sender.prepare_submission();sender.submit(item)
        sender._received(event('submission_ack',DEST,8,1,item['request_id'],state='uploaded',detail='Saved to Firebase'))
        sender._received(event('submission_ack',DEST,8,2,item['request_id'],state='pending',detail='Pending'))
        self.assertEqual(sender.store.receipt(item['request_id'])['state'],'uploaded')

    def test_image_original_waits_independently_and_resumes_after_gateway_restart(self):
        body = b'\x89PNG\r\n\x1a\n' + bytes(4500)
        digest = hashlib.sha256(body).hexdigest()
        item = submission()
        key = item['request_id']
        item['reading'].update(operator='Image fixture operator', module2=dict(event_id=key,kind='image',
            captured_at=item['reading']['timestamp'],data=dict(size=len(body),sha256=digest,image_kind='injury')))
        job = image_job(item)
        inbox = self.path/'originals'
        inbox.mkdir()
        with self.assertRaises(OSError):
            original(job, inbox)
        with self.assertRaises(ValueError):
            original(dict(job, inline=base64.b64encode(b'Other bytes').decode()), inbox)
        delivered = []
        class Backend:
            def __init__(self, config): pass
            def patients(self): return []
            def upload(self, message): pass
            def upload_image(self, pending):
                self_body, mime = original(pending, inbox)
                delivered.append((pending['operator'], pending['session'], mime, self_body))
        first = self.gateway(backend_factory=Backend)
        first.accept(item)
        worker = threading.Thread(target=first.cloud_worker)
        worker.start()
        try:
            deadline = time.monotonic()+3
            while not first.status()['pending_images'] and time.monotonic()<deadline: time.sleep(.02)
            self.assertEqual(first.store.receipt(key)['state'],'uploaded')
            self.assertEqual(first.status()['pending_images'],1)
        finally:
            first.receiver.stop.set()
            worker.join(3)
        (inbox/(key+'-'+digest+'.blob')).write_bytes(body)
        second = self.gateway(backend_factory=Backend)
        worker = threading.Thread(target=second.image_worker)
        worker.start()
        try:
            deadline = time.monotonic()+3
            while second.status()['pending_images'] and time.monotonic()<deadline: time.sleep(.02)
            self.assertEqual(delivered,[('Image fixture operator',item['monitoring_session_id'],'image/png',body)])
            self.assertEqual(second.status()['pending_images'],0)
        finally:
            second.receiver.stop.set()
            worker.join(3)

    def test_directory_push_and_cursor_pull_round_trip_through_the_gateway(self):
        gateway, sender = self.gateway(), self.sender()
        first = sender.store.create_patient('Register One', 30, 'Other', SOURCE)
        sender.store.mark_sync(first)
        gateway.accept(event('patient_push', SOURCE, 5, 1, patients=sender.store.pending_patients(8)))
        ack = gateway.responses.get_nowait()
        self.assertEqual(ack['message_type'], 'patient_push_ack')
        self.assertEqual(ack['results'], [dict(patient_id=first['patient_id'], status='saved')])
        sender._received(ack)
        self.assertEqual(sender.store.sync_counts(), {'synced': 1})
        self.assertEqual(gateway.store.patient(first['patient_id'])['name'], 'Register One')
        # The first pull contains this patient; the cursor then only advances.
        def pull():
            sender.request_sync()
            control = sender.controls.get_nowait()
            sender.last_control = control
            gateway.accept(control)
            page = gateway.responses.get_nowait()
            sender._received(page)
            return page
        page = pull()
        self.assertEqual([item['patient_id'] for item in page['patients']], [first['patient_id']])
        cursor = sender.store.setting('directory_cursor')
        self.assertEqual(cursor, page['cursor'])
        # A patient added on the gateway arrives on the next page only.
        other = gateway.store.create_patient('Added Elsewhere', 41, 'Male', DEST)
        page = pull()
        self.assertEqual([item['patient_id'] for item in page['patients']], [other['patient_id']])
        self.assertEqual(sender.store.patient(other['patient_id'])['name'], 'Added Elsewhere')
        self.assertEqual(len(sender.store.patients()), 2)
        # Repeating the pull with the stored cursor returns nothing new.
        self.assertEqual(pull()['patients'], [])

    def test_gateway_deletion_removes_the_patient_on_the_next_pull(self):
        gateway, sender = self.gateway(), self.sender()
        record = gateway.store.create_patient('Delete Me', 30, 'Other', DEST)
        def pull():
            sender.request_sync()
            control = sender.controls.get_nowait()
            sender.last_control = control
            gateway.accept(control)
            page = gateway.responses.get_nowait()
            sender._received(page)
            return page
        pull()
        self.assertEqual(sender.store.patient(record['patient_id'])['name'], 'Delete Me')
        gateway.delete_patient(record['patient_id'])
        page = pull()
        self.assertEqual([item['patient_id'] for item in page['deleted']], [record['patient_id']])
        self.assertIsNone(sender.store.patient(record['patient_id']))
        self.assertEqual(sender.store.patients(), [])
        # A delayed copy cannot undo the deletion on this module either.
        sender.store.cache(record)
        self.assertIsNone(sender.store.patient(record['patient_id']))

    def test_correction_pushed_from_the_module_reaches_the_gateway_once(self):
        gateway, sender = self.gateway(), self.sender()
        record = sender.store.create_patient('Spelled Wrong', 30, 'Other', SOURCE)
        sender.store.mark_sync(record)
        gateway.accept(event('patient_push', SOURCE, 5, 1, patients=[record]))
        sender._received(gateway.responses.get_nowait())
        corrected = dict(record, name='Spelled Right', profile_revision=1, updated_at=utc_now())
        self.assertTrue(sender.store.mark_sync(corrected))
        gateway.accept(event('patient_push', SOURCE, 5, 2, patients=sender.store.pending_patients(8)))
        ack = gateway.responses.get_nowait()
        self.assertEqual(ack['results'][0]['status'], 'saved')
        sender._received(ack)
        self.assertEqual(gateway.store.patient(record['patient_id'])['name'], 'Spelled Right')
        # A cloud profile upload is queued for the correction, then drained.
        self.assertEqual(gateway.status()['pending_patients'], 1)

    def test_gateway_original_manifest_is_pulled_for_the_sftp_worker(self):
        gateway, sender = self.gateway(), self.sender()
        record = gateway.store.create_patient('Media Owner', 33, 'Other', DEST)
        gateway.accept(event('media_manifest_request', SOURCE, 6, 1,
                             patient_id=record['patient_id'], since=0, limit=8))
        page = gateway.responses.get_nowait()
        self.assertEqual((page['items'], page['more'], page['pending']), ([], False, 0))
        sender.store.save_setting('media_cursor:'+record['patient_id'], page['cursor'])
        self.assertEqual(sender.store.setting('media_cursor:'+record['patient_id']), page['cursor'])
        sender._received(dict(page, request_id='not-ours'))
        self.assertEqual(sender.store.setting('media_cursor:'+record['patient_id']), page['cursor'])

    def test_time_response_persists_cloud_and_fallback_offsets(self):
        sender = self.sender()
        future = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(hours=2)
        sender._received(event('time_response', DEST, 5, 1, str(uuid.uuid4()),
                               time=future.isoformat(), cloud_synced=True))
        self.assertIs(sender.cloud_synced, True)
        self.assertAlmostEqual(sender.clock_offset, 7200, delta=5)
        saved = sender.store.setting('cloud_time')
        self.assertEqual((saved['time'], saved['cloud_synced']), (future.isoformat(), True))
        self.assertLess(
            abs((datetime.fromisoformat(sender.clock_now()) - future).total_seconds()), 2
        )
        fallback = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(hours=1)
        sender._received(event('time_response', DEST, 5, 2, str(uuid.uuid4()),
                               time=fallback.isoformat(), cloud_synced=False))
        self.assertIs(sender.cloud_synced, False)
        self.assertAlmostEqual(sender.clock_offset, 3600, delta=5)
        self.assertEqual(sender.store.setting('cloud_time')['cloud_synced'], False)
        offset = sender.clock_offset
        sender._received(event('time_response', DEST, 5, 3, str(uuid.uuid4()), time='not-a-time'))
        self.assertEqual(sender.clock_offset, offset)
        restarted = self.sender()
        self.assertIs(restarted.cloud_synced, False)
        self.assertAlmostEqual(restarted.clock_offset, 3600, delta=5)

if __name__ == '__main__':unittest.main()
