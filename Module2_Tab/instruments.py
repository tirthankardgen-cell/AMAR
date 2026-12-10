"""Display capabilities and quality checks. All results require a fresh source observation."""

from collections import deque
from datetime import datetime, timezone
import math
from pathlib import Path
import shutil
import subprocess
import threading
import time

from store import now

# key: title, unit, source, operator instruction, permitted spread during stability window
TESTS = {
    "hr": (
        "Optical heart rate",
        "bpm",
        "MAX30102",
        "Rest one finger on the optical window. Keep the hand still.",
        5,
    ),
    "spo2": (
        "Estimated SpO₂",
        "%",
        "MAX30102",
        "Cover the optical window with one finger. Stay still without pressing.",
        2,
    ),
    "temp": (
        "Infrared surface temperature",
        "°C",
        "MLX90614",
        "Aim at the skin from the calibrated working distance. Keep the sensor steady.",
        0.5,
    ),
    "ecg": (
        "ECG-derived rate",
        "bpm",
        "Isolated Nano ECG",
        "Follow the RA, LA and RL lead labels on the approved isolated harness.",
        5,
    ),
    "bp": (
        "Blood pressure",
        "mmHg",
        "Validated cuff",
        "Fit the approved cuff to the bare upper arm and support it at heart level.",
        5,
    ),
    "weight": (
        "Weight",
        "kg",
        "Module 3 load cells",
        "Place the calibrated platform on level ground. Stand still in the centre.",
        0.2,
    ),
    "height": (
        "Height",
        "cm",
        "Module 3 height station",
        "Stand upright under the calibrated height sensor and look ahead.",
        0.5,
    ),
}
GATES = {
    "ecg": "ECG isolation approval required",
    "bp": "Validated cuff interface unavailable",
    "weight": "Scale calibration and platform approval required",
    "height": "Height geometry approval required",
}


def age(stamp):
    if not stamp:
        return float("inf")
    try:
        return (
            datetime.now(timezone.utc) - datetime.fromisoformat(stamp)
        ).total_seconds()
    except (ValueError, TypeError):
        return float("inf")


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def output(args):
    try:
        return subprocess.run(
            args, capture_output=True, text=True, timeout=5, check=False
        ).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


class Hardware:
    def __init__(self):
        self.local, self.ir = {}, {}
        self.stop = threading.Event()

    def poll(self):
        cycle = 0
        while not self.stop.is_set():
            if cycle % 15 == 0:
                audio = output(["arecord", "-l"])
                cameras = output(["rpicam-hello", "--list-cameras"])
                self.local = dict(
                    mic=any(x.startswith("card ") for x in audio.splitlines()),
                    camera=any(
                        x.strip()[:1].isdigit() and ":" in x
                        for x in cameras.splitlines()
                    ),
                    storage=shutil.disk_usage(Path.home()).free,
                    timezone=time.strftime("%Z"),
                )
                cpu = Path("/sys/class/thermal/thermal_zone0/temp")
                if cpu.exists():
                    try:
                        self.local["tab_cpu_c"] = int(cpu.read_text()) / 1000
                    except (OSError, ValueError):
                        pass
            try:
                from smbus import SMBus

                bus = SMBus(1)
                try:
                    raw = bus.read_word_data(0x5A, 0x07)
                    if raw in (0, 65535) or raw & 0x8000:
                        raise ValueError("Invalid IR sample")
                    self.ir = dict(
                        value=round(raw * 0.02 - 273.15, 2),
                        captured_at=now(),
                        quality="good",
                    )
                finally:
                    bus.close()
            except (OSError, ImportError, ValueError):
                self.ir = {}
            try:
                from smbus import SMBus

                bus = SMBus(1)
                try:
                    raw = bus.read_word_data(0x40, 2)
                    value = (((raw & 255) << 8) | (raw >> 8)) >> 3
                    self.local["battery_v"] = round(value * 0.004, 3) if value else None
                finally:
                    bus.close()
            except (OSError, ImportError):
                self.local["battery_v"] = None
            cycle += 1
            self.stop.wait(0.7)


class Guide:
    def __init__(self, key, approval):
        self.key, self.approval = key, approval
        self.samples = deque(maxlen=24)
        self.latest = None

    def reset(self):
        self.samples.clear()
        self.latest = None

    def sample(self, session, live, connected, ir):
        key = self.key
        if key == "bp" or key in GATES and not self.approval.get(key):
            self.reset()
            return GATES[key], None
        reading = live.get("reading") or {}
        group, wave = {}, None
        if key == "temp":
            val, stamp, quality = (
                ir.get("value"),
                ir.get("captured_at"),
                ir.get("quality"),
            )
            if val is None:
                self.reset()
                return "Surface sensor unavailable", None
        else:
            if (
                not connected
                or (live.get("session") or {}).get("session_id") != session["id"]
                or (live.get("session") or {}).get("patient_id") != session["patient"]
            ):
                self.reset()
                return "Waiting for the main unit and matching session", None
            if key in ("weight", "height"):
                group = reading.get("module3", {}).get(key, {})
                val, stamp, quality = (
                    group.get("value"),
                    group.get("observed_at"),
                    group.get("status"),
                )
                if quality != "ready" or group.get("unit") != (
                    "kg" if key == "weight" else "mm"
                ):
                    val = None
                elif key == "height" and finite(val):
                    val /= 10
            else:
                src = "ecg" if key == "ecg" else "pulse"
                group = reading.get("sensors", {}).get(src, {})
                values = group.get("values", {})
                val = values.get("spo2_percent" if key == "spo2" else "heart_rate_bpm")
                quality, stamp = group.get("status"), group.get("captured_at")
                wave = reading.get("waveforms", {}).get(src)
                if (values.get("quality_percent") or 0) < (50 if key == "ecg" else 70):
                    val = None
                if key == "ecg" and (not wave or len(wave.get("values", [])) < 4):
                    val = None
        if (
            not finite(val)
            or not -2 <= age(stamp) <= 3
            or age(stamp) > age(session["started"])
            or (key == "spo2" and not 0 < val <= 100)
            or (key != "temp" and val <= 0)
        ):
            self.reset()
            return (
                quality or "No fresh sample"
            ) if val is None else "Stale or invalid sample", None
        if not self.samples or self.samples[-1][0] != stamp:
            if self.samples and (
                stamp < self.samples[-1][0]
                or age(self.samples[-1][0]) - age(stamp) > 2.2
            ):
                self.reset()
            self.samples.append((stamp, val))
        while len(self.samples) > 1 and age(self.samples[0][0]) - age(stamp) > 4.5:
            self.samples.popleft()
        if (
            max(v for _, v in self.samples) - min(v for _, v in self.samples)
            > TESTS[key][4]
        ):
            self.samples.clear()
            self.samples.append((stamp, val))
        result = dict(
            test=key,
            value=val,
            unit=TESTS[key][1],
            source=TESTS[key][2],
            captured_at=stamp,
            quality=quality or "good",
            age_seconds=round(age(stamp), 2),
        )
        if wave and wave.get("values"):
            pairs = list(zip(wave["time_offset_ms"], wave["values"]))
            # Keep real points and their original time offsets. Preserve discontinuities.
            stride = max(1, math.ceil(len(pairs) / 180))
            result["waveform"] = dict(
                unit=wave["unit"],
                samples=pairs[::stride],
                source_points=len(pairs),
                missing_frames=reading.get("module1", {}).get("ecg_missing_frames")
                if key == "ecg"
                else None,
            )
        if group.get("device_ms") is not None:
            result["device_ms"] = group["device_ms"]
        stable = len(self.samples) >= 3 and age(self.samples[0][0]) - age(stamp) >= 3
        self.latest = result if stable else None
        return ("Reading stable" if stable else "Acquiring · keep still"), result
