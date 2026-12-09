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

The Windows laptop connected to the station twice over BLE. On each
connection it received 12 raw notifications and 12 measurement packets.
Eleven packets overlapped with the USB capture and matched in sequence,
sample timestamps, raw readings and unavailable calibrated fields.
