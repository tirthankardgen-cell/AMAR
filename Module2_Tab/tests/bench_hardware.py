#!/usr/bin/env python3
"""On-device bench check for every Module 2 peripheral.

Run on the tab with the kiosk stopped so the kiosk's GPIO claims are released:

    sudo systemctl stop lightdm
    python3 /home/pi/Desktop/AMAR_Tab/tests/bench_hardware.py
    sudo systemctl start lightdm

Each check uses the same driver the kiosk uses. The script prints PASS/FAIL
per peripheral and exits non-zero when a peripheral the tab needs fails.
"""
import sys
import tempfile
import threading
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import media  # noqa: E402
from instruments import Aim, Buzzer, Hardware  # noqa: E402


def check_camera():
    if not Hardware().camera_present():
        return False, "No camera detected"
    folder = tempfile.TemporaryDirectory()
    try:
        store = type(
            "Store",
            (),
            {"media": Path(folder.name), "space": staticmethod(lambda _need: None)},
        )()
        camera = media.Camera(store)
        result = camera.still(90)
        path = Path(result["path"])
        try:
            data = path.read_bytes()
        finally:
            path.unlink(missing_ok=True)
        jpeg = data[:2] == b"\xff\xd8" and data[-2:] == b"\xff\xd9"
        return jpeg and len(data) > 0, f"{len(data)} bytes, jpeg={jpeg}"
    finally:
        folder.cleanup()


def check_microphone():
    device = media.capture_device()
    levels = media.mic_test(device, 2)["levels"]
    left, right = levels[0], levels[1]
    audible = left["rms"] > 0.001 and right["rms"] > 0.001
    clean = left["peak"] < 0.98 and right["peak"] < 0.98
    return audible and clean, f"{device}  L {left}  R {right}"


def check_aim(aim):
    if not aim.ready:
        return False, "pin not claimed"
    if not aim.on():
        return False, "on() refused"
    time.sleep(1.0)
    lit = aim.is_on
    aim.off()
    return lit and not aim.is_on, f"backend {aim.backend}, on then off"


def check_buzzer(buzzer):
    if not buzzer.ready:
        return False, "pin not claimed"
    started = buzzer.beep(1)
    time.sleep(0.8)
    buzzer.off()
    return started, "one beep played"


def check_temperature(hardware):
    deadline = time.monotonic() + 4
    while time.monotonic() < deadline and not hardware.ir:
        time.sleep(0.2)
    ir = hardware.ir
    if not ir:
        return False, "no object-temperature sample"
    value = ir["value"]
    return -20 <= value <= 125, f"{value:.2f} °C ({ir['quality']})"


def check_temperature_with_aim(hardware):
    """Mirror the Measure Temperature action: beam on, fresh sample, beam off."""
    before = (hardware.ir or {}).get("captured_at")
    lit = hardware.aim.on()
    time.sleep(2.0)
    ir = hardware.ir
    hardware.aim.off()
    fresh = bool(ir) and ir.get("captured_at") != before
    detail = f"beam {'on' if lit else 'unavailable'}, fresh={fresh}"
    if ir:
        detail += f", {ir['value']:.2f} °C"
    return fresh and not hardware.aim.is_on, detail


def main():
    hardware = Hardware()
    threading.Thread(target=hardware.poll, daemon=True).start()
    try:
        checks = [
            ("aim laser", lambda: check_aim(hardware.aim)),
            ("temperature with aim light", lambda: check_temperature_with_aim(hardware)),
            ("surface temperature", lambda: check_temperature(hardware)),
            ("buzzer", lambda: check_buzzer(hardware.buzzer)),
            ("microphone", check_microphone),
            ("camera", check_camera),
        ]
        failures = 0
        for name, check in checks:
            try:
                passed, detail = check()
            except Exception as exc:  # noqa: BLE001 - report every driver failure
                passed, detail = False, f"{type(exc).__name__}: {exc}"
                traceback.print_exc()
            print(f"{'PASS' if passed else 'FAIL'}  {name}: {detail}", flush=True)
            failures += not passed
        print(f"{len(checks) - failures}/{len(checks)} checks passed", flush=True)
        return 1 if failures else 0
    finally:
        hardware.stop.set()
        hardware.aim.close()
        hardware.buzzer.close()


if __name__ == "__main__":
    sys.exit(main())
