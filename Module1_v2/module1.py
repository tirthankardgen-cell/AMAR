#!/usr/bin/env python3
"""Headless Module 1 application. One process owns both module links, sensors and Zigbee."""
import argparse
import base64
from datetime import timezone
import fcntl
import hashlib
import json
import logging
import math
import os
from pathlib import Path
import signal
import sqlite3
import threading
import time
import uuid

import main as sensors_v2
from patient_common import merge, operator_name, patient_key, profile, validate_clinical_capture
from module1_sensors import Acquisition
from module1_links import INLINE_MEDIA, Links, Media
from module1_speech import SpeechManager
from patient_common import date, frames, identifier, utc_now
from patient_sender import PatientSender

BASE = Path(__file__).resolve().parent
PRIVATE = Path.home()/'.config/immortals-module1'
MEDIA_KINDS = {'image', 'audio'}
MAX_FUTURE_SECONDS = 5


class Module1Radio(PatientSender):
    controller = None

    def _received(self, message):
        if message['message_type'] not in ('submission_ack', 'submission_status'):
            return super()._received(message)
        key = message['request_id']
        with self.store.transaction():
            super()._received(message)
            state = self.store.receipt(key)['state']
            if state in ('gateway', 'uploaded'):
                self.store.db.execute("UPDATE m1_media SET state='saved_by_gateway' WHERE id=? AND size<=?",
                                      (key, INLINE_MEDIA))
            elif state == 'pending':
                self.store.db.execute("UPDATE m1_media SET state='pending' WHERE id=? AND size<=?",
                                      (key, INLINE_MEDIA))

    def sync_patient(self, record):
        if self.controller is None:
            return super().sync_patient(record)
        return self.controller.apply_remote(record)

    def delete_patient(self, tombstone):
        """Apply a gateway deletion to the tab directory and derived data."""
        result = super().delete_patient(tombstone)
        if self.controller is not None:
            self.controller.forget_patient(tombstone['patient_id'])
        return result

    def remote_history(self, patient, message):
        if self.controller is not None:
            self.controller.project_history(patient, message['records'])

    def remote_media(self, patient, message):
        if self.controller is not None:
            self.controller.queue_media(patient, message['items'])


def compact(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def small_text(value, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError('Invalid or oversized text')
    return value


class Controller:
    def __init__(self, acquisition, radio, media):
        self.acq, self.radio, self.media = acquisition, radio, media
        self.store = radio.store
        self.db = self.store.db
        self.lock = threading.RLock()
        with self.store.lock:
            self.db.executescript('''
                CREATE TABLE IF NOT EXISTS m1_sessions(id TEXT PRIMARY KEY, patient TEXT NOT NULL,
                    started TEXT NOT NULL, ended TEXT, recording TEXT);
                CREATE UNIQUE INDEX IF NOT EXISTS m1_current ON m1_sessions((1)) WHERE ended IS NULL;
                CREATE TABLE IF NOT EXISTS m1_commands(id TEXT PRIMARY KEY, digest TEXT NOT NULL, reply TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS m1_captures(id TEXT PRIMARY KEY, session TEXT NOT NULL,
                    kind TEXT NOT NULL, captured TEXT NOT NULL, info TEXT NOT NULL);
                CREATE INDEX IF NOT EXISTS m1_captures_session ON m1_captures(session,kind,captured);
                CREATE UNIQUE INDEX IF NOT EXISTS m1_audio_chunks ON m1_captures(
                    session,json_extract(info,'$.stream_id'),json_extract(info,'$.chunk_index')) WHERE kind='audio';
                CREATE TABLE IF NOT EXISTS m1_media(id TEXT PRIMARY KEY, name TEXT NOT NULL,
                    digest TEXT NOT NULL, size INTEGER NOT NULL, state TEXT NOT NULL,
                    direction TEXT NOT NULL DEFAULT 'out');
                CREATE TABLE IF NOT EXISTS m1_profile_edits(patient TEXT PRIMARY KEY, data TEXT NOT NULL);
                CREATE VIEW IF NOT EXISTS m1_directory AS
                    SELECT p.id, coalesce(e.data,p.data) AS data FROM patients p
                    LEFT JOIN m1_profile_edits e ON e.patient=p.id;
                CREATE TABLE IF NOT EXISTS m1_discards(session TEXT PRIMARY KEY, patient TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS m1_history(patient TEXT NOT NULL, submission TEXT PRIMARY KEY,
                    session TEXT, kind TEXT NOT NULL, captured TEXT NOT NULL, info TEXT NOT NULL);
                CREATE INDEX IF NOT EXISTS m1_history_patient ON m1_history(patient,captured);
                CREATE TABLE IF NOT EXISTS m1_speech(id TEXT PRIMARY KEY, session TEXT NOT NULL,
                    patient TEXT NOT NULL, captured TEXT NOT NULL, stream TEXT, chunk INTEGER,
                    language TEXT NOT NULL DEFAULT '', media TEXT NOT NULL, status TEXT NOT NULL,
                    detail TEXT NOT NULL DEFAULT '', attempts INTEGER NOT NULL DEFAULT 0,
                    result TEXT NOT NULL DEFAULT '{}', updated TEXT NOT NULL);
                CREATE INDEX IF NOT EXISTS m1_speech_status ON m1_speech(status,id);
                CREATE INDEX IF NOT EXISTS m1_speech_session ON m1_speech(session,captured);
                CREATE TABLE IF NOT EXISTS m1_speech_events(audio TEXT NOT NULL,
                    transcript TEXT PRIMARY KEY, session TEXT NOT NULL);
                CREATE INDEX IF NOT EXISTS m1_speech_events_audio ON m1_speech_events(audio);
                CREATE INDEX IF NOT EXISTS m1_speech_events_session ON m1_speech_events(session);
            ''')
            self.db.create_function('casefold', 1, str.casefold)
            if 'operator' not in {row[1] for row in self.db.execute('PRAGMA table_info(m1_sessions)')}:
                self.db.execute('ALTER TABLE m1_sessions ADD COLUMN operator TEXT')
            if 'direction' not in {row[1] for row in self.db.execute('PRAGMA table_info(m1_media)')}:
                self.db.execute("ALTER TABLE m1_media ADD COLUMN direction TEXT NOT NULL DEFAULT 'out'")
            # First start after the two-way upgrade: queue the existing directory
            # so the gateway receives profiles registered before synchronization.
            # Revisions make a repeated push harmless.
            with self.store.transaction():
                for (data,) in self.db.execute('SELECT data FROM m1_directory'):
                    self.store.mark_sync(json.loads(data))
        self.media.recover(self.db)
        self.speech = SpeechManager(self, getattr(acquisition, 'cfg', {}))
        self.speech.recover()
        self.start_mono = self.acq.begin()
        self.stable = []
        self.last_links = {}

    def current(self):
        row = self.db.execute('SELECT id,patient,started,recording,operator FROM m1_sessions WHERE ended IS NULL').fetchone()
        return dict(session_id=row[0], patient_id=row[1], started_at=row[2], recording=row[3], operator=row[4]) if row else None

    def context(self, req, active=False):
        key = identifier(req.get('session_id'))
        row = self.db.execute('SELECT patient,started,ended FROM m1_sessions WHERE id=?', (key,)).fetchone()
        if not row or row[0] != req.get('patient_id') or active and row[2] is not None:
            raise ValueError('Patient/session mismatch')
        return row

    def dispatch(self, req, transport):
        op = req.get('op')
        # Station calibration writes to the ESP32 over BLE, so it runs outside
        # the controller lock that serialises record and media operations.
        if op == 'scale':
            return dict(scale=self.acq.scale_command(req.get('command', '')))
        with self.lock, self.store.lock:
            if op == 'live':
                context = self.current()
                response = dict(session=context, radio=self.radio.status(), links=dict(self.last_links))
                response['station'] = self.acq.station_status()
                response['speech'] = self.speech.summary()
                response['sync'] = dict(
                    directory=self.store.sync_counts(),
                    cursor=self.store.setting('directory_cursor', 0),
                    history=self.db.execute('SELECT count(*) FROM m1_history').fetchone()[0],
                    media=self.db.execute("SELECT count(*) FROM m1_media WHERE direction='in' AND state='available'").fetchone()[0])
                response['time'] = self.radio.clock_now()
                response['time_cloud_synced'] = self.radio.cloud_synced
                if context:
                    row = self.db.execute('SELECT data FROM m1_directory WHERE id=?', (context['patient_id'],)).fetchone()
                    response['patient'] = json.loads(row[0])
                    if context['recording']:
                        response['recording_receipt'] = self.store.receipt(context['recording'])
                    snap = self.snapshot(context['session_id'], traces=transport == 'wifi')
                    response['reading'] = self.wire_reading(snap)
                    response['latest_tab'] = self.history(context['session_id'], 0, 10)
                else:
                    idle = self.acq.snapshot(float('inf'), traces=False)
                    response['device_status'] = {n:s['status'] for n,s in idle['sensors'].items()}
                    response['device_status'].update({n:s['status'] for n,s in idle['module1'].items() if isinstance(s,dict)})
                return response
            if op == 'time':
                return dict(time=self.radio.clock_now(), cloud_synced=self.radio.cloud_synced)
            if op == 'patients':
                search = str(req.get('search', ''))[:80].strip().casefold()
                return [json.loads(row[0]) for row in self.db.execute(
                    "SELECT data FROM m1_directory WHERE instr(casefold(json_extract(data,'$.name')||' '||id||' '||"
                    "coalesce(json_extract(data,'$.patient_code'),'')),?)>0 "
                    "ORDER BY casefold(json_extract(data,'$.name')),id LIMIT 10 OFFSET ?", (search, self.offset(req)))]
            if op == 'history':
                self.context(req)
                return self.history(req['session_id'], self.offset(req), 20)
            if op == 'history_remote':
                patient = patient_key(req.get('patient_id'))
                return [dict(submission_id=s, session_id=ses, kind=k, captured_at=t, data=json.loads(info))
                        for s, ses, k, t, info in self.db.execute(
                            'SELECT submission,session,kind,captured,info FROM m1_history WHERE patient=? '
                            'ORDER BY captured DESC LIMIT 20 OFFSET ?', (patient, self.offset(req)))]
            if op == 'speech':
                if req.get('session_id') is None and req.get('patient_id') is None:
                    return dict(summary=self.speech.summary(), jobs=[])
                self.context(req)
                session = identifier(req.get('session_id'))
                return dict(summary=self.speech.summary(),
                            jobs=self.speech.jobs(session, self.offset(req)))
            if op in ('receipt', 'read'):
                key = identifier(req.get('submission_id'))
                result = self.store.receipt(key)
                media = self.db.execute('SELECT state FROM m1_media WHERE id=?', (key,)).fetchone()
                if media:
                    result['media_gateway'] = media[0]
                if op == 'read':
                    row = self.db.execute('SELECT data FROM outbox WHERE id=?', (key,)).fetchone()
                    if row:
                        result['record'] = json.loads(row[0])
                return result
            if op == 'saved':
                return [dict(submission_id=i, state=s) for i, s in self.db.execute(
                    'SELECT id,state FROM outbox ORDER BY created DESC LIMIT 25 OFFSET ?', (self.offset(req),))]
            key = identifier(req.get('id'))
            digest = hashlib.sha256(compact(req).encode()).hexdigest()
            with self.store.transaction():
                session = key if op == 'open' else req.get('session_id')
                if op != 'discard' and session and self.db.execute(
                        'SELECT 1 FROM m1_discards WHERE session=?', (session,)).fetchone():
                    raise ValueError('Encounter was deleted')
                prior = self.db.execute('SELECT digest,reply FROM m1_commands WHERE id=?', (key,)).fetchone()
                if prior:
                    if prior[0] != digest:
                        raise ValueError('Event ID reused with different content')
                    return json.loads(prior[1])
                if self.store.receipt(key)['state'] != 'unknown':
                    raise ValueError('Event ID already exists')
                if self.db.execute('SELECT COUNT(*) FROM m1_commands').fetchone()[0] >= 100000:
                    raise ValueError('Command storage full')
                originals = []
                if op == 'discard':
                    originals = [r[0] for r in self.db.execute(
                        'SELECT m.name FROM m1_media m JOIN m1_captures c ON c.id=m.id WHERE c.session=?',
                        (req.get('session_id'),))]
                reply = self.change(op, key, req)
                self.db.execute('INSERT INTO m1_commands VALUES(?,?,?)', (key, digest, compact(reply)))
            if op == 'discard' and reply['discarded']:
                for name in originals:
                    try:
                        (self.media.directory/name).unlink(missing_ok=True)
                    except OSError:
                        logging.warning('Deferred discarded original cleanup until media recovery')
                self.speech.drop_session(req.get('session_id'))
            if op in ('open', 'close', 'again') or op == 'discard' and not self.current():
                self.start_mono = self.acq.begin()
                self.stable.clear()
            if op == 'close':
                self.speech.prune_registries()
            return reply

    @staticmethod
    def offset(req):
        n = req.get('offset', 0)
        if type(n) is not int or not 0 <= n <= 100000:
            raise ValueError('Invalid page offset')
        return n

    def history(self, session, offset, count):
        return [dict(submission_id=i, kind=k, captured_at=t, data=json.loads(info)) for i, k, t, info in
                self.db.execute('SELECT id,kind,captured,info FROM m1_captures WHERE session=? '
                                'ORDER BY captured DESC LIMIT ? OFFSET ?', (session, count, offset))]

    def apply_remote(self, record):
        """Merge a directory copy received from the gateway into this module."""
        record = profile(record)
        patient = record['patient_id']
        with self.store.transaction():
            if self.store.tombstone(patient):
                # A deletion already arrived; a stale page must not resurrect it.
                return 'stale'
            row = self.db.execute('SELECT data FROM m1_directory WHERE id=?', (patient,)).fetchone()
            current = json.loads(row[0]) if row else None
            status, chosen = ('saved', record) if current is None else merge(current, record)
            if status in ('same', 'stale', 'conflict'):
                return status
            if current is None:
                self.db.execute('INSERT INTO patients(id,data) VALUES (?,?)', (patient, compact(chosen)))
            self.db.execute('INSERT OR REPLACE INTO m1_profile_edits VALUES(?,?)', (patient, compact(chosen)))
        self.store.sync_ack(patient, 'synced', 'Received from gateway')
        return status

    def forget_patient(self, patient):
        """Remove a gateway-deleted patient from this module's directory.

        Recorded submissions keep their own immutable outbox copies; only the
        directory entry, projected history and queued corrections are removed.
        An encounter for that patient is closed so the tab cannot open it.
        """
        with self.store.transaction():
            sessions = [row[0] for row in self.db.execute('SELECT id FROM m1_sessions WHERE patient=?', (patient,))]
            self.db.execute(
                'DELETE FROM m1_speech_events WHERE session IN '
                '(SELECT id FROM m1_sessions WHERE patient=?) OR audio IN '
                '(SELECT id FROM m1_speech WHERE patient=?)', (patient, patient))
            self.db.execute('DELETE FROM m1_speech WHERE patient=?', (patient,))
            self.db.execute('UPDATE m1_sessions SET ended=? WHERE patient=? AND ended IS NULL',
                            (utc_now(), patient))
            self.db.execute('DELETE FROM m1_profile_edits WHERE patient=?', (patient,))
            self.db.execute('DELETE FROM m1_history WHERE patient=?', (patient,))
            self.db.execute('DELETE FROM m1_discards WHERE patient=?', (patient,))
        for session in sessions:
            self.speech.drop_session(session)

    def project_history(self, patient, records):
        """Keep only the patient's latest gateway clinical event.

        Module 1 mirrors one cloud history row per patient: the newest capture.
        Older copies are replaced, so the radio pull stays bounded and the device
        shows the last history entry instead of paging the whole encounter file.
        """
        with self.store.transaction():
            for item in records:
                row = self.db.execute('SELECT captured FROM m1_history WHERE patient=? '
                                      'ORDER BY captured DESC LIMIT 1', (patient,)).fetchone()
                if row and row[0] > item['captured_at']:
                    continue
                self.db.execute('DELETE FROM m1_history WHERE patient=?', (patient,))
                self.db.execute('INSERT OR REPLACE INTO m1_history VALUES (?,?,?,?,?,?)',
                                (patient, item['submission_id'], item.get('session_id'), item['kind'],
                                 item['captured_at'], compact(item['data'])))

    def queue_media(self, patient, items):
        """Queue gateway originals for the SFTP worker; local captures are kept as they are."""
        with self.store.transaction():
            for item in items:
                if self.db.execute('SELECT 1 FROM m1_media WHERE id=?', (item['id'],)).fetchone():
                    continue
                self.db.execute('INSERT INTO m1_media(id,name,digest,size,state,direction) VALUES (?,?,?,?,?,?)',
                                (item['id'], item['file'], item['sha256'], item['size'], 'queued', 'in'))

    def change(self, op, key, req):
        if op == 'register':
            patient = self.radio.create_patient(small_text(req.get('name'), 80), req.get('age'), req.get('sex'), req.get('mobile_number'), req.get('created_by', req.get('operator', req.get('operator_name'))))
            self.store.mark_sync(patient)
            return patient
        if op == 'edit_patient':
            row = self.db.execute('SELECT data FROM m1_directory WHERE id=?', (req.get('patient_id'),)).fetchone()
            if not row:
                raise ValueError('Select a registered patient')
            previous = json.loads(row[0])
            edited = dict(previous)
            for field in ('name', 'age', 'sex', 'mobile_number'):
                edited[field] = req.get(field)
            if edited['age'] != previous['age']:
                edited['age_recorded_at'] = utc_now()
            edited = profile(edited)
            edited['profile_revision'] = previous.get('profile_revision', 0) + 1
            edited['updated_at'] = utc_now()
            # Gateway registration envelopes are immutable across retries.
            self.db.execute('INSERT OR REPLACE INTO m1_profile_edits VALUES(?,?)',
                            (edited['patient_id'], compact(edited)))
            self.store.mark_sync(edited)
            return edited
        if op == 'discard':
            return self.discard(req)
        if op == 'open':
            patient = req.get('patient_id')
            if not isinstance(patient, str) or not self.db.execute('SELECT 1 FROM patients WHERE id=?', (patient,)).fetchone():
                raise ValueError('Select a registered patient')
            if req.get('expect_idle') is True and self.current():
                raise ValueError('Another session is open on the main unit. Finish it before starting this one.')
            now = utc_now()
            self.db.execute('UPDATE m1_sessions SET ended=? WHERE ended IS NULL', (now,))
            self.db.execute('INSERT INTO m1_sessions(id,patient,started,operator) VALUES (?,?,?,?)', (key, patient, now, operator_name(req.get('operator', req.get('operator_name')))))
            return self.current()
        if op in ('close', 'again', 'record'):
            self.context(req, active=True)
            if op == 'close':
                self.db.execute('UPDATE m1_sessions SET ended=? WHERE id=?', (utc_now(), req['session_id']))
                return dict(closed=True)
            current = self.current()
            if op == 'again':
                old = current['recording']
                if old and self.store.receipt(old)['state'] == 'draft':
                    self.store.discard_draft(old)
                    self.db.execute('DELETE FROM m1_captures WHERE id=?', (old,))
                self.db.execute('UPDATE m1_sessions SET recording=NULL WHERE id=?', (current['session_id'],))
                return dict(ready=True)
            if current['recording']:
                return dict(submission_id=current['recording'])
            return self.record(key, current, operator=req.get('operator', req.get('operator_name')))
        if op == 'capture':
            return self.capture(key, req)
        if op == 'send':
            target = identifier(req.get('submission_id'))
            state = self.store.receipt(target)['state']
            if state == 'unknown':
                raise ValueError('No such saved record')
            if state in ('draft', 'rejected'):
                self.store.set_state(target, 'pending', 'Waiting for gateway')
            self.db.execute("UPDATE m1_media SET state='pending' WHERE id=? AND state='draft'", (target,))
            for (transcript,) in self.db.execute(
                    'SELECT transcript FROM m1_speech_events WHERE audio=?', (target,)).fetchall():
                if self.store.receipt(transcript)['state'] in ('draft', 'rejected'):
                    self.store.set_state(transcript, 'pending', 'Waiting for gateway')
            return dict(submission_id=target, state=self.store.receipt(target)['state'])
        if op == 'sync':
            cursor = self.db.execute("UPDATE outbox SET state='pending', detail='Waiting for gateway' WHERE state IN ('draft','rejected')")
            self.db.execute("UPDATE m1_media SET state='pending' WHERE state='draft'")
            return dict(released=cursor.rowcount)
        raise ValueError('Unknown operation')

    def discard(self, req):
        sid, patient = identifier(req.get('session_id')), req.get('patient_id')
        if (not self.db.execute('SELECT 1 FROM patients WHERE id=?', (patient,)).fetchone()
                and not self.store.tombstone(patient)
                and not self.db.execute('SELECT 1 FROM m1_sessions WHERE id=? AND patient=? UNION ALL '
                                        'SELECT 1 FROM m1_discards WHERE session=? AND patient=?',
                                        (sid, patient, sid, patient)).fetchone()):
            raise ValueError('Select a registered patient')
        row = self.db.execute('SELECT patient FROM m1_sessions WHERE id=? UNION ALL '
                              'SELECT patient FROM m1_discards WHERE session=?', (sid, sid)).fetchone()
        if row and row[0] != patient:
            raise ValueError('Patient/session mismatch')
        captures = 'SELECT id FROM m1_captures WHERE session=?'
        # An expired outbox receipt may already have reached the gateway.
        released = self.db.execute("SELECT 1 FROM m1_captures c LEFT JOIN outbox o ON o.id=c.id "
                                   "WHERE c.session=? AND o.state IS NOT 'draft' LIMIT 1", (sid,)).fetchone()
        if released:
            self.db.execute('UPDATE m1_sessions SET ended=coalesce(ended,?) WHERE id=?', (utc_now(), sid))
            return dict(session_id=sid, discarded=False)
        self.db.execute('INSERT OR IGNORE INTO m1_discards VALUES(?,?)', (sid, patient))
        self.db.execute('DELETE FROM m1_speech_events WHERE session=?', (sid,))
        self.db.execute('DELETE FROM m1_speech WHERE session=?', (sid,))
        self.db.execute('DELETE FROM outbox WHERE id IN ('+captures+')', (sid,))
        self.db.execute('DELETE FROM m1_media WHERE id IN ('+captures+')', (sid,))
        self.db.execute('DELETE FROM m1_captures WHERE session=?', (sid,))
        self.db.execute('DELETE FROM m1_sessions WHERE id=?', (sid,))
        return dict(session_id=sid, discarded=True)

    def snapshot(self, session, traces=True):
        snap = self.acq.snapshot(self.start_mono, traces)
        temperature = self.db.execute("SELECT captured,info FROM m1_captures WHERE session=? AND kind='temperature' "
                                      "ORDER BY captured DESC LIMIT 1", (session,)).fetchone()
        if temperature:
            stamp, raw = temperature
            data = json.loads(raw)
            age = max(0, (date(snap['timestamp'])-date(stamp)).total_seconds())
            snap['sensors']['mlx'] = dict(age_seconds=round(age, 3), captured_at=stamp,
                status=data['quality'] if age <= 5 else 'Stale tab temperature',
                values={'object_c':data['object_c'], 'ambient_c':data.get('ambient_c')} if age <= 5 else {})
        return snap

    def wire_reading(self, snap):
        source = self.radio.config_loader()['sender_address']
        reading = sensors_v2.zigbee_message(snap, source, self.radio.session,
                    0, time.monotonic())
        reading.update(module1=snap['module1'], module3=snap['module3'])
        return reading

    def enqueue(self, key, context, reading, kind, info, operator=None, state='draft'):
        # The source, sequence and timestamp are frozen in the original v3 envelope.
        patient_id, session, started = context
        patient = json.loads(self.db.execute('SELECT data FROM patients WHERE id=?', (patient_id,)).fetchone()[0])
        message = self.radio._event('patient_submit', key, patient=patient, monitoring_session_id=session, started_at=started)
        reading.update(sequence=message['sequence'], device_id=message['sender_id'], patient_id=patient_id,
                       patient_code=patient.get('patient_code'), monitoring_session_id=session,
                       reading_id=key, captured_at=reading['timestamp'], recording_mode='submitted_snapshot')
        if operator is None:
            operator = self.db.execute('SELECT operator FROM m1_sessions WHERE id=?', (session,)).fetchone()[0]
        operator = operator_name(operator)
        if operator:
            reading['operator'] = operator
            info = dict(info, operator=operator)
        message['reading'] = reading
        frames(message)
        self.store.enqueue(message, state=state)
        self.db.execute('INSERT INTO m1_captures VALUES(?,?,?,?,?)',
                        (key, session, kind, date(reading['timestamp']).astimezone(timezone.utc).isoformat(), compact(info)))
        return dict(submission_id=key, state=state)

    def record(self, key, current, snapshot=None, operator=None):
        session = current['session_id']
        reading = self.wire_reading(snapshot if snapshot is not None else self.snapshot(session))
        reply = self.enqueue(key, (current['patient_id'], session, current['started_at']), reading, 'record', {}, operator)
        self.db.execute('UPDATE m1_sessions SET recording=? WHERE id=?', (key, session))
        return reply

    def detached_reading(self, stamp):
        """A detached capture describes its original session, never today's sensor buffers."""
        snapshot = self.acq.snapshot(float('inf'), traces=False)
        snapshot.update(timestamp=stamp, module1={}, module3={})
        for name in snapshot['sensors']:
            snapshot['sensors'][name] = dict(status='Not sampled for this tab event', values={}, age_seconds=0)
        return self.wire_reading(snapshot)

    def capture(self, key, req):
        patient, started, ended = self.context(req)
        stamp, kind = req.get('captured_at'), req.get('kind')
        when = date(stamp)
        if when < date(started) or ended and when > date(ended) or (when-date(utc_now())).total_seconds() > MAX_FUTURE_SECONDS:
            raise ValueError('Capture time outside session')
        data = req.get('data')
        if not isinstance(data, dict) or len(compact(data).encode()) > 12288:
            raise ValueError('Invalid capture data')
        quality = small_text(data.get('quality'), 120)
        if kind == 'temperature':
            for name in ('object_c', 'ambient_c'):
                value = data.get(name)
                if value is not None and (type(value) not in (float, int) or not math.isfinite(value) or not -80 <= value <= 450):
                    raise ValueError('Invalid surface-temperature reading')
            if 'object_c' not in data:
                raise ValueError('Missing surface-temperature field')
        elif kind in ('transcript', 'care'):
            validate_clinical_capture(kind, data, stamp)
            if data.get('ended_at') and ended and date(data['ended_at']) > date(ended):
                raise ValueError('Transcript ends outside session')
        elif kind in ('note', 'input'):
            small_text(data.get('text'), 4096)
        elif kind in MEDIA_KINDS:
            self.media.require_file(key, data)
            if 'stream_id' in data or 'chunk_index' in data:
                identifier(data.get('stream_id'))
                if kind != 'audio' or type(data.get('chunk_index')) is not int or not 0 <= data['chunk_index'] < 2**31:
                    raise ValueError('Invalid audio stream index')
            self.db.execute('INSERT INTO m1_media(id,name,digest,size,state,direction) VALUES (?,?,?,?,?,?)',
                (key, self.media.filename(key, data), data['sha256'], data['size'], 'draft', 'out'))
        else:
            raise ValueError('Unknown capture kind')
        # A detached upload describes its original session, never today's sensor buffers.
        snapshot = self.acq.snapshot(float('inf'), traces=False)
        snapshot.update(timestamp=stamp, module1={}, module3={})
        for name in snapshot['sensors']:
            snapshot['sensors'][name] = dict(status='Not sampled for this tab event', values={}, age_seconds=0)
        if kind == 'temperature':
            snapshot['sensors']['mlx'] = dict(status=quality, age_seconds=0,
                                               values={n:data.get(n) for n in ('object_c','ambient_c')})
        reading = self.wire_reading(snapshot)
        reading['module2'] = dict(event_id=key, kind=kind, captured_at=stamp, data=data)
        if kind in MEDIA_KINDS:
            name = self.media.filename(key, data)
            reading['module2']['original_file'] = name
            if data['size'] <= INLINE_MEDIA:
                reading['module2']['original_base64'] = base64.b64encode((self.media.directory/name).read_bytes()).decode('ascii')
        reply = self.enqueue(key, (patient, req['session_id'], started), reading, kind, data, req.get('operator', req.get('operator_name', data.get('operator') or data.get('operator_name'))))
        if kind == 'audio':
            self.speech.queue_audio(key, req['session_id'], patient, stamp, data)
        return reply

    def auto_record(self):
        while not self.acq.stop.wait(.5):
            try:
                with self.lock, self.store.lock:
                    ctx = self.current()
                    if not ctx or ctx['recording']:
                        continue
                    snap = self.snapshot(ctx['session_id'])
                    pulse, ecg, temp = (snap['sensors'][k]['values'] for k in ('pulse','ecg','mlx'))
                    values = (pulse.get('heart_rate_bpm'), pulse.get('spo2_percent'), ecg.get('heart_rate_bpm'),
                              temp.get('object_c'), snap['module3']['weight']['value'], snap['module3']['height']['value'])
                    if (None in values or snap['sensors']['mlx']['status'] not in ('ready', 'good')
                            or pulse.get('quality_percent', 0) < 70 or ecg.get('quality_percent', 0) < 50
                            or len(snap['ecg_trace']) < 100 or len(snap['pulse_trace']) < 25):
                        self.stable.clear()
                        continue
                    now = time.monotonic()
                    self.stable = [(t,v) for t,v in self.stable if now-t < 4] + [(now,values)]
                    if any(max(v[i] for _,v in self.stable)-min(v[i] for _,v in self.stable) > limit
                           for i,limit in enumerate((5,2,5,.5,.2,5))):
                        self.stable = [(now, values)]
                    if now-self.stable[0][0] >= 3:
                        with self.store.transaction():
                            self.record(str(uuid.uuid4()), ctx, snap)
            except (ValueError, OSError, sqlite3.Error) as exc:
                logging.warning('Automatic capture deferred: %s', exc)
                self.acq.stop.wait(5)
            except Exception:
                logging.exception('Automatic capture deferred')
                self.acq.stop.wait(5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=BASE/'module1_config.json')
    parser.add_argument('--storage', type=Path, default=BASE)
    parser.add_argument('--private', type=Path, default=PRIVATE)
    args = parser.parse_args()
    os.umask(0o077)
    logging.basicConfig(level=logging.INFO, format='%(levelname)s %(message)s')
    cfg = json.loads(args.config.read_text())
    # Desktop v2 uses XDG_RUNTIME_DIR when present, /tmp otherwise. Lock both.
    from contextlib import ExitStack
    with ExitStack() as stack:
        paths = {Path('/tmp'), Path('/run/user')/str(os.getuid())}
        for directory in sorted(paths):
            if directory.exists():
                lock = stack.enter_context((directory/f'immortals-monitor-{os.getuid()}.lock').open('a'))
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        acq = Acquisition(cfg)
        radio = Module1Radio(acq, sensors_v2.zigbee_config, sensors_v2.zigbee_message, args.storage)
        media = Media(args.storage/'module1-media', args.private, cfg)
        app = Controller(acq, radio, media)
        radio.controller = app
        radio.focus_patient = lambda: (app.current() or {}).get('patient_id')
        links = Links(app, args.private, cfg)
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, lambda *_: acq.stop.set())
        speech_thread = None
        if app.speech.enabled:
            speech_thread = threading.Thread(target=app.speech.run, name='speech', daemon=True)
            speech_thread.start()
        for name, target in [('zigbee', radio.run), ('auto-record', app.auto_record),
                             ('gateway-originals', lambda:media.forward(app)),
                             ('wifi', lambda:links.serve('wifi')), ('bluetooth', lambda:links.serve('bluetooth'))]:
            threading.Thread(target=target, name=name, daemon=True).start()
        acq.start()
        logging.info('Module 1 ready for tab connections and sensor acquisition')
        acq.stop.wait()
        app.speech.stop()
        if speech_thread is not None:
            speech_thread.join(5)
        app.speech.close_worker()


if __name__ == '__main__':
    main()

