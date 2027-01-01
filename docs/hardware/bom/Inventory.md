# AMAR hardware inventory

Updated 10 December 2026 from the owner's stock count, the Module 3 build and the
Rana Electronics register. On 12 December 2026 the owner reallocated the single
INA219 current monitor to the Module 1 main pack, so the tab no longer has one.
The [editable inventory](Inventory.xlsx) has a
`Module 3 qty` column. Filter it to quantities greater than zero to see the
parts assigned to the weight and height station.

For the Module 1 Pi 5 suitcase unit, use the [Module 1 pick list and wiring guide](../MODULE1_MAIN_WIRING.md).
It gives the quantity needed for one unit, its battery-fed Zigbee connection and both dock outputs. [Printable Module 1 guide](../MODULE-1_WIRING_GUIDE.pdf)

For the Pi Zero 2 W tab, use the [Module 2 pick list and wiring guide](../MODULE2_TAB_WIRING.md).
It gives the quantity needed from each stock entry and identifies the cables,
power hardware and connectors still to confirm. [Printable Module 2 guide](../MODULE-2_WIRING_GUIDE.pdf)

## What is still needed for battery operation

| Stock decision | Required for the portable prototype |
|---|---|
| One recorded shortage | Obtain one additional 1S-to-5 V booster for Module 2. The owner selected a second MT3608-style board. Check the tab's peak load and the board's continuous rating at low cell voltage before buying. Use a higher-current model if needed. The one owned MT3608 stays in Module 3. |
| Main pack and dock protection | Identify the Orange pack and any built-in protection. Provide pack-matched low-voltage cutoff, a pack fuse and holder, and two current-limited dock outputs. Check the owned switch's DC/inrush rating. |
| Main pack charging | An earlier guide mentions an external balance charger. Locate it and confirm chemistry, cell count, charge current and balance connector. Obtain a matched charger if it cannot be used. A battery run can start with an externally charged pack. The lid solar feature separately needs a compatible lithium solar charge controller. [Earlier charger reference](../../../archive/documentation/2026-12-09/Immortals_Wiring_Guide.md) |
| Pi 5 and Zigbee | One blue buck is on hand. A regulated battery-to-USB-C source with the Pi 5's 5.1 V / 5 A-class delivery, suitable cable and thermal margin still needs qualification. Obtain a suitable source/cable if the existing hardware cannot meet it. The Module 1 XBee uses the battery-powered Pi's USB data port. Check its existing CP2102 carrier, antenna and data connection. |
| Tab and scale | Two complete two-pin mating pairs, two TP4056 chargers and two MBR4045PT packages cover the two docks and their detachable sides. Check contact ratings and polarity, charger protection and charge settings, and cell holders/leads. One 21700 is available to trial on the tab. The specified flat 1S 3,000 mAh tab pack is unlisted. |
| Tab battery telemetry | The single INA219 is allocated to Module 1, so the tab cannot report its own pack voltage or current. Add a second monitor, or a divider into an ADC, only if the tab must report its own battery. |
| Actuators | Check the owned drivers at 3.3 V and verify that the XL4015 holds 12 V at minimum loaded pack voltage. The main-unit circuit gives the clamp connections and ratings to check on the parts in stock. |
| Module 0 gateway status display | **Not owned / not in recorded stock:** obtain one 0.96-inch blue 128 x 64 SSD1306 I2C OLED module (address 0x3C or 0x3D) plus one TTP223 capacitive touch module or momentary panel push button (and optional second button) before fitting the optional display in the [Module 0 wiring guide](../MODULE0_GATEWAY_WIRING.md). The feature stays disabled in `receiver_config.json` until the parts are fitted and Pi-verified. |

The Pi 5 USB-C wall adapter and 24 V / 5 A mains supply are owned bench equipment. The battery acceptance test runs with both unplugged. The full [Module 1 parts list](../MODULE1_MAIN_WIRING.md) also covers ECG passives, buzzer parts and pressure fittings. The [Module 2 parts list](../MODULE2_TAB_WIRING.md) covers display/touch cables, the camera ribbon and optional control parts.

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
stock. Module 2 still needs the additional booster identified above.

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
[Master plan, Sections 3.4 and 16.5](../../planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md)

| Item | Quantity recorded | Source | Identification or count notes |
|---|---:|---|---|
| Raspberry Pi 5 | 2 | Owner, 3 Dec 2026 | One for the Module 1 suitcase unit and one for the Module 0 gateway. |
| Raspberry Pi 2 | 1 | Owner, 3 Dec 2026 | Received from Amazon. Earlier tab bench-trial option. |
| Raspberry Pi Zero 2 W | 1 | Owner, 3 Dec 2026 | Module 2 touchscreen tab target. Last reported in use on another project. |
| ESP32 board | 1 | Owner, 2 Dec 2026 | Module 3 controller. USB identified an ESP32-D0WD-V3 rev. 3.1 with a CH9102 USB bridge. |
| Three-wire half-bridge load cells | 5 | Owner, 8 Dec 2026 | Four wired to the HX711, one spare. Red is the centre tap. Capacity unconfirmed. |
| HX711 load-cell amplifier / ADC board | 1 | Owner, 3 Dec 2026 | Module 3 bridge inputs B+ and B−. The ESP32 reads channel B at gain 32. |
| Zigbee module | 2 | Owner, 3 Dec 2026 | One XBee on the Module 1 Pi 5's powered USB/CP2102 carrier. One peer on the separate Module 0 gateway. |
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
| Magnetic pogo-pin dock connectors | 2 mating pairs | Owner, 10 Dec 2026 | Two complete two-pin pairs, one per detachable module. Previously recorded spend ₹1,897. Additional cost unreported. |
| Existing blue DC-DC buck converter board | 1 | Module BOM, Table 4, Pi 5 supply note | Candidate battery buck for the Pi 5. Identify model and test 5.1 V / 5 A-class USB-C delivery, cable and thermal margin. |
| Raspberry Pi 5 USB-C power adapter | 1 | Owner, 10 Dec 2026 | Wall adapter for Pi 5 testing only. Check its label and cable. Price unreported. |
| Pneumatic tubing | Count pending | Owner, 10 Dec 2026 | On hand for the BP circuit. Length, bore, pressure rating and port fit to verify. |
| Cuff bladder | Count pending | Owner, 10 Dec 2026 | On hand. Check the bladder port and rating. Use a rated vessel for initial pressure tests. |
| Pressure-release valve | Count pending | Owner, 10 Dec 2026 | On hand. Identify its action, rating and whether it is distinct from the two invoiced 12 V solenoids. |
| Assorted cables | Count pending | Owner, 10 Dec 2026 | On hand. Match ends, data support and current rating to each device. Quantities by type unreported. |
| Hookup and supply wiring | Count pending | Owner, 10 Dec 2026 | On hand. Gauge, insulation and current rating by circuit still to check. |
| Assorted resistors | Count pending | Owner, 10 Dec 2026 | On hand. Check required values, tolerances and power ratings against each circuit. |
| Assorted capacitors | Count pending | Owner, 10 Dec 2026 | On hand. Check capacitance, voltage ratings and polarity against each circuit. |

The owner also confirmed diodes on hand on 10 December. The three identified MBR4045PT packages are already on Rana line 21. Additional types and quantities were unspecified. The workbook records the confirmation on that line without adding a second count or cost.

The workbook carries forward ₹1,897 for the dock line. Its calculated ₹948.50 per pair spreads that recorded amount across two pairs. The owner confirmed quantity only. Total recorded spending remains ₹14,471.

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
| 12 | XL4015-style adjustable CC/CV buck converter | 1 | 140 | M1 12 V pump/valve rail. R050 shunt and two trimmers. Verify controller, dropout and combined actuator current. |
| 13 | INA219 current/voltage sensor module | 1 | 120 | R100 shunt. Board label lists 0–26 V bus, 3.2 A maximum and 3–5 V logic supply. Allocated to the Module 1 main pack on 12 December 2026; the tab has no battery monitor. Electrical ratings and pack peak current still need verification. |
| 14 | LM2596 DC-DC buck converters | 3 | 200 | Assign one 5 V buck per case dock. Third spare if all three qualify. Only one LM2596S board marking was photo-confirmed. |
| 15 | DS18B20 stainless-steel three-wire temperature probe | 1 | 90 | Owner identified the bill entry “18B20”. Wire mapping pending. |
| 16 | AMS1117-3.3 V linear regulator module | 1 | 50 | PCB marked YP-8. Exact IC suffix pending. |
| 17 | PSSS POWER 21700 Li-ion cells | 2 | 400 | One for M3, one available for an M2 prototype trial. Label 3.7 V, 4,500 mAh, 16.65 Wh, 3C. Check protection, current and holders. |
| 18 | TP4056 USB-C single-cell Li-ion charging modules | 2 | 60 | One per detachable module. Both photographed with B+/B− and OUT+/OUT−. Verify protection, ground paths and charge setting. |
| 19 | MT3608-style adjustable DC-DC boost converter | 1 | 70 | Only owned unit assigned to M3. M2 needs one additional booster sized for the tab load. Board layout matches MT3608, IC unconfirmed. |
| 20 | XL6009E1 DC-DC boost converter module | 1 | 90 | Spare. Its rated input starts at 5 V, above the single cell's 4.2 V maximum. |
| 21 | MBR4045PT Schottky rectifier diodes | 3 | 110 | One package each for M2 and M3, one for M1 clamps. Owner confirms diodes on hand, 10 Dec. Additional types and quantities unreported. |
| 22 | 24 V, 5 A switched-mode power supply | 1 | 670 | Mains bench supply. Can feed an external balance charger only if its input accepts 24 V. |
| 23 | KING SHENG 12 V normally closed single-way solenoid valves | 2 | 520 | Valve type and voltage are from the label. Flow direction and coil current pending. |
| 24 | Toggle switch | 1 | 45 | Voltage and current ratings pending. |
| 25 | Glue gun | 1 | 450 | Workshop tool. |
| 26 | Green perforated prototyping boards | 2 | 220 | One green board serves as the test platform. Bill wording is “New Board 12×8”. Dimensions and sidedness unconfirmed. |
| 27 | Hot-glue sticks | 10 | 100 | Workshop consumables. |
