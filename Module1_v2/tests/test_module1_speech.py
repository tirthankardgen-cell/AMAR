"""Model-free tests for Module 1 offline speech integration.

The real IndicConformer/Sherpa models run in their own Python environment on
the Pi.  These tests use a small fake worker that follows the same private
`_serve` protocol as Speech_Test_Phase3/speech_test.py, so queue persistence,
bounded retries, cancellation, transcript validation and atomic commits are
exercised on the development laptop without importing any model runtime.
"""
from contextlib import ExitStack
import array
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import time
import unittest
import uuid
import wave

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
with ExitStack() as stack:
    from types import ModuleType
    for name in ('smbus2', 'fcntl'):
        if importlib.util.find_spec(name) is None:
            sys.modules[name] = ModuleType(name)
            stack.callback(sys.modules.pop, name)
    import module1
    import module1_speech
    from module1_links import Media
    from module1_sensors import Acquisition
    from patient_common import date, utc_now


FAKE_WORKER = r'''
import json
import os
from pathlib import Path
import sys
import time
import wave

ROOT = Path(__file__).resolve().parent

def save_json(path, value):
    path = Path(path)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False), encoding='utf-8')
    tmp.replace(path)

def behaviour():
    try:
        value = json.loads((ROOT / 'behaviour.json').read_text(encoding='utf-8'))
        return value if isinstance(value, dict) else {}
    except Exception:
        return {}

def record(value):
    with (ROOT / 'observed.jsonl').open('a', encoding='utf-8') as handle:
        handle.write(json.dumps(value, ensure_ascii=False) + '\n')

def serve(directory, threads):
    directory = Path(directory)
    save_json(directory / 'model_ready.json', {'pid': os.getpid()})
    for line in sys.stdin:
        path = Path(json.loads(line))
        config = json.loads(path.read_text(encoding='utf-8'))
        session = Path(config['session'])
        behaviour_now = behaviour()
        mode = behaviour_now.get('mode', 'ok')
        try:
            if mode == 'hang':
                time.sleep(60)
            if mode == 'slow':
                time.sleep(float(behaviour_now.get('seconds', 30)))
            if mode == 'crash':
                os._exit(5)
            files = sorted(p.name for p in session.iterdir())
            with wave.open(str(session / 'audio.wav'), 'rb') as wav:
                info = {
                    'channels': wav.getnchannels(), 'width': wav.getsampwidth(),
                    'rate': wav.getframerate(), 'frames': wav.getnframes(),
                }
            record({
                'language': config.get('language'), 'threads': config.get('threads'),
                'speakers': config.get('speakers'), 'threshold': config.get('threshold'),
                'registry': config.get('speaker_registry'), 'audio': info,
                'session_dir': str(session), 'files': files,
                'original_audio_sha256': __import__('hashlib').sha256(
                    (session / 'audio.wav').read_bytes()).hexdigest(),
            })
            if mode == 'error':
                save_json(session / 'processed.json',
                          {'status': 'error', 'message': 'fixture inference error'})
                continue
            status = {'ok': 'complete', 'no_speech': 'no_speech',
                      'speech_unclear': 'speech_unclear'}.get(mode, 'complete')
            if status == 'no_speech':
                segments = []
                detected = None
            elif status == 'speech_unclear':
                segments = []
                detected = 'hi'
            else:
                segments = behaviour_now.get('segments')
                if segments is None:
                    segments = [
                        {'start_ms': 0, 'end_ms': 200, 'speaker_id': 'Speaker 1',
                         'text': 'नमस्ते', 'quality': 'estimated'},
                        {'start_ms': 200, 'end_ms': 500, 'speaker_id': 'Unknown',
                         'text': 'hello', 'quality': 'insufficient_speaker_coverage'},
                    ]
                detected = config.get('language')
                if detected not in ('hi', 'bn'):
                    detected = 'hi'
            registry = config.get('speaker_registry')
            if registry:
                save_json(Path(registry), [])
            save_json(session / 'transcript.json', {
                'status': status, 'language_detected': detected,
                'segments': segments,
                'models': {
                    'asr': 'AI4Bharat IndicConformer 600M INT8 CTC',
                    'segmentation': 'pyannote segmentation 3.0',
                    'embedding': '3dspeaker CAMPPlus English VoxCeleb 16k',
                    'vad': 'Silero VAD', 'revision': 'fixture-revision',
                    'onnxruntime': '1.23.2', 'sherpa_onnx': '2.0.1',
                    'export': 'fixture-export',
                },
            })
            save_json(session / 'processed.json', {'status': 'complete'})
        except Exception as exc:
            save_json(session / 'processed.json', {'status': 'error', 'message': str(exc)})

if len(sys.argv) == 4 and sys.argv[1] == '_serve':
    serve(Path(sys.argv[2]), int(sys.argv[3]))
'''


def uid():
    return str(uuid.uuid4())


def wait_until(predicate, timeout=8.0, interval=0.05):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        value = predicate()
        if value:
            return value
        time.sleep(interval)
    return predicate()


def make_wav(path, seconds=0.5, channels=2, rate=16000, width=2):
    """Write a valid PCM WAV with a deterministic ramp tone."""
    frames = int(seconds * rate)
    samples = []
    for i in range(frames):
        value = int(1200 * ((i % 80) / 80.0))
        samples.extend([value] * channels)
    raw = array.array('h', samples)
    if sys.byteorder != 'little':
        raw.byteswap()
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), 'wb') as wav:
        wav.setparams((channels, width, rate, frames, 'NONE', 'not compressed'))
        wav.writeframes(raw.tobytes())
    return path


class WavTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_stereo_wav_is_mixed_to_mono_and_original_is_unchanged(self):
        source = make_wav(self.root / 'stereo.wav', seconds=0.25, channels=2)
        original = source.read_bytes()
        with wave.open(str(source), 'wb') as wav:
            wav.setparams((2, 2, 16000, 4, 'NONE', 'not compressed'))
            wav.writeframes(array.array('h', [100, 300, -100, -300, 32767, 32767, -32768, -32768]).tobytes())
        original = source.read_bytes()
        target = self.root / 'mono.wav'
        duration = module1_speech.convert_wav(source, target)
        self.assertAlmostEqual(duration, 4 / 16000)
        self.assertEqual(source.read_bytes(), original)
        with wave.open(str(target), 'rb') as wav:
            self.assertEqual((wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getcomptype()),
                             (1, 2, 16000, 'NONE'))
            values = array.array('h', wav.readframes(wav.getnframes()))
            if sys.byteorder != 'little':
                values.byteswap()
        self.assertEqual(list(values), [200, -200, 32767, -32768])

    def test_mono_wav_is_accepted_and_unsupported_formats_rejected(self):
        mono = make_wav(self.root / 'mono.wav', seconds=0.1, channels=1)
        output = self.root / 'out' / 'copy.wav'
        self.assertAlmostEqual(module1_speech.convert_wav(mono, output), 0.1)
        with wave.open(str(output), 'rb') as wav:
            self.assertEqual((wav.getnchannels(), wav.getnframes()), (1, 1600))
        for name, make in {
            '8bit': lambda p: self._custom(p, 1, 1, 16000, b'\x80' * 160),
            '48k': lambda p: self._custom(p, 1, 2, 48000, b'\x00\x00' * 16),
            'three-channel': lambda p: self._custom(p, 3, 2, 16000, b'\x00\x00' * 48),
            'empty': lambda p: self._custom(p, 1, 2, 16000, b''),
        }.items():
            source = make(self.root / (name + '.wav'))
            with self.assertRaises(module1_speech.UnsupportedAudio):
                module1_speech.convert_wav(source, self.root / (name + '-out.wav'))
        (self.root / 'junk.wav').write_bytes(b'not a wav')
        with self.assertRaises(module1_speech.UnsupportedAudio):
            module1_speech.convert_wav(self.root / 'junk.wav', self.root / 'junk-out.wav')

    @staticmethod
    def _custom(path, channels, width, rate, raw):
        with wave.open(str(path), 'wb') as wav:
            wav.setnchannels(channels)
            wav.setsampwidth(width)
            wav.setframerate(rate)
            wav.writeframes(raw)
        return path


class TranscriptBatchTests(unittest.TestCase):
    CAPTURED = '2026-12-16T10:00:00+05:30'
    AUDIO_ID = '11111111-1111-4111-8111-111111111111'

    def report(self, segments=None, **extra):
        report = {
            'status': 'complete', 'language_detected': 'hi',
            'segments': segments if segments is not None else [
                {'start_ms': 0, 'end_ms': 400, 'speaker_id': 'Speaker 1',
                 'text': 'नमस्ते', 'quality': 'estimated'},
            ],
            'models': {
                'asr': 'AI4Bharat IndicConformer 600M INT8 CTC',
                'segmentation': 'pyannote segmentation 3.0',
                'embedding': '3dspeaker CAMPPlus English VoxCeleb 16k',
                'vad': 'Silero VAD', 'revision': 'abc123',
                'onnxruntime': '1.23.2', 'sherpa_onnx': '2.0.1',
            },
        }
        report.update(extra)
        return report

    def test_valid_report_becomes_bounded_transcript_event(self):
        batches = module1_speech.build_transcript_batches(
            self.AUDIO_ID, 'hi', '22222222-2222-4222-8222-222222222222', 3,
            self.CAPTURED, None, 0.5, self.report())
        self.assertEqual(len(batches), 1)
        data = batches[0]
        self.assertEqual(data['language'], 'hi')
        self.assertEqual(data['source_event_id'], self.AUDIO_ID)
        self.assertEqual(data['stream_id'], '22222222-2222-4222-8222-222222222222')
        self.assertEqual(data['chunk_index'], 3)
        self.assertEqual(data['quality'], 'model-generated; operator review required')
        self.assertEqual(data['transcription_model'], 'AI4Bharat IndicConformer 600M INT8 CTC')
        self.assertIn('pyannote segmentation 3.0', data['diarization_model'])
        self.assertIn('onnxruntime 1.23.2', data['model_version'])
        self.assertEqual(data['segments'][0]['speaker_id'], 'Speaker 1')
        self.assertEqual(date(data['ended_at']), date('2026-12-16T10:00:00.500000+05:30'))

    def test_speaker_labels_are_restricted_to_conservative_session_markers(self):
        segments = [
            {'start_ms': 0, 'end_ms': 100, 'speaker_id': 'Dr Sharma', 'text': 'one', 'quality': 'estimated'},
            {'start_ms': 100, 'end_ms': 200, 'speaker_id': 'Speaker 2', 'text': 'two', 'quality': 'estimated'},
            {'start_ms': 200, 'end_ms': 300, 'speaker_id': 'Ambiguous', 'text': 'three', 'quality': 'overlapping_speakers'},
            {'start_ms': 300, 'end_ms': 400, 'speaker_id': '', 'text': 'four', 'quality': ''},
        ]
        data = module1_speech.build_transcript_batches(
            self.AUDIO_ID, 'auto', None, None, self.CAPTURED, None, 0.5,
            self.report(segments=segments))[0]
        self.assertEqual([s['speaker_id'] for s in data['segments']],
                         ['Unknown', 'Speaker 2', 'Ambiguous', 'Unknown'])
        self.assertEqual([s['quality'] for s in data['segments']],
                         ['estimated', 'estimated', 'overlapping_speakers', 'unknown'])

    def test_requested_english_is_marked_unsupported_and_remapped_to_auto(self):
        data = module1_speech.build_transcript_batches(
            self.AUDIO_ID, 'en', None, None, self.CAPTURED, None, 0.5,
            self.report(language_detected=None))[0]
        self.assertEqual(data['requested_language'], 'en')
        self.assertIn('requested language not supported', data['quality'])
        self.assertEqual(module1_speech.backend_language('en'), 'auto')
        self.assertEqual(module1_speech.backend_language('BN'), 'bn')
        self.assertEqual(module1_speech.backend_language(None), 'auto')

    def test_long_text_segments_and_many_segments_split_into_bounded_events(self):
        long_text = 'न' * 1203
        segments = [
            {'start_ms': 0, 'end_ms': 1000, 'speaker_id': 'Speaker 1',
             'text': long_text, 'quality': 'estimated'},
        ] + [
            {'start_ms': 1000 + i, 'end_ms': 1001 + i, 'speaker_id': 'Speaker 1',
             'text': f'word {i}', 'quality': 'estimated'}
            for i in range(140)
        ]
        batches = module1_speech.build_transcript_batches(
            self.AUDIO_ID, 'hi', None, None, self.CAPTURED, None, 2.0,
            self.report(segments=segments))
        self.assertGreaterEqual(len(batches), 2)
        self.assertEqual(sum(len(b['segments']) for b in batches), 143)
        for batch in batches:
            self.assertLessEqual(len(batch['segments']), 128)
            raw = module1_speech.compact(batch).encode('utf-8')
            self.assertLessEqual(len(raw), 12288)
            for segment in batch['segments']:
                self.assertLessEqual(len(segment['text']), 4096)
        self.assertTrue(all(b['source_event_id'] == self.AUDIO_ID for b in batches))
        keys = [module1_speech.transcript_event_id(self.AUDIO_ID, i) for i in range(len(batches))]
        self.assertEqual(len(set(keys)), len(keys))

    def test_invalid_offsets_are_skipped_and_session_end_clamps_ended_at(self):
        segments = [
            {'start_ms': 10, 'end_ms': 5, 'speaker_id': 'Speaker 1', 'text': 'bad', 'quality': 'estimated'},
            {'start_ms': -1, 'end_ms': 10, 'speaker_id': 'Speaker 1', 'text': 'bad', 'quality': 'estimated'},
            {'start_ms': 100, 'end_ms': 900, 'speaker_id': 'Speaker 1', 'text': 'ok', 'quality': 'estimated'},
        ]
        data = module1_speech.build_transcript_batches(
            self.AUDIO_ID, 'hi', None, None, self.CAPTURED,
            '2026-12-16T10:00:00.300000+05:30', 0.5,
            self.report(segments=segments))[0]
        self.assertEqual(data['segments'][0]['end_ms'], 500)
        self.assertEqual(date(data['ended_at']), date('2026-12-16T10:00:00.300000+05:30'))
        with self.assertRaises(module1_speech.PermanentJobError):
            module1_speech.build_transcript_batches(
                self.AUDIO_ID, 'hi', None, None, self.CAPTURED, None, 0.5,
                self.report(segments=[{'start_ms': 0, 'end_ms': 10, 'text': ' '}]))
        with self.assertRaises(module1_speech.PermanentJobError):
            module1_speech.build_transcript_batches(
                self.AUDIO_ID, 'hi', None, None, self.CAPTURED, None, 0.5, {})


class SpeechHubTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.speech_root = self.root / 'Speech_Test_Phase3'
        self.speech_root.mkdir()
        (self.speech_root / 'speech_test.py').write_text(FAKE_WORKER, encoding='utf-8')
        self.set_behaviour({})
        self.cfg = json.loads((BASE / 'module1_config.json').read_text())
        self.cfg['speech'] = {
            'enabled': True, 'root': str(self.speech_root), 'python': sys.executable,
            'threads': 1, 'timeout_seconds': 5, 'startup_timeout_seconds': 5,
            'max_attempts': 2, 'max_queue': 4,
        }
        self.thread = None
        self.app = None
        self.boot()
        self.addCleanup(self.teardown)

    def boot(self):
        self.stop_worker()
        if self.app is not None:
            try:
                self.app.store.db.close()
            except Exception:
                pass
        acquisition = Acquisition(self.cfg)
        radio = module1.Module1Radio(
            acquisition, module1.sensors_v2.zigbee_config,
            module1.sensors_v2.zigbee_message, self.root)
        media = Media(self.root / 'media', self.root, self.cfg)
        self.app = module1.Controller(acquisition, radio, media)
        radio.controller = self.app
        radio.focus_patient = lambda: (self.app.current() or {}).get('patient_id')
        self.media = media

    def teardown(self):
        self.stop_worker()
        if self.app is not None:
            try:
                self.app.speech.close_worker()
            except Exception:
                pass
            try:
                self.app.store.db.close()
            except Exception:
                pass
            self.app = None

    def start_worker(self):
        if self.thread is None:
            self.thread = threading.Thread(target=self.app.speech.run, name='test-speech', daemon=True)
            self.thread.start()
        return self.thread

    def stop_worker(self):
        if self.thread is not None:
            try:
                self.app.speech.stop()
            except Exception:
                pass
            self.thread.join(5)
            self.thread = None

    def set_behaviour(self, value):
        (self.speech_root / 'behaviour.json').write_text(json.dumps(value), encoding='utf-8')

    def command(self, op, **kwargs):
        return self.app.dispatch(dict(op=op, id=uid(), **kwargs), 'wifi')

    def session(self, operator='Fixture operator'):
        patient = self.command('register', name='Speech Fixture', age=34, sex='Other')
        session = self.command('open', patient_id=patient['patient_id'], operator=operator)
        return {k: session[k] for k in ('patient_id', 'session_id')}

    def audio_capture(self, ctx, wav_path=None, language='hi', stream_id=None, chunk_index=0):
        key = uid()
        stream_id = stream_id or uid()
        wav_path = wav_path or make_wav(self.root / f'audio-{key}.wav', seconds=0.5, channels=2)
        body = wav_path.read_bytes()
        data = {
            'quality': 'Original audio', 'duration_s': 0.5,
            'stream_id': stream_id, 'chunk_index': chunk_index, 'language': language,
            'gap_before': False, 'interrupted': False,
            'sample_rate_hz': 16000, 'channels': 2, 'device': 'fixture',
            'transcription_status': 'Queued for offline processing',
            'size': len(body), 'sha256': hashlib.sha256(body).hexdigest(),
            'content_type': 'audio/wav',
        }
        (self.media.directory / self.media.filename(key, data)).write_bytes(body)
        req = dict(op='capture', id=key, kind='audio', captured_at=utc_now(), data=data, **ctx)
        reply = self.app.dispatch(req, 'wifi')
        self.assertEqual(reply['state'], 'draft')
        return key, req

    def speech_info(self, ctx):
        return self.command('speech', **ctx)

    def job_for(self, ctx, audio_id):
        for job in self.speech_info(ctx)['jobs']:
            if job['audio_event_id'] == audio_id:
                return job
        return None

    def wait_job(self, ctx, audio_id, statuses=('done',), timeout=8):
        result = wait_until(
            lambda: (lambda j: j if j and j['status'] in statuses else None)(
                self.job_for(ctx, audio_id)), timeout=timeout)
        self.assertTrue(result, f'job did not reach {statuses}: {self.job_for(ctx, audio_id)}')
        return result

    def observed(self):
        path = self.speech_root / 'observed.jsonl'
        if not path.is_file():
            return []
        return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line]

    def test_audio_is_transcribed_into_draft_transcript_and_released_with_source(self):
        ctx = self.session()
        self.assertEqual(self.speech_info(ctx)['summary']['counts'], {})
        audio_id, req = self.audio_capture(ctx, language='hi')
        queued = self.job_for(ctx, audio_id)
        self.assertEqual(queued['status'], 'queued')
        self.assertEqual(self.speech_info(ctx)['summary']['counts'], {'queued': 1})
        self.assertEqual(self.app.dispatch({'op': 'live'}, 'wifi')['speech']['counts'], {'queued': 1})
        # The original audio capture remains a normal draft with its original media.
        self.assertEqual(self.command('receipt', submission_id=audio_id)['media_gateway'], 'draft')
        self.start_worker()
        job = self.wait_job(ctx, audio_id)
        self.assertEqual(job['attempts'], 1)
        self.assertEqual(job['language_detected'], 'hi')
        self.assertEqual(len(job['transcript_ids']), 1)
        transcript_id = job['transcript_ids'][0]
        self.assertEqual(
            transcript_id,
            module1_speech.transcript_event_id(audio_id, 0))

        history = self.command('history', **ctx)
        by_id = {item['submission_id']: item for item in history}
        self.assertIn(audio_id, by_id)
        self.assertIn(transcript_id, by_id)
        original = by_id[audio_id]
        self.assertEqual(original['kind'], 'audio')
        original_data = dict(original['data'])
        original_data.pop('operator', None)
        self.assertEqual(original_data, req['data'])
        transcript = by_id[transcript_id]
        self.assertEqual(transcript['kind'], 'transcript')
        data = transcript['data']
        self.assertEqual(data['source_event_id'], audio_id)
        self.assertEqual(data['requested_language'], 'hi')
        self.assertEqual(data['language'], 'hi')
        self.assertEqual(data['stream_id'], req['data']['stream_id'])
        self.assertEqual(data['chunk_index'], 0)
        self.assertIn('operator review required', data['quality'])
        self.assertEqual(data['segments'][0]['speaker_id'], 'Speaker 1')
        self.assertEqual(data['segments'][1]['speaker_id'], 'Unknown')
        self.assertEqual(data['segments'][1]['quality'], 'insufficient_speaker_coverage')
        self.assertAlmostEqual(
            (date(data['ended_at']) - date(req['captured_at'])).total_seconds(), 0.5, places=6)
        self.assertEqual(self.command('receipt', submission_id=transcript_id)['state'], 'draft')
        self.assertEqual(self.command('receipt', submission_id=audio_id)['state'], 'draft')

        # Validate the stored v3 envelope too, as the gateway will see it.
        record = self.command('read', submission_id=transcript_id)['record']
        self.assertEqual(record['reading']['module2']['event_id'], transcript_id)
        self.assertEqual(record['reading']['module2']['kind'], 'transcript')
        self.assertEqual(record['monitoring_session_id'], ctx['session_id'])
        self.assertEqual(record['patient']['patient_id'], ctx['patient_id'])
        self.assertEqual(record['reading']['operator'], 'Fixture operator')

        observed = self.observed()
        self.assertEqual(len(observed), 1)
        self.assertEqual(observed[0]['language'], 'hi')
        self.assertEqual(observed[0]['threads'], 1)
        self.assertEqual(observed[0]['audio']['channels'], 1)
        self.assertEqual(observed[0]['audio']['rate'], 16000)
        self.assertEqual(observed[0]['audio']['width'], 2)
        registry = Path(observed[0]['registry'])
        self.assertEqual(registry, self.app.speech._registry_path(ctx['session_id']))
        self.assertTrue(registry.is_file())

        # A second chunk in the same session uses the same session-only registry.
        second_id, _ = self.audio_capture(ctx, language='bn')
        second_job = self.wait_job(ctx, second_id)
        self.assertEqual(second_job['language_detected'], 'bn')
        self.assertEqual(Path(self.observed()[1]['registry']), registry)
        self.assertEqual(self.observed()[1]['language'], 'bn')
        self.assertEqual(len(self.observed()), 2)

        # Releasing the audio also releases its derived transcripts; the
        # original immutable media capture is untouched.
        self.command('send', submission_id=audio_id)
        self.assertEqual(self.command('receipt', submission_id=audio_id)['state'], 'pending')
        self.assertEqual(self.command('receipt', submission_id=transcript_id)['state'], 'pending')
        second_transcript = second_job['transcript_ids'][0]
        self.assertEqual(self.command('receipt', submission_id=second_transcript)['state'], 'draft')
        self.command('send', submission_id=second_id)
        self.assertEqual(self.command('receipt', submission_id=second_transcript)['state'], 'pending')
        self.assertEqual(self.command('receipt', submission_id=audio_id)['media_gateway'], 'pending')
        original_after = {item['submission_id']: item for item in self.command('history', **ctx)}[audio_id]
        after_data = dict(original_after['data'])
        after_data.pop('operator', None)
        self.assertEqual(after_data, req['data'])
        # Releasing makes the session record protected from discard.
        self.assertFalse(self.command('discard', **ctx)['discarded'])

    def test_close_removes_registry_after_jobs_finish_and_new_session_is_isolated(self):
        ctx = self.session()
        audio_id, _ = self.audio_capture(ctx)
        self.start_worker()
        job = self.wait_job(ctx, audio_id)
        registry = Path(self.observed()[0]['registry'])
        self.assertTrue(registry.is_file())
        self.command('close', **ctx)
        self.assertFalse(registry.exists())
        # A late query for jobs on the closed session remains readable.
        self.assertEqual(self.job_for(ctx, audio_id)['transcript_ids'], job['transcript_ids'])
        ctx2 = self.session()
        audio2, _ = self.audio_capture(ctx2)
        second = self.wait_job(ctx2, audio2)
        self.assertEqual(len(second['transcript_ids']), 1)
        self.assertEqual(len(self.observed()), 2)
        registry2 = Path(self.observed()[1]['registry'])
        self.assertNotEqual(registry, registry2)
        self.assertTrue(registry2.is_file())

    def test_no_speech_unclear_and_unsupported_audio_are_reported_without_transcript(self):
        ctx = self.session()
        self.set_behaviour({'mode': 'no_speech'})
        quiet, _ = self.audio_capture(ctx)
        self.start_worker()
        job = self.wait_job(ctx, quiet, statuses=('no_speech',))
        self.assertEqual(job['transcript_ids'], [])
        self.assertEqual(self.observed()[0]['language'], 'hi')
        # The original remains a draft capture and is still releasable.
        self.assertEqual(self.command('receipt', submission_id=quiet)['state'], 'draft')
        self.assertFalse(any(item['kind'] == 'transcript' for item in self.command('history', **ctx)))

        self.set_behaviour({'mode': 'speech_unclear'})
        unclear, _ = self.audio_capture(ctx, chunk_index=1)
        job = self.wait_job(ctx, unclear, statuses=('speech_unclear',))
        self.assertEqual(job['transcript_ids'], [])

        self.set_behaviour({})
        bad_key = uid()
        body = b'this is not a wav file'
        data = {
            'quality': 'Original audio', 'stream_id': uid(), 'chunk_index': 2,
            'language': 'hi', 'size': len(body),
            'sha256': hashlib.sha256(body).hexdigest(), 'content_type': 'audio/wav',
        }
        (self.media.directory / self.media.filename(bad_key, data)).write_bytes(body)
        req = dict(op='capture', id=bad_key, kind='audio', captured_at=utc_now(), data=data, **ctx)
        self.app.dispatch(req, 'wifi')
        job = self.wait_job(ctx, bad_key, statuses=('unsupported',))
        self.assertIn('Invalid WAV', job['detail'])
        # One prior valid job + the unclear job; the invalid file never reached the worker.
        self.assertEqual(len(self.observed()), 2)

    def test_error_and_crash_retry_to_bounded_error_and_worker_restarts(self):
        ctx = self.session()
        self.set_behaviour({'mode': 'error'})
        first, _ = self.audio_capture(ctx)
        self.start_worker()
        job = self.wait_job(ctx, first, statuses=('error',))
        self.assertEqual(job['attempts'], 2)
        self.assertIn('fixture inference error', job['detail'])
        self.assertEqual(len(self.observed()), 2)
        self.assertEqual(job['transcript_ids'], [])

        self.set_behaviour({'mode': 'crash'})
        second, _ = self.audio_capture(ctx, chunk_index=1)
        crash = self.wait_job(ctx, second, statuses=('error',), timeout=12)
        self.assertEqual(crash['attempts'], 2)
        self.assertIn('Speech worker exited', crash['detail'])

        # The next job starts a fresh worker and commits normally.
        self.set_behaviour({})
        third, _ = self.audio_capture(ctx, chunk_index=2)
        done = self.wait_job(ctx, third, statuses=('done',), timeout=8)
        self.assertEqual(done['attempts'], 1)
        self.assertEqual(len(done['transcript_ids']), 1)
        transcript_ids = [item['submission_id'] for item in self.command('history', **ctx)
                          if item['kind'] == 'transcript']
        self.assertEqual(transcript_ids, done['transcript_ids'])

    def test_timeout_kills_worker_and_is_bounded(self):
        ctx = self.session()
        self.app.speech.timeout = 0.3
        self.app.speech.max_attempts = 1
        self.set_behaviour({'mode': 'hang'})
        audio_id, _ = self.audio_capture(ctx)
        self.start_worker()
        job = self.wait_job(ctx, audio_id, statuses=('error',), timeout=6)
        self.assertEqual(job['attempts'], 1)
        self.assertIn('timed out', job['detail'])
        # A fresh worker can still process the next job after a timeout kill.
        self.set_behaviour({})
        second, _ = self.audio_capture(ctx, chunk_index=1)
        done = self.wait_job(ctx, second, statuses=('done',), timeout=8)
        self.assertEqual(len(done['transcript_ids']), 1)

    def test_startup_missing_runtime_is_a_permanent_job_error(self):
        ctx = self.session()
        (self.speech_root / 'speech_test.py').unlink()
        audio_id, _ = self.audio_capture(ctx)
        self.start_worker()
        job = self.wait_job(ctx, audio_id, statuses=('error',), timeout=8)
        self.assertIn('Speech runtime script is missing', job['detail'])
        self.assertEqual(job['transcript_ids'], [])
        self.assertEqual(job['attempts'], 1)

    def test_restart_recovers_running_job_and_does_not_duplicate_on_replay(self):
        ctx = self.session()
        audio_id, _ = self.audio_capture(ctx)
        # Simulate a power cut while the job was running in the previous process.
        self.app.db.execute(
            "UPDATE m1_speech SET status='running', attempts=1 WHERE id=?", (audio_id,))
        self.app.db.commit()
        self.stop_worker()
        self.app.store.db.close()
        self.app = None
        self.boot()
        self.assertEqual(self.job_for(ctx, audio_id)['status'], 'queued')
        self.assertEqual(self.job_for(ctx, audio_id)['attempts'], 0)
        self.start_worker()
        done = self.wait_job(ctx, audio_id, statuses=('done',))
        transcript_id = done['transcript_ids'][0]
        self.assertEqual(len(self.command('history', **ctx)), 2)
        # Restart again after completion: no duplicate capture/outbox row and no re-run.
        self.stop_worker()
        self.app.store.db.close()
        self.app = None
        self.boot()
        self.set_behaviour({})
        self.start_worker()
        time.sleep(0.3)
        self.assertEqual(self.job_for(ctx, audio_id)['status'], 'done')
        self.assertEqual(self.command('receipt', submission_id=transcript_id)['state'], 'draft')
        captures = self.app.db.execute(
            'SELECT COUNT(*) FROM m1_captures WHERE id=?', (transcript_id,)).fetchone()[0]
        self.assertEqual(captures, 1)
        self.assertEqual(len(self.observed()), 1)

    def test_discard_cancels_running_job_cleans_private_files_and_prevents_resurrection(self):
        ctx = self.session()
        self.app.speech.timeout = 5
        self.set_behaviour({'mode': 'slow', 'seconds': 30})
        audio_id, req = self.audio_capture(ctx)
        registry = self.app.speech._registry_path(ctx['session_id'])
        registry.write_text('[]', encoding='utf-8')
        media_path = self.media.directory / self.media.filename(audio_id, req['data'])
        self.assertTrue(media_path.is_file())
        self.start_worker()
        wait_until(lambda: (self.job_for(ctx, audio_id) or {}).get('status') == 'running', timeout=5)
        self.assertEqual(self.job_for(ctx, audio_id)['status'], 'running')
        self.assertTrue(wait_until(lambda: self.app.speech.summary()['active_job'] == audio_id))
        result = self.command('discard', **ctx)
        self.assertTrue(result['discarded'])
        self.assertFalse(media_path.exists())
        self.assertFalse(registry.exists())
        self.assertEqual(
            self.app.db.execute('SELECT COUNT(*) FROM m1_speech WHERE id=?', (audio_id,)).fetchone()[0], 0)
        self.assertEqual(
            self.app.db.execute('SELECT COUNT(*) FROM m1_captures WHERE session=?',
                                (ctx['session_id'],)).fetchone()[0], 0)
        self.assertTrue(wait_until(lambda: self.app.speech.summary()['active_job'] is None, timeout=5))
        with self.assertRaises(ValueError):
            self.command('history', **ctx)
        # The worker thread stays healthy and starts a fresh process for the next session.
        self.set_behaviour({})
        ctx2 = self.session()
        second, _ = self.audio_capture(ctx2)
        done = self.wait_job(ctx2, second, statuses=('done',), timeout=8)
        self.assertEqual(len(done['transcript_ids']), 1)
        self.assertNotIn(ctx['session_id'], json.dumps(self.command('history', **ctx2)))

    def test_forget_patient_cancels_jobs_and_removes_registry_but_keeps_committed_captures(self):
        ctx = self.session()
        first, _ = self.audio_capture(ctx)
        self.start_worker()
        done = self.wait_job(ctx, first)
        committed = done['transcript_ids'][0]
        registry = self.app.speech._registry_path(ctx['session_id'])
        self.assertTrue(registry.is_file())
        self.set_behaviour({'mode': 'slow', 'seconds': 30})
        pending, _ = self.audio_capture(ctx, chunk_index=1)
        wait_until(lambda: (self.job_for(ctx, pending) or {}).get('status') == 'running', timeout=5)
        self.app.radio.delete_patient(
            dict(patient_id=ctx['patient_id'], deleted_at=utc_now(), revision=1))
        self.assertFalse(registry.exists())
        self.assertEqual(
            self.app.db.execute('SELECT COUNT(*) FROM m1_speech WHERE patient=?',
                                (ctx['patient_id'],)).fetchone()[0], 0)
        self.assertIsNone(self.app.store.patient(ctx['patient_id']))
        self.assertIsNone(self.app.current())
        # Already committed clinical submissions stay in the immutable outbox.
        self.assertEqual(self.command('receipt', submission_id=committed)['state'], 'draft')
        self.assertTrue(wait_until(lambda: self.app.speech.summary()['active_job'] is None, timeout=5))
        # Cancelled running work must not create a transcript or recreate job rows.
        time.sleep(0.2)
        self.assertEqual(
            self.app.db.execute('SELECT COUNT(*) FROM m1_speech WHERE id=?', (pending,)).fetchone()[0], 0)
        self.assertEqual(
            self.app.db.execute("SELECT COUNT(*) FROM m1_captures WHERE kind='transcript'").fetchone()[0], 1)

    def test_queue_limit_marks_overflow_skipped_but_keeps_original_audio(self):
        self.app.speech.max_queue = 1
        ctx = self.session()
        first, _ = self.audio_capture(ctx, chunk_index=0)
        second, _ = self.audio_capture(ctx, chunk_index=1)
        self.assertEqual(self.job_for(ctx, first)['status'], 'queued')
        skipped = self.job_for(ctx, second)
        self.assertEqual(skipped['status'], 'skipped')
        self.assertIn('queue limit', skipped['detail'])
        self.assertEqual(self.command('receipt', submission_id=second)['state'], 'draft')
        self.app.speech.max_queue = 4
        self.start_worker()
        self.wait_job(ctx, first)
        self.assertEqual(self.job_for(ctx, second)['status'], 'skipped')
        self.assertEqual(len(self.observed()), 1)

    def test_sync_releases_derived_transcripts_with_source_drafts(self):
        ctx = self.session()
        audio_id, _ = self.audio_capture(ctx)
        self.start_worker()
        done = self.wait_job(ctx, audio_id)
        transcript_id = done['transcript_ids'][0]
        self.assertEqual(self.command('receipt', submission_id=transcript_id)['state'], 'draft')
        self.command('sync')
        self.assertEqual(self.command('receipt', submission_id=audio_id)['state'], 'pending')
        self.assertEqual(self.command('receipt', submission_id=transcript_id)['state'], 'pending')

    def test_closed_session_queued_job_finishes_clamped_and_prunes_its_registry(self):
        ctx = self.session()
        audio_id, req = self.audio_capture(ctx)
        self.command('close', **ctx)
        ended = self.app.db.execute(
            'SELECT ended FROM m1_sessions WHERE id=?', (ctx['session_id'],)).fetchone()[0]
        registry = self.app.speech._registry_path(ctx['session_id'])
        self.assertFalse(registry.exists())
        self.start_worker()
        done = self.wait_job(ctx, audio_id)
        transcript_id = done['transcript_ids'][0]
        record = self.command('read', submission_id=transcript_id)['record']
        data = record['reading']['module2']['data']
        self.assertEqual(date(data['ended_at']), date(ended))
        self.assertTrue(wait_until(lambda: not registry.exists()))
        self.assertEqual(
            self.command('receipt', submission_id=transcript_id)['state'], 'draft')

    def test_speech_can_be_disabled_without_changing_audio_capture_contract(self):
        self.stop_worker()
        self.app.store.db.close()
        self.app = None
        self.cfg['speech']['enabled'] = False
        self.boot()
        ctx = self.session()
        audio_id, _ = self.audio_capture(ctx)
        self.assertEqual(
            self.app.db.execute('SELECT COUNT(*) FROM m1_speech').fetchone()[0], 0)
        self.assertEqual(self.command('receipt', submission_id=audio_id)['state'], 'draft')
        self.assertFalse(self.speech_info(ctx)['summary']['enabled'])
        self.assertEqual(self.speech_info(ctx)['jobs'], [])
        self.assertIs(self.app.dispatch({'op': 'live'}, 'wifi')['speech']['enabled'], False)


if __name__ == '__main__':
    unittest.main()
