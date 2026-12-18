"""Explicit, session-owned peripheral captures. Original files stay private on the tab."""

import array
import logging
import os
from pathlib import Path
import re
import struct
import select
import subprocess
import sys
import threading
import time
import wave

from store import uid, now

CARD_LINE = re.compile(r"card (\d+): [^\[]*\[([^\]]+)\], device (\d+):")


def camera_permission_state(policy, record):
    """Resolve the app camera-access state: granted, denied or required.

    `policy` is the site/device setting (`granted`, `denied` or empty) and
    `record` is the persisted response from an operator request. Reading this
    state never asks the platform for permission and never touches subject
    consent.
    """
    policy = str(policy or "").strip().lower()
    if policy == "denied":
        return "denied"
    if isinstance(record, dict) and record.get("status") in ("granted", "denied"):
        return record["status"]
    if policy == "granted":
        return "granted"
    return "required"


def camera_permission_result(policy):
    """Return the platform's answer to an explicit camera-access request."""
    return "denied" if str(policy or "").strip().lower() == "denied" else "granted"


def capture_cards(text):
    """Capture cards reported by `arecord -l`, in kernel order."""
    return [
        dict(card=int(m.group(1)), id=m.group(2).strip(), device=int(m.group(3)))
        for m in (CARD_LINE.match(line) for line in text.splitlines())
        if m
    ]


def capture_device(configured="default", cards=None):
    """Resolve a recordable device even when the I2S card is not the default.

    The tab's INMP441 pair arrives as a `googlevoicehat-soundcard` capture card.
    `plughw` lets ALSA resample its native 48 kHz to the 16 kHz encounter rate.
    """
    if configured and str(configured).strip().lower() not in ("", "default"):
        return str(configured).strip()
    if cards is None:
        try:
            text = subprocess.run(
                ["arecord", "-l"], capture_output=True, text=True, timeout=5, check=False
            ).stdout
        except (OSError, subprocess.TimeoutExpired):
            return "default"
        cards = capture_cards(text)
    if not cards:
        return "default"
    preferred = next(
        (
            c
            for c in cards
            if any(
                k in c["id"].lower()
                for k in ("voicehat", "googlevoice", "i2s", "adau", "mic")
            )
        ),
        cards[0],
    )
    return f"plughw:{preferred['card']},{preferred['device']}"


def record(device, seconds, rate=16000, channels=2):
    """Capture raw PCM from ALSA, preferring the I2S native 32-bit frames.

    The adau7002 capture card delivers 24-bit samples left-justified in a
    32-bit slot. Asking ALSA for S16_LE on that hardware interleaves the two
    halves of every word, which reads back as clipped noise, so the native
    format is requested first and narrowed in software.
    """
    for fmt, width in (("S32_LE", 4), ("S16_LE", 2)):
        proc = subprocess.run(
            [
                "arecord", "-q", "-D", device, "-t", "raw", "-f", fmt,
                "-r", str(rate), "-c", str(channels),
                "-d", str(max(1, round(seconds))),
            ],
            capture_output=True,
            timeout=seconds + 8,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout:
            return proc.stdout, width
    raise OSError("The microphones did not return a sample. Check the I2S wiring.")


def pcm16(data, width):
    """Reduce native PCM to signed 16-bit little-endian samples."""
    data = data[: len(data) // width * width]
    if width == 2:
        return data
    values = array.array("i")
    values.frombytes(data)
    if sys.byteorder == "big":
        values.byteswap()
    # A 24-bit sample in a 32-bit slot sits in the high three bytes.
    narrowed = array.array("h", (v >> 16 for v in values))
    if sys.byteorder == "big":
        narrowed.byteswap()
    return narrowed.tobytes()


def mic_test(device, seconds=1.5, rate=16000, channels=2):
    """Record a short sample and report a peak and RMS level for each channel."""
    device = capture_device(device)
    data, width = record(device, seconds, rate, channels)
    scale = 2 ** (width * 8 - 1)
    values = struct.unpack(
        f"<{len(data) // width}{'i' if width == 4 else 'h'}", data
    )
    levels = []
    for index in range(channels):
        channel = values[index::channels]
        if not channel:
            levels.append(dict(peak=0, rms=0))
            continue
        peak = max(abs(v) for v in channel) / scale
        rms = (sum(v * v for v in channel) / len(channel)) ** 0.5 / scale
        levels.append(dict(peak=round(peak, 3), rms=round(rms, 3)))
    return dict(device=device, seconds=seconds, channels=channels, levels=levels)


class Audio:
    RATE, CHANNELS = 16000, 2

    def __init__(self, store, device):
        self.store, self.device = store, device
        self.thread, self.proc = None, None
        self.stopping = threading.Event()
        self.state, self.error, self.started = "off", "", 0
        self.recorded_seconds = 0
        self.stream, self.session, self.index = None, None, 0
        self.device_used = None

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
        journal = self.store.get("audio_chunk")
        if journal and journal.get("id") == j["id"]:
            j = dict(
                j,
                at=journal.get("at", j["at"]),
                clock_ms=journal.get("clock_ms", j.get("clock_ms")),
            )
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
            device=getattr(self, "device_used", None),
            transcription_status="Queued for offline processing",
            **self.store.file_meta(path, "audio/wav"),
        )
        self.store.event(
            j["session"],
            "audio",
            data,
            j["at"],
            str(path),
            j["id"],
            clock_ms=j.get("clock_ms"),
        )
        self.store.put("audio_chunk", None)

    def start(self, session, language, consent):
        if not consent or not session or session["phase"] != "active":
            raise ValueError(
                "Recording requires consent and an active patient encounter."
            )
        if self.thread and self.thread.is_alive():
            if self.state == "recording":
                return
            # A quick Pause then Resume can arrive while the previous chunk is
            # still being written. Let that flush finish before resuming so the
            # press is honoured instead of silently ignored.
            self.thread.join(timeout=5)
            if self.thread.is_alive():
                raise ValueError(
                    "The previous recording is still saving. Try again in a moment."
                )
        self.store.space(2 * 1024 * 1024)
        resume = self.state == "paused" and self.session == session["id"]
        if not resume:
            self.stream, self.index = uid(), 0
            self.recorded_seconds = 0
        self.session, self.started, self.error = session["id"], time.monotonic(), ""
        self.stopping.clear()
        self.device_used = capture_device(self.device)
        self.proc = subprocess.Popen(
            [
                "arecord",
                "-q",
                "-D",
                self.device_used,
                "-t",
                "raw",
                "-f",
                "S32_LE",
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
        residue = b""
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
                    at=self.store.now(),
                    clock_ms=self.store.clock_ms(),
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
                        block = residue + chunk
                        usable = len(block) // 4 * 4
                        residue = block[usable:]
                        wav.writeframes(pcm16(block[:usable], 4))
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
    supports_lamp = False
    # rpicam previews at 480x320 and saves 1600x1200 originals (4:3).
    # Preview runs at 10 fps so the live view is smooth; saved originals keep
    # their 1600x1200 resolution and the operator-selected quality.
    PREVIEW_FPS = 10
    PREVIEW_QUALITY = 75
    ROTATION = 180
    ratios = ("4:3",)

    def __init__(self, store):
        self.store = store
        self.preview_process = None
        self.frame = None
        self.preview_error = ""
        self.guard = threading.Lock()
        self.generation = 0
        self.capture_clocks = {}

    def clock_for(self, key):
        return self.capture_clocks.pop(key, None)

    def lamp(self, on=True):
        raise OSError("This camera has no flash")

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
                    str(self.PREVIEW_FPS),
                    "--quality",
                    str(self.PREVIEW_QUALITY),
                    "--rotation",
                    str(self.ROTATION),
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
        clock = getattr(self.store, "now", now)
        stamp = clock()
        clock_ms = getattr(self.store, "clock_ms", lambda: 0)()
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
                        "--rotation",
                        str(self.ROTATION),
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
                    with path.open("rb+") as image:
                        os.fsync(image.fileno())
                    self.capture_clocks[key] = clock_ms
                    return dict(id=key, path=str(path), at=stamp)
                time.sleep(0.25)
            raise OSError("Camera unavailable")
        except subprocess.TimeoutExpired as exc:
            path.unlink(missing_ok=True)
            raise OSError("Camera unavailable") from exc
        except BaseException:
            path.unlink(missing_ok=True)
            raise


def make_camera(store, config=None):
    """Return the Raspberry Pi CSI camera backend.

    Legacy `camera_source`/`camera_device`/`camera_baud` keys in `device.json`
    are ignored; the tab now always uses the Pi Camera Module and `rpicam`.
    """
    return Camera(store)
