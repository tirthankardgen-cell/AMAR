# Hardware and software interfaces

| Endpoint | Ownership | Transport and implementation |
|---|---|---|
| Module 1 — Raspberry Pi 5 main unit | Patient ID, session, vitals, event identity and durable Module 1 outbox | The headless service sends immutable v3 records over Zigbee, owns the tab Wi-Fi AP and receives scale BLE. [Module 1 contract](../../Sender_v2/MODULE1.md) |
| Module 2 — Raspberry Pi Zero 2 W touchscreen tab | Captures images, stereo audio, notes and surface temperature for the selected patient | Module 1 serves authenticated Wi-Fi media and display requests and Bluetooth RFCOMM control. Tab client implementation and physical pairing are open. [Tab wiring](../hardware/MODULE2_TAB_WIRING.md) |
| Module 3 — ESP32 weight and height station | Takes bridge and distance samples and publishes raw readings and quality | Module 1 subscribes to the calibrated BLE packets from the configured station. Actual Pi reception, fixture calibration and patient-bound bench capture are open. [Firmware contract](../../Module3_Scale/README.md) |
| Module 0 gateway | Persists incoming submissions and owns Firebase credentials | Gateway acceptance follows durable local storage. Cloud completion is a separate acknowledgement. [Gateway protocol](../../Receiver_v2/ZIGBEE_PROTOCOL.md) |

## ECG acquisition on Module 1

The legacy desktop Module 1 application reads AD8232 output on ADS1115 A0 and lead-off on A1/A2. The headless service expects the isolated Nano's three-byte frames at 125 samples/s, 9600 baud, 8N1. Byte 0 has the start bit (bit 7), bit 6 clear and a six-bit sequence. Byte 1 carries LO+, LO− and the upper five sample bits. Byte 2 carries the lower five bits. The Pi reader resynchronizes, starts a new segment on loss and drops duplicates. Conversion uses the configured Nano reference voltage divided by 1023. The battery divider defaults off. Bench wiring, reference measurement and simulator acceptance are open. [Module 1 wiring](../hardware/MODULE1_MAIN_WIRING.md)

## Capture and recovery

Keep sampling, touchscreen interaction, transfer, inference and gateway upload independent. Preserve patient ID, session, event ID, original sample times, units, unavailable values and quality flags through retries. Validate reconnect across a patient switch against the original capture. Optical heart rate and ECG-derived rate have separate sources.

Module 3 advertises a raw text characteristic and a 20-byte binary measurement characteristic. The latter carries sequence, device sample times, weight and height statuses, and calibrated values when available. Device times are milliseconds since boot. A receiving client must handle reset and wrap before associating a reading with an encounter. The station has no patient identifiers in its bench packets. [BLE byte layout](../../Module3_Scale/README.md)
