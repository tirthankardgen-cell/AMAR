"""Persistent offline speech jobs for Module 1.

Each microphone chunk uploaded by Module 2 stays in the normal immutable media
and draft-capture path.  This module adds a bounded, single-worker queue that
decodes the original chunk, runs the existing Speech_Test_Phase3 models in a
separate Python process, and commits conservative transcript captures into the
same patient/session outbox.

Design constraints:
* No model imports in the Module 1 process; all inference stays in the speech
  tester's own virtual environment and subprocess.
* The original audio capture and original media file are never modified.
* Transcript captures are deterministic per audio event and commit atomically
  with the job result, so a restart cannot duplicate or resurrect discarded data.
* Speaker identities are session-scoped names only (Speaker 1, Unknown,
  Ambiguous); the registry is deleted with the session or after its last job.
* Work is bounded by one inference process, parent-enforced deadlines, retry
  limits, a queue limit, and conservative audio/size checks.
"""
import copy
from datetime import timedelta, timezone
import hashlib
import json
import logging
import os
from pathlib import Path
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import wave
from array import array

from patient_common import date, identifier, utc_now, validate_clinical_capture

DEFAULT_ROOT = '/home/pi/Desktop/Immortals_Speech_Test_Phase3'
SPEECH_NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, 'https://amar.local/module1/speech/transcript')
RATE = 16000
MAX_SECONDS = 120
MAX_SEGMENTS_PER_EVENT = 128
MAX_SEGMENTS_TOTAL = 1024
MAX_TRANSCRIPT_BYTES = 11000
MAX_RESULT_BYTES = 8 * 1024 * 1024
TERMINAL = ('done', 'no_speech', 'speech_unclear', 'error', 'unsupported', 'skipped')
PENDING = ('queued', 'running')
REGISTRY_FILE = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\.json$')
SPEAKER_LABEL = re.compile(r'^(?:Unknown|Ambiguous|Speaker [1-9][0-9]?)$')
TEXT_PIECE = 500


class UnsupportedAudio(ValueError):
    """The original chunk is not a bounded 16 kHz 16-bit mono/stereo WAV."""


class PermanentJobError(RuntimeError):
    """A job cannot succeed on retry (missing original, invalid result, bad runtime path)."""


class WorkerFailure(RuntimeError):
    """The inference worker failed or timed out for this attempt."""


class Interrupted(Exception):
    """Service shutdown interrupted the attempt without consuming a retry."""


class Canceled(Exception):
    """The session was discarded or its patient was removed."""


def compact(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def _bounded_int(config, key, default, minimum, maximum):
    value = config.get(key, default)
    try:
        value = int(value)
    except (TypeError, ValueError):
        return default
    return min(maximum, max(minimum, value))


def _bounded_float(config, key, default, minimum, maximum):
    value = config.get(key, default)
    try:
        value = float(value)
    except (TypeError, ValueError):
        return default
    if value != value or value in (float('inf'), float('-inf')):
        return default
    return min(maximum, max(minimum, value))


def _short(value, limit=160):
    if not isinstance(value, str):
        return ''
    return value.strip()[:limit]


def _read_tail(path, limit=500):
    try:
        with open(path, 'rb') as handle:
            handle.seek(0, os.SEEK_END)
            size = handle.tell()
            handle.seek(max(0, size - limit * 2))
            text = handle.read().decode('utf-8', 'replace')
    except OSError:
        return ''
    text = re.sub(r'[\x00-\x1f\x7f]+', ' ', text).strip()
    return text[-limit:]


def convert_wav(source, destination):
    """Decode a Module 2 stereo (or mono) 16 kHz S16 WAV into mono 16 kHz S16.

    Returns duration in seconds.  The caller keeps the original untouched.
    """
    source, destination = Path(source), Path(destination)
    try:
        with wave.open(str(source), 'rb') as wav:
            if wav.getcomptype() != 'NONE':
                raise UnsupportedAudio('Compressed WAV audio is not supported')
            channels, width, rate = wav.getnchannels(), wav.getsampwidth(), wav.getframerate()
            frames = wav.getnframes()
            if width != 2 or rate != RATE or channels not in (1, 2):
                raise UnsupportedAudio(
                    f'Unsupported WAV format: {channels} channel(s), {rate} Hz, {width * 8}-bit')
            if not 0 < frames <= MAX_SECONDS * RATE:
                raise UnsupportedAudio(f'Audio must be between 0 and {MAX_SECONDS} seconds')
            raw = wav.readframes(frames)
            if len(raw) != frames * channels * width:
                raise UnsupportedAudio('Truncated WAV audio')
    except UnsupportedAudio:
        raise
    except (wave.Error, EOFError, struct.error, ValueError) as exc:
        raise UnsupportedAudio(f'Invalid WAV audio: {exc}') from None

    if channels == 1:
        mono = raw
    else:
        samples = array('h')
        samples.frombytes(raw)
        if sys.byteorder != 'little':
            samples.byteswap()
        mixed = array('h', ((samples[i] + samples[i + 1]) // 2 for i in range(0, len(samples), 2)))
        if sys.byteorder != 'little':
            mixed.byteswap()
        mono = mixed.tobytes()

    destination.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(destination), 'wb') as wav:
        wav.setparams((1, 2, RATE, frames, 'NONE', 'not compressed'))
        wav.writeframes(mono)
    return frames / RATE


def backend_language(requested):
    """The bundled IndicConformer export only accepts auto, hi or bn."""
    value = requested.strip().lower() if isinstance(requested, str) else ''
    return value if value in ('hi', 'bn') else 'auto'


def transcript_event_id(audio_id, index):
    """Stable event ID per source chunk and batch, allowing idempotent retries."""
    identifier(audio_id)
    return str(uuid.uuid5(SPEECH_NAMESPACE, f'{audio_id}:transcript:{index}'))


def _split_text_segment(segment):
    # Keep every segment well below the 12 KiB capture limit even when
    # non-ASCII text is escaped by compact JSON.  Normal speech segments are
    # far shorter; this only protects against pathological text.
    text = segment['text']
    if len(text) <= TEXT_PIECE:
        return [segment]
    pieces = []
    total = len(text)
    for start in range(0, total, TEXT_PIECE):
        piece = text[start:start + TEXT_PIECE]
        begin = segment['start_ms'] + (segment['end_ms'] - segment['start_ms']) * start // total
        finish = segment['start_ms'] + (segment['end_ms'] - segment['start_ms']) * min(total, start + TEXT_PIECE) // total
        pieces.append(dict(segment, text=piece, start_ms=begin, end_ms=max(begin, finish)))
    return pieces


def build_transcript_batches(audio_id, requested_language, stream_id, chunk_index,
                             captured_at, ended_limit, duration_s, report):
    """Validate a speech_test transcript document and split it into bounded events.

    Segment offsets remain relative to the original chunk captured_at.  Returned
    data dictionaries satisfy validate_clinical_capture('transcript', ...).
    """
    if not isinstance(report, dict):
        raise PermanentJobError('Speech result is not an object')
    raw_segments = report.get('segments')
    if not isinstance(raw_segments, list):
        raise PermanentJobError('Speech result has no segment list')
    if len(raw_segments) > MAX_SEGMENTS_TOTAL:
        raise PermanentJobError('Speech result exceeds the segment limit')
    requested = requested_language.strip().lower() if isinstance(requested_language, str) else ''
    captured_dt = date(captured_at)
    try:
        duration_s = float(duration_s)
    except (TypeError, ValueError):
        raise PermanentJobError('Invalid audio duration') from None
    if not 0 < duration_s <= MAX_SECONDS:
        raise PermanentJobError('Invalid audio duration')
    duration_ms = int(round(duration_s * 1000))
    segments = []
    for item in raw_segments:
        if not isinstance(item, dict):
            continue
        begin, end = item.get('start_ms'), item.get('end_ms')
        if type(begin) is not int or type(end) is not int or begin < 0 or end < begin:
            continue
        end = min(end, duration_ms)
        begin = min(begin, end)
        text = item.get('text')
        if not isinstance(text, str) or not text.strip():
            continue
        text = text.strip()
        speaker = item.get('speaker_id')
        speaker = speaker.strip() if isinstance(speaker, str) else ''
        if not SPEAKER_LABEL.match(speaker):
            speaker = 'Unknown'
        quality = item.get('quality')
        if not isinstance(quality, str) or not quality.strip() or len(quality) > 120:
            quality = 'unknown'
        segment = dict(start_ms=begin, end_ms=end, speaker_id=speaker,
                       text=text, quality=quality.strip())
        segments.extend(_split_text_segment(segment))
    if not segments:
        raise PermanentJobError('Speech result contains no valid segments')

    detected = report.get('language_detected')
    if not isinstance(detected, str) or not detected.strip():
        detected = requested if requested in ('hi', 'bn') else 'auto'
    detected = _short(detected, 160) or 'auto'
    models = report.get('models') if isinstance(report.get('models'), dict) else {}
    transcription_model = _short(models.get('asr')) or 'Offline IndicConformer speech transcription'
    parts = []
    for key in ('segmentation', 'embedding', 'vad'):
        value = _short(models.get(key))
        if value and value not in parts:
            parts.append(value)
    diarization_model = _short(' + '.join(parts)) if parts else 'Sherpa-ONNX speaker diarization'
    version_parts = []
    if models.get('revision'):
        version_parts.append('revision ' + _short(str(models.get('revision')), 32))
    if models.get('onnxruntime'):
        version_parts.append('onnxruntime ' + _short(str(models.get('onnxruntime')), 32))
    if models.get('sherpa_onnx'):
        version_parts.append('sherpa-onnx ' + _short(str(models.get('sherpa_onnx')), 32))
    model_version = _short('; '.join(version_parts)) or _short(models.get('export'))
    quality = 'model-generated; operator review required'
    if requested and requested not in ('auto', 'hi', 'bn'):
        quality += '; requested language not supported by current model'
    ended_dt = captured_dt + timedelta(seconds=duration_s)
    if ended_limit:
        limit_dt = date(ended_limit)
        if limit_dt >= captured_dt:
            ended_dt = min(ended_dt, limit_dt)
    data_base = {
        'language': detected,
        'quality': quality,
        'transcription_model': transcription_model,
        'diarization_model': diarization_model,
        'ended_at': ended_dt.astimezone(timezone.utc).isoformat(),
        'requested_language': requested or 'auto',
        'source_event_id': identifier(audio_id),
    }
    if model_version:
        data_base['model_version'] = model_version
    if stream_id is not None:
        data_base['stream_id'] = stream_id
    if chunk_index is not None:
        data_base['chunk_index'] = chunk_index

    batches, current = [], []
    for segment in segments:
        candidate = current + [segment]
        payload = dict(data_base, segments=candidate)
        raw = compact(payload).encode('utf-8')
        if current and (len(candidate) > MAX_SEGMENTS_PER_EVENT or len(raw) > MAX_TRANSCRIPT_BYTES):
            batches.append(dict(data_base, segments=current))
            current = [segment]
        else:
            current = candidate
    if current:
        batches.append(dict(data_base, segments=current))
    for batch in batches:
        if len(batch['segments']) > MAX_SEGMENTS_PER_EVENT:
            raise PermanentJobError('Transcript segment batch exceeds limit')
        if len(compact(batch).encode('utf-8')) > 12288:
            raise PermanentJobError('Transcript event exceeds capture size limit')
        try:
            validate_clinical_capture('transcript', batch, captured_at)
        except (ValueError, KeyError, TypeError) as exc:
            raise PermanentJobError(f'Invalid transcript result: {exc}') from None
    return batches


class SpeechManager:
    """Single background queue feeding the standalone speech inference process."""

    def __init__(self, controller, config):
        self.controller = controller
        self.store = controller.store
        self.db = controller.db
        config = config.get('speech') if isinstance(config, dict) else None
        config = config if isinstance(config, dict) else {}
        enabled = config.get('enabled', True)
        self.enabled = enabled is not False and str(enabled).strip().lower() not in ('0', 'false', 'no', 'off')
        self.root = Path(str(config.get('root') or DEFAULT_ROOT)).expanduser()
        python = config.get('python') or str(self.root / '.venv' / 'bin' / 'python')
        self.python = str(Path(str(python)).expanduser()) if (os.sep in str(python) or '/' in str(python)) else str(python)
        self.threads = _bounded_int(config, 'threads', 2, 1, 4)
        self.timeout = _bounded_float(config, 'timeout_seconds', 120.0, 0.1, 3600.0)
        self.startup_timeout = _bounded_float(config, 'startup_timeout_seconds', 120.0, 0.1, 3600.0)
        self.max_attempts = _bounded_int(config, 'max_attempts', 3, 1, 10)
        self.max_queue = _bounded_int(config, 'max_queue', 128, 1, 2000)

        self.base = Path(controller.media.private) / 'speech'
        self.registry_dir = self.base / 'registries'
        self.work_dir = self.base / 'work'
        for directory in (self.base, self.registry_dir, self.work_dir):
            directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self._wake = threading.Event()
        self.stopping = threading.Event()
        self._state_lock = threading.RLock()
        self._active = None
        self._worker = None

    # ----- persistence and status -----
    def recover(self):
        """Reset interrupted jobs and remove temporary files after a restart."""
        self._clean_work_dir()
        with self.controller.lock, self.store.lock:
            with self.store.transaction():
                self.db.execute(
                    "UPDATE m1_speech SET status='queued', attempts=MAX(0,attempts-1), "
                    "detail='Retrying after restart', updated=? WHERE status='running'",
                    (utc_now(),))
                self.db.execute(
                    "DELETE FROM m1_speech WHERE session NOT IN (SELECT id FROM m1_sessions) "
                    "OR EXISTS(SELECT 1 FROM m1_discards d WHERE d.session=m1_speech.session) "
                    "OR NOT EXISTS(SELECT 1 FROM patients p WHERE p.id=m1_speech.patient)")
                self.db.execute(
                    "DELETE FROM m1_speech_events WHERE audio NOT IN (SELECT id FROM m1_speech) "
                    "OR session NOT IN (SELECT id FROM m1_sessions)")
            self._prune_registries_locked()

    def summary(self):
        with self.store.lock:
            counts = dict(self.db.execute(
                'SELECT status,COUNT(*) FROM m1_speech GROUP BY status').fetchall())
            last = self.db.execute("SELECT MAX(updated) FROM m1_speech").fetchone()[0]
        with self._state_lock:
            worker = self._worker is not None and self._worker['proc'].poll() is None
            active = self._active['id'] if self._active else None
        return dict(enabled=self.enabled, counts=counts, total=sum(counts.values()),
                    worker_loaded=worker, active_job=active, last_updated=last)

    def jobs(self, session, offset=0):
        rows = self.db.execute(
            'SELECT id,stream,chunk,captured,language,status,detail,attempts,result,updated '
            'FROM m1_speech WHERE session=? ORDER BY rowid DESC LIMIT 50 OFFSET ?',
            (session, offset)).fetchall()
        result = []
        for row in rows:
            try:
                saved = json.loads(row[8]) if row[8] else {}
            except (ValueError, TypeError):
                saved = {}
            result.append(dict(
                audio_event_id=row[0], stream_id=row[1], chunk_index=row[2],
                captured_at=row[3], requested_language=row[4], status=row[5],
                detail=row[6], attempts=row[7], transcript_ids=saved.get('transcript_ids', []),
                language_detected=saved.get('language_detected'), updated_at=row[9]))
        return result

    def queue_audio(self, key, session, patient, captured_at, data):
        """Insert one speech job in the caller's open capture transaction."""
        if not self.enabled:
            return
        key = identifier(key)
        captured = date(captured_at).astimezone(timezone.utc).isoformat()
        language = data.get('language')
        language = language.strip().lower() if isinstance(language, str) else ''
        if len(language) > 16:
            language = ''
        stream = data.get('stream_id') if isinstance(data.get('stream_id'), str) else None
        chunk = data.get('chunk_index') if type(data.get('chunk_index')) is int else None
        media = self.controller.media.filename(key, data)
        pending = self.db.execute(
            "SELECT COUNT(*) FROM m1_speech WHERE status IN ('queued','running')").fetchone()[0]
        status = 'queued' if pending < self.max_queue else 'skipped'
        detail = '' if status == 'queued' else 'Speech queue limit reached; original audio retained'
        now = utc_now()
        self.db.execute(
            'INSERT OR IGNORE INTO m1_speech(id,session,patient,captured,stream,chunk,language,'
            'media,status,detail,attempts,result,updated) VALUES (?,?,?,?,?,?,?,?,?,?,0,?,?)',
            (key, session, patient, captured, stream, chunk, language, media, status, detail, '{}', now))
        if status == 'queued':
            self._wake.set()

    # ----- session cleanup / cancellation -----
    def _registry_path(self, session):
        return self.registry_dir / (identifier(session) + '.json')

    def drop_session(self, session):
        """Cancel an active job for a discarded/forgotten session and remove its registry."""
        try:
            identifier(session)
        except ValueError:
            return
        with self._state_lock:
            active = self._active
            if active and active['session'] == session:
                active['cancel'].set()
        try:
            self._registry_path(session).unlink(missing_ok=True)
        except OSError:
            logging.warning('Could not remove speech registry for %s', session)

    def prune_registries(self):
        with self.controller.lock, self.store.lock:
            self._prune_registries_locked()

    def _prune_registries_locked(self):
        if not self.registry_dir.is_dir():
            return
        keep = {row[0] for row in self.db.execute(
            "SELECT id FROM m1_sessions WHERE ended IS NULL OR id IN "
            "(SELECT DISTINCT session FROM m1_speech WHERE status IN ('queued','running'))")}
        for path in self.registry_dir.glob('*.json'):
            if not REGISTRY_FILE.match(path.name):
                continue
            if path.stem in keep:
                continue
            try:
                path.unlink(missing_ok=True)
            except OSError:
                logging.warning('Deferred speech registry cleanup for %s', path.name)

    def stop(self):
        self.stopping.set()
        self._wake.set()

    def close_worker(self):
        self._kill_worker()

    def _clean_work_dir(self):
        if not self.work_dir.is_dir():
            self.work_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
            return
        for child in self.work_dir.iterdir():
            try:
                if child.is_dir():
                    shutil.rmtree(child, ignore_errors=True)
                else:
                    child.unlink(missing_ok=True)
            except OSError:
                pass

    # ----- queue loop -----
    def run(self):
        if not self.enabled:
            return
        try:
            while not self.stopping.is_set() and not self.controller.acq.stop.is_set():
                self._wake.clear()
                try:
                    job = self._next_job()
                    if job is None:
                        self._prune_idle()
                        self._wake.wait(0.5)
                        continue
                    self._process_job(job)
                    self._prune_idle()
                except Exception:
                    logging.exception('Speech worker iteration failed')
                    self._wake.wait(1)
        finally:
            self._kill_worker()

    def _next_job(self):
        with self.store.lock:
            return self.db.execute(
                'SELECT id,session,patient,captured,stream,chunk,language,media,status,attempts '
                "FROM m1_speech WHERE status='queued' ORDER BY rowid LIMIT 1").fetchone()

    def _prune_idle(self):
        try:
            self.prune_registries()
        except Exception:
            logging.exception('Could not prune speech registries')

    def _mark_running(self, job_id):
        with self.controller.lock, self.store.lock:
            with self.store.transaction():
                row = self.db.execute(
                    'SELECT session,patient,status,attempts FROM m1_speech WHERE id=?',
                    (job_id,)).fetchone()
                if not row or row[2] != 'queued':
                    return None
                session, patient, _, attempts = row
                valid = self.db.execute(
                    'SELECT 1 FROM m1_sessions WHERE id=? AND patient=?', (session, patient)).fetchone()
                discarded = self.db.execute(
                    'SELECT 1 FROM m1_discards WHERE session=?', (session,)).fetchone()
                known_patient = self.db.execute(
                    'SELECT 1 FROM patients WHERE id=?', (patient,)).fetchone()
                if not valid or discarded or not known_patient:
                    self.db.execute('DELETE FROM m1_speech_events WHERE audio=?', (job_id,))
                    self.db.execute('DELETE FROM m1_speech WHERE id=?', (job_id,))
                    return None
                attempts += 1
                self.db.execute(
                    "UPDATE m1_speech SET status='running',attempts=?,detail='',updated=? WHERE id=?",
                    (attempts, utc_now(), job_id))
        active = dict(id=job_id, session=session, cancel=threading.Event())
        with self._state_lock:
            self._active = active
        return active

    def _clear_active(self, active):
        with self._state_lock:
            if self._active is active:
                self._active = None

    def _process_job(self, job):
        job_id, session, patient, captured, stream, chunk, language, media, _, _ = job
        active = self._mark_running(job_id)
        if active is None:
            return
        job_dir = Path(tempfile.mkdtemp(prefix='job-', dir=self.work_dir))
        report = duration = None
        try:
            with self.store.lock:
                media_row = self.db.execute(
                    'SELECT name,digest,size FROM m1_media WHERE id=?', (job_id,)).fetchone()
            if not media_row or media_row[0] != media or Path(media).name != media:
                raise PermanentJobError('Original audio record is unavailable')
            source = self.controller.media.directory / media
            try:
                if not source.is_file() or source.stat().st_size != media_row[2]:
                    raise PermanentJobError('Original audio file is unavailable')
                digest = hashlib.sha256()
                with source.open('rb') as handle:
                    for block in iter(lambda: handle.read(65536), b''):
                        digest.update(block)
                if digest.hexdigest() != media_row[1]:
                    raise PermanentJobError('Original audio checksum mismatch')
                duration = convert_wav(source, job_dir / 'audio.wav')
            except UnsupportedAudio as exc:
                self._finish(job_id, 'unsupported', str(exc))
                return
            config = dict(
                session=str(job_dir), speakers=0, threshold=0.5,
                language=backend_language(language), threads=self.threads,
                speaker_registry=str(self._registry_path(session)))
            report = self._infer(job_dir, config, active)
        except PermanentJobError as exc:
            self._finish(job_id, 'error', str(exc))
            return
        except Canceled:
            self._finish_canceled(job_id)
            return
        except Interrupted:
            self._restore_interrupted(job_id)
            return
        except WorkerFailure as exc:
            self._fail(job_id, str(exc))
            return
        except OSError as exc:
            self._fail(job_id, f'Audio preparation failed: {exc}')
            return
        except Exception as exc:
            logging.exception('Speech job %s failed', job_id)
            self._fail(job_id, str(exc) or exc.__class__.__name__)
            return
        finally:
            self._clear_active(active)
            shutil.rmtree(job_dir, ignore_errors=True)
        if report is None or duration is None:
            return
        self._handle_report(job_id, session, captured, language, stream, chunk, duration, report)

    def _handle_report(self, job_id, session, captured, language, stream, chunk, duration, report):
        if not isinstance(report, dict):
            self._finish(job_id, 'error', 'Speech result is not an object')
            return
        status = report.get('status')
        if status == 'no_speech':
            self._finish(job_id, 'no_speech', 'No speech detected',
                         compact(dict(status=status)))
            return
        segments = report.get('segments')
        if not isinstance(segments, list) or not segments:
            detail = ('Speech unclear' if status == 'speech_unclear'
                      else 'No clear transcript segments')
            self._finish(job_id, 'speech_unclear', detail,
                         compact(dict(status=status or 'speech_unclear')))
            return
        try:
            with self.controller.lock, self.store.lock:
                session_row = self.db.execute(
                    'SELECT ended FROM m1_sessions WHERE id=?', (session,)).fetchone()
                ended_limit = session_row[0] if session_row else None
                batches = build_transcript_batches(
                    job_id, language, stream, chunk, captured, ended_limit, duration, report)
            committed = self._commit_result(job_id, session, captured, batches, report)
        except PermanentJobError as exc:
            self._finish(job_id, 'error', str(exc))
            return
        except Canceled:
            self._finish_canceled(job_id)
            return
        except Exception as exc:
            logging.exception('Speech transcript commit failed for %s', job_id)
            self._fail(job_id, str(exc) or exc.__class__.__name__)
            return
        if committed:
            self._prune_idle()

    def _commit_result(self, job_id, session, captured, batches, report):
        with self.controller.lock, self.store.lock:
            with self.store.transaction():
                row = self.db.execute(
                    'SELECT session,patient,captured,stream,chunk,language,status '
                    'FROM m1_speech WHERE id=?', (job_id,)).fetchone()
                if not row or row[6] != 'running':
                    return False
                job_session, patient, job_captured, stream, chunk, language, _ = row
                session_row = self.db.execute(
                    'SELECT patient,started,ended FROM m1_sessions WHERE id=?', (job_session,)).fetchone()
                discarded = self.db.execute(
                    'SELECT 1 FROM m1_discards WHERE session=?', (job_session,)).fetchone()
                patient_row = self.db.execute(
                    'SELECT 1 FROM patients WHERE id=?', (patient,)).fetchone()
                if job_session != session or not session_row or session_row[0] != patient \
                        or discarded or not patient_row:
                    self.db.execute('DELETE FROM m1_speech_events WHERE audio=?', (job_id,))
                    self.db.execute('DELETE FROM m1_speech WHERE id=?', (job_id,))
                    return False
                patient, started, _ = session_row
                source_state = self.db.execute(
                    'SELECT state FROM outbox WHERE id=?', (job_id,)).fetchone()
                state = 'pending' if source_state and source_state[0] != 'draft' else 'draft'
                reading_base = self.controller.detached_reading(captured)
                transcript_ids = []
                for index, data in enumerate(batches):
                    key = transcript_event_id(job_id, index)
                    existing = self.db.execute(
                        'SELECT session FROM m1_captures WHERE id=?', (key,)).fetchone()
                    if existing:
                        if existing[0] != job_session:
                            raise PermanentJobError('Transcript event ID collision')
                    else:
                        reading = copy.deepcopy(reading_base)
                        reading['module2'] = dict(
                            event_id=key, kind='transcript', captured_at=captured, data=data)
                        self.controller.enqueue(
                            key, (patient, job_session, started), reading,
                            'transcript', data, None, state=state)
                    self.db.execute(
                        'INSERT OR REPLACE INTO m1_speech_events(audio,transcript,session) '
                        'VALUES (?,?,?)', (job_id, key, job_session))
                    transcript_ids.append(key)
                result = dict(
                    language_detected=batches[0].get('language'),
                    segments=sum(len(batch['segments']) for batch in batches),
                    transcript_ids=transcript_ids,
                    model_version=batches[0].get('model_version'),
                    status=report.get('status'))
                detail = f"{result['segments']} segment(s) in {len(batches)} transcript event(s)"
                self.db.execute(
                    "UPDATE m1_speech SET status='done',detail=?,result=?,updated=? WHERE id=?",
                    (detail, compact(result), utc_now(), job_id))
                return True

    def _finish(self, job_id, status, detail, result=None):
        with self.controller.lock, self.store.lock:
            with self.store.transaction():
                row = self.db.execute('SELECT 1 FROM m1_speech WHERE id=?', (job_id,)).fetchone()
                if not row:
                    return
                if result is None:
                    self.db.execute(
                        'UPDATE m1_speech SET status=?,detail=?,updated=? WHERE id=?',
                        (status, str(detail)[:500], utc_now(), job_id))
                else:
                    self.db.execute(
                        'UPDATE m1_speech SET status=?,detail=?,result=?,updated=? WHERE id=?',
                        (status, str(detail)[:500], result, utc_now(), job_id))

    def _finish_canceled(self, job_id):
        with self.controller.lock, self.store.lock:
            with self.store.transaction():
                self.db.execute('DELETE FROM m1_speech_events WHERE audio=?', (job_id,))
                self.db.execute('DELETE FROM m1_speech WHERE id=?', (job_id,))

    def _restore_interrupted(self, job_id):
        with self.controller.lock, self.store.lock:
            with self.store.transaction():
                row = self.db.execute('SELECT 1 FROM m1_speech WHERE id=?', (job_id,)).fetchone()
                if not row:
                    return
                self.db.execute(
                    "UPDATE m1_speech SET status='queued', attempts=MAX(0,attempts-1), "
                    "detail='Interrupted; retrying', updated=? WHERE id=?",
                    (utc_now(), job_id))

    def _fail(self, job_id, message):
        message = str(message or 'Speech processing failed')[:500]
        with self.controller.lock, self.store.lock:
            with self.store.transaction():
                row = self.db.execute(
                    'SELECT attempts FROM m1_speech WHERE id=?', (job_id,)).fetchone()
                if not row:
                    return
                if row[0] >= self.max_attempts:
                    self.db.execute(
                        "UPDATE m1_speech SET status='error',detail=?,updated=? WHERE id=?",
                        (message, utc_now(), job_id))
                else:
                    self.db.execute(
                        "UPDATE m1_speech SET status='queued',detail=?,updated=? WHERE id=?",
                        ('Retrying: ' + message, utc_now(), job_id))

    # ----- inference subprocess -----
    def _kill_worker(self):
        worker = self._worker
        self._worker = None
        if not worker:
            return
        proc = worker['proc']
        try:
            if proc.stdin:
                try:
                    proc.stdin.close()
                except OSError:
                    pass
            if proc.poll() is None:
                try:
                    if os.name == 'posix':
                        os.killpg(proc.pid, signal.SIGTERM)
                    else:
                        proc.terminate()
                except (OSError, ProcessLookupError):
                    pass
                try:
                    proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    try:
                        if os.name == 'posix':
                            os.killpg(proc.pid, signal.SIGKILL)
                        else:
                            proc.kill()
                    except (OSError, ProcessLookupError):
                        pass
                    try:
                        proc.wait(timeout=2)
                    except (subprocess.TimeoutExpired, OSError):
                        pass
        finally:
            try:
                worker['log'].close()
            except OSError:
                pass
            shutil.rmtree(worker['dir'], ignore_errors=True)

    def _ensure_worker(self, active=None):
        if self._worker and self._worker['proc'].poll() is None:
            return self._worker
        if self._worker:
            self._kill_worker()
        script = self.root / 'speech_test.py'
        if not script.is_file():
            raise PermanentJobError(f'Speech runtime script is missing: {script}')
        if os.sep in self.python or '/' in self.python:
            executable = Path(self.python)
            if not executable.is_file():
                raise PermanentJobError(f'Speech Python environment is missing: {executable}')
            command = [str(executable)]
        else:
            found = shutil.which(self.python)
            if not found:
                raise PermanentJobError(f'Speech Python environment is missing: {self.python}')
            command = [found]
        worker_dir = Path(tempfile.mkdtemp(prefix='worker-', dir=self.work_dir))
        log_path = worker_dir / 'inference.log'
        log = open(log_path, 'w', encoding='utf-8')
        try:
            proc = subprocess.Popen(
                command + ['-u', '-B', str(script), '_serve', str(worker_dir), str(self.threads)],
                stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT,
                text=True, encoding='utf-8', cwd=str(self.root),
                start_new_session=(os.name == 'posix'))
        except OSError as exc:
            log.close()
            shutil.rmtree(worker_dir, ignore_errors=True)
            raise PermanentJobError(f'Could not start speech runtime: {exc}') from None
        worker = dict(proc=proc, dir=worker_dir, log=log, log_path=log_path)
        self._worker = worker
        ready = worker_dir / 'model_ready.json'
        deadline = time.monotonic() + self.startup_timeout
        try:
            while not ready.exists():
                if self.stopping.is_set() or self.controller.acq.stop.is_set():
                    raise Interrupted
                if active is not None and active['cancel'].is_set():
                    raise Canceled
                if proc.poll() is not None:
                    detail = _read_tail(log_path)
                    raise WorkerFailure(
                        f'Speech worker exited {proc.returncode}' + (f': {detail}' if detail else ''))
                if time.monotonic() > deadline:
                    raise WorkerFailure('Speech worker startup timed out')
                time.sleep(0.05)
        except BaseException:
            self._kill_worker()
            raise
        return worker

    def _infer(self, job_dir, config, active):
        worker = self._ensure_worker(active)
        proc = worker['proc']
        config_path = job_dir / 'config.json'
        config_path.write_text(json.dumps(config, ensure_ascii=False) + '\n', encoding='utf-8')
        processed = job_dir / 'processed.json'
        try:
            proc.stdin.write(json.dumps(str(config_path)) + '\n')
            proc.stdin.flush()
        except (BrokenPipeError, OSError):
            detail = _read_tail(worker['log_path'])
            self._kill_worker()
            raise WorkerFailure(
                'Speech worker stopped accepting work' + (f': {detail}' if detail else '')) from None
        deadline = time.monotonic() + self.timeout
        while not processed.exists():
            if self.stopping.is_set() or self.controller.acq.stop.is_set():
                self._kill_worker()
                raise Interrupted
            if active['cancel'].is_set():
                self._kill_worker()
                raise Canceled
            if proc.poll() is not None:
                detail = _read_tail(worker['log_path'])
                self._kill_worker()
                raise WorkerFailure(
                    f'Speech worker exited {proc.returncode}' + (f': {detail}' if detail else ''))
            if time.monotonic() > deadline:
                self._kill_worker()
                raise WorkerFailure('Speech processing timed out')
            time.sleep(0.05)
        try:
            raw_status = processed.read_text(encoding='utf-8')
            if len(raw_status) > 1024 * 1024:
                raise ValueError('Status file too large')
            status = json.loads(raw_status)
            if not isinstance(status, dict):
                raise ValueError('Invalid status')
            if status.get('status') != 'complete':
                detail = _short(str(status.get('message', 'inference error')), 400)
                raise WorkerFailure(f'Speech processing failed: {detail}')
            transcript_path = job_dir / 'transcript.json'
            if not transcript_path.is_file() or transcript_path.stat().st_size > MAX_RESULT_BYTES:
                raise ValueError('Transcript result missing or too large')
            report = json.loads(transcript_path.read_text(encoding='utf-8'))
            if not isinstance(report, dict):
                raise ValueError('Transcript result is not an object')
            return report
        except WorkerFailure:
            raise
        except (OSError, ValueError, TypeError) as exc:
            self._kill_worker()
            raise WorkerFailure(f'Invalid speech worker result: {exc}') from None
