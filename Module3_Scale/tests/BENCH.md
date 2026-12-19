# Module 3 — ESP32 weight and height bench checks

Load the [firmware](../README.md) and bring up the
[sensor circuit](../../docs/hardware/MODULE3_SCALE_WIRING.md) one board at
a time. Unplug USB before changing wiring and keep the battery and dock
disconnected for the USB checks. Use a rigid fixture and test weights.
These checks require the actual hardware.

| Test | Expected result |
|---|---|
| Boot the bare ESP32 on USB and open serial at 115200 baud | Serial sends `w=NA d=NA` at about two lines per second and `seq` advances. |
| Connect the VL53L0X by itself and aim it at a flat target about 300 mm away | `d` tracks the measured gap and `w=NA` continues. This tests the I²C wiring before work on the HX711 bridge. |
| Boot on USB with each sensor disconnected in turn | The missing field shows `NA`. The present sensor, serial output and Wi-Fi link continue. |
| Present a ruler target, then remove it so the sensor faces beyond its range | In-range distances appear. An invalid return shows `NA` and recovers when a valid target returns. |
| Tare, calibrate and test a second known weight at the centre and corners | The recorded mass error and unloaded zero repeatability allow assessment of the platform and bridge. |
| Set the mount reference and test a known target height | Record the reference, reported distance and height against the ruler. |
| Reboot after calibration | Saved tare, scale factor and mount height are available on restart. |
| Reboot, then power-cycle the access point | The station rejoins, reopens the TCP link and the `seq` continues; Module 1 reports the station online again within 20 seconds. |
| Dock and undock while the link is carrying readings | The ESP32 sequence continues while 5 V dock power is connected and removed. The rail stays within tolerance, and the charger terminates when the cell fills. |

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

The owner's 9 December board photos show `P2` along the input edge of the
green HX711 breakout. Viewed from the component side with `P2` across the
top and `P1` at the bottom, the `P2` pads run left to right `B+`, `B−`,
`A+`, `A−`, `E−`, `E+`. `P1` reads `VCC`, `SCK`, `DT`, `GND` in the
same view. The red signal leads have inline jumper connectors. With USB,
battery and dock disconnected, probe the metal crimp through the window
on the red-wire half of each joined connector and the corresponding `P2`
pad. Compare with the resistance of the meter probes touching. This tests
the connector and carrier wiring without disturbing the sealed gauges.
The five photos show the component side of the carrier. The routing on its
solder side is outside these views.

In the swapped wiring the owner then measured 0.8 Ω from cell 4's red-wire
crimp to `A+`, and 0.5 Ω from cell 2's crimp to `A−`. Both paths conduct.
For the channel B comparison on this board, keep red 1 on `E+` and red 3
on `E−`. With all power removed, move red 2 to `B+` and red 4 to `B−` and
remove the temporary A-input connections. Record the empty differential
at the B pads, upload the B build, and check the raw response to the same
193 g reference before calibrating.

After moving the leads, the owner measured 1.34 V from each B input to
`E−` and 0 V directly between `B+` and `B−` at the meter's displayed
resolution. These measurements were taken before uploading the B build.

The Windows laptop connected to the station twice over BLE. On each
connection it received 12 raw notifications and 12 measurement packets.
Eleven packets overlapped with the USB capture and matched in sequence,
sample timestamps, raw readings and unavailable calibrated fields.

## 9 December 2026 — Channel B and the mounting handoff

Four flash regions verified on COM7. The board booted with `HX711 input=B gain=32`.
With red 1 on E+, red 3 on E−, red 2 on B+ and red 4 on B−, the ESP32
returned 21 empty readings with a median of −177,878 raw counts. The empty
`TARE` returned `OK saved`. The 193 g centre reference later gave a median
of +1,894 counts above tare. After the final removal, 24 readings with the
platform confirmed empty had a median of +4,202. The recorder skipped
`CAL 0.193` and the device continued to report `kg=NA`.

The green board served as a temporary platform. Testing is paused while the
four-cell mount is made. Resume with a fresh empty tare, repeatable centre
and corner loads and an independently checked height reference. Battery and
dock transitions have yet to be measured. The dated captures and firmware
upload are identified in the [development log](../../docs/development/development.md).

## 18 December 2026 — Platform mount weight test (unstable)

- Link: USB COM7 at 115200 showed `HX711 input=B gain=32`; after a hardware reset the ESP32 joined `Immortals-Module1`, received DHCP `10.73.1.15` (RSSI about -78 dBm) and opened TCP to `10.73.1.1:8890`. Module 1 logged `Weight station joined over Wi-Fi`; `Module3_Scale/tests/check_station.py` passed online, height and INFO checks. Restarting `immortals-module1` also reconnected in about 3 seconds.
- Initial failure seen before reset: serial `WIFI` reported `wifi=down mode=1 ip=- status=4 link=none` and `SCAN` returned `found=-2`; Module 1's AP was active on channel 11 and port 8890 was listening. A reset restored association.
- Weight: with the new platform fitted and empty, raw was about +5,159,500 counts against the previous tare. The first empty `TARE` saved, then the 193 g centre reference produced about +49,500 counts. `CAL 0.193` saved `cpk=256849.734` counts/kg and reported `kg=0.193`, `ws=6`, height ready at 83–93 mm (`mount=0`).
- Repeatability failed. Unloading drifted from about -147,000 counts to +20,000 counts over about 90 seconds. After settling and retaring, zero was stable within ±300 counts for 12 seconds, but placing the same 193 g reference again gave +3,300 counts (0.013 kg) at first, then jumped between -0.24 kg and +0.09 kg; a controlled placement gave -55,000 to -61,000 counts (-0.21 to -0.24 kg) and later -273,000 counts (-1.065 kg) while loaded. After the weight was removed, `CLEAR` reset the saved tare/factor and the empty raw count still drifted from -668,160 to -822,416 in 10.5 seconds (about 15,000 counts/s).
- Result: `CLEAR` was issued so weight is `needs_tare` (`ws=3`, kg null) instead of reporting false ready values. Height stayed `ready` around 91–94 mm with `mount=0`. Do not calibrate or trust weight until the platform mount does not bind or preload the cells and the bridge wiring/splices are stable; then tare empty, confirm zero stability, calibrate with known masses at centre and corners, and verify height against a ruler target.
