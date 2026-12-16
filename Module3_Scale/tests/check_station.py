#!/usr/bin/env python3
"""Bench check for the Module 3 weight/height station, seen through Module 1.

The station is verified the way the tab uses it: an authenticated `live` poll
that carries the station readings, then a `scale` command round-trip. Run on
the tab, which holds the pairing certificate and token:

    python3 /home/pi/Desktop/AMAR_Tab/tests/check_station.py

From another machine, point ``--app-dir`` at the Module2_Tab checkout and
``--config`` at a directory holding the tab's ``tab.crt``, ``tab.token`` and
``connection.json``.

``--tare`` and ``--cal KG`` write calibration and stay opt-in; the operator
normally tares and calibrates on the tab's Weight & Height Station page.

Exit status is non-zero when the station is offline, a reading is missing or
malformed, or a command request fails.
"""
import argparse
import json
import sys
import time
from pathlib import Path

READY = "ready"
WEIGHT_READY = (READY, "needs_calibration", "needs_tare")
HEIGHT_READY = (READY,)
CALIBRATION_KEYS = {"tare", "cpk", "mount", "raw", "ws", "hs", "kg", "hm"}


def load_client(app_dir, config):
    sys.path.insert(0, str(app_dir))
    from link import MainUnit  # imported after the app directory is on sys.path

    return MainUnit(config)


def station_of(live):
    station = live.get("station") if isinstance(live, dict) else None
    if not isinstance(station, dict):
        raise ValueError("live reply carried no station block")
    return station


def describe(reading):
    if not isinstance(reading, dict):
        return "missing"
    return (
        f"{reading.get('status')} value={reading.get('value')} "
        f"unit={reading.get('unit')} observed={reading.get('observed_at')}"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--app-dir",
        default="/home/pi/Desktop/AMAR_Tab",
        help="directory holding link.py (default: the tab install)",
    )
    parser.add_argument(
        "--config",
        default=str(Path.home() / ".config" / "amar-tab"),
        help="directory holding tab.crt, tab.token and connection.json",
    )
    parser.add_argument(
        "--tare", action="store_true", help="tare the empty platform during the check"
    )
    parser.add_argument(
        "--cal", metavar="KG", type=float, help="calibrate with this known mass"
    )
    parser.add_argument(
        "--settle",
        type=float,
        default=2.0,
        help="seconds to wait for a fresh telemetry line (default 2)",
    )
    args = parser.parse_args()

    client = load_client(args.app_dir, args.config)
    failures = []

    def report(ok, name, detail):
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)
        if not ok:
            failures.append(name)

    try:
        live = client.call({"op": "live"})
    except Exception as exc:  # noqa: BLE001 - a bench check reports the reason
        print(f"FAIL  live poll: {type(exc).__name__}: {exc}")
        return 1

    try:
        station = station_of(live)
    except ValueError as exc:
        print(f"FAIL  live poll: {exc}")
        return 1

    report(station.get("online") is True, "station online", str(station.get("online")))
    if station.get("online") is not True:
        print(
            "      The station joins Module 1's access point. Check module3_config.json, "
            "the AP service and the ESP32 serial banner.",
            flush=True,
        )
        return 1

    time.sleep(max(0.0, args.settle))
    live = client.call({"op": "live"})
    station = station_of(live)

    weight, height = station.get("weight"), station.get("height")
    weight_ok = isinstance(weight, dict) and weight.get("status") in WEIGHT_READY
    height_ok = isinstance(height, dict) and height.get("status") in HEIGHT_READY
    report(weight_ok, "weight", describe(weight))
    report(height_ok, "height", describe(height))
    if weight_ok and weight.get("status") in ("needs_tare", "needs_calibration"):
        print(
            "      Weight waits for a tare and known-mass calibration on the tab.",
            flush=True,
        )
    if height_ok:
        value = height.get("value")
        report(
            isinstance(value, (int, float)) and 0 < value <= 2000,
            "height value",
            f"{value} mm",
        )

    try:
        reply = client.call({"op": "scale", "command": "INFO"})
    except Exception as exc:  # noqa: BLE001
        report(False, "INFO command", f"{type(exc).__name__}: {exc}")
    else:
        scale = reply.get("scale") if isinstance(reply, dict) else None
        info = scale.get("info") if isinstance(scale, dict) else None
        ok = (
            isinstance(scale, dict)
            and scale.get("ok") == 1
            and isinstance(info, dict)
            and CALIBRATION_KEYS.issubset(info)
        )
        report(ok, "INFO command", json.dumps(scale)[:220] if scale else "no reply")

    if args.tare:
        try:
            reply = client.call({"op": "scale", "command": "TARE"})
            scale = reply.get("scale") if isinstance(reply, dict) else {}
            report(bool(scale.get("ok")), "TARE", str(scale.get("detail")))
        except Exception as exc:  # noqa: BLE001
            report(False, "TARE", f"{type(exc).__name__}: {exc}")

    if args.cal is not None:
        if args.cal <= 0:
            report(False, "CAL", "known mass must be positive")
        else:
            try:
                reply = client.call({"op": "scale", "command": f"CAL {args.cal:g}"})
                scale = reply.get("scale") if isinstance(reply, dict) else {}
                report(bool(scale.get("ok")), "CAL", str(scale.get("detail")))
            except Exception as exc:  # noqa: BLE001
                report(False, "CAL", f"{type(exc).__name__}: {exc}")

    print(
        f"{'ALL CHECKS PASSED' if not failures else str(len(failures)) + ' CHECK(S) FAILED'}",
        flush=True,
    )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
