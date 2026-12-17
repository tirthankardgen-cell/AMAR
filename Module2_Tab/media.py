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
import zlib

from store import uid, now

ESP32_SOURCES = {"esp32", "esp32cam", "esp32-cam", "uart"}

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
        self.store.event(j["session"], "audio", data, j["at"], str(path), j["id"])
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
    ratios = ("4:3",)

    def __init__(self, store):
        self.store = store
        self.preview_process = None
        self.frame = None
        self.preview_error = ""
        self.guard = threading.Lock()
        self.generation = 0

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


class Esp32Camera:
    """Camera served by the Module 2 ESP32-CAM over the Pi GPIO UART.

    The tab sends one ASCII command per line and receives a CRC32-checked JPEG
    for every capture; the firmware is `Module2_Camera/firmware/AmarCam`. The
    CSI class above stays the default so an undamaged camera needs no change.
    """

    BAUD = 921600
    REPLY_TIMEOUT = 8.0
    HEADER_TIMEOUT = 4.0
    ATTEMPTS = 3
    THUMB_SIZE, THUMB_QUALITY, THUMB_INTERVAL = "qvga", 18, 0.30
    SIZES = {"high": ("qxga", 10), "normal": ("uxga", 14)}
    DIMENSIONS = {
        "qvga": (320, 240),
        "vga": (640, 480),
        "svga": (800, 600),
        "uxga": (1600, 1200),
        "qxga": (2048, 1536),
    }
    MAX_IMAGE = 4 * 1024 * 1024
    REPLY_TOKENS = ("PONG", "INFO", "IMG", "ERR", "LAMP", "RESETTING")
    supports_lamp = True
    # Every firmware frame size (qvga through qxga) is a 4:3 sensor frame.
    ratios = ("4:3",)

    def __init__(self, store, device="/dev/serial0", baud=None):
        self.store = store
        self.device = device
        self.baud = int(baud or self.BAUD)
        self.frame = None
        self.preview_error = ""
        self.generation = 0
        self.lamp_on = False
        self.guard = threading.Lock()
        self.link_guard = threading.Lock()
        self.bus = threading.Lock()
        self.port = None

    # -- transport ---------------------------------------------------------
    def _link(self):
        with self.link_guard:
            if self.port is not None:
                return self.port
            try:
                import serial
            except ImportError as exc:
                raise OSError("pyserial is not installed") from exc
            try:
                port = serial.Serial(
                    self.device,
                    self.baud,
                    timeout=0.2,
                    write_timeout=3,
                    dsrdtr=False,
                    rtscts=False,
                )
            except (OSError, ValueError) as exc:
                raise OSError(
                    f"ESP32 camera is not answering on {self.device}"
                ) from exc
            # On the Pi the link is the GPIO UART, which carries no reset line.
            # A USB bridge does assert DTR/RTS, so release them when present.
            try:
                port.dtr = False
                port.rts = False
            except (OSError, ValueError):
                pass
            port.reset_input_buffer()
            self.port = port
            return port

    def close(self):
        if self.lamp_on:
            try:
                self.lamp(False)
            except OSError:
                pass
        with self.link_guard:
            port, self.port = self.port, None
        if port is not None:
            try:
                port.close()
            except OSError:
                pass

    def _line(self, port, deadline):
        text = bytearray()
        while time.monotonic() < deadline:
            chunk = port.read(1)
            if not chunk:
                continue
            if chunk == b"\n":
                return bytes(text).rstrip(b"\r").decode("ascii", "replace").strip()
            text.extend(chunk)
            if len(text) > 200:
                return ""
        raise OSError("ESP32 camera timed out")

    def _start(self, command, deadline):
        port = self._link()
        port.reset_input_buffer()
        port.write(command.encode() + b"\n")
        port.flush()
        return port

    def _reply(self, port, deadline):
        while time.monotonic() < deadline:
            line = self._line(port, deadline)
            if not line:
                continue
            # Boot ROM output shares the wire; start at the real reply token.
            for token in self.REPLY_TOKENS:
                index = line.find(token)
                if index >= 0:
                    return line[index:]
        raise OSError("ESP32 camera timed out")

    def _ask(self, command, attempts=None):
        """Send a command and return its reply line.

        The command is resent on the same open link rather than reopening it:
        a USB bridge resets the board when the port opens, so a single send can
        race the boot.
        """
        last = None
        for _ in range(attempts or self.ATTEMPTS):
            deadline = time.monotonic() + self.HEADER_TIMEOUT
            try:
                return self._reply(self._start(command, deadline), deadline)
            except OSError as exc:
                last = exc
                time.sleep(0.7)
        raise last

    def ping(self):
        line = self._ask("PING")
        if not line.startswith("PONG"):
            raise OSError(f"ESP32 camera rejected the handshake: {line}")
        return line.split()[1] if len(line.split()) > 1 else ""

    def info(self):
        line = self._ask("INFO")
        if not line.startswith("INFO"):
            raise OSError(f"ESP32 camera rejected the status request: {line}")
        return dict(part.split("=", 1) for part in line.split()[1:] if "=" in part)

    def lamp(self, on=True):
        """Turn the board's flash LED on or off. Returns the new state."""
        with self.bus:
            line = self._ask("LAMP 1" if on else "LAMP 0", attempts=2)
        if not line.startswith("LAMP"):
            raise OSError(f"ESP32 camera rejected the flash request: {line}")
        self.lamp_on = line.split()[1:2] == ["1"]
        if self.lamp_on != bool(on):
            raise OSError("ESP32 camera did not change its flash")
        return self.lamp_on

    def lamp_off(self):
        """Release the flash from another thread without blocking the screen."""

        def work():
            try:
                self.lamp(False)
            except OSError:
                self.lamp_on = False

        threading.Thread(target=work, daemon=True).start()

    def capture(self, size, quality):
        """Request one JPEG. Returns (bytes, width, height) or raises OSError."""
        line = self._ask(f"CAP {size} {quality}", attempts=2)
        if not line.startswith("IMG"):
            raise OSError(f"ESP32 camera refused the capture: {line}")
        try:
            _, length, width, height, crc = line.split()
            length, width, height = int(length), int(width), int(height)
            expected = int(crc, 16)
        except (TypeError, ValueError) as exc:
            raise OSError("ESP32 camera sent a malformed header") from exc
        if not 0 < length <= self.MAX_IMAGE:
            raise OSError("ESP32 camera sent an invalid image length")
        port = self._link()
        # 921600 baud is roughly 92 kB/s; allow four times the nominal time.
        deadline = time.monotonic() + max(self.REPLY_TIMEOUT, length / 20000)
        data = bytearray()
        while len(data) < length:
            chunk = port.read(length - len(data))
            if chunk:
                data.extend(chunk)
            elif time.monotonic() > deadline:
                raise OSError("ESP32 camera stopped part way through an image")
        data = bytes(data)
        if zlib.crc32(data) & 0xFFFFFFFF != expected:
            raise OSError("ESP32 camera sent a corrupt image")
        if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
            raise OSError("ESP32 camera sent an incomplete image")
        return data, width, height

    # -- camera interface used by the encounter screens --------------------
    def stop(self):
        with self.guard:
            self.generation += 1
            self.frame = None

    def preview(self):
        self.stop()
        self.preview_error = ""
        generation = self.generation

        def produce():
            try:
                while True:
                    with self.guard:
                        if self.generation != generation:
                            return
                    with self.bus:
                        with self.guard:
                            if self.generation != generation:
                                return
                        data, _, _ = self.capture(
                            self.THUMB_SIZE, self.THUMB_QUALITY
                        )
                    with self.guard:
                        if self.generation != generation:
                            return
                        self.frame = data
                        self.preview_error = ""
                    time.sleep(self.THUMB_INTERVAL)
            except OSError:
                with self.guard:
                    if self.generation == generation:
                        self.frame = None
                        self.preview_error = (
                            "Camera unavailable. Check the connection and retry."
                        )

        threading.Thread(target=produce, daemon=True).start()

    def still(self, quality, generation=None):
        if generation is None:
            self.stop()
            generation = self.generation
        self.store.space(4 * 1024 * 1024)
        key = uid()
        path = self.store.media / (key + ".jpg")
        stamp = now()
        size, esp_quality = self.SIZES["high" if quality >= 88 else "normal"]
        try:
            for attempt in range(2):
                with self.guard:
                    if self.generation != generation:
                        raise OSError("Camera capture canceled")
                try:
                    with self.bus:
                        with self.guard:
                            if self.generation != generation:
                                raise OSError("Camera capture canceled")
                        data, width, height = self.capture(size, esp_quality)
                    if (width, height) == self.DIMENSIONS[size]:
                        break
                    # A frame queued before the resolution change can arrive
                    # at the old geometry.
                    if attempt:
                        raise OSError("ESP32 camera sent the wrong resolution")
                    time.sleep(0.3)
                except OSError:
                    if attempt:
                        raise
                    time.sleep(0.3)
            path.write_bytes(data)
            with path.open("rb+") as image:
                os.fsync(image.fileno())
            return dict(id=key, path=str(path), at=stamp)
        except BaseException:
            path.unlink(missing_ok=True)
            raise


def make_camera(store, config=None):
    """Return the camera backend selected by the tab's `device.json`."""
    config = config or {}
    source = str(config.get("camera_source") or "csi").strip().lower()
    if source in ESP32_SOURCES:
        return Esp32Camera(
            store,
            config.get("camera_device") or "/dev/serial0",
            config.get("camera_baud"),
        )
    return Camera(store)
