# Hardware build guides

| Module | Hardware and scope | Status on 10 December 2026 |
|---|---|---|
| [Module 1 — Raspberry Pi 5 main unit](MODULE1_MAIN_WIRING.md) · [Print Module 1](MODULE-1_WIRING_GUIDE.pdf) | Battery-powered Module 1 suitcase unit, USB Zigbee, sensors, 12 V actuators and two 5 V docks | Module 1 v2 uses ADS1115 for ECG. Battery-only operation with Zigbee and loaded docks awaits testing. Nano ECG, INA219 pack monitoring and bench BP are proposed revisions. |
| [Module 2 — Raspberry Pi Zero 2 W touchscreen tab](MODULE2_TAB_WIRING.md) · [Print Module 2](MODULE-2_WIRING_GUIDE.pdf) | Display, touch, camera, two microphones, IR sensor and single-cell dock supply | One additional tab booster required. Loaded battery/dock transitions, tab application and local links await integration. |
| [Module 3 — ESP32 weight and height station](MODULE3_SCALE_WIRING.md) | Four half-bridge cells, HX711 B/32, VL53L0X and two-contact power dock | USB readings and BLE reconnect recorded. Weight calibration is paused while the mount is built. Height and dock acceptance are open. |

The [combined printable wiring guide](MODULE_WIRING_GUIDE.pdf) includes a required-parts list for each of the three modules. PDF bookmarks open those lists, the Pi 5 GPIO pin map and the pump-to-bladder tubing diagram. The [stock inventory](bom/Inventory.md) records confirmed allocations and workshop stock. The [BOM index](bom/README.md) links stock, receipts and cost estimates.

Use the [hardware interfaces](../architecture/HARDWARE_INTERFACES.md) for transport and capture contracts. Enclosure exports live in `cad/` (`MAIN CASE.stl`, `RING.stl` and `case3.gcode`), and the [recorded bench checks](../../Module3_Scale/tests/BENCH.md) cover the ESP32. The [archive](../../archive/README.md) holds earlier board revisions and numbered purchasing drafts.
