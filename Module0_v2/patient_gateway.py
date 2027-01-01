"""Durable patient submissions and an independent Firebase/Firestore worker."""
import copy
from datetime import datetime, timedelta, timezone
import email.utils
import hashlib
import json
import logging
import os
from pathlib import Path
import queue
import re
import threading
import time
import urllib.error
import urllib.request
import uuid
from patient_common import Store, date, derive_vitals, event, merge, mirror, profile, utc_now, validate_event
from patient_images import image_job, upload_original

BASE = Path(__file__).resolve().parent
# The gateway role runs as `pi` on the older gateway and as `module0` on the
# Module 0 Pi 5. Look in the running user's home first, then the legacy path.
CONFIG_PATHS = (Path.home()/'.config/immortals/firebase.json',
                Path('/home/pi/.config/immortals/firebase.json'))


def iso_time(value):
    """Firestore timestamps, datetimes and strings in one comparable form."""
    if value is None:
        return None
    if isinstance(value, str):
        return date(value).isoformat()
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, dict) and isinstance(value.get('seconds'), (int, float)):
        return datetime.fromtimestamp(value['seconds'], tz=timezone.utc).isoformat()
    raise ValueError('Invalid cloud time')


def fetch_cloud_time(url, timeout):
    """Read the authoritative UTC time from an HTTPS response Date header."""
    request = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'AMAR-Module0/1'})
    header = None
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            header = response.headers.get('Date')
    except urllib.error.HTTPError as exc:
        try:
            header = exc.headers.get('Date') if exc.headers else None
        finally:
            exc.close()
        if not header:
            raise
    if not header:
        raise ValueError('Cloud response has no Date header')
    value = email.utils.parsedate_to_datetime(header)
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def cloud_profile(key, data):
    """Apply staff corrections to a cloud patient document for the device cache.

    Registration fields stay as originally recorded; profile_edits carries later
    staff corrections and wins over them, exactly as the website displays it.
    """
    item = data if isinstance(data, dict) else {}
    edits = item.get('profile_edits') if isinstance(item.get('profile_edits'), dict) else {}
    record = {name: item.get(name) for name in ('patient_id', 'name', 'age', 'sex', 'created_at',
                                                'age_recorded_at', 'created_by', 'patient_code',
                                                'patient_uuid', 'mobile_number', 'device_id')}
    record['patient_id'] = record.get('patient_id') or key
    if record.get('patient_code') is None and record['patient_id'].startswith('IMM-'):
        record['patient_code'] = record['patient_id']
    for field in ('name', 'age', 'sex', 'mobile_number'):
        value = edits.get(field)
        if value is None or value == '':
            continue
        if field == 'age':
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                continue
            value = int(value)
        record[field] = value
    record['profile_revision'] = int(item.get('profile_revision') or 0)
    record['updated_at'] = (iso_time(edits.get('edited_at')) or iso_time(item.get('updated_at'))
                            or iso_time(record.get('created_at')))
    return profile(record)


def clinical_document(reading):
    capture = reading.get('module2', {})
    kind = capture.get('kind') if isinstance(capture, dict) else None
    if kind not in ('transcript', 'care', 'note', 'input'):
        return None
    data = capture.get('data', {})
    # Only these clinical fields are projected. Association comes from the gateway-validated envelope.
    fields = ('language', 'model', 'model_version', 'quality', 'review_status', 'recorded_by', 'source_refs')
    body = {key: data[key] for key in fields if key in data}
    for key in ('patient_id', 'monitoring_session_id', 'device_id', 'captured_at', 'received_at', 'uploaded_at'):
        body[key] = reading[key]
    if reading.get('operator'):
        body['operator'] = reading['operator']
    if kind == 'transcript':
        body.update(started_at=capture['captured_at'], segments=data['segments'])
        body.update({key: data[key] for key in ('ended_at', 'transcription_model', 'diarization_model') if key in data})
        return 'transcripts', body
    body.update(category=data['category'] if kind == 'care' else 'note', text=data['text'])
    return 'care_events', body


class FirestoreBackend:
    def __init__(self, config):
        import firebase_admin
        from firebase_admin import credentials, firestore
        credential = config.get('credential_path') or os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')
        if credential and not Path(credential).is_file():
            raise RuntimeError('Gateway Firebase credential file missing')
        app = firebase_admin.initialize_app(credentials.Certificate(credential) if credential else credentials.ApplicationDefault(),
                                           {'projectId': config['project_id']}, name='immortals-gateway-'+uuid.uuid4().hex)
        self.app, self.config = app, config
        self.db = firestore.client(app=app, database_id=config.get('database_id'))
        self.firestore, self.timeout = firestore, config.get('request_timeout_seconds', 10)

    def upload_image(self, job):
        from firebase_admin import storage
        patient = self.db.collection('patients').document(job['patient'])
        def patient_open():
            snapshot = patient.get(timeout=self.timeout, retry=None)
            return snapshot.exists and not snapshot.to_dict().get('image_uploads_closed')
        bucket = storage.bucket(self.config.get('storage_bucket', self.config['project_id']+'.firebasestorage.app'), app=self.app)
        upload_original(job, self.config['image_inbox'], bucket, patient_open, self.timeout)

    def patients(self):
        # Limit the synchronized cache; radio pagination is ten patients per page.
        result, self.skipped = [], 0
        for doc in self.db.collection('patients').limit(10000).stream(timeout=self.timeout, retry=None):
            try:
                result.append(cloud_profile(doc.id, doc.to_dict()))
            except ValueError:
                self.skipped += 1
                logging.warning('Cloud patient cache skipped %s', doc.id)
        return result

    def delete_patient(self, patient):
        """Delete a patient profile, its gateway-written documents and images.

        Firestore keeps subcollections when a document is removed, so they are
        cleared explicitly before the profile document itself.
        """
        from firebase_admin import storage
        ref = self.db.collection('patients').document(patient)
        for collection in ('monitoring', 'readings', 'sessions', 'transcripts', 'care_events'):
            for document in ref.collection(collection).stream(timeout=self.timeout, retry=None):
                document.reference.delete(timeout=self.timeout, retry=None)
        bucket = storage.bucket(self.config.get('storage_bucket', self.config['project_id']+'.firebasestorage.app'), app=self.app)
        for blob in bucket.list_blobs(prefix=f'patients/{patient}/'):
            blob.delete(timeout=self.timeout, retry=None)
        ref.delete(timeout=self.timeout, retry=None)

    def upload_patient(self, record):
        """Create the cloud profile for a patient registered on a module.

        Registration fields are written once. Staff corrections stay in
        profile_edits and are never overwritten by a device copy.
        """
        from google.api_core.exceptions import AlreadyExists
        if self.db.collection('patients').document(record['patient_id']).get(timeout=self.timeout, retry=None).exists:
            return
        body = dict(profile(record), updated_at=record['updated_at'],
                    profile_revision=record['profile_revision'], registration_source='module1')
        try:
            self.db.collection('patients').document(record['patient_id']).create(body)
        except AlreadyExists:
            return

    def patient_images(self, patient):
        """Cloud originals for one patient, including staff attachments."""
        from firebase_admin import storage
        bucket = storage.bucket(self.config.get('storage_bucket', self.config['project_id']+'.firebasestorage.app'), app=self.app)
        items = []
        for blob in bucket.list_blobs(prefix=f'patients/{patient}/images/', max_results=100):
            name = blob.name.rsplit('/', 1)[-1]
            metadata = blob.metadata or {}
            digest = metadata.get('sha256')
            items.append(dict(object=name,
                              key=name[7:] if name.startswith('device-') else name,
                              sha256=digest if isinstance(digest, str) and re.fullmatch('[0-9a-f]{64}', digest) else None,
                              size=int(blob.size or 0),
                              kind=metadata.get('kind') if isinstance(metadata.get('kind'), str) else 'image',
                              captured=iso_time(metadata.get('captured_at')) if metadata.get('captured_at') else None,
                              session=metadata.get('session_id') if isinstance(metadata.get('session_id'), str) else None))
        return items

    def image_bytes(self, patient, name):
        from firebase_admin import storage
        bucket = storage.bucket(self.config.get('storage_bucket', self.config['project_id']+'.firebasestorage.app'), app=self.app)
        return bucket.blob(f'patients/{patient}/images/{name}').download_as_bytes(timeout=self.timeout, retry=None)

    def upload(self, submission):
        patient = profile(submission['patient'])
        reading = copy.deepcopy(submission['reading'])
        if isinstance(reading.get('module2'), dict) and reading['module2'].get('kind') == 'image':
            reading['module2'].pop('original_base64', None)
        reading.update(received_at=submission['received_at'], uploaded_at=utc_now())
        reading.setdefault('captured_at', reading['timestamp'])
        reading.setdefault('device_id', submission['sender_id'])
        reading.setdefault('reading_id', submission['request_id'])
        derived = derive_vitals(reading)
        if derived:
            reading['derived_vitals'] = derived
        else:
            reading.pop('derived_vitals', None)
        patient_ref = self.db.collection('patients').document(patient['patient_id'])
        latest_ref = patient_ref.collection('monitoring').document('latest')
        history_ref = patient_ref.collection('readings').document(submission['request_id'])
        session_ref = patient_ref.collection('sessions').document(submission['monitoring_session_id'])
        clinical = clinical_document(reading)
        clinical_ref = patient_ref.collection(clinical[0]).document(submission['request_id']) if clinical else None
        store_reading = not clinical or any(
            value is not None for group in reading.get('sensors', {}).values()
            for value in group.get('values', {}).values()) or any(
                wave.get('values') for wave in reading.get('waveforms', {}).values())

        def commit(tx):
            saved_patient = patient_ref.get(transaction=tx, timeout=self.timeout, retry=None)
            latest = latest_ref.get(transaction=tx, timeout=self.timeout, retry=None) if store_reading else None
            history = history_ref.get(transaction=tx, timeout=self.timeout, retry=None) if store_reading else None
            saved_event = clinical_ref.get(transaction=tx, timeout=self.timeout, retry=None) if clinical_ref is not None else None
            for saved, content in ((history, reading), (saved_event, clinical[1] if clinical else {})):
                if saved is not None and saved.exists:
                    prior = saved.to_dict()
                    if saved is history:
                        if isinstance(prior.get('module2'), dict) and prior['module2'].get('kind') == 'image':
                            prior['module2'].pop('original_base64', None)
                        prior.setdefault('reading_id', submission['request_id'])
                        prior.setdefault('captured_at', prior.get('timestamp'))
                        prior.setdefault('device_id', prior.get('sender_id'))
                    # A retry can follow a formula upgrade or a derived-only
                    # backfill. Only the original capture defines its identity.
                    if any(prior.get(k) != v for k, v in content.items()
                           if k not in ('received_at', 'uploaded_at', 'derived_vitals')):
                        raise ValueError('Submission identity already contains another capture')
            if saved_patient.exists:
                old = saved_patient.to_dict()
                if (old.get('patient_uuid') and patient.get('patient_uuid')
                        and old['patient_uuid'] != patient['patient_uuid']):
                    raise ValueError('Firebase patient ID belongs to a different patient')
                extra = {k: patient[k] for k in ('mobile_number', 'created_by') if patient.get(k) and not old.get(k)}
                if not old.get('device_id'):
                    extra['device_id'] = patient.get('device_id') or reading['device_id']
                if extra:
                    tx.set(patient_ref, extra, merge=True)
            else:
                tx.set(patient_ref, dict(patient, updated_at=patient['created_at'],
                                         device_id=patient.get('device_id') or reading['device_id']))
            if history is not None and not history.exists:
                tx.set(history_ref, reading)
            if saved_event is not None and not saved_event.exists:
                tx.set(clinical_ref, clinical[1])
            tx.set(session_ref, dict(patient_id=patient['patient_id'], monitoring_session_id=submission['monitoring_session_id'],
                                     device_id=reading['device_id'], started_at=submission['started_at'], recording_mode='submitted_snapshot'), merge=True)
            old_capture = latest.to_dict().get('captured_at') if latest is not None and latest.exists else None
            previous_time = date(old_capture) if isinstance(old_capture, str) else old_capture
            if store_reading and not history.exists and (not isinstance(previous_time, datetime) or previous_time <= date(reading['captured_at'])):
                tx.set(latest_ref, reading)
            # SDK transaction helpers omit timeout options; use the same GAPIC
            # calls explicitly so both begin and atomic commit have deadlines.
            self.db._firestore_api.commit(request={'database':self.db._database_string,
                                                  'writes':tx._write_pbs,'transaction':tx.id},
                                          metadata=self.db._rpc_metadata,timeout=self.timeout,retry=None)
        from google.api_core.exceptions import Aborted
        for attempt in range(3):
            try:
                transaction = self.db.transaction(max_attempts=1)
                begun = self.db._firestore_api.begin_transaction(request={'database':self.db._database_string},
                                                                 metadata=self.db._rpc_metadata,timeout=self.timeout,retry=None)
                transaction._id = begun.transaction
                commit(transaction)
                return
            except Aborted:
                if attempt == 2:
                    raise

class PatientGateway:
    def __init__(self, receiver, validate_reading, config=None, storage=None, backend_factory=FirestoreBackend):
        self.receiver, self.validate_reading = receiver, validate_reading
        self.config = dict(project_id='immortals-3', request_timeout_seconds=10,
                           image_inbox='/home/immortals-media/originals',
                           max_pending_records=500, max_pending_bytes=32*1024*1024)
        for path in CONFIG_PATHS:
            if path.exists():
                self.config.update(json.loads(path.read_text()))
                break
        if config:
            self.config.update(config)
        self.store = Store((storage or BASE)/'gateway_data.sqlite3', self.config['max_pending_records'], self.config['max_pending_bytes'])
        self.backend_factory = backend_factory
        self.responses = queue.Queue(maxsize=64)
        self._response_local = threading.local()
        self.lock = threading.Lock()
        self.time_url = self.config.get('time_url', 'https://firestore.googleapis.com/')
        self.time_interval = float(self.config.get('time_sync_seconds', 300))
        self.cloud_time, self.cloud_time_mono = None, None
        saved_time = self.store.setting('cloud_time')
        if isinstance(saved_time, dict):
            try:
                self.cloud_time = date(saved_time.get('time'))
            except (TypeError, ValueError):
                self.cloud_time = None
        self.session = int.from_bytes(uuid.uuid4().bytes[:4], 'big')
        self.sequence = 0
        self.state = dict(status='Connecting to Firebase', last_error=None, last_uploaded_at=None,
                          uploaded_count=0, unsaved_count=0, project_id=self.config['project_id'],
                          uploaded_patients=0, conflicts=0, directory_seq=0)
        with self.store.lock:
            self.store.db.execute('CREATE TABLE IF NOT EXISTS image_uploads(id TEXT PRIMARY KEY, job TEXT NOT NULL, retry_at REAL NOT NULL DEFAULT 0)')
            self.store.db.execute('CREATE TABLE IF NOT EXISTS patient_uploads(patient TEXT PRIMARY KEY, data TEXT NOT NULL, retry_at REAL NOT NULL DEFAULT 0)')
            self.store.db.execute('CREATE TABLE IF NOT EXISTS media_refresh(patient TEXT PRIMARY KEY, retry_at REAL NOT NULL DEFAULT 0)')
            self.store.db.execute('''CREATE TABLE IF NOT EXISTS media_publish(id TEXT PRIMARY KEY, patient TEXT NOT NULL,
                file TEXT NOT NULL, kind TEXT NOT NULL, captured TEXT NOT NULL, session TEXT, size INTEGER NOT NULL,
                sha256 TEXT NOT NULL, state TEXT NOT NULL, retry_at REAL NOT NULL DEFAULT 0)''')
            self.store.db.execute('CREATE TABLE IF NOT EXISTS cloud_known(patient TEXT PRIMARY KEY, seen_at REAL NOT NULL)')
            self.store.db.execute('CREATE TABLE IF NOT EXISTS patient_deletes(patient TEXT PRIMARY KEY, retry_at REAL NOT NULL DEFAULT 0)')
            saved = self.store.db.execute('SELECT data,detail FROM outbox ORDER BY created DESC LIMIT 1').fetchone()
        if saved:
            prior = json.loads(saved[0])
            self.receiver.latest = copy.deepcopy(prior['reading'])
            self.receiver.capture_age_at_receive = max(0,(date(utc_now())-date(prior['reading']['timestamp'])).total_seconds())

    def status(self):
        with self.lock:
            result = dict(self.state)
        result['queue'] = self.store.counts()
        with self.store.lock:
            result['pending_images'] = self.store.db.execute('SELECT count(*) FROM image_uploads').fetchone()[0]
            result['pending_patients'] = self.store.db.execute('SELECT count(*) FROM patient_uploads').fetchone()[0]
            result['media_pending'] = self.store.db.execute("SELECT count(*) FROM media_publish WHERE state!='ready'").fetchone()[0]
        result['directory_seq'] = self.store.dir_cursor()
        patients = self.store.patients()
        result['patient_count'] = len(patients)
        result['device_count'] = len({item.get('device_id') for item in patients
                                      if item.get('device_id')})
        return result

    def respond(self, kind, key, **data):
        with self.lock:
            self.sequence = (self.sequence+1) & 0xffffffff
            response = event(kind, self.receiver.config['receiver_address'], self.session, self.sequence, key, **data)
        sink = getattr(self._response_local, 'sink', None)
        if sink is not None:
            # Direct IP requests receive the same response synchronously.
            sink.append(response)
            return
        try:
            self.responses.put_nowait(response)
        except queue.Full:
            # Module 1 retries controls/status; never block RF reception for an ACK.
            logging.warning('Gateway response queue full')

    def request_response(self, message):
        """Run the same accept path for a direct IP request and return its response."""
        sink = []
        previous = getattr(self._response_local, 'sink', None)
        self._response_local.sink = sink
        try:
            self.accept(message)
        finally:
            self._response_local.sink = previous
        return sink[-1] if sink else None

    def accept(self, message):
        kind, key = message['message_type'], message['request_id']
        if kind == 'patient_list_request':
            since = message.get('since')
            if since is None:
                # Legacy offset page, still answered while an older Module 1 exists.
                offset = message['offset']
                patients = self.store.patients(offset=offset, limit=11)
                self.respond('patient_list_page', key, patients=patients[:10], more=len(patients)>10,
                             next_offset=offset+min(10, len(patients)), cursor=self.store.dir_cursor())
            else:
                records, deleted, cursor, more = self.store.dir_changes(since, message.get('limit', 6))
                self.respond('patient_list_page', key, patients=records, deleted=deleted, more=more,
                             next_offset=0, cursor=cursor)
        elif kind == 'patient_push':
            results = []
            for record in message['patients']:
                if self.store.tombstone(record['patient_id']):
                    results.append(dict(patient_id=record['patient_id'], status='rejected',
                                        detail='Patient was deleted on the gateway'))
                    continue
                try:
                    status, chosen = self.store.merge_patient(record)
                except ValueError as exc:
                    results.append(dict(patient_id=record['patient_id'], status='rejected', detail=str(exc)[:300]))
                    continue
                if status == 'saved':
                    self.queue_patient_upload(chosen)
                item = dict(patient_id=record['patient_id'], status=status)
                if status == 'conflict':
                    with self.lock:
                        self.state['conflicts'] += 1
                if status in ('conflict', 'stale'):
                    item.update(patient=chosen, detail='Gateway copy is newer')
                results.append(item)
            if results:
                self.respond('patient_push_ack', key, results=results)
        elif kind == 'history_request':
            records, cursor, more = self.store.history(message['patient_id'], message.get('since'),
                                                      message.get('limit', 4),
                                                      latest=bool(message.get('latest')))
            self.respond('history_page', key, records=records, cursor=cursor, more=more)
        elif kind == 'media_manifest_request':
            patient = message['patient_id']
            self.queue_media_refresh(patient)
            items, cursor, more, pending = self.media_page(patient, message['since'], message.get('limit', 8))
            self.respond('media_manifest_page', key, items=items, cursor=cursor, more=more, pending=pending)
        elif kind == 'time_request':
            value, synced = self.gateway_time_info()
            self.respond('time_response', key, time=value, cloud_synced=synced)
        elif kind == 'submission_status_request':
            receipt = self.store.receipt(key)
            if receipt['state'] == 'pending':
                receipt['detail'] = 'Saved on gateway; waiting for Firebase'
            self.respond('submission_status', key, **receipt)
        elif kind == 'patient_submit':
            try:
                validate_event(message,message['sender_id'],int(message['session_id'],16),message['sequence'])
                self.validate_reading(message['reading'], message['sender_id'], int(message['session_id'],16), message['sequence'], partial=True)
                captured = date(message['reading']['timestamp'])
                if (captured-date(utc_now())).total_seconds() > 5:
                    raise ValueError('Module 1 clock ahead — synchronize clocks')
                if image_job(message) and self.store.receipt(key)['state'] == 'unknown':
                    with self.store.lock:
                        if self.store.db.execute('SELECT count(*) FROM image_uploads').fetchone()[0] >= self.store.limit:
                            raise ValueError('Gateway image queue full; retry after image synchronization')
                if self.store.tombstone(message['patient']['patient_id']):
                    raise ValueError('Patient was deleted on the gateway')
                self.store.cache(message['patient'])
                # Persist the exact wire message before ACK; reception metadata is stored separately at upload.
                added = self.store.enqueue(message)
                if added:
                    self.store.set_state(key, 'pending', utc_now())
                    with self.receiver.lock:
                        prior = self.receiver.latest
                        is_latest = not prior or captured >= date(prior['timestamp'])
                        if is_latest:
                            self.receiver.latest = copy.deepcopy(message['reading'])
                            self.receiver.received_mono = time.monotonic()
                            self.receiver.received_at = utc_now()
                            self.receiver.capture_age_at_receive = max(0, (date(utc_now())-captured).total_seconds())
                        self.receiver.state['snapshots_received'] += 1
                receipt = self.store.receipt(key)
                # Internal receipt detail holds original received_at for queue recovery.
                if receipt['state'] == 'pending':
                    receipt['detail'] = 'Saved on gateway; waiting for Firebase'
                self.respond('submission_ack', key, **receipt)
            except (ValueError, OSError) as exc:
                with self.lock:
                    self.state['unsaved_count'] += 1
                self.respond('submission_ack', key, state='rejected', detail=str(exc)[:300])

    def gateway_time_info(self):
        """Current UTC time and whether it came from the cloud clock."""
        with self.lock:
            value, mono = self.cloud_time, self.cloud_time_mono
        if value is None:
            return utc_now(), False
        if mono is not None:
            value = value + timedelta(seconds=max(0.0, time.monotonic() - mono))
        return value.astimezone(timezone.utc).isoformat(), True

    def gateway_time(self):
        """Current cloud-synchronized UTC time, persisted across restarts."""
        return self.gateway_time_info()[0]

    def refresh_cloud_time(self):
        fetched = fetch_cloud_time(self.time_url, min(10, self.config.get('request_timeout_seconds', 10)))
        if not isinstance(fetched, datetime) or fetched.tzinfo is None:
            raise ValueError('Invalid cloud time')
        fetched = fetched.astimezone(timezone.utc)
        with self.lock:
            self.cloud_time, self.cloud_time_mono = fetched, time.monotonic()
        self.store.save_setting('cloud_time', dict(time=fetched.isoformat(), saved_at=utc_now()))
        return fetched.isoformat()

    def time_worker(self):
        retry = 5.0
        while not self.receiver.stop.is_set():
            try:
                self.refresh_cloud_time()
                retry = 5.0
                self.receiver.stop.wait(max(30.0, self.time_interval))
            except Exception as exc:
                logging.warning('Cloud time pending: %s: %s', type(exc).__name__, exc)
                self.receiver.stop.wait(retry)
                retry = min(60.0, retry * 2)

    def queue_patient_upload(self, record):
        raw = json.dumps(profile(record), allow_nan=False)
        with self.store.lock, self.store.db:
            self.store.db.execute('INSERT OR REPLACE INTO patient_uploads(patient,data,retry_at) VALUES (?,?,0)',
                                  (record['patient_id'], raw))

    def queue_media_refresh(self, patient):
        with self.store.lock, self.store.db:
            self.store.db.execute('INSERT OR IGNORE INTO media_refresh(patient,retry_at) VALUES (?,0)', (patient,))

    def media_page(self, patient, since, limit):
        with self.store.lock:
            rows = self.store.db.execute(
                "SELECT rowid,id,file,kind,captured,session,size,sha256 FROM media_publish "
                "WHERE patient=? AND state='ready' AND rowid>? ORDER BY rowid LIMIT ?",
                (patient, since, limit+1)).fetchall()
            pending = self.store.db.execute("SELECT count(*) FROM media_publish WHERE patient=? AND state!='ready'",
                                            (patient,)).fetchone()[0]
        items = [dict(id=row[1], file=row[2], kind=row[3], captured_at=row[4], session_id=row[5],
                      size=row[6], sha256=row[7]) for row in rows[:limit]]
        return items, (rows[:limit][-1][0] if items else since), len(rows) > limit, pending

    def merge_cloud(self, record):
        """Adopt a cloud profile correction; keep a newer device copy.

        Cloud edits are ordered by their own edit time, because a device clock
        can be days off on an offline module. The adopted copy gets the next
        local revision so it also supersedes the device copy on the next pull.
        """
        if self.store.tombstone(record['patient_id']):
            # A deliberate deletion stays deleted; only a fresh registration
            # with a new patient ID returns that person to the directory.
            return
        with self.store.lock, self.store.db:
            self.store.db.execute('INSERT OR IGNORE INTO cloud_known(patient,seen_at) VALUES (?,?)',
                                  (record['patient_id'], time.time()))
        current = self.store.patient(record['patient_id'])
        if current is None:
            self.store.merge_patient(record)
            return
        if mirror(current) == mirror(record):
            return
        if date(record['updated_at']) <= date(current['updated_at']):
            # The device copy is newer; the cloud has not caught up yet.
            return
        adopted = dict(record, profile_revision=current['profile_revision'] + 1)
        self.store.merge_patient(adopted)

    def sync_cloud(self, backend):
        """Adopt cloud profiles and propagate cloud deletions to the modules."""
        records = backend.patients()
        for record in records:
            try:
                self.merge_cloud(record)
            except ValueError:
                logging.warning('Cloud patient cache conflict')
        if len(records) >= 10000 or getattr(backend, 'skipped', 0):
            # A truncated or partly unreadable listing cannot prove deletion.
            return
        seen = {record['patient_id'] for record in records}
        with self.store.lock:
            known = [row[0] for row in self.store.db.execute('SELECT patient FROM cloud_known')]
        for patient in known:
            if patient not in seen:
                self.delete_patient(patient, cloud=True)

    def delete_patient(self, patient, cloud=False):
        """Remove a patient from the gateway directory and notify the modules.

        A deletion made on the gateway is also queued for Firestore; one that
        came from Firestore is already gone there. Both leave a tombstone that
        Module 1 applies on its next pull.
        """
        tombstone = self.store.delete_patient(patient)
        with self.store.lock, self.store.db:
            self.store.db.execute('DELETE FROM patient_uploads WHERE patient=?', (patient,))
            self.store.db.execute('DELETE FROM media_refresh WHERE patient=?', (patient,))
            self.store.db.execute('DELETE FROM media_publish WHERE patient=?', (patient,))
            self.store.db.execute('DELETE FROM cloud_known WHERE patient=?', (patient,))
            if not cloud:
                self.store.db.execute('INSERT OR REPLACE INTO patient_deletes(patient,retry_at) VALUES (?,0)',
                                      (patient,))
        return tombstone

    def delete_cloud_patients(self, backend):
        """Drain deletions made on the gateway to Firestore with bounded retries."""
        while not self.receiver.stop.is_set():
            with self.store.lock:
                row = self.store.db.execute('SELECT patient FROM patient_deletes WHERE retry_at<=? '
                                            'ORDER BY rowid LIMIT 1', (time.time(),)).fetchone()
            if not row:
                return
            try:
                backend.delete_patient(row[0])
            except Exception as exc:
                logging.warning('Cloud patient deletion pending: %s: %s', type(exc).__name__, exc)
                with self.store.lock, self.store.db:
                    self.store.db.execute('UPDATE patient_deletes SET retry_at=? WHERE patient=?',
                                          (time.time()+120, row[0]))
                return
            with self.store.lock, self.store.db:
                self.store.db.execute('DELETE FROM patient_deletes WHERE patient=?', (row[0],))

    def upload_patients(self, backend):
        while not self.receiver.stop.is_set():
            with self.store.lock:
                row = self.store.db.execute('SELECT patient,data FROM patient_uploads WHERE retry_at<=? '
                                            'ORDER BY rowid LIMIT 1', (time.time(),)).fetchone()
            if not row:
                return
            try:
                backend.upload_patient(json.loads(row[1]))
            except Exception as exc:
                logging.warning('Cloud patient profile pending: %s: %s', type(exc).__name__, exc)
                with self.store.lock, self.store.db:
                    self.store.db.execute('UPDATE patient_uploads SET retry_at=? WHERE patient=?',
                                          (time.time()+60, row[0]))
                return
            with self.store.lock, self.store.db:
                self.store.db.execute('DELETE FROM patient_uploads WHERE patient=?', (row[0],))
                self.store.db.execute('INSERT OR IGNORE INTO cloud_known(patient,seen_at) VALUES (?,?)',
                                      (row[0], time.time()))
            with self.lock:
                self.state['uploaded_patients'] += 1

    def media_worker(self):
        """Publish cloud originals into the inbox Module 1 reads over SFTP."""
        backend = None
        while not self.receiver.stop.is_set():
            with self.store.lock:
                row = self.store.db.execute('SELECT patient FROM media_refresh WHERE retry_at<=? '
                                            'ORDER BY rowid LIMIT 1', (time.time(),)).fetchone()
            if not row:
                self.receiver.stop.wait(3)
                continue
            try:
                if backend is None:
                    backend = self.backend_factory(self.config)
                self.publish_media(backend, row[0])
                with self.store.lock, self.store.db:
                    self.store.db.execute('DELETE FROM media_refresh WHERE patient=?', (row[0],))
            except Exception as exc:
                logging.warning('Image originals pending: %s: %s', type(exc).__name__, exc)
                with self.store.lock, self.store.db:
                    self.store.db.execute('UPDATE media_refresh SET retry_at=? WHERE patient=?',
                                          (time.time()+120, row[0]))

    def publish_media(self, backend, patient):
        inbox = Path(self.config['image_inbox'])
        inbox.mkdir(parents=True, exist_ok=True, mode=0o750)
        for item in backend.patient_images(patient):
            key, digest, size = item['key'], item.get('sha256'), item.get('size') or 0
            path = inbox/(key+'-'+digest+'.blob') if digest and size else None
            if path and path.is_file() and path.stat().st_size == size:
                body = None
            else:
                body = backend.image_bytes(patient, item['object'])
                digest, size = hashlib.sha256(body).hexdigest(), len(body)
                if not 0 < size <= 16*1024*1024:
                    logging.warning('Cloud image is too large for the radio manifest')
                    continue
                path = inbox/(key+'-'+digest+'.blob')
                if not path.exists():
                    temporary = inbox/('.part-'+uuid.uuid4().hex)
                    temporary.write_bytes(body)
                    if os.name == 'posix':
                        os.chmod(temporary, 0o640)
                    os.replace(temporary, path)
            with self.store.lock, self.store.db:
                self.store.db.execute('INSERT INTO media_publish'
                                      '(id,patient,file,kind,captured,session,size,sha256,state,retry_at)'
                                      ' VALUES (?,?,?,?,?,?,?,?,?,?)'
                                      ' ON CONFLICT(id) DO UPDATE SET file=excluded.file, kind=excluded.kind,'
                                      ' captured=excluded.captured, session=excluded.session, size=excluded.size,'
                                      ' sha256=excluded.sha256, state=excluded.state, retry_at=excluded.retry_at',
                                      (key, patient, path.name, item.get('kind') or 'image',
                                       item.get('captured') or utc_now(), item.get('session'),
                                       size, digest, 'ready', 0))

    def image_worker(self):
        backend = None
        while not self.receiver.stop.is_set():
            with self.store.lock:
                row = self.store.db.execute('SELECT id,job FROM image_uploads WHERE retry_at<=? ORDER BY retry_at,rowid LIMIT 1',
                                            (time.time(),)).fetchone()
            if not row:
                self.receiver.stop.wait(2)
                continue
            try:
                if backend is None:
                    backend = self.backend_factory(self.config)
                backend.upload_image(json.loads(row[1]))
                with self.store.lock, self.store.db:
                    self.store.db.execute('DELETE FROM image_uploads WHERE id=?', (row[0],))
            except Exception as exc:
                logging.warning('Image original pending: %s: %s', type(exc).__name__, exc)
                with self.store.lock, self.store.db:
                    self.store.db.execute('UPDATE image_uploads SET retry_at=? WHERE id=?', (time.time()+60, row[0]))

    def cloud_worker(self):
        backend, retry, next_sync = None, 2., 0.
        while not self.receiver.stop.is_set():
            try:
                if backend is None:
                    backend = self.backend_factory(self.config)
                self.upload_patients(backend)
                self.delete_cloud_patients(backend)
                pending = self.store.pending()
                if pending:
                    item = pending[0]
                    received = self.store.receipt(item['request_id'])['detail']
                    try:
                        date(received)
                    except ValueError:
                        received = item['reading']['timestamp']
                    try:
                        backend.upload(dict(item, received_at=received))
                    except ValueError as exc:
                        self.store.set_state(item['request_id'], 'rejected', str(exc))
                        pending = []
                    else:
                        # Commit the outstanding original and the metadata receipt together.
                        with self.store.lock, self.store.db:
                            job = image_job(item)
                            if job:
                                self.store.db.execute('INSERT OR IGNORE INTO image_uploads(id,job) VALUES(?,?)',
                                                      (job['id'], json.dumps(job)))
                            self.store.db.execute("UPDATE outbox SET state='uploaded', detail='Saved to Firebase' WHERE id=?",
                                                  (item['request_id'],))
                        with self.lock:
                            self.state.update(status='Connected to Firebase', last_error=None, last_uploaded_at=utc_now())
                            self.state['uploaded_count'] += 1
                        retry = 2.
                        # Notification rides the same Zigbee worker; Module 1 also polls persisted status.
                        self.respond('submission_status', item['request_id'], state='uploaded', detail='Saved to Firebase')
                if time.monotonic() >= next_sync:
                    self.sync_cloud(backend)
                    next_sync = time.monotonic()+60
                    with self.lock:
                        self.state.update(status='Connected to Firebase', last_error=None)
                if pending:
                    continue
                self.receiver.stop.wait(.5)
            except Exception as exc:
                logging.warning('Firebase upload pending: %s: %s', type(exc).__name__, exc)
                with self.lock:
                    self.state.update(status='Firebase unavailable — submissions saved locally', last_error=str(exc)[:200])
                self.receiver.stop.wait(retry)
                retry = min(60, retry*2)
