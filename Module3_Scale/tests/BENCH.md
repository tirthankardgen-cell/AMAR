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
