# AMAR Module 3 — ESP32 weight and height station

The current four-cell circuit is wired to HX711 channel B at gain 32. Weight
testing is paused while the platform mount is being made. [Wiring and power](../docs/hardware/MODULE3_SCALE_WIRING.md)

## Build and upload

1. In Arduino IDE, install **esp32 by Espressif Systems** and the **VL53L0X**
   library by Pololu. The compiled target uses ESP32 Arduino core 2.0.17 and
   VL53L0X 1.3.1. BLE, Wire and Preferences are included with the board core.
   The sketch includes the HX711 reader.
2. Open [ImmortalsScale.ino](firmware/ImmortalsScale/ImmortalsScale.ino).
   For a classic ESP32-WROOM DevKit, choose **ESP32 Dev Module**, select its
   COM port and confirm the target. For the current B-wired board use the
   B/32 compile and upload commands below.
3. Open Serial Monitor at **115200 baud** with **Newline** selected. A live
   line appears about twice per second. `w` is the average HX711 count, with
   the saved tare subtracted when present. `d` is the distance below the
   sensor in millimetres. Available calibrated values appear as `kg` and
   `height_mm`. `NA` is accompanied by its status.

From the repository root, build for the current wiring and upload from the
same build directory. Substitute the actual USB port if it differs from COM7.

```powershell
arduino-cli compile --fqbn esp32:esp32:esp32 --warnings all --build-property "compiler.cpp.extra_flags=-DIMMORTALS_HX711_INPUT_B=1" --build-path .work/cache/module3-scale-b32-build Module3_Scale/firmware/ImmortalsScale
arduino-cli upload -p COM7 --fqbn esp32:esp32:esp32 --input-dir .work/cache/module3-scale-b32-build Module3_Scale/firmware/ImmortalsScale
```

The serial boot message for this station is `HX711 input=B gain=32`.
For hardware wired to channel A, omit the B build property and use a separate
build directory. The default then selects A/128.
Each input has its own saved calibration, including the mount reference.
The default A build reads the original calibration record. After power-up
or a gap, the B build discards the first word and four settling conversions
before filling the weight average.

## Bench calibration

| Serial command | What to do |
|---|---|
| `TARE` | Empty the platform. Let the five-reading average settle, then send the command. |
| `CAL 5.000` | Place a known load near the centre. Wait until the count settles, then send its weight in kg. Use `5.000` only for a 5 kg test weight. |
| `MOUNT 2000` | Enter the measured distance in mm from the ToF sensor face to the platform where the load stands. Keep the sensor mount fixed and perpendicular. |

Each accepted command prints `OK saved` and persists in ESP32 flash. Repeat
tare with an empty platform when the zero drifts. Repeat the full calibration
after altering the bridge or fixture. `height_mm = mount_mm - d`. The
initial distance gate is 30–1200 mm and requires a completed range status.
An invalid or stale distance produces `NA`. Recheck weight with at least a
second known load, and height against a flat target of known height. The
station uses signed raw counts and accepts either bridge response direction
during calibration.

When the HX711 rejects a conversion, USB serial reports the rejected `raw`
count and `dout_after_25` at most once every five seconds. A value of `1`
means DOUT returned high after clock pulse 25. With DOUT high, `-8388608`
and `8388607` indicate the negative and positive ADC limits respectively.
A value of `0` means DOUT stayed low after the clock pulses. These diagnostic
counts describe the fault. The weight field stays unavailable.

## BLE test

Scan for **IMM-SCALE** in nRF Connect. Connect and enable notifications for
the characteristic ending in `0003` under service
`6e400001-b5a3-f393-e0a9-e50e24dcca9e`. View this characteristic as UTF-8.
It sends the existing draft format, for example `w=263104 d=332` or
`w=NA d=332`. Disconnect and scan again to test re-advertising.

The same service also exposes a 20-byte calibrated notification on
`586834b0-a010-48f7-bcf5-a4fd24dcb972`. Multi-byte fields are little-endian.

| Byte(s) | Field |
|---|---|
| 0 | Format version, currently 1 |
| 1, 2 | Weight status, height status |
| 3 | Reserved, zero |
| 4–7 | Latest HX711 buffer sample time in ms since boot |
| 8–11 | Latest ToF result read time in ms since boot |
| 12–15 | Calibrated weight in signed grams |
| 16–17 | Computed height in unsigned mm |
| 18–19 | Notification sequence, wrapping at 65536 |

Status codes are `0 no_data`, `1 collecting`, `2 invalid`, `3 needs_tare`,
`4 needs_calibration`, `5 needs_mount`, and `6 ready`. Decode the value as
unavailable unless its status is 6. A measurement with no current sample
has timestamp zero. Timestamps wrap at 2³² ms and reset at boot. A repeated
capture time refers to the same latest sensor sample. This is a live bench
stream. Pi client integration, pairing, patient/session association and
durable capture are future integration work.

Status is **Implemented but not fully verified**. On 9 December 2026 the
Module 3 ESP32 passed flash verification and sent 36 consecutive readings
over USB. LiDAR distance ranged from 77 to 83 mm, with a median of 80 mm.
Channel A clipped with the four cells connected. With the same bridge on B,
the flashed B/32 image reported live counts and saved an empty tare. The 193 g
load did not give a repeatable result. Calibrated weight and height remain
unavailable. A Windows BLE client received both notifications on two successive
connections. The next weight test uses the completed mount and a fresh tare.
[Bench measurements and checks](tests/BENCH.md)
