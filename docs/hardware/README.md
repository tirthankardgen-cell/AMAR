# Hardware build guides

| Module | Hardware and scope | Bench status on 9 December 2026 |
|---|---|---|
| [Module 1 — Raspberry Pi 5 main unit](MODULE1_MAIN_WIRING.md) | Suitcase sender, sensors, processing, Zigbee and dock supplies | Sender v2 uses the ADS1115 ECG path. Nano ECG, battery monitoring and bench BP are proposed revisions. |
| [Module 2 — Raspberry Pi Zero 2 W touchscreen tab](MODULE2_TAB_WIRING.md) | Display, touch, camera, stereo microphones and infrared surface temperature | Tab application, battery power path and local links await integration. |
| [Module 3 — ESP32 weight and height station](MODULE3_SCALE_WIRING.md) | Four half-bridge cells, HX711 B/32, VL53L0X and two-contact power dock | USB readings and BLE reconnect recorded. Weight calibration is paused while the mount is built. Height and dock acceptance are open. |

The [printable wiring guide](MODULE_WIRING_GUIDE.pdf) is generated from these three build guides. The [stock inventory](bom/Inventory.md) lists the parts assigned to Module 3. The [BOM index](bom/README.md) distinguishes on-hand stock, supplier receipts and cost estimates.

Use the [hardware interfaces](../architecture/HARDWARE_INTERFACES.md) for transport and capture contracts, and the [recorded bench checks](../../Module3_Scale/tests/BENCH.md) for the ESP32. The [archive](../../archive/README.md) holds earlier board revisions and numbered purchasing drafts.
