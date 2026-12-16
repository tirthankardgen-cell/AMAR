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
from media import ESP32_SOURCES

# Camera sources served over the tab's GPIO UART by `Module2_Camera`.

# Aiming laser: BCM GPIO23 / physical pin 16, low-side NPN switch.
AIM_GPIO = 23

# Buzzer: BCM GPIO17 / physical pin 11, BC547 low-side switch.
BUZZER_GPIO = 17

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
        "Body temperature",
        "°C",
        "MLX90614 thermometer",
        "Hold the thermometer at the calibrated distance and keep the sensor steady.",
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

# Why the Module 3 station cannot supply a measurement yet. The operator clears
# these states from Device & Settings; see `page_scale`.
STATION_STATES = {
    "no_data": "Weight station has no fresh sensor sample",
    "collecting": "Weight station is starting up",
    "invalid": "Weight station reports an invalid sample",
    "needs_tare": "Tare the empty platform in Device & Settings",
    "needs_calibration": "Calibrate the platform with a known weight",
    "needs_mount": "Set the height reference in Device & Settings",
    "waiting_for_station": "Weight and height station is not connected",
    "waiting_for_fresh_sample": "Waiting for a fresh weight-station sample",
}


def age(stamp, at=None):
    """Seconds since `stamp`, optionally measured from a supplied reference.

    Sensor timestamps are written by Module 1 while the tab keeps its own
    clock, so a freshness check must measure from when the poll was received
    rather than from the tab's wall clock.
    """
    if not stamp:
        return float("inf")
    try:
        reference = (
            datetime.fromisoformat(at)
            if isinstance(at, str)
            else at or datetime.now(timezone.utc)
        )
        return (reference - datetime.fromisoformat(stamp)).total_seconds()
    except (ValueError, TypeError):
        return float("inf")


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def celsius_to_fahrenheit(value):
    """Convert a stored Celsius reading for display only.

    The wire protocol, the device database, the gateway and Firestore keep
    ``object_c`` in Celsius; only the operator-facing text uses Fahrenheit.
    """
    return None if value is None else value * 9 / 5 + 32


def display_unit(key, unit):
    """Unit shown next to a reading; body temperature is shown in Fahrenheit."""
    if key == "temp" and unit in ("°C", "degC", "C"):
        return "°F"
    return unit


def unrecorded_reading(latest, recorded_at):
    """Return the stable reading that has not been stored yet, if any.

    Acquisition pages call this on every refresh so a reading is recorded once
    as soon as it stabilises. The Save Reading button shares the same guard, so
    a reading cannot be stored twice.
    """
    return latest if latest and latest.get("captured_at") != recorded_at else None


def measurement_text(key, value, unit):
    """Format a reading for the operator. Heights also carry imperial units."""
    if not isinstance(value, (int, float)):
        return "—"
    if key == "temp" and unit in ("°C", "degC", "C"):
        return f"{celsius_to_fahrenheit(value):.1f} °F"
    if key == "height":
        if unit not in ("cm", "mm"):
            return f"{value:g} {unit}"
        cm = value / 10 if unit == "mm" else value
        inches = cm / 2.54
        feet = int(inches // 12)
        return (
            f"{cm:.1f} cm  ·  {inches:.1f} in  ·  "
            f"{feet} ft {inches - feet * 12:.1f} in"
        )
    return f"{value:g} {unit}"


def output(args):
    try:
        return subprocess.run(
            args, capture_output=True, text=True, timeout=5, check=False
        ).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


class Aim:
    """The aiming laser on GPIO23, held off unless a measurement asks for it.

    A visible laser is a hazard, so every failure path leaves it dark: an
    unavailable GPIO backend reports `ready` false and `on()` does nothing, and
    a watchdog releases the beam after `max_on` seconds in case the screen
    stops updating.
    """

    MAX_ON = 90.0

    def __init__(self, gpio=AIM_GPIO, max_on=None, openers=None):
        self.gpio = gpio
        self.max_on = self.MAX_ON if max_on is None else max_on
        self.ready = False
        self.since = None
        self.backend = None
        self._mod = None
        self._handle = None
        self._closed = False
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self.pwm_active = False
        self.pwm_ok = True
        self._openers = tuple(
            openers
            if openers is not None
            else (self._open_lgpio, self._open_rpi, self._open_sysfs)
        )
        self._connect()
        threading.Thread(target=self._watch, daemon=True).start()

    def _connect(self):
        """Claim the pin, returning True once a backend drives it."""
        if self._closed:
            return False
        for opener in self._openers:
            try:
                if opener():
                    self.ready = True
                    return True
            except Exception:  # a lost chip or a competing claim
                continue
        self.ready = False
        return False

    # -- backends ----------------------------------------------------------
    def _open_lgpio(self):
        try:
            import lgpio
        except ImportError:
            return False
        try:
            handle = lgpio.gpiochip_open(0)
            lgpio.gpio_claim_output(handle, self.gpio, 0)
        except Exception:  # no GPIO chip, or the pin belongs to another user
            try:
                lgpio.gpiochip_close(locals().get("handle"))
            except Exception:
                pass
            return False
        self.backend, self._mod, self._handle = "lgpio", lgpio, handle
        return True

    def _open_rpi(self):
        try:
            import RPi.GPIO as GPIO
        except (ImportError, RuntimeError):
            return False
        try:
            GPIO.setwarnings(False)
            GPIO.setmode(GPIO.BCM)
            GPIO.setup(self.gpio, GPIO.OUT, initial=GPIO.LOW)
        except Exception:
            return False
        self.backend, self._mod = "rpi", GPIO
        return True

    def _open_sysfs(self):
        base = Path("/sys/class/gpio")
        if not base.exists():
            return False
        try:
            pin = base / f"gpio{self.gpio}"
            if not pin.exists():
                (base / "export").write_text(str(self.gpio))
            (pin / "direction").write_text("out")
            (pin / "value").write_text("0")
        except OSError:
            return False
        self.backend = "sysfs"
        return True

    def _write(self, high):
        if self.backend == "lgpio":
            self._mod.gpio_write(self._handle, self.gpio, 1 if high else 0)
        elif self.backend == "rpi":
            self._mod.output(
                self.gpio, self._mod.HIGH if high else self._mod.LOW
            )
        else:
            pin = Path("/sys/class/gpio") / f"gpio{self.gpio}" / "value"
            pin.write_text("1" if high else "0")

    # -- control -----------------------------------------------------------
    @property
    def is_on(self):
        return self.since is not None

    def on(self):
        """Switch the beam on. Returns True only if the pin was driven."""
        with self._lock:
            if not self.ready and not self._connect():
                return False
            try:
                self._write(True)
            except (OSError, RuntimeError, ValueError):
                self.ready, self.since = False, None
                return False
            self.since = time.monotonic()
            return True

    def off(self):
        with self._lock:
            was_on, self.since = self.since, None
            self._pwm_off_locked()
            if not self.ready:
                return False
            try:
                self._write(False)
            except (OSError, RuntimeError, ValueError):
                self.ready = False
                return False
            return was_on is not None

    @property
    def supports_pwm(self):
        """PWM needs lgpio with a working tx_pwm on the claimed pin."""
        return (
            self.backend == "lgpio"
            and self._handle is not None
            and self.pwm_ok
            and hasattr(self._mod, "tx_pwm")
        )

    def pwm(self, frequency, duty):
        """Drive a duty cycle. Returns False when PWM is unavailable.

        The same pin is used by the buzzer, so a tone sets the switch's
        watchdog timestamp exactly as `on()` does. A backend that cannot run
        PWM is remembered so later cues fall back to a steady tone instead of
        retrying a failing call on every pulse.
        """
        with self._lock:
            if not self.ready and not self._connect():
                return False
            if not self.supports_pwm:
                return False
            try:
                self._mod.tx_pwm(
                    self._handle,
                    self.gpio,
                    max(200, int(frequency)),
                    max(0.0, min(100.0, float(duty))),
                )
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
                self.pwm_ok, self.pwm_active = False, False
                return False
            self.pwm_active = True
            self.since = time.monotonic()
            return True

    def pwm_off(self):
        with self._lock:
            return self._pwm_off_locked()

    def _pwm_off_locked(self):
        """Stop a running PWM without taking the lock again."""
        if not self.pwm_active:
            return True
        self.pwm_active = False
        if self.backend != "lgpio" or self._handle is None:
            return True
        try:
            self._mod.tx_pwm(self._handle, self.gpio, 0, 0)
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            self.pwm_ok = False
            return False
        return True

    def close(self):
        self.off()
        self._closed = True
        self._stop.set()
        if self.backend == "lgpio" and self._handle is not None:
            try:
                self._mod.gpio_free(self._handle, self.gpio)
            except Exception:
                pass
            try:
                self._mod.gpiochip_close(self._handle)
            except Exception:
                pass
            self._handle = None
        elif self.backend == "rpi" and self._mod is not None:
            try:
                self._mod.cleanup(self.gpio)
            except Exception:
                pass
        self.ready = False

    def _watch(self):
        while not self._stop.is_set():
            self._stop.wait(1.0)
            if self.since is not None and time.monotonic() - self.since > self.max_on:
                self.off()


class Buzzer:
    """The 5 V buzzer on GPIO17 through a BC547 low-side switch.

    Patterns run in a short-lived thread so the screen never waits for a tone.
    The switch is shared with `Aim`'s watchdog: a lost thread or a stuck tone
    is cut after `MAX_ON`, and `close()` leaves the pin driven low.
    """

    MAX_ON = 5.0
    PWM_HZ = 3000

    def __init__(self, gpio=BUZZER_GPIO, switch=None, passive=False):
        self.switch = switch or Aim(gpio=gpio, max_on=self.MAX_ON)
        self.passive = bool(passive)
        self._stop = threading.Event()
        self._thread = None
        self._lock = threading.Lock()

    @property
    def ready(self):
        return bool(self.switch.ready)

    @property
    def volume_supported(self):
        """True when the pin can be duty-driven instead of only on/off."""
        return bool(getattr(self.switch, "supports_pwm", False))

    def duty(self, essential, volume):
        """Duty cycle for a cue.

        Passive buzzers are loudest near a 50 percent square wave, so their
        ceiling is 50. An active buzzer is loudest when held on, so essential
        cues use a steady high and quieter cues are chopped above hearing.
        """
        volume = volume if volume in ("Low", "Normal", "High") else "Normal"
        if self.passive:
            quiet = {"Low": 20.0, "Normal": 30.0, "High": 40.0}[volume]
            return 50.0 if essential else quiet
        quiet = {"Low": 30.0, "Normal": 50.0, "High": 70.0}[volume]
        return 100.0 if essential else quiet

    def _pwm_off(self):
        stop = getattr(self.switch, "pwm_off", None)
        return stop() if stop else True

    def beep(self, times=1, on=0.12, gap=0.09):
        """Sound `times` short tones. Returns False when the pin is unavailable."""
        if not self.ready:
            return False
        try:
            times, on, gap = max(1, int(times)), max(0.02, float(on)), max(0.02, float(gap))
        except (TypeError, ValueError):
            return False
        with self._lock:
            if self._thread and self._thread.is_alive():
                return False
            stop = threading.Event()
            self._stop = stop
            self._thread = threading.Thread(
                target=self._pattern, args=(times, on, gap, stop), daemon=True
            )
            self._thread.start()
        return True

    def _pattern(self, times, on, gap, stop):
        try:
            for index in range(times):
                if stop.is_set() or not self.switch.on():
                    break
                if stop.wait(on):
                    break
                self.switch.off()
                if index + 1 < times:
                    stop.wait(gap)
        finally:
            self._pwm_off()
            self.switch.off()

    def play(self, segments, gap=0.09, duty=100.0):
        """Play a named cue's pulses, interrupting a lower-priority tone.

        `segments` is a sequence of `(on_ms, frequency_hz)`. The frequency is
        used only by a passive buzzer with PWM; an active buzzer is chopped at
        `PWM_HZ` when the requested duty is below full.
        """
        if not self.ready:
            return False
        try:
            pulses = tuple(
                (max(0.02, float(on) / 1000.0),
                 None if frequency is None else max(200, int(frequency)))
                for on, frequency in segments
            )
            gap = max(0.02, float(gap))
            duty = max(1.0, min(100.0, float(duty)))
        except (TypeError, ValueError):
            return False
        if not pulses:
            return False
        with self._lock:
            previous, previous_stop = self._thread, self._stop
            previous_stop.set()
            stop = threading.Event()
            self._stop = stop

            def run():
                if previous and previous.is_alive():
                    previous.join(0.60)
                if stop.is_set():
                    return
                self._play(pulses, gap, duty, stop)

            self._thread = threading.Thread(target=run, daemon=True)
            self._thread.start()
        return True

    def _play(self, pulses, gap, duty, stop):
        pwm_supported = self.volume_supported
        try:
            for index, (on, frequency) in enumerate(pulses):
                if stop.is_set():
                    break
                pwm = False
                if pwm_supported and (self.passive or duty < 99.5):
                    pwm = bool(self.switch.pwm(frequency or self.PWM_HZ, duty))
                if not pwm and not self.switch.on():
                    break
                if stop.wait(on):
                    break
                if pwm:
                    self._pwm_off()
                else:
                    self.switch.off()
                if index + 1 < len(pulses):
                    stop.wait(gap)
        finally:
            self._pwm_off()
            self.switch.off()

    def off(self):
        self._stop.set()
        self._pwm_off()
        return self.switch.off()

    def close(self):
        self._stop.set()
        self._pwm_off()
        self.switch.off()
        thread = self._thread
        if thread and thread.is_alive():
            thread.join(1.0)
        self.switch.close()


class Hardware:
    def __init__(self, camera_source="csi", camera_device="/dev/serial0", buzzer_passive=False):
        self.camera_source = str(camera_source or "csi").strip().lower()
        self.camera_device = camera_device
        self.aim = Aim()
        self.buzzer = Buzzer(passive=buzzer_passive)
        self.local, self.ir = {}, {}
        self.stop = threading.Event()
        self.probe_signal = threading.Event()
        self.probed_at = None

    def camera_present(self):
        """An ESP32-CAM is present when its configured serial link exists."""
        if self.camera_source in ESP32_SOURCES:
            return Path(self.camera_device).exists()
        cameras = output(["rpicam-hello", "--list-cameras"])
        return any(
            x.strip()[:1].isdigit() and ":" in x for x in cameras.splitlines()
        )

    def probe(self):
        """Re-run peripheral detection for the poll loop or Check Again."""
        audio = output(["arecord", "-l"])
        self.local = dict(
            mic=any(x.startswith("card ") for x in audio.splitlines()),
            camera=self.camera_present(),
            storage=shutil.disk_usage(Path.home()).free,
            timezone=time.strftime("%Z"),
        )
        cpu = Path("/sys/class/thermal/thermal_zone0/temp")
        if cpu.exists():
            try:
                self.local["tab_cpu_c"] = int(cpu.read_text()) / 1000
            except (OSError, ValueError):
                pass
        self.probed_at = now()

    def poll(self):
        cycle = 0
        while not self.stop.is_set():
            if cycle % 15 == 0 or self.probe_signal.is_set():
                self.probe_signal.clear()
                self.probe()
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

    def gate(self, key, live):
        """Explain the blocked measurement, naming the station state to clear."""
        if key not in ("weight", "height"):
            return GATES[key]
        station = live.get("station") or {}
        if not station.get("online"):
            return "Weight and height station offline · open Device & Settings"
        measure = station.get(key) or {}
        status = measure.get("device_status") or measure.get("status")
        if status == "ready":
            return GATES[key]
        return STATION_STATES.get(status, "Weight station is not ready")

    def sample(self, session, live, connected, ir, seen_at=None):
        """Evaluate one live sample.

        `seen_at` is the tab time at which the `live` reply was received. The
        sensor timestamps inside that reply are written by Module 1, whose
        clock is not guaranteed to match the tab's, so freshness is measured
        from the receipt time instead of subtracting two wall clocks.
        """
        key = self.key
        if key == "bp" or key in GATES and not self.approval.get(key):
            self.reset()
            return self.gate(key, live), None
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
                return "Body-temperature sensor unavailable", None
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
        anchor = stamp if key == "temp" or not seen_at else seen_at
        if (
            not finite(val)
            or not -2 <= age(anchor) <= 3
            or age(anchor) > age(session["started"])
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
