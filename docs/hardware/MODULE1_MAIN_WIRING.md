# Module 1 — Raspberry Pi 5 main unit

The suitcase Pi owns patient and session identity, sensor acquisition, offline processing and the Zigbee outbox. The receiver gateway is a separate computer. This guide distinguishes the wiring used by Sender v2 from the proposed bench expansion.

## Signals used by Sender v2

| Device | Pi connection | Function |
|---|---|---|
| ADS1115 | Physical 1 (3V3), 6 (GND), 3 (GPIO2 SDA), 5 (GPIO3 SCL). ADDR to GND for 0x48. | AD8232 OUTPUT to A0. LO+ to A1 and LO− to A2, both active high. |
| MAX30102 | Same 3.3 V I²C bus at 0x57. Optional INT on physical 15 (GPIO22). | Optical pulse and estimated SpO2. ECG rate has its own source and quality state. |
| XBee | CP2102 USB adapter | Receives gateway acknowledgements over the existing Zigbee link. |

The deployed sensor configuration also polls MLX90614, BMP180 and DHT22. The proposed tab carries the IR sensor. Required-sensor configuration and the patient recording gate must reflect the fitted hardware before commissioning. [Sender v2](../../Sender_v2/README.md)

## Proposed expansion pins

| Device | Physical pin and BCM GPIO | Connection and commissioning |
|---|---|---|
| GPS, NEO-6M | 10 / GPIO15 RX and 8 / GPIO14 TX | GPS TX goes to Pi RX. Connect Pi TX to GPS RX only if needed. Verify breakout supply, 3.3 V UART levels, the Pi 5 UART0 overlay, port and NMEA baud rate. |
| Isolated ECG, UART3 | 21 / GPIO9 RX and 24 / GPIO8 TX | EL817 collector to RX with 2.2 kΩ pull-up to Pi 3V3, emitter to Pi GND. Leave TX open. Verify the UART3 overlay, port and SPI pin ownership on the target. |
| HX710B pressure board | 29 / GPIO5 and 31 / GPIO6 | OUT and SCK respectively. Check the board supply, pressure range and raw zero using a rated rigid test vessel. |
| Pump and two normally closed valves | 32 / GPIO12, 36 / GPIO16 and 37 / GPIO26 | Feed each external driver control through the qualified 3.3 V interface. Use 10 kΩ pull-downs, a rated 12 V load rail and flyback protection at each inductive load. |
| Buzzer | 18 / GPIO24 | Draft 1 kΩ base resistor to NPN, emitter to host GND and buzzer between 5 V and collector. Check buzzer type and current. |

The BP bench needs a manual release, independent pressure limit and a vent that opens on power loss before cuff use. Raw pressure has no validated systolic or diastolic conversion. One of the three stock MBR4045PT packages is allocated to Module 3. Reconcile the remaining driver protection before building the three-load circuit.

## ECG and power revisions

The proposed ECG front end powers the Nano from the isolated B0505S output and the AD8232 from an isolated AMS1117 3.3 V rail. AD8232 OUTPUT, LO+ and LO− go to Nano A0, D2 and D3. Nano D1 sinks the optocoupler LED current through the draft 470 Ω resistor from isolated 5 V. Confirm actual part pinouts, supply voltage under load, idle polarity and the 125 Hz UART waveform with an ECG simulator. Keep the isolated ground, USB and test-equipment returns clear of the Pi-side circuit. Human-connected isolation and leakage assessment remain open.

The proposed main-battery monitor uses a 68 kΩ / 15 kΩ divider and 0.1 µF on ADS1115 A0. Sender v2 currently reads A0 as ECG. Move that input only after commissioning the separate UART reader and battery telemetry. Check full-charge tolerance and the ADC-off condition before attaching a pack.

Use the Pi 5's rated 27 W USB-C bench supply. The 24 V bench supply and XL4015 provide the proposed 12 V actuator rail. The LM2596 dock rail targets regulated 5 V. Check the combined dock load, polarity and backfeed independently of the patient-side circuit. The 4S battery option requires verified pack markings, matching protection and balance charging, a fuse, and a Pi-rated 5 V supply. Solar charging and runtime remain open. [Inventory](bom/Inventory.md)
