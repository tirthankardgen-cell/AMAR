"""Manual snapshot submission. Sensor/UI workers never wait on radio delivery."""
import copy
from datetime import datetime, timedelta, timezone
import json
import logging
from pathlib import Path
import queue
import threading
import time
import uuid
from patient_common import Store, Assembler, date, device_code, event, frames, operator_name, profile, utc_now

BASE = Path(__file__).resolve().parent

class PatientSender:
    def __init__(self, monitor, config_loader, snapshot_builder, storage=None):
        self.monitor = monitor
        self.storage = Path(storage or BASE)
        self.config_loader, self.snapshot_builder = config_loader, snapshot_builder
        self.store = Store((storage or BASE)/'patient_data.sqlite3')
        initial_config = config_loader()
        configured_device = initial_config.get('device_id') or initial_config['sender_address']
        self.device_id = self.store.ensure_device_id(device_code(configured_device))
        from transport import TransportManager
        self.transport_manager = TransportManager(config_loader, monitor.stop)
        self.lock = threading.RLock()
        self.session = int.from_bytes(uuid.uuid4().bytes[:4], 'big')
        self.sequence = 0
        self.clock_offset = None
        self.cloud_synced = False
        saved_time = self.store.setting('cloud_time')
        if isinstance(saved_time, dict):
            try:
                offset = saved_time.get('offset_s')
                if isinstance(offset, bool) or not isinstance(offset, (int, float)):
                    raise ValueError
                offset = float(offset)
                if offset != offset or abs(offset) > 10*365*86400:
                    raise ValueError
                self.clock_offset = offset
                # Older records only existed for cloud-derived responses.
                self.cloud_synced = bool(saved_time.get('cloud_synced', True))
            except (TypeError, ValueError):
                self.clock_offset = None
                self.cloud_synced = False
        self.active = None
        self.controls = queue.Queue(maxsize=32)
        self.state = dict(enabled=True, status='Connecting to gateway', last_error=None,
                          sent_snapshots=0, failed_snapshots=0, sync_status='Using saved patient list')
        with self.store.lock:
            latest = self.store.db.execute('SELECT id FROM outbox ORDER BY created DESC LIMIT 1').fetchone()
        self.last_submission = latest[0] if latest else None
        self.last_control = None
        self.last_history = None
        self.last_media = None
        self.push_request = None
        self.pull_rotation = []
        self.media_pending = 0
        self.focus_patient = None
        self.stable_values = []

    def status(self):
        with self.lock:
            result = dict(self.state)
            active = copy.deepcopy(self.active)
            last = self.last_submission
        counts = self.store.counts()
        sync = self.store.sync_counts()
        result.update(device_id=self.device_id,
                      pending_count=counts.get('pending', 0), gateway_pending_count=counts.get('gateway', 0),
                      recorded_count=counts.get('draft',0),
                      rejected_count=counts.get('rejected', 0), active_patient=active,
                      submission_id=last, submission=self.store.receipt(last) if last else None,
                      transport=self.transport_manager.status(),
                      patient_sync=dict(counts=sync, pending=sync.get('pending', 0)+sync.get('conflict', 0),
                                        failed=sync.get('failed', 0),
                                        cursor=self.store.setting('directory_cursor', 0)))
        return result

    def set_enabled(self, enabled):
        # Radio remains available for lists/ACKs; vitals only travel after Submit.
        return None

    def set_ecg_available(self, available):
        available = bool(available)
        with self.monitor.lock:
            self.monitor.ecg_enabled = available
            self.monitor.ecg_trace.clear()
        with self.lock:
            self.stable_values = []
        path = self.storage/'settings.json'
        try:
            settings = json.loads(path.read_text())
            if not isinstance(settings,dict):
                settings = {}
        except (OSError,ValueError):
            settings = {}
        settings['ecg_enabled'] = available
        temporary = self.storage/'.settings-ecg.tmp'
        temporary.write_text(json.dumps(settings,indent=2))
        temporary.replace(path)

    def _event(self, kind, request_id=None, **data):
        config = self.config_loader()
        with self.lock:
            self.sequence = (self.sequence+1) & 0xffffffff
            message = event(kind, config['sender_address'], self.session, self.sequence, request_id, **data)
            message['device_id'] = self.device_id
            return message

    def clock_now(self):
        """Cloud-synchronized UTC time, or the local clock until first sync."""
        if self.clock_offset is None:
            return utc_now()
        return (datetime.now(timezone.utc)+timedelta(seconds=self.clock_offset)).isoformat()

    def save_cloud_time(self, value, cloud_synced=True):
        authority = date(value).astimezone(timezone.utc)
        local = datetime.now(timezone.utc)
        offset = (authority-local).total_seconds()
        cloud_synced = bool(cloud_synced)
        with self.store.transaction():
            self.store.save_setting('cloud_time', dict(time=authority.isoformat(), offset_s=offset,
                                                        cloud_synced=cloud_synced,
                                                        saved_at=local.isoformat()))
        with self.lock:
            self.clock_offset = offset
            self.cloud_synced = cloud_synced
        return authority.isoformat()

    def create_patient(self, name, age, sex, mobile_number=None, created_by=None):
        return self.store.create_patient(name, age, sex, self.config_loader()['sender_address'],
                                         mobile_number, created_by, device_id=self.device_id)

    def select(self, patient, operator=None):
        patient = profile(patient)
        if not any(p['patient_id'] == patient['patient_id'] for p in self.store.patients()):
            raise ValueError('Choose a saved or newly registered patient')
        with self.lock:
            self.active = dict(patient=patient, operator=operator_name(operator), monitoring_session_id=str(uuid.uuid4()),
                               started_at=utc_now(), started_mono=time.monotonic())
            self.stable_values = []
        with self.monitor.lock:
            self.monitor.pulse_trace.clear()
            self.monitor.ecg_trace.clear()
        return self.active

    def end_session(self):
        with self.lock:
            self.active = None

    def patient_snapshot(self, traces=True):
        snapshot = self.monitor.snapshot(traces=traces)
        with self.lock:
            context = copy.deepcopy(self.active)
        if not context:
            for state in snapshot['sensors'].values():
                state.update(values={}, status='Choose a patient to check readings')
            snapshot.update(pulse_trace=[], ecg_trace=[])
            return snapshot
        start = context['started_mono']
        now = time.monotonic()
        for name, state in snapshot['sensors'].items():
            if now-state['age_seconds'] < start or name == 'pulse' and now-start < 8.3:
                state.update(values={}, status='Collecting for selected patient')
        for name in ('pulse', 'ecg'):
            snapshot[name+'_trace'] = [(t, v) for t, v in snapshot.get(name+'_trace', []) if t >= start]
        if not snapshot['ecg_enabled']:
            snapshot['sensors']['ecg'].update(values={},status='ECG not available — skipped')
            snapshot['ecg_trace'] = []
        return snapshot

    def prepare_submission(self):
        with self.lock:
            context = copy.deepcopy(self.active)
        if not context:
            raise ValueError('Choose a patient first')
        message = self._event('patient_submit', patient=context['patient'],
                              monitoring_session_id=context['monitoring_session_id'], started_at=context['started_at'])
        captured = time.monotonic()
        snapshot = self.patient_snapshot(traces=True)
        # The immutable preview and uploaded record are exactly this capture.
        message['reading'] = self.snapshot_builder(snapshot, message['sender_id'], self.session,
                                                  message['sequence'], captured)
        message['reading'].update(patient_id=context['patient']['patient_id'],
                                  patient_code=context['patient'].get('patient_code'),
                                  monitoring_session_id=context['monitoring_session_id'], device_id=message['device_id'],
                                  captured_at=snapshot['timestamp'], reading_id=message['request_id'], recording_mode='submitted_snapshot')
        if context.get('operator'):
            message['reading']['operator'] = context['operator']
        frames(message)  # Confirm radio size before committing the user's capture.
        return message

    def submit(self, message):
        with self.lock:
            saved_draft = self.store.receipt(message['request_id'])['state'] == 'draft'
            if not saved_draft and (not self.active or message['monitoring_session_id'] != self.active['monitoring_session_id']):
                raise ValueError('Patient changed — check readings again')
        self.store.enqueue(message)
        if self.store.receipt(message['request_id'])['state'] == 'draft':
            self.store.set_state(message['request_id'],'pending','Saved on Module 1 — sending to gateway')
        with self.lock:
            self.last_submission = message['request_id']
            self.state.update(status='Saved on Module 1 — sending to gateway', last_error=None)
        return message['request_id']

    def record(self):
        message = self.prepare_submission()
        self.store.enqueue(message,state='draft')
        with self.lock:
            self.last_submission = message['request_id']
        self.store.set_state(message['request_id'],'draft','Vitals recorded on this device — ready to send')
        return message

    def readiness(self):
        snapshot = self.patient_snapshot(traces=True)
        required = {'pulse':('heart_rate_bpm','spo2_percent'), 'mlx':('object_c','ambient_c'),
                    'dht':('temperature_c','humidity_percent'), 'bmp':('temperature_c','pressure_hpa'),
                    'ecg':('voltage_v',)}
        ecg_available = snapshot.get('ecg_enabled',True)
        if not ecg_available:
            required.pop('ecg')
        missing = []
        for name, fields in required.items():
            values = snapshot['sensors'][name]['values']
            if any(not isinstance(values.get(field),(int,float)) for field in fields):
                missing.append({'pulse':'heart rate / SpO2','mlx':'surface temperature','dht':'room temperature / humidity',
                                'bmp':'pressure / board temperature','ecg':'ECG samples'}[name])
        now=time.monotonic()
        for name,count in (('pulse',25),('ecg',100)):
            if name == 'ecg' and not ecg_available:
                continue
            trace=snapshot[name+'_trace']
            if len(trace)<count or now-trace[-1][0]>.5:
                missing.append(name+' waveform')
        if snapshot['sensors']['pulse']['values'].get('quality_percent',0)<70:
            missing.append('stable optical signal')
        ecg=snapshot['sensors']['ecg']['values']
        if ecg_available and (ecg.get('heart_rate_bpm') is None or ecg.get('quality_percent',0)<50):
            missing.append('stable ECG / electrode contact')
        if missing:
            self.stable_values=[]
            return False,missing
        measurements=[snapshot['sensors'][name]['values'][field] for name,fields in required.items()
                      if name!='ecg' for field in fields]
        tolerances=[5,2,.5,.5,.5,3,.5,2]
        self.stable_values.append((now,measurements))
        self.stable_values=[item for item in self.stable_values if now-item[0]<=3.5]
        if any(max(item[1][i] for item in self.stable_values)-min(item[1][i] for item in self.stable_values)>limit
               for i,limit in enumerate(tolerances)):
            self.stable_values=[(now,measurements)]
        elapsed=now-self.stable_values[0][0]
        return elapsed>=3,[] if elapsed>=3 else [f'all sensors stabilizing ({max(1,round(3-elapsed))}s)']

    def sync_all(self):
        saved=self.store.pending(('draft','pending','gateway','rejected'),500)
        for item in saved:
            if self.store.receipt(item['request_id'])['state'] in ('draft','rejected'):
                self.store.set_state(item['request_id'],'pending','Saved on Module 1 — waiting for gateway')
        # Push every stored profile too, so edits and registrations leave the
        # device even when no operator opens that patient again.
        for record in self.store.patients(limit=500):
            self.store.mark_sync(record)
        with self.lock:
            self.state.update(status='Syncing all saved records with gateway',last_error=None)
        return [item['request_id'] for item in saved]

    def request_sync(self, since=None):
        """Pull one page of the gateway directory from a durable cursor."""
        since = int(self.store.setting('directory_cursor', 0)) if since is None else int(since)
        message = self._event('patient_list_request', since=since, limit=6)
        try:
            self.controls.put_nowait(message)
        except queue.Full:
            return
        with self.lock:
            self.state['sync_status'] = 'Synchronizing patients…'

    def sync_patient(self, record):
        """Store one directory copy received from the gateway."""
        return self.store.cache(record)

    def delete_patient(self, tombstone):
        """Drop a patient the gateway reports deleted, with its queued pushes."""
        return self.store.delete_patient(tombstone['patient_id'], tombstone.get('revision'),
                                         tombstone.get('deleted_at'))

    def next_pull_patient(self):
        """Round-robin over the stored directory so history and media fill in."""
        if not self.pull_rotation:
            self.pull_rotation = [item['patient_id'] for item in self.store.patients(limit=500)]
        if not self.pull_rotation:
            return None
        patient = self.pull_rotation.pop(0)
        self.pull_rotation.append(patient)
        return patient

    def remote_history(self, patient_id, message):
        """Hook for a module that projects gateway clinical events locally."""

    def remote_media(self, patient_id, message):
        """Hook for a module that queues gateway originals for transfer."""

    def _received(self, message):
        kind, key = message['message_type'], message['request_id']
        if kind == 'patient_list_page':
            if not self.last_control or key != self.last_control['request_id']:
                return
            for item in message['patients']:
                try:
                    self.sync_patient(item)
                except ValueError:
                    logging.warning('Patient cache conflict for %s', item['patient_id'])
            for item in message.get('deleted', []):
                try:
                    self.delete_patient(item)
                except ValueError:
                    logging.warning('Patient deletion conflict for %s', item.get('patient_id'))
            self.last_control = None
            if message.get('cursor') is not None:
                self.store.save_setting('directory_cursor', message['cursor'])
            if message['more'] and message.get('cursor') is not None:
                self.request_sync(message['cursor'])
            elif message['more']:
                # Legacy offset page from an older gateway.
                self.request_sync(0)
            else:
                with self.lock:
                    self.state['sync_status'] = 'Patient directory synchronized with gateway'
        elif kind == 'patient_push_ack':
            self.push_request = None
            for item in message['results']:
                key, status = item['patient_id'], item['status']
                if status in ('saved', 'same'):
                    self.store.sync_ack(key, 'synced', item.get('detail', ''))
                elif status in ('conflict', 'stale'):
                    record = item.get('patient')
                    if record:
                        try:
                            self.sync_patient(record)
                        except ValueError:
                            logging.warning('Gateway patient copy rejected for %s', key)
                    self.store.sync_ack(key, 'synced', 'Gateway copy adopted')
                else:
                    self.store.sync_ack(key, 'failed', item.get('detail', 'Gateway rejected the profile'))
                    logging.warning('Gateway rejected patient profile %s: %s', key, item.get('detail', ''))
        elif kind == 'history_page':
            request = self.last_history
            if not request or key != request['request_id']:
                return
            self.last_history = None
            self.remote_history(request['patient_id'], message)
            if message.get('cursor') is not None and not request.get('latest'):
                self.store.save_setting('history_cursor:'+request['patient_id'], message['cursor'])
        elif kind == 'media_manifest_page':
            request = self.last_media
            if not request or key != request['request_id']:
                return
            self.last_media = None
            self.media_pending = int(message.get('pending', 0))
            self.remote_media(request['patient_id'], message)
            if message.get('cursor') is not None:
                self.store.save_setting('media_cursor:'+request['patient_id'], message['cursor'])
        elif kind == 'time_response':
            try:
                self.save_cloud_time(message.get('time'), message.get('cloud_synced', True))
            except (TypeError, ValueError):
                logging.warning('Gateway time response rejected')
        elif kind in ('submission_ack', 'submission_status'):
            state = message['state']
            if state == 'unknown':
                if self.store.receipt(key)['state'] == 'gateway':
                    self.store.set_state(key, 'pending', 'Gateway receipt missing — resending original capture')
            elif state in ('pending', 'uploaded', 'rejected'):
                # Never downgrade a completed receipt after a delayed ACK.
                if self.store.receipt(key)['state'] != 'uploaded':
                    self.store.set_state(key, 'gateway' if state == 'pending' else state, message.get('detail', ''))
                with self.lock:
                    self.state.update(status={'pending':'Gateway saved — synchronization pending',
                                             'uploaded':'Gateway confirmed saved', 'rejected':'Submission needs attention'}[state])

    def run(self):
        """Sync scheduler shared by every transport adapter.

        The durable outbox owns delivery.  Each event is sent through the first
        healthy transport in configured priority order; if Zigbee bytes went out
        but no application acknowledgement arrived after bounded retries, the next
        attempt prefers the alternate path while keeping the same event ID.
        """
        manager = self.transport_manager
        next_submit, next_sync, next_status = 0., 0., 0.
        next_push = next_history = next_media = next_time = 0.
        last_sent_key = None
        retry_control_at = 0.
        attempts, last_transport = {}, {}
        ack_fallback_attempts = 2
        connected = False
        try:
            while not self.monitor.stop.is_set():
                now = time.monotonic()
                manager.connect_due(now)
                for inbound in manager.poll(now):
                    try:
                        self._received(inbound)
                    except Exception:
                        logging.exception('Gateway response rejected')
                if not manager.any_connected():
                    connected = False
                    with self.lock:
                        self.state.update(status='Gateway unavailable — captures stay saved')
                    self.monitor.stop.wait(.1)
                    continue
                if not connected:
                    connected = True
                    with self.lock:
                        self.state.update(status='Ready — check readings and submit', last_error=None)
                now = time.monotonic()
                if now >= next_sync:
                    if not self.last_control:
                        self.request_sync()
                    next_sync = now+120
                outgoing = None
                pending = self.store.pending()
                if pending and (now >= next_submit or pending[0]['request_id'] != last_sent_key):
                    # A released capture is the operator's priority on the shared link.
                    outgoing = pending[0]
                    last_sent_key = outgoing['request_id']
                    next_submit = now+25
                elif now >= next_time:
                    # Ask the gateway for cloud time; persist the offset so an
                    # offline reboot still keeps the last known synchronized time.
                    outgoing = self._event('time_request')
                elif now >= next_push:
                    batch = self.store.pending_patients(8)
                    if batch:
                        if self.push_request and self.push_request['keys'] == [item['patient_id'] for item in batch]:
                            # The gateway never acknowledged. Stop blocking the
                            # directory on one bad copy and report it instead.
                            self.push_request['attempts'] += 1
                        else:
                            self.push_request = dict(keys=[item['patient_id'] for item in batch], attempts=1)
                        if self.push_request['attempts'] > 4:
                            for key in self.push_request['keys']:
                                self.store.sync_ack(key, 'failed', 'Gateway did not acknowledge the profile')
                            self.push_request = None
                            next_push = now
                        else:
                            outgoing = self._event('patient_push', patients=batch)
                            with self.lock:
                                self.state['sync_status'] = 'Sending patient directory to gateway'
                    if self.push_request is not None or not batch:
                        next_push = now+12
                elif now >= next_status:
                    waiting = self.store.pending(('gateway',), 1)
                    if waiting:
                        outgoing = self._event('submission_status_request', waiting[0]['request_id'])
                    next_status = now+10
                elif now >= next_history:
                    # Refresh only the patient's latest cloud history entry;
                    # the device keeps one row per patient, not the whole file.
                    patient = self.focus_patient() if self.focus_patient is not None else None
                    if not patient:
                        patient = self.next_pull_patient()
                    next_history = now+30
                    if patient:
                        outgoing = self._event('history_request', patient_id=patient, limit=1, latest=True)
                        self.last_history = dict(patient_id=patient, request_id=outgoing['request_id'],
                                                 latest=True)
                elif now >= next_media:
                    patient = self.focus_patient() if self.focus_patient is not None else None
                    if not patient:
                        patient = self.next_pull_patient()
                    next_media = now+(15 if self.media_pending else 300)
                    if patient:
                        since = int(self.store.setting('media_cursor:'+patient, 0) or 0)
                        outgoing = self._event('media_manifest_request', patient_id=patient, since=since, limit=8)
                        self.last_media = dict(patient_id=patient, request_id=outgoing['request_id'])
                if outgoing is None:
                    if not self.last_control:
                        try:
                            self.last_control = self.controls.get_nowait()
                            retry_control_at = 0
                        except queue.Empty:
                            pass
                    if self.last_control and now >= retry_control_at:
                        outgoing = self.last_control
                        retry_control_at = now+20
                if outgoing:
                    key = outgoing.get('request_id')
                    count = attempts.get(key, 0)
                    prefer_other = last_transport.get(key) if count >= ack_fallback_attempts else None
                    try:
                        name, responses = manager.send(outgoing, prefer_other_of=prefer_other, now=now)
                    except Exception as exc:
                        with self.lock:
                            self.state.update(status='Gateway unavailable — captures stay saved',
                                              last_error=str(exc)[:200])
                            self.state['failed_snapshots'] += 1
                        if outgoing['message_type'] == 'patient_submit':
                            last_sent_key = None
                            next_submit = time.monotonic()+2
                        elif outgoing['message_type'] == 'patient_push':
                            next_push = 0
                    else:
                        if key:
                            attempts[key] = count+1
                            last_transport[key] = name
                            if len(attempts) > 512:
                                for old in list(attempts)[:256]:
                                    attempts.pop(old, None)
                                    last_transport.pop(old, None)
                        for response in responses:
                            try:
                                self._received(response)
                            except Exception:
                                logging.exception('Gateway response rejected')
                        with self.lock:
                            if outgoing['message_type'] == 'patient_submit':
                                self.state['sent_snapshots'] += 1
                            self.state.update(last_error=None)
                        if outgoing['message_type'] == 'time_request':
                            next_time = now + (3600 if self.cloud_synced else 120)
                self.monitor.stop.wait(.02)
        finally:
            manager.close()
