"""Patient submission protocol v3 and durable bounded storage (no hardware imports)."""
import copy
from datetime import datetime, timezone
import json
import math
import re
from pathlib import Path
import sqlite3
import struct
import threading
import time
import uuid
import zlib

HEADER = struct.Struct('>2sBBIIHHI')
PATIENT_CODE = r'IMM-\d{8}-[0-9A-F]{8}-\d{5,9}'
SEXES = ('Female', 'Male', 'Other', 'Prefer not to say')
# Fields an operator may correct. Copies that agree on these are the same profile.
PROFILE_FIELDS = ('name', 'age', 'sex', 'mobile_number')
SYNC_STATES = ('saved', 'same', 'conflict', 'stale', 'rejected')
MAX_JSON, MAX_COMPRESSED = 262144, 65536

def utc_now():
    return datetime.now(timezone.utc).isoformat()

def identifier(value):
    if not isinstance(value, str) or str(uuid.UUID(value)) != value:
        raise ValueError('Invalid unique ID')
    return value


def device_code(value):
    """Stable, operator-readable field-unit identity (for example AMAR-M1-PROTO-001)."""
    if (not isinstance(value, str) or not 3 <= len(value) <= 64
            or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:-]*', value)):
        raise ValueError('Invalid device ID')
    return value


def patient_key(value):
    """A displayed IMM-... code or a legacy UUID patient key."""
    if not isinstance(value, str):
        raise ValueError('Invalid patient key')
    if re.fullmatch(PATIENT_CODE, value):
        return value
    return identifier(value)


def date(value):
    if not isinstance(value, str) or len(value) > 64:
        raise ValueError('Invalid capture time')
    result = datetime.fromisoformat(value)
    if result.tzinfo is None:
        raise ValueError('Time must include timezone')
    return result

def operator_name(value):
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > 80 or any(ord(c) < 32 for c in value):
        raise ValueError('Enter an operator name of up to 80 characters')
    return value.strip()


def profile(value):
    if not isinstance(value, dict):
        raise ValueError('Patient details required')
    patient_id = value.get('patient_id')
    if not isinstance(patient_id,str) or not re.fullmatch(PATIENT_CODE,patient_id):
        identifier(patient_id)  # Read legacy UUID patient records during migration.
    name, age, sex = value.get('name'), value.get('age'), value.get('sex')
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 80 or any(ord(c) < 32 for c in name):
        raise ValueError('Enter a patient name (1–80 characters)')
    if isinstance(age, bool) or not isinstance(age, int) or not 0 <= age <= 130:
        raise ValueError('Age must be a whole number from 0 to 130')
    if sex not in SEXES:
        raise ValueError('Choose sex')
    for key in ('created_at', 'age_recorded_at'):
        date(value.get(key))
    result = {key: value[key] for key in ('patient_id', 'name', 'age', 'sex', 'created_at', 'age_recorded_at')}
    creator = operator_name(value.get('created_by'))
    if creator:
        result['created_by'] = creator
    code = value.get('patient_code')
    if code is not None:
        if not isinstance(code, str) or not re.fullmatch(PATIENT_CODE, code):
            raise ValueError('Invalid patient display ID')
        result['patient_code'] = code
    if re.fullmatch(PATIENT_CODE,patient_id) and code != patient_id:
        raise ValueError('Displayed and stored patient IDs must match')
    if value.get('patient_uuid') is not None:
        result['patient_uuid'] = identifier(value['patient_uuid'])
    mobile = value.get('mobile_number')
    if mobile is not None:
        if not isinstance(mobile, str) or not re.fullmatch(r'[+]?[0-9]{7,15}', mobile):
            raise ValueError('Invalid mobile number')
        result['mobile_number'] = mobile
    unit = value.get('device_id')
    if unit is not None:
        result['device_id'] = device_code(unit)
    # Revision metadata travels with the record so copies can be merged without
    # a central clock. A correction must be strictly newer to replace a copy.
    revision = value.get('profile_revision', 0)
    if isinstance(revision, bool) or not isinstance(revision, int) or not 0 <= revision <= 10**9:
        raise ValueError('Invalid profile revision')
    updated = value.get('updated_at', value.get('created_at'))
    date(updated)
    result['profile_revision'], result['updated_at'] = revision, updated
    return result


def stamp(record):
    """Ordering key for two copies of one patient profile.

    The revision is our own monotonic counter, so it decides before the
    timestamp: an offline module whose clock lags must still win with a newer
    correction. Timestamps only break equal-revision disagreements.
    """
    return int(record['profile_revision']), date(record['updated_at'])


def mirror(record):
    return {key: record.get(key) for key in PROFILE_FIELDS}


def merge(current, incoming):
    """Choose between two copies of a patient profile.

    Returns (status, record) with status saved/same/stale/conflict. A strictly
    newer copy wins; equal revisions mean a real disagreement, which never
    silently replaces data. The caller decides how to report a conflict.
    """
    current, incoming = profile(current), profile(incoming)
    if current['patient_id'] != incoming['patient_id']:
        raise ValueError('Patient IDs differ')
    if mirror(current) == mirror(incoming):
        return 'same', current
    left, right = stamp(current), stamp(incoming)
    if right > left:
        return 'saved', incoming
    if left > right:
        return 'stale', current
    return 'conflict', current


def prefer(record, fallback):
    """Keep registration extras that only one copy carries."""
    record = dict(record)
    for key in ('mobile_number', 'created_by', 'device_id'):
        if record.get(key) is None and fallback.get(key) is not None:
            record[key] = fallback[key]
    return record


CARE_CATEGORIES = {'checkup', 'recommended', 'not_recommended', 'ai_suggestion',
                   'treatment_done', 'treatment_not_done', 'note', 'summary'}


def validate_clinical_capture(kind, data, captured_at):
    """Validate text events before queueing. Identity belongs to the surrounding submission."""
    def short(item, field, maximum, required=False):
        value = item.get(field)
        if (required or value is not None) and (not isinstance(value, str) or not value.strip() or len(value) > maximum):
            raise ValueError('Invalid clinical field: '+field)

    if not isinstance(data, dict):
        raise ValueError('Invalid clinical capture')
    for field in ('quality', 'language', 'review_status', 'recorded_by', 'model',
                  'transcription_model', 'diarization_model', 'model_version'):
        short(data, field, 160)
    if kind == 'transcript':
        segments = data.get('segments')
        if not isinstance(segments, list) or not 1 <= len(segments) <= 128:
            raise ValueError('Transcript segments required')
        if 'ended_at' in data and date(data['ended_at']) < date(captured_at):
            raise ValueError('Invalid transcript end time')
        for segment in segments:
            if not isinstance(segment, dict):
                raise ValueError('Invalid transcript segment')
            begin, end = segment.get('start_ms'), segment.get('end_ms')
            if type(begin) is not int or type(end) is not int or not 0 <= begin <= end:
                raise ValueError('Invalid transcript offsets')
            short(segment, 'text', 4096, required=True)
            short(segment, 'speaker_id', 120)
            short(segment, 'quality', 120)
    elif kind == 'care':
        if not isinstance(data.get('category'), str) or data['category'] not in CARE_CATEGORIES:
            raise ValueError('Unknown care category')
        short(data, 'text', 4096, required=True)
        refs = data.get('source_refs', [])
        if not isinstance(refs, list) or len(refs) > 32 or any(not isinstance(ref, str) or not 1 <= len(ref) <= 256 for ref in refs):
            raise ValueError('Invalid care source references')


def event(kind, source, session, sequence, request_id=None, **data):
    return dict(schema_version=3, message_type=kind, sender_id=source,
                session_id=f'{session:08x}', sequence=sequence,
                request_id=request_id or str(uuid.uuid4()), **data)

def validate_event(message, source, session, sequence):
    if not isinstance(message, dict) or message.get('schema_version') != 3:
        raise ValueError('Unsupported patient protocol')
    if (message.get('sender_id') != source or message.get('session_id') != f'{session:08x}'
            or message.get('sequence') != sequence):
        raise ValueError('Patient identity differs from radio header')
    identifier(message.get('request_id'))
    # Additive device identity: existing records default to the radio address.
    unit = device_code(message.get('device_id', source))
    kind = message.get('message_type')
    if kind == 'patient_submit':
        patient = profile(message.get('patient'))
        identifier(message.get('monitoring_session_id'))
        date(message.get('started_at'))
        reading = message.get('reading')
        if not isinstance(reading, dict) or reading.get('patient_id') != patient['patient_id'] or reading.get('monitoring_session_id') != message['monitoring_session_id']:
            raise ValueError('Reading has a different patient or session')
        if reading.get('sender_id') != source or reading.get('session_id') != message['session_id'] or reading.get('sequence') != sequence:
            raise ValueError('Reading identity differs from submission')
        if (reading.get('reading_id', message['request_id']) != message['request_id']
                or device_code(reading.get('device_id', unit)) != unit
                or date(reading.get('captured_at', reading.get('timestamp'))) != date(reading.get('timestamp'))):
            raise ValueError('Saved capture differs from its envelope')
        operator_name(reading.get('operator'))
        capture = reading.get('module2')
        if isinstance(capture, dict) and capture.get('kind') in ('note', 'input'):
            details = capture.get('data')
            if not isinstance(details, dict) or not isinstance(details.get('text'), str) or not details['text'].strip():
                raise ValueError('Clinical note text required')
        if isinstance(capture, dict) and capture.get('kind') in ('transcript', 'care'):
            if capture.get('event_id') != message['request_id'] or capture.get('captured_at') != reading.get('timestamp'):
                raise ValueError('Clinical capture identity differs from submission')
            validate_clinical_capture(capture['kind'], capture.get('data'), capture['captured_at'])
        if date(reading.get('timestamp')) < date(message['started_at']):
            raise ValueError('Capture precedes patient selection')
    elif kind == 'patient_list_request':
        offset = message.get('offset')
        since = message.get('since')
        if offset is None and since is None:
            raise ValueError('Invalid list cursor')
        if offset is not None and (isinstance(offset, bool) or not isinstance(offset, int) or not 0 <= offset <= 10000):
            raise ValueError('Invalid list offset')
        if since is not None and (isinstance(since, bool) or not isinstance(since, int) or not 0 <= since <= 10**12):
            raise ValueError('Invalid directory cursor')
        limit = message.get('limit', 6)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 10:
            raise ValueError('Invalid list size')
    elif kind == 'patient_list_page':
        if not isinstance(message.get('patients'), list) or len(message['patients']) > 10:
            raise ValueError('Invalid patient page')
        for item in message['patients']:
            profile(item)
        deleted = message.get('deleted', [])
        if not isinstance(deleted, list) or len(deleted) > 10:
            raise ValueError('Invalid patient deletion page')
        for item in deleted:
            if not isinstance(item, dict):
                raise ValueError('Invalid patient deletion')
            patient_key(item.get('patient_id'))
            date(item.get('deleted_at'))
            revision = item.get('revision')
            if isinstance(revision, bool) or not isinstance(revision, int) or not 0 <= revision <= 10**9:
                raise ValueError('Invalid patient deletion revision')
        if type(message.get('next_offset')) is not int or not 0 <= message['next_offset'] <= 10000 or type(message.get('more')) is not bool:
            raise ValueError('Invalid patient page cursor')
        cursor = message.get('cursor')
        if cursor is not None and (isinstance(cursor, bool) or not isinstance(cursor, int) or not 0 <= cursor <= 10**12):
            raise ValueError('Invalid directory cursor')
    elif kind == 'patient_push':
        patients = message.get('patients')
        if not isinstance(patients, list) or not 1 <= len(patients) <= 8:
            raise ValueError('Invalid patient push')
        for item in patients:
            profile(item)
    elif kind == 'patient_push_ack':
        results = message.get('results')
        if not isinstance(results, list) or len(results) > 8:
            raise ValueError('Invalid patient acknowledgement')
        for item in results:
            if not isinstance(item, dict) or item.get('status') not in SYNC_STATES:
                raise ValueError('Invalid patient acknowledgement')
            patient_key(item.get('patient_id'))
            if not isinstance(item.get('detail', ''), str) or len(item.get('detail', '')) > 300:
                raise ValueError('Invalid patient detail')
            if item.get('patient') is not None and profile(item['patient'])['patient_id'] != item['patient_id']:
                raise ValueError('Acknowledged patient differs')
    elif kind == 'history_request':
        patient_key(message.get('patient_id'))
        if message.get('since') is not None:
            date(message['since'])
        if message.get('latest') not in (None, True, False):
            raise ValueError('Invalid history mode')
        limit = message.get('limit', 4)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 6:
            raise ValueError('Invalid history size')
    elif kind == 'history_page':
        records = message.get('records')
        if not isinstance(records, list) or len(records) > 6:
            raise ValueError('Invalid history page')
        for item in records:
            if not isinstance(item, dict) or not isinstance(item.get('kind'), str) or len(item['kind']) > 40:
                raise ValueError('Invalid history record')
            identifier(item.get('submission_id'))
            identifier(item.get('session_id'))
            date(item.get('captured_at'))
            if not isinstance(item.get('data'), dict):
                raise ValueError('Invalid history data')
        if message.get('cursor') is not None:
            date(message['cursor'])
        if type(message.get('more')) is not bool:
            raise ValueError('Invalid history cursor')
    elif kind == 'media_manifest_request':
        patient_key(message.get('patient_id'))
        since = message.get('since')
        if isinstance(since, bool) or not isinstance(since, int) or not 0 <= since <= 10**12:
            raise ValueError('Invalid media cursor')
        limit = message.get('limit', 8)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 10:
            raise ValueError('Invalid media page size')
    elif kind == 'media_manifest_page':
        items = message.get('items')
        if not isinstance(items, list) or len(items) > 10:
            raise ValueError('Invalid media manifest')
        for item in items:
            if not isinstance(item, dict):
                raise ValueError('Invalid media item')
            identifier(item.get('id'))
            if item.get('session_id') is not None:
                identifier(item['session_id'])
            name = item.get('file')
            if not isinstance(name, str) or not re.fullmatch(r'[0-9a-fA-F-]{36}-[0-9a-f]{64}\.blob', name):
                raise ValueError('Invalid media file name')
            if not isinstance(item.get('kind'), str) or len(item['kind']) > 40:
                raise ValueError('Invalid media kind')
            date(item.get('captured_at'))
            if type(item.get('size')) is not int or not 0 < item['size'] <= 16 * 1024 * 1024:
                raise ValueError('Invalid media size')
            if not re.fullmatch('[0-9a-f]{64}', str(item.get('sha256'))):
                raise ValueError('Invalid media checksum')
        cursor = message.get('cursor')
        if isinstance(cursor, bool) or not isinstance(cursor, int) or not 0 <= cursor <= 10**12:
            raise ValueError('Invalid media cursor')
        if type(message.get('more')) is not bool:
            raise ValueError('Invalid media cursor')
        if type(message.get('pending', 0)) is not int or not 0 <= message.get('pending', 0) <= 10**6:
            raise ValueError('Invalid pending media count')
    elif kind in ('submission_ack', 'submission_status'):
        if message.get('state') not in ('pending', 'uploaded', 'rejected', 'unknown'):
            raise ValueError('Invalid submission status')
        if not isinstance(message.get('detail', ''), str) or len(message.get('detail', '')) > 300:
            raise ValueError('Invalid submission detail')
    elif kind == 'time_response':
        date(message.get('time'))
        if 'cloud_synced' in message and type(message.get('cloud_synced')) is not bool:
            raise ValueError('Invalid time source')
    elif kind == 'time_request':
        pass
    elif kind != 'submission_status_request':
        raise ValueError('Unknown patient message')
    return message

def frames(message, max_packet_bytes=84):
    raw = json.dumps(message, separators=(',', ':'), allow_nan=False).encode()
    if len(raw) > MAX_JSON:
        raise ValueError('Submission too large')
    compressed = zlib.compress(raw)
    if len(compressed) > MAX_COMPRESSED or not 64 <= max_packet_bytes <= 255:
        raise ValueError('Submission exceeds radio capacity')
    size = max_packet_bytes-HEADER.size
    count = math.ceil(len(compressed)/size)
    session, sequence = int(message['session_id'], 16), message['sequence']
    return [HEADER.pack(b'IM', 3, 1, session, sequence, index, count, zlib.crc32(compressed))
            + compressed[index*size:(index+1)*size] for index in range(count)]

class Assembler:
    def __init__(self, source, timeout=60):
        self.source, self.timeout = source, timeout
        self.pending = {}

    def feed(self, source, data):
        now = time.monotonic()
        self.pending = {k: v for k, v in self.pending.items() if now-v['time'] < self.timeout}
        key = None
        try:
            if source != self.source or not 21 <= len(data) <= 255:
                raise ValueError('Invalid source/size')
            magic, version, flags, session, sequence, index, count, crc = HEADER.unpack(data[:20])
            if (magic, version, flags) != (b'IM', 3, 1) or not 0 <= index < count <= 1024:
                raise ValueError('Invalid header')
            key = session, sequence
            if key not in self.pending:
                if len(self.pending) >= 4:
                    del self.pending[next(iter(self.pending))]
                self.pending[key] = dict(time=now, count=count, crc=crc, parts={})
            item = self.pending[key]
            if (count, crc) != (item['count'], item['crc']):
                raise ValueError('Conflicting fragment')
            if index in item['parts'] and item['parts'][index] != data[20:]:
                raise ValueError('Conflicting duplicate')
            item['parts'][index] = data[20:]
            if sum(map(len, item['parts'].values())) > MAX_COMPRESSED:
                raise ValueError('Compressed size exceeded')
            if len(item['parts']) < count:
                return None
            del self.pending[key]
            raw = b''.join(item['parts'][i] for i in range(count))
            if zlib.crc32(raw) != crc:
                raise ValueError('CRC mismatch')
            decoder = zlib.decompressobj()
            decoded = decoder.decompress(raw, MAX_JSON+1)
            if len(decoded) > MAX_JSON or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
                raise ValueError('Invalid compression')
            def invalid(value):
                raise ValueError('Non-finite JSON')
            return validate_event(json.loads(decoded, parse_constant=invalid), source, session, sequence)
        except (ValueError, TypeError, KeyError, struct.error, zlib.error, OverflowError, RecursionError):
            self.pending.pop(key, None)
            return None

class Store:
    """SQLite WAL commits before an application ACK; bounded count and bytes."""
    def __init__(self, path, limit=500, byte_limit=32*1024*1024):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        self.db = sqlite3.connect(path, timeout=2, check_same_thread=False)
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.execute('PRAGMA synchronous=FULL')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS patients(id TEXT PRIMARY KEY, data TEXT NOT NULL,
                dir_seq INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS counters(id TEXT PRIMARY KEY, value INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS outbox(id TEXT PRIMARY KEY, data TEXT NOT NULL, state TEXT NOT NULL,
            detail TEXT NOT NULL DEFAULT '', created REAL NOT NULL);
            CREATE TABLE IF NOT EXISTS sync_state(k TEXT PRIMARY KEY, v TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS patient_sync(patient TEXT PRIMARY KEY, data TEXT NOT NULL,
            revision INTEGER NOT NULL, updated_at TEXT NOT NULL, state TEXT NOT NULL,
            detail TEXT NOT NULL DEFAULT '', pushed_at REAL NOT NULL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS deleted(patient TEXT PRIMARY KEY, deleted_at TEXT NOT NULL,
            revision INTEGER NOT NULL DEFAULT 0, seq INTEGER NOT NULL);''')
        if 'dir_seq' not in {row[1] for row in self.db.execute('PRAGMA table_info(patients)')}:
            # Upgrade a directory created before two-way synchronization.
            self.db.execute('ALTER TABLE patients ADD COLUMN dir_seq INTEGER NOT NULL DEFAULT 0')
            self.db.execute('UPDATE patients SET dir_seq=rowid WHERE dir_seq=0')
        self.db.execute('CREATE INDEX IF NOT EXISTS patients_dir ON patients(dir_seq)')
        self.db.execute('CREATE INDEX IF NOT EXISTS deleted_seq ON deleted(seq)')
        self.db.commit()
        self.limit, self.byte_limit = limit, byte_limit

    def _next_dir_seq(self):
        """A strictly increasing change sequence that survives row removal."""
        # MAX() over the two tables can go backwards when a row is removed: an
        # operator cleanup, a tombstone purge or a restored database. A puller
        # that had already passed that number would then skip every later change,
        # so the highest value ever issued is remembered in sync_state.
        with self.lock:
            high = int(self.setting('dir_high', 0) or 0)
            nxt = max(high,
                      self.db.execute('SELECT COALESCE(MAX(dir_seq),0) FROM patients').fetchone()[0],
                      self.db.execute('SELECT COALESCE(MAX(seq),0) FROM deleted').fetchone()[0])+1
            # Write through without closing the caller's transaction.
            outer = self.db.in_transaction
            self.db.execute('INSERT OR REPLACE INTO sync_state VALUES (?,?)',
                            ('dir_high', json.dumps(nxt)))
            if not outer:
                self.db.commit()
        return nxt

    def create_patient(self, name, age, sex, device, mobile_number=None, created_by=None, device_id=None):
        now = datetime.now(timezone.utc)
        # Registration date is shown in the operator's India timezone.
        from datetime import timedelta
        day = now.astimezone(timezone(timedelta(hours=5, minutes=30))).strftime('%Y%m%d')
        prefix = f'IMM-{day}-{device[-8:].upper()}'
        with self.lock, self.db:
            row = self.db.execute('SELECT value FROM counters WHERE id=?', (prefix,)).fetchone()
            counter = (row[0] if row else 0)+1
            existing = {json.loads(row[0]).get('patient_code') for row in self.db.execute('SELECT data FROM patients')}
            while f'{prefix}-{counter:05d}' in existing:
                counter += 1
            code = f'{prefix}-{counter:05d}'
            item = profile(dict(patient_id=code, patient_code=code, patient_uuid=str(uuid.uuid4()),
                                name=name.strip(), age=age, sex=sex, mobile_number=mobile_number,
                                created_by=created_by, device_id=device_id, created_at=now.isoformat(),
                                age_recorded_at=now.isoformat(), profile_revision=0, updated_at=now.isoformat()))
            self.db.execute('INSERT OR REPLACE INTO counters VALUES (?,?)', (prefix, counter))
            self.db.execute('INSERT INTO patients(id,data,dir_seq) VALUES (?,?,?)',
                            (item['patient_id'], json.dumps(item), self._next_dir_seq()))
        return item

    def patient(self, key):
        with self.lock:
            row = self.db.execute('SELECT data FROM patients WHERE id=?', (key,)).fetchone()
        return profile(json.loads(row[0])) if row else None

    def _store_patient(self, patient):
        """Write one directory copy, keeping a strictly fresh cursor for pullers."""
        self.db.execute('INSERT OR REPLACE INTO patients(id,data,dir_seq) VALUES (?,?,?)',
                        (patient['patient_id'], json.dumps(patient), self._next_dir_seq()))
        return patient

    def merge_patient(self, patient):
        """Merge a copy arriving from the other module. Newest correction wins."""
        patient = profile(patient)
        with self.lock, self.db:
            prior = self.patient(patient['patient_id'])
            status, chosen = ('saved', patient) if prior is None else merge(prior, patient)
            if status in ('same', 'stale', 'conflict'):
                return status, prior
            chosen = prefer(chosen, prior or {})
            code = chosen.get('patient_code')
            if code and any(json.loads(row[0]).get('patient_code') == code and json.loads(row[0])['patient_id'] != chosen['patient_id']
                            for row in self.db.execute('SELECT data FROM patients')):
                raise ValueError('Patient display ID already belongs to another patient')
            self._store_patient(chosen)
        return status, chosen

    def cache(self, patient):
        """Accept a submitted registration copy without downgrading a correction."""
        patient = profile(patient)
        with self.lock, self.db:
            if self.tombstone(patient['patient_id']):
                # A deletion already reached this copy; a late page must not undo it.
                return None
            prior = self.patient(patient['patient_id'])
            status, chosen = ('saved', patient) if prior is None else merge(prior, patient)
            if status == 'conflict':
                raise ValueError('Patient ID already has different details')
            if status in ('same', 'stale'):
                return prior
            chosen = prefer(chosen, prior or {})
            code = chosen.get('patient_code')
            if code and any(json.loads(row[0]).get('patient_code') == code and json.loads(row[0])['patient_id'] != chosen['patient_id']
                            for row in self.db.execute('SELECT data FROM patients')):
                raise ValueError('Patient display ID already belongs to another patient')
            self._store_patient(chosen)
        return chosen

    def dir_changes(self, since=0, limit=6):
        """One page of directory changes, including deletions, in change order."""
        with self.lock:
            rows = self.db.execute(
                "SELECT 0, data, dir_seq, NULL, NULL FROM patients WHERE dir_seq>? "
                "UNION ALL SELECT 1, patient, seq, deleted_at, revision FROM deleted WHERE seq>? "
                "ORDER BY 3 LIMIT ?", (since, since, limit+1)).fetchall()
        page = rows[:limit]
        records = [profile(json.loads(row[1])) for row in page if row[0] == 0]
        deleted = [dict(patient_id=row[1], deleted_at=row[3], revision=row[4]) for row in page if row[0] == 1]
        return records, deleted, (page[-1][2] if page else since), len(rows) > limit

    def dir_cursor(self):
        with self.lock:
            return max(self.db.execute('SELECT COALESCE(MAX(dir_seq),0) FROM patients').fetchone()[0],
                       self.db.execute('SELECT COALESCE(MAX(seq),0) FROM deleted').fetchone()[0])

    def tombstone(self, key):
        """Recorded deletion of one patient, if the other module still needs it."""
        with self.lock:
            row = self.db.execute('SELECT patient,deleted_at,revision FROM deleted WHERE patient=?',
                                  (key,)).fetchone()
        return dict(patient_id=row[0], deleted_at=row[1], revision=row[2]) if row else None

    def delete_patient(self, key, revision=None, deleted_at=None):
        """Remove one directory entry and leave a tombstone for the puller.

        The tombstone takes the next change sequence, so a module that pulls
        from an older cursor removes its copy instead of keeping a ghost. Any
        queued profile push is dropped so the next synchronization round
        cannot recreate the patient.
        """
        patient_key(key)
        with self.lock, self.db:
            prior = self.patient(key)
            if prior is None and self.tombstone(key) is None:
                return None
            if revision is None:
                revision = prior['profile_revision']+1 if prior else 0
            deleted_at = deleted_at or utc_now()
            date(deleted_at)
            seq = self._next_dir_seq()
            self.db.execute('DELETE FROM patients WHERE id=?', (key,))
            self.db.execute('DELETE FROM patient_sync WHERE patient=?', (key,))
            self.db.execute('INSERT OR REPLACE INTO deleted(patient,deleted_at,revision,seq) VALUES (?,?,?,?)',
                            (key, deleted_at, int(revision), seq))
        return dict(patient_id=key, deleted_at=deleted_at, revision=int(revision))

    def setting(self, key, default=None):
        with self.lock:
            row = self.db.execute('SELECT v FROM sync_state WHERE k=?', (key,)).fetchone()
        return json.loads(row[0]) if row else default

    def save_setting(self, key, value):
        with self.lock, self.db:
            self.db.execute('INSERT OR REPLACE INTO sync_state VALUES (?,?)', (key, json.dumps(value, allow_nan=False)))

    def mark_sync(self, record):
        """Queue the current copy of a patient for the other module."""
        record = profile(record)
        with self.lock, self.db:
            row = self.db.execute('SELECT revision,updated_at,state FROM patient_sync WHERE patient=?',
                                  (record['patient_id'],)).fetchone()
            if row and row[2] == 'synced' and (row[0], row[1]) == (record['profile_revision'], record['updated_at']):
                return False
            self.db.execute('INSERT OR REPLACE INTO patient_sync VALUES (?,?,?,?,?,?,?)',
                            (record['patient_id'], json.dumps(record), record['profile_revision'],
                             record['updated_at'], 'pending', '', time.time()))
        return True

    def pending_patients(self, limit=8):
        with self.lock:
            rows = self.db.execute("SELECT data FROM patient_sync WHERE state IN ('pending','conflict') "
                                   "ORDER BY rowid LIMIT ?", (limit,)).fetchall()
        return [profile(json.loads(row[0])) for row in rows]

    def sync_ack(self, key, state, detail=''):
        with self.lock, self.db:
            self.db.execute('UPDATE patient_sync SET state=?,detail=?,pushed_at=? WHERE patient=?',
                            (state, detail[:300], time.time(), key))

    def sync_counts(self):
        with self.lock:
            return dict(self.db.execute('SELECT state,COUNT(*) FROM patient_sync GROUP BY state').fetchall())

    def history(self, patient_id, since=None, limit=4, byte_limit=40000, latest=False):
        """Clinical captures of one patient, oldest first, bounded per page.

        ``latest`` answers with the newest capture only. A module that shows the
        patient's last cloud history entry should not page the whole file over
        the radio, so the query runs newest first and returns a single record.
        """
        with self.lock:
            rows = self.db.execute(
                "SELECT data FROM outbox WHERE state IN ('pending','uploaded') "
                "AND json_extract(data,'$.patient.patient_id')=? "
                "AND json_extract(data,'$.reading.module2.kind') IS NOT NULL "
                "AND json_extract(data,'$.reading.timestamp')>? "
                "ORDER BY json_extract(data,'$.reading.timestamp') "
                + ('DESC' if latest else '') + " LIMIT ?",
                (patient_id, since or '', 1 if latest else limit+1)).fetchall()
        records, size = [], 0
        for row in rows:
            item = json.loads(row[0])
            capture = item['reading']['module2']
            data = {key: value for key, value in capture.get('data', {}).items() if key != 'original_base64'}
            record = dict(submission_id=item['request_id'], session_id=item['monitoring_session_id'],
                          kind=capture['kind'], captured_at=item['reading']['timestamp'], data=data)
            used = len(json.dumps(record, separators=(',', ':'), allow_nan=False))
            if records and (latest or len(records) >= limit or size+used > byte_limit):
                break
            records.append(record)
            size += used
        more = False if latest else len(rows) > len(records)
        return records, (records[-1]['captured_at'] if records else since), more

    def patients(self, search='', offset=0, limit=10000):
        with self.lock:
            items = [json.loads(row[0]) for row in self.db.execute('SELECT data FROM patients')]
        search = search.strip().casefold()
        items = [item for item in items if search in (item['name']+' '+item['patient_id']+' '+item.get('patient_code', '')).casefold()]
        return sorted(items, key=lambda p: (p['name'].casefold(), p['patient_id']))[offset:offset+limit]

    def enqueue(self, message, state='pending'):
        raw = json.dumps(message, separators=(',', ':'), allow_nan=False)
        with self.lock, self.db:
            previous = self.db.execute('SELECT data FROM outbox WHERE id=?', (message['request_id'],)).fetchone()
            if previous:
                if previous[0] != raw:
                    raise ValueError('Submission ID reused with different data')
                return False
            # Keep bounded recent receipts; pending/rejected records are never dropped.
            self.db.execute("DELETE FROM outbox WHERE id IN (SELECT id FROM outbox WHERE state='uploaded' ORDER BY created DESC LIMIT -1 OFFSET 50)")
            count, size = self.db.execute("SELECT COUNT(*),COALESCE(SUM(LENGTH(data)),0) FROM outbox WHERE state!='uploaded'").fetchone()
            if count >= self.limit or size+len(raw.encode()) > self.byte_limit:
                raise ValueError('Storage full — submission was not saved. Retry after uploads complete.')
            self.db.execute('INSERT INTO outbox VALUES (?,?,?, ?,?)', (message['request_id'], raw, state, '', time.time()))
        return True

    def set_state(self, key, state, detail=''):
        with self.lock, self.db:
            self.db.execute('UPDATE outbox SET state=?,detail=? WHERE id=?', (state, detail[:300], key))

    def receipt(self, key):
        # Draft cancellation never removes a record released for delivery.
        with self.lock:
            row = self.db.execute('SELECT state,detail FROM outbox WHERE id=?', (key,)).fetchone()
        return dict(state=row[0], detail=row[1]) if row else dict(state='unknown', detail='Not yet received')

    def discard_draft(self,key):
        with self.lock,self.db:
            self.db.execute("DELETE FROM outbox WHERE id=? AND state='draft'",(key,))

    def pending(self, states=('pending',), limit=1):
        with self.lock:
            rows = self.db.execute('SELECT data FROM outbox WHERE state IN ('+','.join('?' for _ in states)+') ORDER BY created LIMIT ?', (*states, limit)).fetchall()
        return [json.loads(row[0]) for row in rows]

    def counts(self):
        with self.lock:
            return dict(self.db.execute('SELECT state,COUNT(*) FROM outbox GROUP BY state').fetchall())


# Derived screening values persisted with a capture (`derived_vitals`). They use
# only that capture's own values. See AMAR-Connect/src/lib/derived-vitals.ts.
DERIVED_VITALS_SCHEMA_VERSION = 2
DERIVED_VITALS_FORMULA_VERSION = 2
HRV_WINDOW_SECONDS = 8
MIN_HRV_INTERVALS = 5
MIN_SIGNAL_QUALITY = 50


def _finite_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _round(value):
    """JavaScript Math.round for non-negative values (half rounds up)."""
    return int(math.floor(value + 0.5))


def _unit_key(unit, fallback):
    value = unit if isinstance(unit, str) else fallback
    return ''.join(value.strip().lower().replace('.', '').split())


def _kilograms(value, unit):
    if not _finite_number(value) or value <= 0:
        return None
    u = _unit_key(unit, 'kg')
    if u in ('kg', 'kgs', 'kilogram', 'kilograms'):
        factor = 1.0
    elif u in ('g', 'gram', 'grams'):
        factor = 0.001
    elif u in ('lb', 'lbs', 'pound', 'pounds', 'lbm'):
        factor = 0.45359237
    elif u in ('oz', 'ounce', 'ounces'):
        factor = 0.028349523125
    else:
        return None
    kg = value * factor
    return kg if 0.2 < kg <= 500 else None


def _metres(value, unit):
    if not _finite_number(value) or value <= 0:
        return None
    u = _unit_key(unit, 'mm')
    if u in ('mm', 'millimeter', 'millimeters', 'millimetre', 'millimetres'):
        factor = 0.001
    elif u in ('cm', 'centimeter', 'centimeters', 'centimetre', 'centimetres'):
        factor = 0.01
    elif u in ('m', 'meter', 'meters', 'metre', 'metres'):
        factor = 1.0
    elif u in ('in', 'inch', 'inches'):
        factor = 0.0254
    elif u in ('ft', 'foot', 'feet'):
        factor = 0.3048
    else:
        return None
    height = value * factor
    return height if 0.2 < height <= 2.5 else None


def _usable_source(state):
    status = str(state.get('status') or '').strip().replace('_', ' ')
    if status != 'Status unavailable' and re.search(
            r'invalid|stale|disconnected|disabled|poor|unreliable|noisy|weak|unstable|error|failed|'
            r'not fitted|not sampled|waiting|needs |collecting|no data|no signal|lost|raw|bench|'
            r'uncalibrated|lead off|unavailable', status, re.I):
        return False
    age = state.get('age_seconds')
    if _finite_number(age) and age > 3:
        return False
    values = state.get('values', state)
    if isinstance(values, dict) and 'quality_percent' in values:
        quality = values['quality_percent']
        return _finite_number(quality) and MIN_SIGNAL_QUALITY <= quality <= 100
    return True


def _scale_inputs(reading, name, convert, default_unit):
    module3 = reading.get('module3')
    state = module3.get(name) if isinstance(module3, dict) else None
    if isinstance(state, dict) and state:
        if not _usable_source(state):
            return None
        value = state.get('value')
        unit = state.get('unit')
        if not isinstance(unit, str) or not unit.strip():
            unit = default_unit
        return convert(value, unit)
    state = _sensor_state(reading, name)
    if _usable_source(state) and isinstance(state.get('values'), dict):
        values = state['values']
        unit = state.get('unit') or values.get('unit')
        units = reading.get('units')
        if (not isinstance(unit, str) or not unit.strip()) and isinstance(units, dict):
            unit = units.get(name)
        if not isinstance(unit, str) or not unit.strip():
            unit = default_unit
        return convert(values.get(name), unit)
    return None


def _sensor_state(reading, name):
    merged = {}
    if isinstance(reading.get('sensors'), dict):
        merged.update(reading['sensors'])
    if isinstance(reading.get('module1'), dict):
        merged.update(reading['module1'])
    state = merged.get(name)
    return state if isinstance(state, dict) else {}


def _cuff_reading(reading, units):
    """Only a complete same-source pair in mmHg, never raw HX710B or ambient readings."""
    pairs = (('systolic_mmhg', 'diastolic_mmhg'), ('sbp_mmhg', 'dbp_mmhg'), ('systolic', 'diastolic'))
    for name in ('bp', 'blood_pressure', 'pressure'):
        state = _sensor_state(reading, name)
        values = state.get('values')
        if not isinstance(values, dict):
            continue
        for top, bottom in pairs:
            if top not in values and bottom not in values:
                continue
            supplied = [state.get('unit') or values.get('unit') or units.get(name), units.get(top), units.get(bottom)]
            supplied = [_unit_key(u, '') for u in supplied if isinstance(u, str)]
            if (not supplied and not top.endswith('_mmhg')) or any(u != 'mmhg' for u in supplied):
                return None
            systolic, diastolic = values.get(top), values.get(bottom)
            if (_usable_source(state) and _finite_number(systolic) and _finite_number(diastolic)
                    and 0 < diastolic < systolic <= 400):
                return systolic, diastolic, state
            return None
    return None


def _coincident(first, second):
    if first is None or second is None:
        return True  # Older snapshots only have a shared capture time.
    if _finite_number(first) and _finite_number(second):
        return abs(first - second) <= 3000
    try:
        return abs((date(first) - date(second)).total_seconds()) <= 3
    except (ValueError, TypeError, AttributeError):
        return False


def _circulatory_vitals(reading):
    units = reading.get('units')
    units = units if isinstance(units, dict) else {}
    pulse = _sensor_state(reading, 'pulse')
    values = pulse.get('values')
    rate = values.get('heart_rate_bpm') if isinstance(values, dict) else None
    result = {}
    if (_usable_source(pulse) and _finite_number(rate) and 20 <= rate <= 300
            and _unit_key(units.get('heart_rate_bpm'), 'bpm') == 'bpm'):
        result['pulse_interval_ms'] = _round(60000 / rate)
    bp = _cuff_reading(reading, units)
    if bp:
        top, bottom, cuff = bp
        result['pulse_pressure_mmhg'] = _round((top - bottom) * 10) / 10
        result['mean_arterial_pressure_mmhg'] = _round((top + 2 * bottom) / 3 * 10) / 10
        if 'pulse_interval_ms' in result and _coincident(pulse.get('captured_at'), cuff.get('captured_at')):
            result['shock_index'] = _round(rate / top * 100) / 100
    return result


def _waveform_series(wave, max_gap):
    if not isinstance(wave, dict) or wave.get('clear') is True:
        return None
    times, values = wave.get('time_offset_ms'), wave.get('values')
    if (not isinstance(times, list) or not isinstance(values, list)
            or len(times) != len(values) or len(times) < 24):
        return None
    segments, ts, vs, last = [], [], [], None
    for raw_t, raw_v in zip(times, values):
        if not _finite_number(raw_t) or not _finite_number(raw_v):
            if ts:
                segments.append((ts, vs))
                ts, vs = [], []
            last = None
            continue
        t, v = raw_t / 1000.0, float(raw_v)
        if ts and (not t > last or t - last > max_gap):
            segments.append((ts, vs))
            ts, vs = [], []
        ts.append(t)
        vs.append(v)
        last = t
    if ts:
        segments.append((ts, vs))
    best = None
    for segment in segments:
        if best is None or segment[0][-1] - segment[0][0] > best[0][-1] - best[0][0]:
            best = segment
    if best is None or len(best[0]) < 24 or best[0][-1] - best[0][0] < 5:
        return None
    steps = sorted(b - a for a, b in zip(best[0], best[0][1:]))
    dt = steps[len(steps) // 2]
    return (best[0], best[1], dt) if dt > 0 and math.isfinite(dt) else None


def _moving_average(values, window):
    size = max(1, _round(window))
    prefix = [0.0] * (len(values) + 1)
    for index, value in enumerate(values):
        prefix[index + 1] = prefix[index] + value
    half = size // 2
    result = []
    for index in range(len(values)):
        start = max(0, index - half)
        end = min(len(values) - 1, index + half)
        result.append((prefix[end + 1] - prefix[start]) / (end - start + 1))
    return result


def _percentile(values, fraction):
    ordered = sorted(values)
    if not ordered:
        return 0.0
    position = (len(ordered) - 1) * fraction
    lower, upper = math.floor(position), math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def _peak_time(times, values, index):
    if index <= 0 or index >= len(values) - 1:
        return times[index]
    left, middle, right = values[index - 1], values[index], values[index + 1]
    denominator = left - 2 * middle + right
    if not math.isfinite(denominator) or abs(denominator) < 1e-12:
        return times[index]
    offset = max(-0.5, min(0.5, 0.5 * (left - right) / denominator))
    return times[index] + offset * (times[index + 1] - times[index])


def _choose_peaks(candidates, min_distance):
    chosen = []
    for index, _ in sorted(candidates, key=lambda item: -item[1]):
        if all(abs(other - index) >= min_distance for other in chosen):
            chosen.append(index)
    return sorted(chosen)


def _detect_ecg_peaks(series):
    times, values, dt = series
    if len(values) < 60:
        return None
    baseline = _moving_average(values, max(3, _round(0.2 / dt)))
    high_pass = [value - baseline[index] for index, value in enumerate(values)]
    qrs = _moving_average(high_pass, max(1, _round(0.04 / dt)))
    slope = [qrs[index] - qrs[index - 1] if index else 0.0 for index in range(len(qrs))]
    energy = _moving_average([value * value for value in slope], max(3, _round(0.104 / dt)))
    floor, p95 = _percentile(energy, 0.2), _percentile(energy, 0.95)
    threshold = floor + max(1e-12, p95 * 0.25, floor * 5)
    candidates = []
    for index in range(1, len(energy) - 1):
        if times[index] - times[0] < 0.15 or times[-1] - times[index] < 0.15:
            continue
        if energy[index] > energy[index - 1] and energy[index] >= energy[index + 1] and energy[index] >= threshold:
            candidates.append((index, energy[index]))
    chosen = _choose_peaks(candidates, max(1, _round(0.27 / dt)))
    if len(chosen) < MIN_HRV_INTERVALS + 1:
        return None
    return [_peak_time(times, energy, index) for index in chosen]


def _detect_pulse_peaks(series):
    times, values, dt = series
    if len(values) < 24:
        return None
    smooth = _moving_average(values, max(1, _round(0.08 / dt)))
    baseline = _moving_average(smooth, max(3, _round(0.6 / dt)))
    signal = [value - baseline[index] for index, value in enumerate(smooth)]
    rms = math.sqrt(sum(value * value for value in signal) / len(signal))
    if not math.isfinite(rms) or rms <= 0:
        return None
    candidates = []
    for index in range(2, len(signal) - 2):
        if signal[index] > signal[index - 1] and signal[index] >= signal[index + 1] and signal[index] >= rms * 0.35:
            candidates.append((index, signal[index]))
    chosen = _choose_peaks(candidates, max(1, _round(0.3 / dt)))
    if len(chosen) < MIN_HRV_INTERVALS + 1:
        return None
    return [_peak_time(times, signal, index) for index in chosen]


def _stress_from_variability(rmssd_ms, mean_interval_ms):
    if (not _finite_number(rmssd_ms) or not _finite_number(mean_interval_ms)
            or rmssd_ms < 0 or mean_interval_ms <= 0):
        return None
    ratio = rmssd_ms / mean_interval_ms
    score = _round(100 * min(1, max(0, (0.08 - ratio) / 0.065)))
    category = 'Low' if score < 34 else 'Moderate' if score < 67 else 'High'
    return score, category


def _hrv_from_peaks(source, peaks, sensor_rate):
    if not peaks or len(peaks) < MIN_HRV_INTERVALS + 1:
        return None
    intervals = [(peaks[index] - peaks[index - 1]) * 1000 for index in range(1, len(peaks))]
    if any(not math.isfinite(value) or value < 270 or value > 1600 for value in intervals):
        return None
    if len(intervals) < MIN_HRV_INTERVALS:
        return None
    mean_interval = sum(intervals) / len(intervals)
    mean_rate = 60000 / mean_interval
    if not 40 <= mean_rate <= 220:
        return None
    if sensor_rate is not None and abs(mean_rate - sensor_rate) > max(12, sensor_rate * 0.2):
        return None
    sdnn = math.sqrt(sum((value - mean_interval) ** 2 for value in intervals) / len(intervals))
    rmssd = math.sqrt(sum((intervals[index] - intervals[index - 1]) ** 2
                          for index in range(1, len(intervals))) / (len(intervals) - 1))
    stress = _stress_from_variability(rmssd, mean_interval)
    if stress is None or not math.isfinite(sdnn):
        return None
    return dict(source=source, intervals=len(intervals), mean_rate=mean_rate,
                rmssd=rmssd, sdnn=sdnn, stress_score=stress[0], stress_category=stress[1])


def _waveform_hrv(reading, source):
    state = _sensor_state(reading, source)
    values = state.get('values')
    if (not _usable_source(state) or not isinstance(values, dict)
            or not _finite_number(values.get('quality_percent'))):
        return None
    sensor_rate = values.get('heart_rate_bpm')
    sensor_rate = sensor_rate if _finite_number(sensor_rate) else None
    waveforms = reading.get('waveforms')
    wave = waveforms.get(source) if isinstance(waveforms, dict) else None
    if source == 'ecg' and reading.get('ecg_enabled') is False and isinstance(wave, dict):
        wave = dict(wave, clear=True)
    if source == 'ecg':
        series = _waveform_series(wave, 0.12)
        peaks = _detect_ecg_peaks(series) if series else None
    else:
        series = _waveform_series(wave, 0.2)
        peaks = _detect_pulse_peaks(series) if series else None
    return _hrv_from_peaks(source, peaks, sensor_rate)


def derive_vitals(reading):
    """Return the storeable derived-vitals map for one capture, or None."""
    if not isinstance(reading, dict):
        return None
    try:
        weight = _scale_inputs(reading, 'weight', _kilograms, 'kg')
        height = _scale_inputs(reading, 'height', _metres, 'mm')
        bmi = weight / (height * height) if weight is not None and height is not None else None
        bsa = math.sqrt(height * 100 * weight / 3600) if weight is not None and height is not None else None
        if bmi is not None and not math.isfinite(bmi):
            bmi = None
        if bsa is not None and not math.isfinite(bsa):
            bsa = None
        hrv = None
        for source in ('ecg', 'pulse'):
            hrv = _waveform_hrv(reading, source)
            if hrv:
                break
        stored = dict(schema_version=DERIVED_VITALS_SCHEMA_VERSION,
                      formula_version=DERIVED_VITALS_FORMULA_VERSION)
        stored.update(_circulatory_vitals(reading))
        if bmi is not None:
            stored['bmi_kg_m2'] = _round(bmi * 100) / 100
        if bsa is not None:
            stored['bsa_m2'] = _round(bsa * 100) / 100
        if hrv is not None:
            stored.update(hrv_rmssd_ms=_round(hrv['rmssd'] * 10) / 10,
                          hrv_sdnn_ms=_round(hrv['sdnn'] * 10) / 10,
                          hrv_mean_rate_bpm=_round(hrv['mean_rate'] * 10) / 10,
                          hrv_source=hrv['source'],
                          hrv_intervals=hrv['intervals'],
                          stress_score=hrv['stress_score'],
                          stress_category=hrv['stress_category'],
                          hrv_window_seconds=HRV_WINDOW_SECONDS)
        return stored if len(stored) > 2 else None
    except (ArithmeticError, TypeError, ValueError, KeyError, OverflowError):
        return None
