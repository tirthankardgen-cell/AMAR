# Immortals prototype and project review

**8 December 2026.** The 15 December target is a working bench demonstration
of the main Pi 5, the ESP32 weight/height station and the detachable controller.
The updated circuit is at draft stage. The current Sender v2 source and the
new circuit need different ECG wiring, and the new three-module workflow has
no recorded end-to-end acceptance. The [master plan](../planning/IMMORTALS_MASTER_PROJECT_DOCUMENT_v2.md)
sets the requirements. Use this review alongside the [4 December circuit build guide](../Immortals_Circuit_Build_Guide.pdf)
and its [firmware draft](../Immortals_Agent_Spec.md). The
[3 December wiring guide](../Immortals_Wiring_Guide.md) describes an earlier wiring proposal.

## Findings to resolve before combining the modules

| Finding | Action and evidence needed |
|---|---|
| **The ADS1115 A0 connection changes function.** Sender v2 treats it as ECG voltage and expects lead-off on A1/A2. The circuit draft uses A0 for main battery voltage and leaves A1/A2 unwired. Mixed hardware and software can present a battery reading as ECG data. | Keep the current ECG mapping paired with its deployed code. Commission the Nano receiver and battery monitor with a recorded, explicit cutover. Verify that a missing Nano clears ECG values and that battery voltage appears only as battery telemetry. |
| **The circuit PDF mixes physical and BCM numbering.** Page 4 calls physical pin 8 UART3 TX. Physical pin 8 is GPIO14, GPS UART0 TX. | ECG UART3 RX is physical **21 / GPIO9**. UART3 TX is physical **24 / GPIO8** and is unused for one-way ECG. Verify both UART mappings, port names and SPI pin ownership on the installed Pi image. |
| **The ECG and BP assemblies need bench-only checks.** The new ECG isolation barrier is unverified. The two BP valves close on loss of power and can trap pressure. | Use an ECG simulator with the electrodes off people. Test pressure on a rated rigid vessel with independent pressure limiting and a manual release. Verify venting on loss of power before any cuff use. |
| **The tab dock-sense input has too little voltage margin.** The draft 10 kΩ / 20 kΩ divider presents about 3.33 V at 5.0 V and 3.50 V at 5.25 V before resistor tolerances. | Revise the interface for the documented GPIO limits, worst-case dock voltage and Pi-off state. Verify GPIO25 during dock/undock, contact bounce and partial insertion and check that the dock cannot back-power the tab. |
| **Automatic recording expects sensors removed or relocated by the draft.** It requires local MLX, DHT22 and BMP180 values even when ECG is disabled. | Make required measurements and their tolerances configurable by prototype build and field. Accept a remote temperature only with fresh capture/status for the active session. Exercise both a complete three-second stable recording and a deliberately partial recording. |

## Module 1, main suitcase and ECG

### ECG revision and isolation

| Evidence | Signal path |
|---|---|
| Sender v2 working tree and 3 December Pi log | AD8232 OUTPUT → ADS1115 A0. LO+ → A1 and LO− → A2, both active high. The code samples ECG at a nominal 125 Hz and tests lead-off about every 100 ms. The earlier plan's physical pins 11/13 for lead-off are historical. |
| 4 December bench design | AD8232 OUTPUT → Nano A0. LO+ → D2 and LO− → D3. Nano D1 TX sinks the EL817GAS10 input LED through the draft 470 Ω resistor from `+5V_ISO`. On the Pi side the collector goes to RX with a draft 2.2 kΩ pull-up to Pi 3.3 V. The emitter returns to Pi ground. |

```mermaid
flowchart LR
    subgraph Front["Isolated ECG side"]
        AFE["AD8232"] -->|"Signal and lead-off"| Nano["Arduino Nano"]
        Rail["+5V_ISO and GND_ISO"] --> Nano
        Rail --> Reg["3.3 V regulator"] --> AFE
    end
    subgraph Host["Pi side"]
        Power["Pi 5 V and GND"]
        Rx["Pi UART3 RX · pin 21"]
    end
    Power --> DC["B0505S power barrier"] --> Rail
    Nano --> Opto["EL817GAS10 signal barrier"] --> Rx
```

Verify the B0505S terminal numbering for the actual module before wiring. Confirm
the Nano is the draft's classic 5 V variant, and identify the optocoupler package
and pin 1 before mounting. The draft EL817 pin numbering is 1 anode, 2 cathode,
3 emitter and 4 collector. Measure the loaded `+5V_ISO`, the regulator's
`+3V3_ISO`, startup behavior, ripple and the ADC reference. Check that the
AD8232 lead-off high level is valid at the Nano's measured supply voltage.
The Nano USB, test instrument grounds, the perfboard copper on both sides,
mounting hardware and connectors must preserve the barrier. A continuity
check and clean UART waveform are bench checks. Human-connected operation
requires qualified review and complete applied-part isolation and leakage
assessment under master Sections 3.4 and 9.

The draft UART carries 375 bytes/s at 125 samples/s. At 9600 8N1 that is
3750 bit/s, about 39% of link capacity. Scope the collector rise/fall,
verify normal idle-high polarity, and check a five-minute run with a known
pattern and zero framing or sequence errors. The example's start marker and
6-bit sequence detect some errors. It accepts reserved bits in the last byte,
has no checksum, treats a duplicate counter as 63 lost samples and wraps every
512 ms. Define handling for corrupt, duplicated and missing frames and for a
Nano restart. Reconstruct sample timing at 8 ms intervals from sequence and
arrival timing. A buffered read can deliver many samples at once. Clear values
on stale data or either lead-off flag, preserve waveform gaps, and keep the
MAX30102 optical rate independent of the ECG estimate.

The 3 December Pi evidence covers the deployed ADS1115 implementation. With the
electrode cable removed and ADC powered, both lead-off channels stayed near
3.295 V. With the cable attached and pads off-body, both crossed the 1.65 V
threshold and the UI intermittently entered collecting. Powering down the ECG
hardware made the ADC unreachable. The comparison leaves the cable, connector,
pads and pickup open for investigation. See the
[3 December comparisons and Pi evidence](../development/development.md#2026-12-03--compare-the-ecg-lead-off-inputs-with-the-electrode-cable-attached)
and the [ECG worker](../../Sender_v2/main.py).

### Pi 5 signal and power connections in the December draft

| Function | Pi physical / BCM and module connections | Bench decision |
|---|---|---|
| Pi-side I²C | **3 / GPIO2 SDA**, **5 / GPIO3 SCL**. MAX30102 at `0x57`, ADS1115 at `0x48` with ADDR at GND. MAX30102 INT **15 / GPIO22** is optional. | Verify breakout supply and pull-ups stay compatible with 3.3 V. Preserve optical heart rate and estimated SpO₂ quality and missing states. The local Sender v2 code still polls DHT22, BMP180 and MLX90614. |
| ADS1115 battery input | Pi-side only. Draft A0 divider has 68 kΩ from battery positive and 15 kΩ to Pi ground. | At 16.8 V the nominal input is 3.04 V. A live pack can still drive A0 when the ADC rail falls. Design the switching/protection for loss of ADC power and verify tolerances, full-charge voltage and calibration before attaching the pack. |
| ECG UART3 | **21 / GPIO9 RX**, **24 / GPIO8 TX unused**, `dtoverlay=uart3-pi5`. | Expect `/dev/ttyAMA3`. Verify pin mux and device node and check for use of the same pins by SPI0. Ground on this side returns only to Pi ground. |
| GPS UART0 | NEO-6M TX → **10 / GPIO15 RX**. **8 / GPIO14 TX** → GPS RX if needed. Raspberry Pi documents `dtoverlay=uart0-pi5` for these pins. | Verify actual breakout supply and TX voltage and a separate device node from ECG. Capture NMEA at the module's verified settings, with no-fix and stale statuses. |
| BP and buzzer | HX710B OUT/SCK → **29 / GPIO5** and **31 / GPIO6**. Pump and valve controls use **32 / GPIO12**, **36 / GPIO16**, **37 / GPIO26**. Buzzer driver uses **18 / GPIO24**. | Verify pressure-sensor model and range, hold drivers off in reset and fault states, and qualify the complete actuator switching path under measured load. |
| Zigbee | Existing XBee on the CP2102 USB path. | Keep the USB transport independent of both GPIO UARTs. Check capture, fragmentation and acknowledgements with the existing 84-byte packet limit. [Sender v2 protocol](../../Sender_v2/ZIGBEE_PROTOCOL.md) |
| Power | Pi 5 bench supply and a separately rated protected 12 V bench rail for pump/valves and dock conversion. Join the 12 V return to Pi ground only on the host side where the selected driver needs that reference. | Confirm the actual pack label, BMS/charger, panel Vmp/Voc and loaded rail margins. A buck can only maintain the 12 V rail while pack voltage under load exceeds its output and dropout. Check Pi supply headroom, USB-C delivery, fuse/wiring ratings, dock simultaneous current and brownouts. |

The owned IRF520N boards have no demonstrated 3.3 V switching margin. An IRF520
on-resistance rating at 10 V gate drive gives no guarantee at 3.3 V. Select or
qualify a driver at the actual gate drive, pump startup and valve current and
verify flyback polarity at each load. The draft shows one valve on the manifold
and leaves the second valve's pneumatic role unspecified. Define that role, a
power-loss vent, independent pressure limit, manual release and failure behavior.
HX710B output is raw pressure until calibration and a validated BP method or
supported BP donor interface establish systolic and diastolic values.

References for the electrical review
[Raspberry Pi UART overlays](https://github.com/raspberrypi/firmware/blob/master/boot/overlays/README),
[RP1 pin functions](https://github.com/raspberrypi/linux/blob/rpi-6.12.y/arch/arm64/boot/dts/broadcom/rp1.dtsi),
[Arduino Nano](https://docs.arduino.cc/hardware/nano/),
[TI ADS1115 absolute maximum ratings](https://www.ti.com/lit/ds/symlink/ads1115.pdf),
[Vishay IRF520 characteristics](https://www.vishay.com/docs/91017/irf520.pdf).

## Module 2, ESP32 weight and height station

| Draft connection | Review and acceptance |
|---|---|
| HX711 DT → GPIO19, SCK → GPIO18. VL53L0X SDA/SCL → GPIO21/22, expected `0x29`. Draft supplies both from ESP32 3V3. | Confirm the ESP32 board, amplifier model, load-cell bridge type and breakout supply requirements. Identify three-wire half-bridge center taps and polarity by measurement before using the PDF's bridge table. A four-wire full bridge requires its own wiring. |
| Four load cells plus a telescopic ToF fixture. | Use a rigid platform with test weights. Check tare, calibration, center/corner loading, repeatability and return to zero. Measure a fixed vertical reference and keep the measurement inside the sensor's usable range and geometry. Publish invalid/null on timeout or obstruction. |
| One labelled 4500 mAh 21700, TP4056, AO3401 dock cutoff, MT3608 to ESP32 VIN. GPIO34 reads the switched cell through the draft divider. | Verify the charger protection and the mapping of B−/OUT−/IN−, boost output across full cell range, peak load, onboard USB backfeed, keying, safe contact sequencing and that docking cuts the station load. Measure the master's eight-hour runtime with battery cutoff and realistic BLE/sensor duty. |
| Reference sketch sends raw weight and distance text over BLE. | The sketch is embedded in the draft. It uses raw counts and no pairing or patient/session identity. The initial HX711 ready timeout does not bound each later conversion in `read_average(5)` or tare. Test sensor disconnection without hanging and a BLE reconnect without reassigning a measurement. Associate measurements using source time, sequence and quality at the Pi 5. |

## Module 3, detachable controller

| Draft connection | Review and acceptance |
|---|---|
| Raspberry Pi 2 first trial, Pi Zero 2 W fallback in the current inventory. | The master uses Pi Zero 2 W as the target. The Pi 2 trial requires USB Wi-Fi and Bluetooth dongles. Verify board revision, radio reconnect, the matching board/camera CSI ribbon, HDMI video, USB touch and display power. |
| GY-906 and INA219 on I²C, Pi physical **3/5**, expected `0x5A/0x40`. INMP441 BCLK/WS/data → **12/35/38**, one microphone left and one right. | Verify voltages and pull-ups with the actual breakouts and two distinct synchronized audio channels on the installed image. Retain original image/audio and capture times. IR output is surface temperature. |
| One 21700, INA219 in series with cell positive, a 1S power-path charger/boost, dock sense on **22 / GPIO25**, laser driver on **16 / GPIO23**. | The charge-and-run board remains unspecified. Check shunt drop, worst-case load, charge/operate transition and clean shutdown if power falls. Verify corrected dock-sense levels and off-state current. Leave the laser disconnected until its rating, driver defaults and optical use are reviewed. |
| Bluetooth lightweight data/control and local Wi-Fi for images/audio to Pi 5. | Define pairing, patient/session binding, event ID and capture time, durable retry and backpressure. Verify one control/status exchange and actual image and audio transfer with external internet off. Delay a transfer across a patient switch and check its original association. |

## Software and project acceptance

| Master scope | Status and next evidence |
|---|---|
| A. Sensor monitor | **Implemented but not fully verified.** The existing worker, filtering and quality states have local regression and dated Pi evidence. The updated bench circuit needs Nano firmware, a Pi UART reader, a battery driver and test records. Confirm retained sensors and real quality before declaring the new monitor verified. |
| B. Patient workflow | **Implemented but not fully verified.** Local fixed drafts, patient/session IDs, release to the gateway and Record Available exist. Required sensors and positional tolerances still reflect the current set. Retest readiness with the approved build and preserve the original identity and time in both partial and complete captures. |
| C. Gateway, cloud and website | **Implemented but not fully verified.** Existing v3 patient submissions and separate gateway/cloud acknowledgements have local tests and 12 November Pi/cloud records. The gateway validator still expects the existing five sensor groups, including for v3 submissions. Coordinate schema changes with the sender and website, retain read compatibility for old records, and test queues and delayed data through radio, internet and restart interruptions. The checked-in Firestore rules allow anonymous reads and deletes of patient records. Use synthetic demo records and complete the master access review before real-data release. |
| D. Three-module prototype | **In progress** at design/inventory level. Nano link, HX710B and actuators, GPS, battery monitoring, ESP32 build and Pi BLE client, controller app, docks and local module links await bench integration evidence. The 15 December scope still includes automatic BP transfer and the detachable links. The rough case/mock-up is suitable for the demonstration. Field-ready structure, ingress rating and clinical validation are later acceptance work. |
| E. Speech | **Implemented but not fully verified** for the standalone Hindi/Bengali IndicConformer tester. The dated Pi run used reference audio offline and tested a USB microphone. Two INMP441 channels, English and live multilingual patient-session capture, synchronization and field conditions remain open. The patient-linked speech path is **Not started / planned**. |
| F. Documents, VLM and Qwen | **Not started / planned.** Verify local report capture, preserve the original image, benchmark OCR/VLM and Qwen on Pi 5 with internet disabled and link summary statements to available evidence. Review output language, uncertainty, retention and authorized access. |
| Later scope | Consented patient/doctor access and staged wider language/dialect support remain **Not started / planned**. Thermal respiratory-rate sensing is conditional research for this product. Blood glucose belongs to B Immortals 2.0. Original-project publication and filing history are still open. See master Sections 7.5, 14.8 and 16. |

Source evidence for the status
[Sender v2 validation](../../Sender_v2/VALIDATION.md),
[readiness implementation](../../Sender_v2/patient_sender.py),
[gateway validator](../../Receiver_v2/main.py),
[gateway validation](../../Receiver_v2/VALIDATION.md),
[Firestore rules](../../Website/firestore.rules),
[speech validation](../../Speech_Test_Phase3/VALIDATION.md).

### Sequence for the 15 December demonstration

1. Confirm actual board markings, supply and connector ratings and which ECG
   revision is on the bench. Close the GPIO, ECG and BP build issues before
   applying power to the affected circuits. Bring up M2 on USB with test
   weights and M3 on rated bench supplies while M1 ECG is checked with a
   simulator. Record the netlist, board IDs and measured rail ranges.
2. Integrate firmware in the order needed for a complete encounter. Bring up
   Nano ECG and the Pi reader, approve and configure the required sensors, then
   add calibrated scale/height, tab links, GPS, battery and bench BP telemetry.
   If no supported systolic/diastolic source is ready, report automatic BP
   transfer as an open milestone item and label raw pressure accordingly.
3. With external internet off, capture a synthetic patient's vitals, weight,
   height, image and audio in the same session and confirm a durable local
   result. Exercise module loss, radio loss, restart and retry. Reconnect the
   gateway to the internet and verify one history entry with its original
   capture time and distinct gateway and cloud acknowledgements.
4. Record the release, test date, target hardware and evidence for each result.
   Joint bench integration, runtime, clinical and field acceptance remain open
   until the relevant tests are performed.

## Review evidence and inventory

The Windows project runner passed 22 receiver, 18 patient/ECG and 21 model-free
speech tests, plus website lint, types, 13 tests and the production build.
The local Firestore emulator passed nine rules tests. Synthetic probes reproduced
the parser, readiness and gateway-schema issues above. The legacy sender suite
was skipped by the runner because it needs Linux. Local source hashes match the
listed Sender v2 and Receiver v2 runtime files. Both dated manifests still
reference their removed duplicate `project.md` manuals. The speech manifest
matches its listed source files. A current physical inspection of the prototype
and new Pi, cloud or clinical tests remain open.

The inventory records the Arduino Nano with count and board variant pending,
and one EL817GAS10 documented in the circuit guide.
The circuit guide's one-Nano entry is a build quantity. Pricing and actual
availability for the demo still need confirmation from the stock record.
[Editable inventory](bom/Inventory.xlsx) · [Written inventory](bom/Inventory.md)
