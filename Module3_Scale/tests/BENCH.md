# Module 3 bench checks

Load the [firmware](../README.md) and bring up the
[sensor circuit](../../docs/hardware/MODULE3_SCALE_WIRING.md) one board at
a time. Unplug USB before changing wiring and keep the battery and dock
disconnected for the USB checks. Use a rigid fixture and test weights.
These checks require the actual hardware.

| Test | Expected result |
|---|---|
| Boot the bare ESP32 on USB and open serial at 115200 baud | Serial sends `w=NA d=NA` at about two lines per second and `seq` advances. |
| Connect the VL53L0X by itself and aim it at a flat target about 300 mm away | `d` tracks the measured gap and `w=NA` continues. This tests the I²C wiring before work on the HX711 bridge. |
| Boot on USB with each sensor disconnected in turn | The missing field shows `NA`. The present sensor, serial output and BLE continue. |
| Present a ruler target, then remove it so the sensor faces beyond its range | In-range distances appear. An invalid return shows `NA` and recovers when a valid target returns. |
| Tare, calibrate and test a second known weight at the centre and corners | The recorded mass error and unloaded zero repeatability allow assessment of the platform and bridge. |
| Set the mount reference and test a known target height | Record the reference, reported distance and height against the ruler. |
| Reboot after calibration | Saved tare, scale factor and mount height are available on restart. |
| Disconnect and reconnect the phone | `IMM-SCALE` advertises again. Notifications resume after subscribing. |
| Dock and undock while subscribed to the calibrated BLE notification | The ESP32 sequence continues while 5 V dock power is connected and removed. The rail stays within tolerance, and the charger terminates when the cell fills. |

Record the date, exact board and cell markings, fixture geometry, measured
power rails and observed results in the project development log. Record
battery runtime separately against the eight-hour target.

## 9 December 2026 — First four-cell bridge test

| Platform condition | USB readings | LiDAR distance | HX711 |
|---|---:|---:|---|
| Owner's 193 g reference on the platform | 14 | 424–450 mm | All invalid |
| Platform empty after removal | 14 | 310–463 mm | All invalid |
| Empty, firmware with HX711 diagnostic | 24 | 107–112 mm | Three fault reports at raw −8,388,608 with DOUT high after pulse 25 |

The owner measured 2.69 V at `E+`, 0.90 V at `A+` and 1.34 V at `A−`,
all relative to `E−`. The unloaded signal `A+` minus `A−` was −0.44 V.
Its sign agreed with the negative clipping reported over USB. An empty
balanced bridge with this excitation should put both A inputs near 1.345 V.
No tare or calibration was saved during this test. Check the `A+` tap and
its two adjacent splices. With all power removed and all four red leads
lifted from the HX711, the intact ring of eight 1 kΩ arms should measure
about 1.5 kΩ between adjacent red taps and 2 kΩ between opposite taps.

With all four red leads lifted and the splices intact, the owner measured
1.488, 1.486, 1.488 and 1.488 kΩ around the four adjacent pairs (1–2,
2–3, 3–4, 4–1). With only excitation connected, the direct red 2 minus
red 4 reading was −0.001 V. After both signal leads were attached, the
meter showed +0.43 V with its red probe on `A−` and black on `A+`, or
−0.43 V in `A+` minus `A−` polarity. The large imbalance appeared at the
connected inputs. These measurements do not identify a defective part.

For an equal-input check, the owner lifted red 2 and jumpered `A+` to `A−`
with red 4 still on `A−`. On laptop USB, VCC was 3.33 V, excitation was
2.70 V, the joined inputs were at 0.96 V relative to `E−`, and the meter
read 0 V between them. The laptop received 12 finite raw HX711 counts from
−165,919 to −165,817 over BLE. The last was −165,876 and the weight status
was `needs_tare`. No calibration command was sent with the inputs joined.
If `E−` is analog ground and `E+` is AVDD on this breakout, the HX711's
specified common-mode range at 2.70 V is 1.20–1.40 V. The 0.96 V reading
falls below that range. [HX711 datasheet, Table 2](https://cdn.sparkfun.com/datasheets/Sensors/ForceFlex/hx711_english.pdf)

After removing the jumper and reversing the signal leads (red 4 on `A+`,
red 2 on `A−`), the owner measured 0.96 V at `A+` and 1.53 V at `A−`
relative to `E−`. All 12 BLE weight samples were again invalid. The lower
voltage stayed at `A+` with either signal lead attached.

The Windows laptop connected to the station twice over BLE. On each
connection it received 12 raw notifications and 12 measurement packets.
Eleven packets overlapped with the USB capture and matched in sequence,
sample timestamps, raw readings and unavailable calibrated fields.
