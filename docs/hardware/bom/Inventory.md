# Immortals hardware inventory

Updated 9 December 2026 from the owner's stock count, the Module 3 build and the
Rana Electronics register. The [editable inventory](Inventory.xlsx) has a
`Module 3 qty` column. Filter it to quantities greater than zero to see the
parts assigned to the weight and height station.

## Module 3 parts in use or allocated

| Stock entry | Module 3 qty | Use in this build |
|---|---:|---|
| ESP32 board | 1 | Runs the scale firmware and sends readings over USB or Bluetooth. |
| Three-wire half-bridge load cells | 4 | Four wired as one bridge. The fifth cell is a spare. |
| HX711 load-cell amplifier / ADC board | 1 | Reads the bridge on channel B at gain 32. |
| VL53L0X time-of-flight distance sensor module | 1 | Measures the distance from the sensor face to the target. |
| PSSS POWER 21700 Li-ion cells | 1 | Single-cell battery supply. |
| TP4056 USB-C single-cell Li-ion charging modules | 1 | Charges the 21700 cell from the dock. Board protection variant still to confirm. |
| MT3608-style adjustable DC-DC boost converter | 1 | Provides the 5 V rail. The only unit is allocated to Module 3. |
| MBR4045PT Schottky rectifier diodes | 1 | Dual diode feeds the booster from the battery or the dock. |
| Magnetic pogo-pin dock connectors | 1 mating pair | Two contacts carry dock 5 V and return. |
| Green perforated prototyping boards | 1 | Temporary platform over the four cells while the mount is being made. |

The electronics sit on a separate brown perforated board with hookup wire and
jumper leads. Its purchase source is unconfirmed. The XL6009E1 stays in spare
stock. Module 2 still needs its own battery regulator.

Laptop USB powered the sensor checks. The ESP32 reported raw weight counts
and LiDAR distance. Weight calibration is paused until the four-cell mount is
ready. The height reference, battery operation, dock transitions and charge
termination still need verification. [Bench notes](../../../Module3_Scale/tests/BENCH.md) ·
[Module 3 wiring](../MODULE3_SCALE_WIRING.md)

## Other inventory

The archived purchasing BOM identifies existing hardware in Tables 1, 3 and 4 under its original numbering. Rows O01–O05
in the prototype workbook corroborate five entries. The editable BOM records
the existing ECG leads, and the master plan documents the open battery and
solar panel specifications.
[Module BOM](../../../archive/documentation/2026-12-09/hardware/bom/Immortals_Purchase_BOM_by_Module_v2.pdf) ·
[Prototype workbook](history/Immortals_Prototype_BOM_2026-11-16.xlsx) ·
[Editable BOM](Immortals_Purchase_BOM.xlsx) ·
[Master plan, Sections 3.4 and 16.5](../../planning/IMMORTALS_MASTER_PROJECT_DOCUMENT_v2.md)

| Item | Quantity recorded | Source | Identification or count notes |
|---|---:|---|---|
| Raspberry Pi 5 | 2 | Owner, 3 Dec 2026 | One for the sender suitcase and one for the receiver gateway. |
| Raspberry Pi 2 | 1 | Owner, 3 Dec 2026 | Received from Amazon. Earlier tab bench-trial option. |
| Raspberry Pi Zero 2 W | 1 | Owner, 3 Dec 2026 | Module 2 touchscreen tab target. Last reported in use on another project. |
| ESP32 board | 1 | Owner, 2 Dec 2026 | Module 3 controller. USB identified an ESP32-D0WD-V3 rev. 3.1 with a CH9102 USB bridge. |
| Three-wire half-bridge load cells | 5 | Owner, 8 Dec 2026 | Four wired to the HX711, one spare. Red is the centre tap. Capacity unconfirmed. |
| HX711 load-cell amplifier / ADC board | 1 | Owner, 3 Dec 2026 | Module 3 bridge inputs B+ and B−. The ESP32 reads channel B at gain 32. |
| Zigbee module | 2 | Owner, 3 Dec 2026 | One for the sender and one for the receiver gateway. |
| 64 GB SD cards | 3 | Owner, 3 Dec 2026 | Purchased. Card form factor pending. |
| Waveshare 7-inch touchscreen | 1 | Module BOM, Table 3 | Exact model and connector details pending. |
| Raspberry Pi 5 MP camera module with cable | 1 | Owner, 3 Dec 2026 | Purchased. Fixed focus with 1080p video. Sensor model and cable connector type pending. |
| AD8232 ECG module | 1 | Owner, 3 Dec 2026 | Confirmed on hand as part of the existing wired sensor set. |
| Arduino Nano | Count pending | Owner, 8 Dec 2026 | M1 ECG sampler. Draft specifies 5 V ATmega328P. Confirm board variant and stock count. |
| EL817GAS10 optocoupler | 1 | Build guide, 4 Dec 2026 | Surface-mount part for the draft M1 ECG UART link. Verify package marking. |
| ECG lead wires | Count pending | Owner, 3 Dec 2026 | Lead wires confirmed on hand. Count and connector type pending. |
| ADS1115 ADC module | 1 | Module BOM, Table 1 | Part of the existing wired sensor set. |
| MAX30102 optical sensor module | 1 | Module BOM, Table 1 | Part of the existing wired sensor set. |
| Orange main drone battery pack | 1 | Module BOM, Table 4 | Checklist description is Orange 4S LiPo, 14.8 V, 5,200 mAh, 40C. Actual pack label, chemistry, cell count and capacity are pending confirmation. |
| Solar panel | 1 | Module BOM, Table 4 | Nominal 12 V. Checklist lists 500 mA (about 6 W). Panel label and electrical ratings are pending confirmation. |
| Magnetic pogo-pin dock connectors | At least 1 mating pair | Owner, 8 Dec 2026 | One two-pin pair allocated to Module 3. The BOM calls for two mating pairs. Total pair count unconfirmed. |
| Existing blue DC-DC buck converter board | 1 | Module BOM, Table 4, Pi 5 supply note | Exact model and continuous current rating pending. |

## Rana Electronics purchases

All **27 bill lines total ₹6,075**. Quantities are the recorded purchase
quantities. Photo counts and identification limits are noted where recorded.
[Purchase register workbook](Immortals_Rana_Electronics_Purchase_Register_UPDATED.xlsx) ·
[Written register and photo notes](Immortals_Rana_Electronics_Purchase_Register_UPDATED.md)

| Bill line | Item | Quantity on bill | Line amount (₹) | Identification or count notes |
|---:|---|---:|---:|---|
| 1 | u-blox NEO-6M V2 GPS/GNSS module | 1 | 300 | Label reads NEO-6M-0-001. |
| 2 | ECG electrode pad packs | 2 packs | 180 | Owner confirmed two packets. Pad type and count per packet pending. |
| 3 | 5 V buzzer | 2 | 50 | Active/passive type pending. |
| 4 | HX710B-style digital pressure sensor module | 1 | 200 | Red breakout with a pressure port. Exact IC and pressure range pending. |
| 5 | HiClass 12 V DC air pump | 1 | 470 | Housing marked “12V 555 high speed”. Current, pressure, flow and duty-cycle ratings pending. |
| 6 | IRF520N MOSFET driver module | 3 | 170 | One board identified from its marking. Markings of the other two are pending. |
| 7 | VL53L0X time-of-flight distance sensor module | 1 | 190 | Connected over 3.3 V I²C. Raw distance received on USB. Height reference pending. |
| 8 | INMP441 digital I²S MEMS microphone module | 2 | 320 | Model confirmed by the owner. Breakout pin labels pending. |
| 9 | GY-906 infrared surface-temperature sensor breakout | 1 | 700 | Likely MLX90614 family. Exact variant and pinout pending. |
| 10 | Wired brass laser emitter module | 1 | 50 | Input voltage, wavelength and optical power pending. |
| 11 | Hi-Link B0505S-1WR3 isolated DC-DC converter | 1 | 110 | Photo shows the part number. Likely 5 V input, 5 V output, 1 W. |
| 12 | XL4015-style adjustable CC/CV buck converter | 1 | 140 | Two screw-terminal ports, two trimmers and an R050 shunt. Exact controller marking pending. |
| 13 | INA219 current/voltage sensor module | 1 | 120 | R100 shunt. Board label lists 0–26 V bus, 3.2 A maximum and 3–5 V logic supply. Electrical ratings pending verification. |
| 14 | LM2596 DC-DC buck converters | 3 | 200 | One LM2596S-based unit photo-confirmed. The other two units and their markings remain unverified. |
| 15 | DS18B20 stainless-steel three-wire temperature probe | 1 | 90 | Owner identified the bill entry “18B20”. Wire mapping pending. |
| 16 | AMS1117-3.3 V linear regulator module | 1 | 50 | PCB marked YP-8. Exact IC suffix pending. |
| 17 | PSSS POWER 21700 Li-ion cells | 2 | 400 | One allocated to the scale. Cell label lists 4,500 mAh, 3.7 V, 16.65 Wh and 3C. |
| 18 | TP4056 USB-C single-cell Li-ion charging modules | 2 | 60 | Owner has one for Module 3. Two were billed and photographed with B+/B− and OUT+/OUT−. Protection variant pending. |
| 19 | MT3608-style adjustable DC-DC boost converter | 1 | 70 | Sole booster of this type allocated to Module 3. Board layout matches MT3608. IC marking unconfirmed. |
| 20 | XL6009E1 DC-DC boost converter module | 1 | 90 | Spare. Its rated input starts at 5 V, above the single cell's 4.2 V maximum. |
| 21 | MBR4045PT Schottky rectifier diodes | 3 | 110 | One dual Schottky allocated to the scale battery and dock feed. Part identified from its marking. |
| 22 | 24 V, 5 A switched-mode power supply | 1 | 670 | Recorded specification from the purchase register. |
| 23 | KING SHENG 12 V normally closed single-way solenoid valves | 2 | 520 | Valve type and voltage are from the label. Flow direction and coil current pending. |
| 24 | Toggle switch | 1 | 45 | Voltage and current ratings pending. |
| 25 | Glue gun | 1 | 450 | Workshop tool. |
| 26 | Green perforated prototyping boards | 2 | 220 | One green board serves as the test platform. Bill wording is “New Board 12×8”. Dimensions and sidedness unconfirmed. |
| 27 | Hot-glue sticks | 10 | 100 | Workshop consumables. |
