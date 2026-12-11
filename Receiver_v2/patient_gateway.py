"""Durable patient submissions and an independent Firebase/Firestore worker."""
import copy
from datetime import datetime
import json
import logging
import os
from pathlib import Path
import queue
import threading
import time
import uuid
from patient_common import Store, date, event, profile, utc_now, validate_event
from patient_images import image_job, upload_original

BASE = Path(__file__).resolve().parent
CONFIG_PATH = Path('/home/pi/.config/immortals/firebase.json')

def clinical_document(reading):
    capture = reading.get('module2', {})
    kind = capture.get('kind') if isinstance(capture, dict) else None
    if kind not in ('transcript', 'care', 'note', 'input'):
        return None
    data = capture.get('data', {})
    # Only these clinical fields are projected. Association comes from the receiver-validated envelope.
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
        return [profile(doc.to_dict()) for doc in self.db.collection('patients').limit(10000).stream(timeout=self.timeout, retry=None)]

    def upload(self, submission):
        patient = profile(submission['patient'])
        reading = copy.deepcopy(submission['reading'])
        if isinstance(reading.get('module2'), dict) and reading['module2'].get('kind') == 'image':
            reading['module2'].pop('original_base64', None)
        reading.update(received_at=submission['received_at'], uploaded_at=utc_now())
        reading.setdefault('captured_at', reading['timestamp'])
        reading.setdefault('device_id', submission['sender_id'])
        reading.setdefault('reading_id', submission['request_id'])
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
                    if any(prior.get(k) != v for k, v in content.items() if k not in ('received_at', 'uploaded_at')):
                        raise ValueError('Submission identity already contains another capture')
            if saved_patient.exists:
                old = saved_patient.to_dict()
                if any(old.get(k) != patient[k] for k in ('name', 'age', 'sex')):
                    raise ValueError('Firebase patient ID already has different details')
                extra = {k: patient[k] for k in ('mobile_number', 'created_by') if patient.get(k) and not old.get(k)}
                if extra:
                    tx.set(patient_ref, extra, merge=True)
            else:
                tx.set(patient_ref, dict(patient, updated_at=patient['created_at'], device_id=reading['device_id']))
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
        if CONFIG_PATH.exists():
            self.config.update(json.loads(CONFIG_PATH.read_text()))
        if config:
            self.config.update(config)
        self.store = Store((storage or BASE)/'gateway_data.sqlite3', self.config['max_pending_records'], self.config['max_pending_bytes'])
        self.backend_factory = backend_factory
        self.responses = queue.Queue(maxsize=64)
        self.lock = threading.Lock()
        self.session = int.from_bytes(uuid.uuid4().bytes[:4], 'big')
        self.sequence = 0
        self.state = dict(status='Connecting to Firebase', last_error=None, last_uploaded_at=None,
                          uploaded_count=0, unsaved_count=0, project_id=self.config['project_id'])
        with self.store.lock:
            self.store.db.execute('CREATE TABLE IF NOT EXISTS image_uploads(id TEXT PRIMARY KEY, job TEXT NOT NULL, retry_at REAL NOT NULL DEFAULT 0)')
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
        result['patient_count'] = len(self.store.patients())
        return result

    def respond(self, kind, key, **data):
        with self.lock:
            self.sequence = (self.sequence+1) & 0xffffffff
            response = event(kind, self.receiver.config['receiver_address'], self.session, self.sequence, key, **data)
        try:
            self.responses.put_nowait(response)
        except queue.Full:
            # Sender retries controls/status; never block RF reception for an ACK.
            logging.warning('Gateway response queue full')

    def accept(self, message):
        kind, key = message['message_type'], message['request_id']
        if kind == 'patient_list_request':
            offset = message['offset']
            patients = self.store.patients(offset=offset, limit=11)
            self.respond('patient_list_page', key, patients=patients[:10], more=len(patients)>10,
                         next_offset=offset+min(10, len(patients)))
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
                    raise ValueError('Sender clock ahead — synchronize clocks')
                if image_job(message) and self.store.receipt(key)['state'] == 'unknown':
                    with self.store.lock:
                        if self.store.db.execute('SELECT count(*) FROM image_uploads').fetchone()[0] >= self.store.limit:
                            raise ValueError('Gateway image queue full; retry after image synchronization')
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
                logging.warning('Image original pending: %s', type(exc).__name__)
                with self.store.lock, self.store.db:
                    self.store.db.execute('UPDATE image_uploads SET retry_at=? WHERE id=?', (time.time()+60, row[0]))

    def cloud_worker(self):
        backend, retry, next_sync = None, 2., 0.
        while not self.receiver.stop.is_set():
            try:
                if backend is None:
                    backend = self.backend_factory(self.config)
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
                        continue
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
                    # Notification rides the same Zigbee worker; sender also polls persisted status.
                    self.respond('submission_status', item['request_id'], state='uploaded', detail='Saved to Firebase')
                    continue
                if time.monotonic() >= next_sync:
                    for patient in backend.patients():
                        try:
                            self.store.cache(patient)
                        except ValueError:
                            logging.warning('Cloud patient cache conflict')
                    next_sync = time.monotonic()+60
                    with self.lock:
                        self.state.update(status='Connected to Firebase', last_error=None)
                self.receiver.stop.wait(.5)
            except Exception as exc:
                logging.warning('Firebase upload pending: %s: %s', type(exc).__name__, exc)
                with self.lock:
                    self.state.update(status='Firebase unavailable — submissions saved locally', last_error=str(exc)[:200])
                self.receiver.stop.wait(retry)
                retry = min(60, retry*2)
