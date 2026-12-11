"""Explicit, session-owned peripheral captures. Original files stay private on the tab."""

import logging
import os
from pathlib import Path
import select
import subprocess
import threading
import time
import wave

from store import uid, now


class Audio:
    RATE, CHANNELS = 16000, 2

    def __init__(self, store, device):
        self.store, self.device = store, device
        self.thread, self.proc = None, None
        self.stopping = threading.Event()
        self.state, self.error, self.started = "off", "", 0
        self.recorded_seconds = 0
        self.stream, self.session, self.index = None, None, 0

    def recover(self):
        journal = self.store.get("audio_chunk")
        if not journal:
            return
        # A pending discard owns the journal until the main unit acknowledges it.
        if self.store.rows("SELECT id FROM sessions WHERE id=? AND phase='deleting'", (journal["session"],)):
            return
        path = Path(journal["path"])
        if self.store.rows("SELECT id FROM events WHERE id=?", (journal["id"],)):
            self.store.put("audio_chunk", None)
            return
        if path.is_file() and path.stat().st_size > 44:
            self._commit(journal, interrupted=True)
        else:
            self.store.put("audio_chunk", None)
        self.error = "Recording was interrupted. Review the saved audio and restart recording if needed."

    def _commit(self, j, interrupted=False):
        path = Path(j["path"])
        with wave.open(str(path), "rb") as w:
            duration = round(w.getnframes() / w.getframerate(), 3)
        data = dict(
            quality="Interrupted audio" if interrupted else "Original audio",
            duration_s=duration,
            stream_id=j["stream"],
            chunk_index=j["index"],
            language=j["language"],
            gap_before=j["gap"],
            interrupted=interrupted,
            sample_rate_hz=self.RATE,
            channels=self.CHANNELS,
            transcription_status="Queued for offline processing",
            **self.store.file_meta(path, "audio/wav"),
        )
        self.store.event(j["session"], "audio", data, j["at"], str(path), j["id"])
        self.store.put("audio_chunk", None)

    def start(self, session, language, consent):
        if not consent or not session or session["phase"] != "active":
            raise ValueError(
                "Recording requires consent and an active patient encounter."
            )
        if self.thread and self.thread.is_alive():
            return
        self.store.space(2 * 1024 * 1024)
        resume = self.state == "paused" and self.session == session["id"]
        if not resume:
            self.stream, self.index = uid(), 0
            self.recorded_seconds = 0
        self.session, self.started, self.error = session["id"], time.monotonic(), ""
        self.stopping.clear()
        self.proc = subprocess.Popen(
            [
                "arecord",
                "-q",
                "-D",
                self.device,
                "-t",
                "raw",
                "-f",
                "S16_LE",
                "-r",
                str(self.RATE),
                "-c",
                str(self.CHANNELS),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
        self.state = "recording"
        self.thread = threading.Thread(
            target=self._read, args=(self.proc, language, resume), daemon=True
        )
        self.thread.start()

    def _read(self, proc, language, resume):
        try:
            while not self.stopping.is_set():
                self.store.space(1024 * 1024)
                first = proc.stdout.read(4096)
                if not first:
                    if not self.stopping.is_set():
                        raise OSError(
                            "Microphone stopped. Reconnect it and start recording again."
                        )
                    break
                key = uid()
                path = self.store.media / (key + ".wav")
                j = dict(
                    id=key,
                    path=str(path),
                    at=now(),
                    session=self.session,
                    stream=self.stream,
                    index=self.index,
                    language=language,
                    gap=resume,
                )
                self.store.put("audio_chunk", j)
                with wave.open(str(path), "wb") as wav:
                    wav.setparams(
                        (self.CHANNELS, 2, self.RATE, 0, "NONE", "not compressed")
                    )
                    chunk = first
                    while chunk:
                        wav.writeframes(chunk[: len(chunk) // 4 * 4])
                        if wav.tell() >= self.RATE * 10 or self.stopping.is_set():
                            break
                        chunk = proc.stdout.read(4096)
                with path.open("rb") as recorded:
                    os.fsync(recorded.fileno())
                self._commit(j)
                self.index += 1
                resume = False
        except (OSError, ValueError, wave.Error) as exc:
            logging.warning("Audio capture interrupted (%s)", type(exc).__name__)
            self.error = (
                "Microphone or storage unavailable. Review the encounter and retry."
            )
            self.state = "off"
        finally:
            proc.stdout.close()
            if proc.poll() is None:
                proc.terminate()
            try:
                proc.wait(3)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            if self.state == "recording":
                self.state = "off"

    def stop(self, pause=False):
        if self.state == "recording":
            self.recorded_seconds += time.monotonic() - self.started
        self.state = "paused" if pause else "off"
        self.stopping.set()
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()

    @property
    def elapsed(self):
        return self.recorded_seconds + (
            time.monotonic() - self.started if self.state == "recording" else 0
        )

    @property
    def flushing(self):
        return bool(self.thread and self.thread.is_alive())


class Camera:
    FRAME_TIMEOUT = 8.0

    def __init__(self, store):
        self.store = store
        self.preview_process = None
        self.frame = None
        self.preview_error = ""
        self.guard = threading.Lock()
        self.generation = 0

    def stop(self):
        with self.guard:
            self.generation += 1
            proc, self.preview_process, self.frame = self.preview_process, None, None
            if proc and proc.poll() is None:
                proc.terminate()

    def preview(self):
        self.stop()
        self.preview_error = ""
        generation = self.generation

        def produce():
            try:
                cmd = [
                    "rpicam-vid",
                    "-n",
                    "-t",
                    "0",
                    "--codec",
                    "mjpeg",
                    "--width",
                    "480",
                    "--height",
                    "320",
                    "--framerate",
                    "4",
                    "-o",
                    "-",
                ]
                with subprocess.Popen(
                    cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
                ) as proc:
                    try:
                        with self.guard:
                            if self.generation != generation:
                                return
                            self.preview_process = proc
                        self._read_preview(proc.stdout, generation)
                    finally:
                        if proc.poll() is None:
                            proc.terminate()
                            try:
                                proc.wait(timeout=1)
                            except subprocess.TimeoutExpired:
                                proc.kill()
            except OSError:
                pass
            with self.guard:
                if self.generation == generation:
                    self.preview_process = self.frame = None
                    self.preview_error = (
                        "Camera unavailable. Check the connection and retry."
                    )

        threading.Thread(target=produce, daemon=True).start()

    def _read_preview(self, stream, generation):
        # A detected sensor can leave rpicam-vid alive but deliver no CSI frames.
        deadline = time.monotonic() + self.FRAME_TIMEOUT
        buf = bytearray()
        while self.generation == generation:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return
            if not select.select([stream], [], [], min(0.5, remaining))[0]:
                continue
            block = stream.read1(8192)
            if not block:
                return
            buf.extend(block)
            while (end := buf.find(b"\xff\xd9")) >= 0:
                begin = buf.find(b"\xff\xd8", 0, end)
                if begin >= 0:
                    with self.guard:
                        if self.generation != generation:
                            return
                        self.frame = bytes(buf[begin : end + 2])
                    deadline = time.monotonic() + self.FRAME_TIMEOUT
                del buf[: end + 2]
            if len(buf) > 1024 * 1024:
                buf.clear()

    def still(self, quality, generation=None):
        if generation is None:
            self.stop()
            generation = self.generation
        self.store.space(4 * 1024 * 1024)
        key = uid()
        path = self.store.media / (key + ".jpg")
        stamp = now()
        try:
            for attempt in range(2):
                if self.generation != generation:
                    raise OSError("Camera capture canceled")
                p = subprocess.run(
                    [
                        "rpicam-still",
                        "-n",
                        "-t",
                        "600",
                        "--width",
                        "1600",
                        "--height",
                        "1200",
                        "--quality",
                        str(quality),
                        "-o",
                        str(path),
                    ],
                    timeout=12,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                if p.returncode == 0 and path.exists() and path.stat().st_size > 0:
                    with path.open("rb") as image:
                        os.fsync(image.fileno())
                    return dict(id=key, path=str(path), at=stamp)
                time.sleep(0.25)
            raise OSError("Camera unavailable")
        except subprocess.TimeoutExpired as exc:
            path.unlink(missing_ok=True)
            raise OSError("Camera unavailable") from exc
        except BaseException:
            path.unlink(missing_ok=True)
            raise
