"""Module 0 gateway: two-way directory, history and image synchronization only.

No radio, Firebase project or Pi is used. Cloud calls use recording substitutes.
"""
import copy
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'Module0_v2'))
from patient_common import Store, event, merge, profile, utc_now
from patient_gateway import FirestoreBackend, PatientGateway, cloud_profile, fetch_cloud_time

SOURCE, DEST = '0013A200408DF0F0', '0013A200408DF0CE'


def uid():
    return str(uuid.uuid4())


def patient(name='Directory Fixture', patient_id='IMM-20261215-408DF0F0-00001'):
    return dict(patient_id=patient_id, patient_code=patient_id,
                name=name, age=32, sex='Female', created_at=utc_now(), age_recorded_at=utc_now(),
                profile_revision=0, updated_at=utc_now())


def clinical(patient_id, kind, text_value, captured):
    session = uid()
    item = event('patient_submit', SOURCE, 99, 1,
                 patient=dict(patient(patient_id=patient_id), patient_id=patient_id,
                              patient_code=patient_id),
                 monitoring_session_id=session, started_at=captured)
    item['reading'] = dict(timestamp=captured, patient_id=patient_id, monitoring_session_id=session,
                           device_id=SOURCE, captured_at=captured, reading_id=item['request_id'],
                           module2=dict(event_id=item['request_id'], kind=kind, captured_at=captured,
                                        data=dict(text=text_value, quality='fixture', original_base64='AAAA')))
    return item


class FakeReceiver:
    def __init__(self):
        self.config = dict(sender_address=SOURCE, receiver_address=DEST)
        self.stop = threading.Event()
        self.lock = threading.Lock()
        self.latest = None
        self.state = dict(snapshots_received=0)


class FakeBackend:
    def __init__(self, config=None):
        self.config, self.uploaded, self.images = config or {}, [], []
        self.bodies, self.directory, self.skipped, self.deleted = {}, [], 0, []

    def patients(self):
        return list(self.directory)

    def delete_patient(self, patient_id):
        self.deleted.append(patient_id)

    def upload(self, item):
        self.uploaded.append(item)

    def upload_patient(self, record):
        self.uploaded.append(record['patient_id'])

    def upload_image(self, job):
        pass

    def patient_images(self, patient_id):
        return [item for item in self.images if item['patient'] == patient_id]

    def image_bytes(self, patient_id, name):
        return self.bodies[(patient_id, name)]


class GatewaySyncTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)
        self.stores = []

    def tearDown(self):
        for store in self.stores:
            store.db.close()
        self.temp.cleanup()

    def store(self):
        value = Store(self.path/'directory.sqlite3')
        self.stores.append(value)
        return value

    def gateway(self, **kwargs):
        parent = self.path/'gateway'
        parent.mkdir(exist_ok=True)
        options = dict(backend_factory=FakeBackend)
        options.update(kwargs)
        value = PatientGateway(FakeReceiver(), lambda *args, **kw: args[0], storage=parent,
                               **options)
        self.stores.append(value.store)
        return value

    def test_revision_merge_is_newest_wins_and_never_guesses(self):
        store = self.store()
        original = store.create_patient('Old spelling', 30, 'Female', SOURCE)
        self.assertEqual(original['profile_revision'], 0)
        self.assertEqual(original['updated_at'], original['created_at'])
        corrected = dict(original, name='New spelling', profile_revision=1, updated_at=utc_now())
        self.assertEqual(merge(original, corrected)[0], 'saved')
        self.assertEqual(merge(corrected, original)[0], 'stale')
        self.assertEqual(merge(original, dict(original))[0], 'same')
        self.assertEqual(merge(original, dict(original, name='Different'))[0], 'conflict')
        status, chosen = store.merge_patient(corrected)
        self.assertEqual((status, store.patient(original['patient_id'])['name']), ('saved', 'New spelling'))
        self.assertEqual(store.merge_patient(original)[0], 'stale')
        self.assertEqual(store.patient(original['patient_id'])['name'], 'New spelling')

    def test_directory_pages_follow_a_stable_cursor(self):
        store = self.store()
        for index in range(3):
            store.create_patient('Patient '+str(index), 20+index, 'Other', SOURCE)
        first, _, cursor, more = store.dir_changes(0, 2)
        self.assertEqual(len(first), 2)
        self.assertTrue(more)
        second, _, cursor2, more = store.dir_changes(cursor, 2)
        self.assertEqual(len(second), 1)
        self.assertFalse(more)
        self.assertGreater(cursor2, cursor)
        self.assertEqual(store.dir_changes(cursor2, 2)[0], [])
        self.assertEqual(store.dir_cursor(), cursor2)

    def test_cursor_never_goes_backwards_when_a_row_disappears(self):
        store = self.store()
        store.create_patient('Kept', 20, 'Other', SOURCE)
        removed = store.create_patient('Removed', 21, 'Other', SOURCE)
        high = store.dir_cursor()
        # An operator cleanup removes the newest row, then the process restarts.
        store.db.execute('DELETE FROM patients WHERE id=?', (removed['patient_id'],))
        store.db.commit()
        store.db.close()
        store = Store(self.path/'directory.sqlite3')
        self.stores.append(store)
        after = store.create_patient('After cleanup', 22, 'Other', SOURCE)
        records, _, cursor, _ = store.dir_changes(high, 10)
        self.assertEqual([record['patient_id'] for record in records], [after['patient_id']])
        self.assertGreater(cursor, high)

    def test_push_acknowledges_new_same_conflict_and_stale_copies(self):
        gateway = self.gateway()
        record = patient()
        def push(items):
            gateway.accept(event('patient_push', SOURCE, 5, 1, patients=items))
            return gateway.responses.get_nowait()
        self.assertEqual(push([record])['results'][0]['status'], 'saved')
        self.assertEqual(push([record])['results'][0]['status'], 'same')
        conflicting = dict(record, name='Forged rename')
        ack = push([conflicting])['results'][0]
        self.assertEqual((ack['status'], ack['patient']['name']), ('conflict', record['name']))
        stale = dict(record, name='Older rename', profile_revision=0,
                     updated_at='2026-01-01T00:00:00+00:00')
        ack = push([stale])['results'][0]
        self.assertEqual(ack['status'], 'stale')
        self.assertEqual(ack['patient']['name'], record['name'])
        self.assertEqual(gateway.status()['conflicts'], 1)
        self.assertEqual(gateway.store.patient(record['patient_id'])['name'], record['name'])

    def test_cloud_staff_correction_wins_and_reaches_the_device_directory(self):
        gateway = self.gateway()
        gateway.store.cache(patient('Device spelling'))
        staff_time = (datetime.now(timezone.utc) + timedelta(minutes=1)).isoformat()
        staff = dict(patient('Staff spelling'), updated_at=staff_time)
        gateway.merge_cloud(staff)
        stored = gateway.store.patient(staff['patient_id'])
        self.assertEqual(stored['name'], 'Staff spelling')
        self.assertEqual(stored['profile_revision'], 1)
        records, _, _, _ = gateway.store.dir_changes(0, 6)
        self.assertEqual([item['name'] for item in records], ['Staff spelling'])

    def test_lagging_device_clock_still_wins_with_a_newer_revision(self):
        gateway = self.gateway()
        record = patient()
        gateway.accept(event('patient_push', SOURCE, 5, 1, patients=[record]))
        gateway.responses.get_nowait()
        # A module whose clock is two days behind must still supersede its own
        # earlier copy: the revision, not the wall clock, orders two devices.
        corrected = dict(record, name='Corrected offline', profile_revision=1,
                         updated_at='2020-01-01T00:00:00+00:00')
        gateway.accept(event('patient_push', SOURCE, 5, 2, patients=[corrected]))
        self.assertEqual(gateway.responses.get_nowait()['results'][0]['status'], 'saved')
        self.assertEqual(gateway.store.patient(record['patient_id'])['name'], 'Corrected offline')

    def test_older_cloud_copy_never_replaces_a_newer_device_edit(self):
        gateway = self.gateway()
        gateway.store.cache(patient('Device newest'))
        gateway.merge_cloud(dict(patient('Staff older'), updated_at='2026-01-01T00:00:00+00:00'))
        self.assertEqual(gateway.store.patient(patient()['patient_id'])['name'], 'Device newest')
        self.assertEqual(gateway.status()['conflicts'], 0)

    def test_deleted_patient_leaves_a_tombstone_on_the_next_directory_page(self):
        gateway = self.gateway()
        record = patient()
        gateway.store.cache(record)
        gateway.accept(event('patient_list_request', SOURCE, 8, 1, since=0))
        first = gateway.responses.get_nowait()
        self.assertEqual([item['patient_id'] for item in first['patients']], [record['patient_id']])
        self.assertEqual(first['deleted'], [])
        tombstone = gateway.delete_patient(record['patient_id'])
        self.assertIsNone(gateway.store.patient(record['patient_id']))
        self.assertEqual(tombstone['revision'], record['profile_revision']+1)
        gateway.accept(event('patient_list_request', SOURCE, 8, 2, since=first['cursor']))
        page = gateway.responses.get_nowait()
        self.assertEqual(page['patients'], [])
        self.assertEqual([item['patient_id'] for item in page['deleted']], [record['patient_id']])
        self.assertEqual(page['deleted'][0]['revision'], record['profile_revision']+1)

    def test_cloud_deletion_reaches_the_directory_and_never_returns(self):
        gateway = self.gateway()
        record = patient()
        backend = FakeBackend()
        backend.directory = [record]
        gateway.sync_cloud(backend)
        self.assertEqual(gateway.store.patient(record['patient_id'])['name'], record['name'])
        backend.directory = []
        gateway.sync_cloud(backend)
        self.assertIsNone(gateway.store.patient(record['patient_id']))
        self.assertIsNotNone(gateway.store.tombstone(record['patient_id']))
        # A later listing that still carries the old document must not undo it.
        backend.directory = [record]
        gateway.sync_cloud(backend)
        self.assertIsNone(gateway.store.patient(record['patient_id']))

    def test_a_pushed_copy_cannot_recreate_a_deleted_patient(self):
        gateway = self.gateway()
        record = patient()
        gateway.store.cache(record)
        gateway.delete_patient(record['patient_id'])
        gateway.accept(event('patient_push', SOURCE, 5, 1, patients=[record]))
        ack = gateway.responses.get_nowait()['results'][0]
        self.assertEqual(ack['status'], 'rejected')
        self.assertIsNone(gateway.store.patient(record['patient_id']))

    def test_gateway_deletion_is_queued_for_firestore(self):
        gateway = self.gateway()
        record = patient()
        gateway.store.cache(record)
        gateway.delete_patient(record['patient_id'])
        backend = FakeBackend()
        gateway.delete_cloud_patients(backend)
        self.assertEqual(backend.deleted, [record['patient_id']])
        self.assertEqual(gateway.status()['patient_count'], 0)

    def test_status_counts_distinct_devices_among_cached_patients(self):
        gateway = self.gateway()
        for index, device in ((1, 'AMAR-M1-PROTO-001'), (2, 'AMAR-M1-PROTO-001'),
                              (3, 'AMAR-M1-PROTO-002')):
            record = dict(patient(f'Device Fixture {index}',
                                  patient_id=f'IMM-20261215-408DF0F0-{index:05d}'),
                          device_id=device)
            gateway.store.cache(record)
        gateway.store.cache(patient('Legacy Fixture', patient_id='IMM-20261215-408DF0F0-00099'))
        status = gateway.status()
        self.assertEqual(status['patient_count'], 4)
        self.assertEqual(status['device_count'], 2)

    def test_new_patient_is_created_in_the_cloud_once(self):
        gateway = self.gateway()
        backend = FakeBackend()
        record = patient()
        gateway.accept(event('patient_push', SOURCE, 5, 1, patients=[record]))
        gateway.responses.get_nowait()
        self.assertEqual(gateway.status()['pending_patients'], 1)
        gateway.upload_patients(backend)
        self.assertEqual(backend.uploaded, [record['patient_id']])
        self.assertEqual(gateway.status()['pending_patients'], 0)
        gateway.upload_patients(backend)
        self.assertEqual(backend.uploaded, [record['patient_id']])
        self.assertEqual(gateway.status()['uploaded_patients'], 1)

    def firestore(self, documents):
        class Snapshot:
            def __init__(self, data):
                self._data = data
                self.exists = data is not None
            def to_dict(self):
                return copy.deepcopy(self._data)

        class Doc:
            def __init__(self, db, path):
                self.db, self.path = db, path
            def collection(self, name):
                return Collection(self.db, self.path + (name,))
            def get(self, **kwargs):
                return Snapshot(self.db.docs.get(self.path))

        class Collection:
            def __init__(self, db, path):
                self.db, self.path = db, path
            def document(self, key):
                return Doc(self.db, self.path + (str(key),))

        class Transaction:
            def __init__(self, db):
                self.db, self.id, self.sets, self._write_pbs = db, b'tx', [], []
            def set(self, ref, data, merge=False):
                self.sets.append((ref.path, copy.deepcopy(data), merge))

        class Api:
            def __init__(self):
                self.commits = 0
            def begin_transaction(self, **kwargs):
                return type('Begun', (), {'transaction': b'tx'})()
            def commit(self, **kwargs):
                self.commits += 1

        class Db:
            def __init__(self):
                self.docs = {tuple(key.split('/')): value for key, value in documents.items()}
                self._firestore_api = Api()
                self._database_string = 'fixture'
                self._rpc_metadata = {}
                self.tx = None
            def collection(self, name):
                return Collection(self, (name,))
            def transaction(self, max_attempts=1):
                self.tx = Transaction(self)
                return self.tx

        backend = FirestoreBackend.__new__(FirestoreBackend)
        backend.db, backend.timeout = Db(), 5
        return backend, backend.db

    def upload_item(self, patient_record):
        stamp = utc_now()
        session = uid()
        item = event('patient_submit', SOURCE, 99, 1, patient=patient_record,
                     monitoring_session_id=session, started_at=stamp)
        item['reading'] = dict(
            sender_id=SOURCE, session_id=item['session_id'], sequence=1,
            timestamp=stamp, patient_id=patient_record['patient_id'],
            monitoring_session_id=session, device_id=SOURCE, captured_at=stamp,
            reading_id=item['request_id'], sensors={}, waveforms={},
        )
        item['received_at'] = utc_now()
        return item

    def test_firestore_upload_accepts_staff_profile_edits_for_same_patient_uuid(self):
        pid, patient_uuid = 'IMM-20261215-408DF0F0-00001', uid()
        old = dict(patient(patient_id=pid), patient_uuid=patient_uuid,
                   name='Old spelling', age=30, sex='Female')
        backend, db = self.firestore({f'patients/{pid}': old})
        changed = dict(old, name='Staff spelling', age=31, sex='Other',
                       mobile_number='+12025550143')
        backend.upload(self.upload_item(changed))
        self.assertEqual(db._firestore_api.commits, 1)
        patient_sets = [(data, merge) for path, data, merge in db.tx.sets
                        if path == ('patients', pid)]
        self.assertEqual(patient_sets, [({'mobile_number': '+12025550143',
                                           'device_id': SOURCE}, True)])
        self.assertTrue(any(path == ('patients', pid, 'monitoring', 'latest')
                            for path, _, _ in db.tx.sets))

    def test_firestore_upload_rejects_patient_uuid_mismatch(self):
        pid = 'IMM-20261215-408DF0F0-00001'
        old = dict(patient(patient_id=pid), patient_uuid=uid(),
                   name='Stored patient', age=30, sex='Female')
        submitted = dict(old, patient_uuid=uid(), name='Other patient', age=31)
        backend, db = self.firestore({f'patients/{pid}': old})
        with self.assertRaisesRegex(ValueError, 'different patient'):
            backend.upload(self.upload_item(submitted))
        self.assertEqual(db.tx.sets, [])
        self.assertEqual(db._firestore_api.commits, 0)

    def test_cloud_worker_runs_sync_while_uploads_are_pending(self):
        events = []
        holder = {}
        class Backend:
            def __init__(self, config):
                pass
            def patients(self):
                events.append('sync')
                return []
            def upload(self, item):
                events.append('upload-' + item['request_id'])
                if sum(entry.startswith('upload-') for entry in events) >= 2:
                    holder['gateway'].receiver.stop.set()
        gateway = self.gateway(backend_factory=Backend)
        holder['gateway'] = gateway
        items = [
            self.upload_item(dict(patient(patient_id=f'IMM-20261215-408DF0F0-0000{n}'),
                                  patient_uuid=uid(), name=f'Pending {n}', age=30, sex='Female'))
            for n in (1, 2)
        ]
        for item in items:
            gateway.accept(item)
        worker = threading.Thread(target=gateway.cloud_worker, daemon=True)
        worker.start()
        deadline = time.monotonic() + 3
        while worker.is_alive() and time.monotonic() < deadline:
            time.sleep(0.02)
        gateway.receiver.stop.set()
        worker.join(2)
        self.assertFalse(worker.is_alive())
        uploads = [index for index, entry in enumerate(events) if entry.startswith('upload-')]
        self.assertEqual(len(uploads), 2, events)
        self.assertIn('sync', events[uploads[0] + 1:uploads[1]], events)

    def test_cloud_profile_applies_staff_corrections_without_touching_registration(self):
        record = cloud_profile('IMM-20261215-408DF0F0-00009', dict(
            patient_id='IMM-20261215-408DF0F0-00009', patient_code='IMM-20261215-408DF0F0-00009',
            name='Registered', age=40, sex='Male', created_at='2026-12-15T05:00:00+00:00',
            age_recorded_at='2026-12-15T05:00:00+00:00',
            profile_edits=dict(name='Corrected', age=41, mobile_number='+12025550143',
                               edited_at='2026-12-16T05:00:00+00:00')))
        self.assertEqual((record['name'], record['age']), ('Corrected', 41))
        self.assertEqual(record['updated_at'], '2026-12-16T05:00:00+00:00')
        self.assertEqual(record['profile_revision'], 0)

    def test_history_pages_clinical_captures_without_media_bytes(self):
        gateway = self.gateway()
        record = patient()
        gateway.store.cache(record)
        for index, kind in enumerate(('care', 'transcript', 'note')):
            item = clinical(record['patient_id'], kind, 'Fixture '+str(index),
                            f'2026-12-15T05:00:0{index}+00:00')
            gateway.store.enqueue(item)
            gateway.store.set_state(item['request_id'], 'uploaded')
        gateway.accept(event('history_request', SOURCE, 6, 1,
                             patient_id=record['patient_id'], since=None, limit=2))
        page = gateway.responses.get_nowait()
        self.assertEqual([item['kind'] for item in page['records']], ['care', 'transcript'])
        self.assertTrue(page['more'])
        self.assertNotIn('original_base64', page['records'][0]['data'])
        gateway.accept(event('history_request', SOURCE, 6, 2,
                             patient_id=record['patient_id'], since=page['cursor'], limit=2))
        page = gateway.responses.get_nowait()
        self.assertEqual([item['kind'] for item in page['records']], ['note'])
        self.assertFalse(page['more'])

    def test_latest_history_request_returns_only_the_newest_capture(self):
        gateway = self.gateway()
        record = patient()
        gateway.store.cache(record)
        for index, kind in enumerate(('care', 'transcript', 'note')):
            item = clinical(record['patient_id'], kind, 'Fixture '+str(index),
                            f'2026-12-15T05:00:0{index}+00:00')
            gateway.store.enqueue(item)
            gateway.store.set_state(item['request_id'], 'uploaded')
        gateway.accept(event('history_request', SOURCE, 6, 1,
                             patient_id=record['patient_id'], since=None, limit=1, latest=True))
        page = gateway.responses.get_nowait()
        self.assertEqual([item['kind'] for item in page['records']], ['note'])
        self.assertFalse(page['more'])

    def test_cloud_originals_are_published_for_the_sftp_pull(self):
        gateway = self.gateway(config={'image_inbox': str(self.path/'inbox')})
        backend = FakeBackend()
        event_id, body = uid(), b'\x89PNG\r\n\x1a\n' + bytes(6000)
        digest = hashlib.sha256(body).hexdigest()
        backend.images = [dict(patient='IMM-20261215-408DF0F0-00001', object='device-'+event_id,
                               key=event_id, sha256=None, size=0, kind='injury', captured=None, session=None)]
        backend.bodies = {('IMM-20261215-408DF0F0-00001', 'device-'+event_id): body}
        gateway.publish_media(backend, 'IMM-20261215-408DF0F0-00001')
        published = self.path/'inbox'/(event_id+'-'+digest+'.blob')
        self.assertEqual(published.read_bytes(), body)
        gateway.accept(event('media_manifest_request', SOURCE, 7, 1,
                             patient_id='IMM-20261215-408DF0F0-00001', since=0, limit=8))
        page = gateway.responses.get_nowait()
        self.assertEqual(page['items'][0]['file'], event_id+'-'+digest+'.blob')
        self.assertEqual(page['items'][0]['sha256'], digest)
        self.assertEqual((page['pending'], page['more']), (0, False))
        gateway.accept(event('media_manifest_request', SOURCE, 7, 2,
                             patient_id='IMM-20261215-408DF0F0-00001', since=page['cursor'], limit=8))
        self.assertEqual(gateway.responses.get_nowait()['items'], [])

    def test_legacy_offset_page_still_answers_an_older_module1(self):
        gateway = self.gateway()
        for index in range(2):
            gateway.store.cache(dict(patient(), patient_id=f'IMM-20261215-408DF0F0-0000{index+1}',
                                     patient_code=f'IMM-20261215-408DF0F0-0000{index+1}'))
        gateway.accept(event('patient_list_request', SOURCE, 8, 1, offset=0))
        page = gateway.responses.get_nowait()
        self.assertEqual((len(page['patients']), page['more'], page['next_offset']), (2, False, 2))
        self.assertEqual(page['cursor'], gateway.store.dir_cursor())

    def test_cloud_time_header_is_parsed_without_a_cloud_credential(self):
        class Response:
            headers = {'Date': 'Fri, 18 Dec 2026 10:00:00 GMT'}
            def __enter__(self):
                return self
            def __exit__(self, *_):
                pass
        with patch('patient_gateway.urllib.request.urlopen', return_value=Response()):
            self.assertEqual(fetch_cloud_time('https://example.test/', 1),
                             datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc))
        Response.headers = {}
        with patch('patient_gateway.urllib.request.urlopen', return_value=Response()):
            with self.assertRaises(ValueError):
                fetch_cloud_time('https://example.test/', 1)

    def test_cloud_time_is_persisted_and_served_to_module1(self):
        fixed = datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc)
        gateway = self.gateway()
        with patch('patient_gateway.fetch_cloud_time', return_value=fixed):
            self.assertEqual(gateway.refresh_cloud_time(), fixed.isoformat())
        self.assertEqual(gateway.store.setting('cloud_time')['time'], fixed.isoformat())
        request = event('time_request', SOURCE, 9, 1)
        gateway.accept(request)
        response = gateway.responses.get_nowait()
        self.assertEqual((response['message_type'], response['request_id']),
                         ('time_response', request['request_id']))
        self.assertIs(response['cloud_synced'], True)
        served = datetime.fromisoformat(response['time'])
        self.assertLess(abs((served - fixed).total_seconds()), 1)
        # A restarted gateway keeps serving the saved cloud time while the
        # cloud clock is temporarily unreachable.
        restarted = self.gateway()
        self.assertEqual(restarted.gateway_time_info(), (fixed.isoformat(), True))
        restarted.accept(event('time_request', SOURCE, 9, 2))
        response = restarted.responses.get_nowait()
        self.assertEqual((response['time'], response['cloud_synced']),
                         (fixed.isoformat(), True))

    def test_time_request_without_cloud_time_reports_local_fallback(self):
        gateway = self.gateway()
        before = datetime.now(timezone.utc)
        gateway.accept(event('time_request', SOURCE, 9, 1))
        response = gateway.responses.get_nowait()
        self.assertIs(response['cloud_synced'], False)
        served = datetime.fromisoformat(response['time'])
        self.assertLess(abs((served - before).total_seconds()), 5)


if __name__ == '__main__':
    unittest.main()
