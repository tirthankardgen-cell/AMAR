# Module 1 — Raspberry Pi 5 main unit

Parts and wiring for **one battery-powered Module 1 suitcase unit**, checked against the owner's 10 December 2026 stock update. The main pack runs the Pi 5, its USB Zigbee radio, sensors, actuators and both charging docks. The tab and scale each run from their own cell when detached. The gateway has its own supply. “Stock” is the project-wide recorded quantity. [Stock ledger](bom/Inventory.md) · [Inventory workbook](bom/Inventory.xlsx)

```text
Orange pack -> matched protection -> fuse -> DC switch -> switched positive
Each branch below takes switched positive and protected pack return.
  +-- Pi buck + USB-C source -> Pi 5 -> USB/CP2102 -> XBee )) Zigbee (( gateway
  +-- XL4015 12 V -----------> three drivers -> pump, valve 1, valve 2
  +-- tab LM2596 5 V --------> branch current limit -> two-pin tab dock
  +-- scale LM2596 5 V ------> branch current limit -> two-pin scale dock
```

**Choose the ECG wiring first.** With the current Module 1 v2 software, keep the AD8232 on ADS1115 A0/A1/A2 and leave the battery divider disconnected. The isolated Nano circuit and battery monitor are a later, coordinated hardware/software change. Use an ECG simulator for either circuit and a pressure-rated rigid vessel for the BP bench. Human-connected ECG and cuff operation require separate electrical and pressure-safety acceptance. [Implementation status](../planning/IMPLEMENTATION_STATUS.md)

## Module 1 — required parts missing from inventory

For one suitcase. These items have no separate stock entry in the 10 December ledger. Check assemblies for built-in protection and locate the bench equipment before ordering.

| Item and quantity | When it is needed |
|---|---|
| Main DC fuse and holder — 1 set | At the main pack output. Select the rating after identifying the pack and measuring peak load. |
| Pack-matched protection/BMS — 1 | Required for portable use if the pack lacks verified cell protection and low-voltage cutoff. Choose the series count from the pack label. |
| Pi 5 battery-to-USB-C source — 1 | The blue buck is owned. If it regulates at full load, complete it with compatible 5 V / 5 A source negotiation if absent. Otherwise use one complete Pi-rated DC supply. |
| 5 V dock current limiters — up to 2 | One protected output per dock. Fit a limiter on each branch whose buck lacks suitable protection at the contact rating. |
| Pack-compatible balance charger — 1 | The older build guide mentions an external charger. Locate it and confirm the pack match before purchasing. |
| Small NPN transistor — 1 | Buzzer switch, for example a 2N2222 of sufficient current rating. |
| Pressure manifold — 1 assembly | For the proposed BP circuit. Include a metering orifice for Valve 1 if it lacks an integral restriction. Check the pump's built-in non-return action before deciding on an external check valve. |
| Reference gauge, pressure-rated rigid vessel and ECG simulator — 1 each | Bench equipment. Borrow or locate these before testing the pressure and ECG circuits. |

**For specific revisions.** Lid charging needs one matched solar charge controller. The isolated ECG revision may need one EL817 package adapter if its footprint does not fit. The battery-sense revision needs one power-off-safe ADC input disconnect or protector. A 12 V buck-boost or 3.3 V-compatible actuator drivers are replacements only if the owned XL4015 or IRF520N boards fail their load checks.

**Earlier sensor build.** Module 1 v2 polls a BMP180 and a DHT22, one each. Both were historically documented and neither has a stock row. Check the assembled Module 1 main unit before sourcing. The directly connected IR sensor also needs locating if retaining the old recording gate while the inventoried GY-906 is on the tab.

## Pick list — computer, radio and sensors

| Inventory item | Stock | Pick for one Module 1 |
|---|---|---|
| Raspberry Pi 5 | 2, including the gateway Pi | 1 Module 1 suitcase unit. |
| 64 GB SD cards | 3, form factor unconfirmed | 1 microSD boot card for the Pi 5 slot. |
| Zigbee module (XBee) | 2, including the gateway radio | 1 Module 1 radio with its existing CP2102 USB carrier. |
| Green perforated prototyping boards | 2, one used for the Module 3 platform | 1 for the suitcase. Check both copper faces, space for the ECG isolation gap and available area before also cutting a tab carrier from this board. |
| AD8232 ECG module | 1 | 1, reused in either ECG circuit. |
| ECG lead wires | Count pending | 1 compatible three-lead set. Check the jack and RA/LA/RL markings. |
| ECG electrode pad packs | 2 packs, pad count per pack unknown | Three compatible pads per set when approved for use. The bench uses a simulator. |
| ADS1115 ADC module | 1 | 1. Reads ECG now, or battery voltage after the Nano change. |
| INA219 current/voltage monitor | 1 | 1 for the main pack, with its shunt in the protected positive lead. Not fitted on the tab. |
| MAX30102 optical module | 1 | 1 for optical pulse and estimated SpO2. |
| u-blox NEO-6M V2 GPS | 1 | 1 for the proposed GPS input. Check the breakout supply and antenna. |

## Pick list — isolated ECG, pressure bench and alert

| Inventory item | Stock | Pick for the proposed circuit |
|---|---|---|
| Arduino Nano | Count pending | 1 classic 5 V ATmega328P Nano. Confirm the board variant and count. |
| Hi-Link B0505S-1WR3 | 1 | 1 isolated 5 V to 5 V converter for the Nano and ECG regulator. |
| AMS1117-3.3 V module | 1 | 1 for the isolated AD8232 supply. Check the YP-8 board pin labels. |
| EL817GAS10 optocoupler | 1 | 1 for one-way ECG data. Confirm the surface-mount package and pin 1. |
| HX710B-style pressure board | 1 | 1. Identify the fitted transducer, voltage and pressure range. |
| HiClass 12 V DC pump | 1 | 1. Measure start/run current within the pump's rating. |
| KING SHENG 12 V normally closed valves | 2 | 2 coils, each with its own driver. Both close on loss of power. |
| IRF520N driver modules | 3 billed, one board marking confirmed | 3 switching channels, one per load. Qualify 3.3 V control or fit suitable drivers. |
| MBR4045PT dual Schottky rectifiers | 3 packages | 1 available for actuator clamps after reserving 1 each for the tab and scale. Check onboard clamps on all three drivers. |
| 5 V buzzer | 2 | 1 for Module 1 with an external transistor, 1 allocated to the Module 2 tab. Identify active/passive type and current. |

## Pick list — power and charging docks

| Inventory item | Stock | Pick for one Module 1 |
|---|---|---|
| Pi 5 USB-C wall adapter | 1, owner-confirmed | Bench testing only. Read its output profiles and check its cable. Portable operation uses the battery-fed Pi supply. |
| 24 V, 5 A switched-mode supply | 1 | Bench DC input for suitably rated converters. Remove for the battery test. |
| XL4015-style CC/CV buck | 1 | 1 for the regulated 12 V rail. Set voltage and current limit before fitting loads. |
| LM2596 bucks | 3 billed, one board marking confirmed | Pick 2. Each takes power from the switched pack and supplies one separately protected 5.0 V dock. Verify both boards and their continuous output current. |
| Magnetic pogo-pin connectors | 2 complete two-pin mating pairs | Fit one pair between case and tab and one between case and scale. Each has a case half and a device half. Verify orientation and contact ratings. |
| Orange main drone battery | 1 | 1 for portable power after label and connector identification. The 4S, 14.8 V, 5,200 mAh description is provisional. |
| Solar panel | 1 | 1 for the proposed lid charging input. The nominal 12 V, 500 mA description needs label/measurement confirmation. |
| Toggle switch | 1 | 1 on the protected battery output if its DC and inrush ratings suit the complete load. |
| Blue DC-DC buck board | 1 | Candidate for the portable Pi supply only. Model, continuous rating and Pi 5 power delivery are unconfirmed. |

The DS18B20 and XL6009E1 stay spare. The GY-906, camera, microphones, aiming emitter and display belong to the tab. The single INA219 is allocated to the main pack, so the tab has no battery monitor. The one owned MT3608 goes to the scale. The tab needs another suitably rated booster. Each detachable unit has one TP4056 and one dual Schottky on its side of the dock. [Tab wiring](MODULE2_TAB_WIRING.md) · [Scale wiring](MODULE3_SCALE_WIRING.md)

## Pick list — connections and workshop stock

| Circuit | What to select for assembly |
|---|---|
| Pi, radio and wiring | Pick the USB data cable, hookup wire and rated supply leads from owner-confirmed stock. Match the terminals, headers and keyed connectors, then locate the CP2102/XBee carrier and antenna. |
| Isolated ECG | 1 each of 470 Ω and 2.2 kΩ. The converter draft also specifies 1 each of 270 Ω, 4.7 µF, 10 µF and 0.1 µF. Confirm preload and capacitance against the fitted converter and regulator data. Allow a suitable EL817 adapter/footprint, any required regulator capacitors and access to an ECG simulator. |
| Battery sense | 1 each of 68 kΩ, 15 kΩ and 0.1 µF, plus a means of disconnecting or protecting the ADC input when it loses power. The INA219 needs no passives beyond its own board and the I²C wiring. |
| Pressure and buzzer drivers | 3 × 10 kΩ pull-downs, 1 × 1 kΩ base resistor and 1 rated small NPN (e.g. 2N2222). Confirm three qualified load switches and three clamp paths. Add a buzzer clamp if magnetic. |
| Pneumatics | The owner confirms tubing, bladder and a pressure-release valve. Check bore, port fit, pressure rating and release action. Pick the two billed 12 V normally closed solenoids. Trace each to its driver and labelled manifold branch. |
| Loose passives | The owner confirms resistors, capacitors and diodes. Select the values above from stock and verify the ratings for the fitted components. The three identified MBR4045PT packages retain their existing allocations. |

## Bench power and grounds

Pi header numbers below are **physical pins**. GPIO numbers use **BCM**. “Host GND” means Pi ground, for example pin 6 or 9. “ISO GND” is the isolated converter output return. Wire with power removed. Set each converter with its load unplugged, then measure voltage and polarity at the destination under load. [Raspberry Pi power specifications](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/power-supplies.adoc)

| Source terminal | Destination terminal(s) and return |
|---|---|
| Owned Pi wall adapter | To Pi 5 USB-C power socket for testing. Check its rating against the load. Disconnect the battery USB-C source first. Insert the boot microSD. Pin 1 or 17 supplies host 3.3 V. Pin 2 supplies host 5 V for the buzzer and isolated converter primary. |
| 24 V supply DC + / − | With the battery disconnected, substitute this DC input at the XL4015 and the two dock bucks only after checking each board's input rating. Use an enclosed, appropriately earthed supply. Keep the Pi on its separate bench adapter. |
| XL4015 OUT+ / OUT− | Set to 12.0 V. Feed the three actuator driver power inputs. Return pump and coil currents directly to this rail return. Join host-referenced driver control ground to Pi GND at one point. |
| Each LM2596 OUT+ / OUT− | Set each to 5.0 V and feed only its own current-limited dock branch. Keep the two positive outputs and the Pi 5 V output separate. |
| Grounds on the carrier | Route host sensors and control returns to host GND. Keep the ECG secondary copper, ISO GND and all isolated test connections clear of host GND, the 12 V return, docks, chassis and USB. |

## Raspberry Pi 5 GPIO pin map

Look down on the component side with the USB and Ethernet ports towards you. The 40-pin header is on the right. Pin 1 is at the marked end in the inner column. Contact numbers are physical positions. GPIO labels use BCM numbering. GPS, isolated ECG and pressure controls show the proposed assignments. [Raspberry Pi GPIO orientation and numbering](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#gpio)

![Pi 5 header seen from above, with all 40 physical pin numbers, BCM labels and Module 1 connections](figures/pi5-module1-header.png)

## Pi 5 header — bench wiring card

Find the pin 1 mark on the board. Each row below is one pair of pins across the header. “Open” means leave that pin unwired. GND pins are internally common on the Pi. The card includes the proposed additions. Only the isolated ECG revision uses the EL817 connections.

| Physical pair | Odd-numbered pin | Even-numbered pin |
|---|---|---|
| 1 / 2 | 3.3 V, host sensors, INA219 and EL817 pull-up | 5 V, B0505S input and buzzer + |
| 3 / 4 | GPIO2, shared I²C SDA for ADS1115, MAX30102 and INA219 | 5 V, spare |
| 5 / 6 | GPIO3, shared I²C SCL for the same three boards | GND, sensor and primary-side return |
| 7 / 8 | GPIO4, DHT22 DATA if fitted | GPIO14, optional TX to GPS RX |
| 9 / 10 | GND, EL817 emitter | GPIO15, RX from GPS TX |
| 11 / 12 | GPIO17, open | GPIO18, open |
| 13 / 14 | GPIO27, open | GND, spare |
| 15 / 16 | GPIO22, optional MAX30102 INT | GPIO23, open |
| 17 / 18 | 3.3 V, GPS if breakout accepts 3.3 V | GPIO24, to buzzer driver |
| 19 / 20 | GPIO10, open | GND, GPS return |
| 21 / 22 | GPIO9, UART3 RX from EL817 collector | GPIO25, open |
| 23 / 24 | GPIO11, open | GPIO8, UART3 TX left open |
| 25 / 26 | GND, spare | GPIO7, open |
| 27 / 28 | GPIO0 / ID_SD, reserved and open | GPIO1 / ID_SC, reserved and open |
| 29 / 30 | GPIO5, input from HX710B OUT | GND, spare |
| 31 / 32 | GPIO6, output to HX710B SCK | GPIO12, to pump driver input |
| 33 / 34 | GPIO13, open | GND, spare |
| 35 / 36 | GPIO19, open | GPIO16, to valve 1 driver input |
| 37 / 38 | GPIO26, to valve 2 driver input | GPIO20, open |
| 39 / 40 | GND, spare | GPIO21, open |

Pi power enters through USB-C, the boot card uses the microSD slot and the XBee carrier uses a USB host port. Pump/valve load current and dock charging current use their own power wiring.

## Current Module 1 v2 — ECG, optical sensor and radio

| From | To |
|---|---|
| Pi pin 1 (3.3 V) / pin 6 (GND) | ADS1115 VDD / GND, MAX30102 breakout VIN / GND, and AD8232 3.3V / GND. Tie AD8232 SDN high to this 3.3 V if exposed and active-low on the fitted board. |
| Pi pin 3 / GPIO2 (SDA) | ADS1115 SDA and MAX30102 SDA on I²C bus 1. |
| Pi pin 5 / GPIO3 (SCL) | ADS1115 SCL and MAX30102 SCL. Verify breakout power compatibility and 3.3 V bus pull-ups. |
| ADS1115 ADDR | Host GND for address 0x48. Leave A3 and ALERT/RDY open. |
| AD8232 OUTPUT | ADS1115 A0. This is the ECG waveform input. |
| AD8232 LO+ and LO− | ADS1115 A1 and A2 respectively, both active high. Module 1 v2 reads both on the ADC. Leave historical Pi pins 11/13 free. |
| AD8232 RA, LA, RL jack | Corresponding labelled wires of the three-lead cable to the ECG simulator. Use the cable labels to establish the connections. |
| MAX30102 INT | Optional Pi pin 15 / GPIO22. Polling needs only power, ground, SDA and SCL. Address 0x57. Leave RD and IRD open. The extra GND pad may stay open. |
| Battery-powered Pi 5 USB host port | Plug in the Module 1 CP2102/XBee carrier via a USB data connection. VBUS and GND power the carrier. D+ and D− carry USB data. The carrier provides regulated radio VCC and matching logic levels. Check 3.3 V for the fitted XBee. Keep USB 5 V away from bare radio VCC. |
| CP2102 to Module 1 XBee on the carrier | TXD to XBee DIN, XBee DOUT to RXD, common GND. These traces are already on a fitted carrier. Attach its matching antenna. Leave the Pi header UARTs available for GPS and isolated ECG. |
| Module 1 antenna to gateway antenna | Over Zigbee to the second XBee on the separately powered gateway USB/CP2102 carrier. Both serial configurations use 115200 baud. On battery, send a dummy record and observe a durable gateway acknowledgement at the Pi 5. |

Keep optical heart rate and estimated SpO2 identified as MAX30102 measurements. ECG-derived rate belongs to the ECG source. [Module 1 ECG and sensor workers](../../Module1_v2/main.py) · [Module 1 radio configuration](../../Module1_v2/zigbee_config.json) · [Gateway radio configuration](../../Module0_v2/receiver_config.json)

## Earlier sensors still polled by Module 1 v2

| Device, if fitted | Power, return and signal |
|---|---|
| BMP180 (ambient pressure/temperature) | Compatible VCC to pin 1 (3.3 V), GND to pin 6, SDA to pin 3, SCL to pin 5. Expected 0x77. No stock row. |
| DHT22 (room temperature/humidity) | VCC to pin 1, GND to pin 6, DATA to pin 7 / GPIO4. A bare sensor needs a 4.7–10 kΩ pull-up from DATA to 3.3 V. Check for a fitted pull-up on a breakout. Leave NC open. No stock row. |
| HW-691 / MLX90614 (surface temperature) | On the earlier main unit, compatible VIN to pin 1, GND to pin 6, SDA to pin 3, SCL to pin 5. Expected 0x5A. The proposed build places the inventoried GY-906 on Module 2. |

The current automatic recording gate expects these groups. Changing which sensors are fitted requires matching software and a recording test with the actual sensor set. [Master sensor baseline](../planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md) · [Module 1 v2](../../Module1_v2/README.md)

## Proposed GPS and accessory links

| Endpoint | Module 1 connection |
|---|---|
| NEO-6M VCC / GND | Pi pin 17 (3.3 V) only if the breakout accepts it, and pin 20 (host GND). Otherwise use the board-specified supply and verify or translate the UART levels. Pi GPIO accepts 3.3 V logic. Fit the matching antenna at the module. |
| GPS TX / optional RX | GPS TX to pin 10 / GPIO15 (UART0 RX). Pin 8 / GPIO14 (UART0 TX) to GPS RX only for configuration. Receive-only operation leaves GPS RX open. Check the UART0 overlay, device node and console ownership. Start the NMEA check at 9600 baud, 8N1, and verify the receiver setting. |
| Module 2 tab | Pi 5 Bluetooth for control/small readings and local Wi-Fi for images and audio. Power arrives at the tab's charger via its dock. Camera, touch, microphone and I²C leads terminate on the tab. |
| Module 3 station | Pi 5 Bluetooth Low Energy receives the station's readings. The dock carries power only. Station USB serial at 115200 baud is a bench interface. Pi collection and patient binding still need integration. |

Leave UART hardware flow control off for these signal assignments. Enabling CTS/RTS on UART0 would claim GPIO16, the valve 1 control. [Pi 5 UART overlay reference](https://github.com/raspberrypi/firmware/blob/master/boot/overlays/README) · [Hardware and software interfaces](../architecture/HARDWARE_INTERFACES.md)

## Proposed isolated ECG — power and signal

Move the AD8232 completely off the host supply, host GND and ADS1115 before assembling this revision. Use functional converter pin names and the manufacturer's drawing for the exact package. The B0505S crosses the barrier for power and the EL817 crosses it for data.

| Source or component | Destination and return |
|---|---|
| Pi pin 2 (5 V) / pin 6 (host GND) | B0505S +VIN / −VIN. The draft 4.7 µF input capacitor goes across these two input terminals. |
| B0505S +VO / 0V output | +VO is isolated 5 V. It feeds the classic Nano **5V** pin and AMS1117 VIN. Output 0V is ISO GND and feeds Nano GND, AMS1117 GND and AD8232 GND. Leave Nano VIN and USB open during operation. |
| Isolated 5 V to ISO GND | Draft 10 µF and 0.1 µF capacitors in parallel. The proposed 270 Ω preload is across these same terminals if the converter requires it. Check permitted capacitance, capacitor polarity, regulation and total load against the 1 W part. |
| AMS1117 VOUT | Isolated 3.3 V to AD8232 3.3V and SDN. Fit the regulator's specified local capacitors to ISO GND if absent from the board. |
| AD8232 OUTPUT, LO+, LO− | Nano A0, D2, D3 respectively. Verify lead-off high level at the Nano's measured supply. The RA/LA/RL cable terminates at the simulator. |
| Isolated 5 V and Nano D1/TX | Isolated 5 V through 470 Ω to EL817 anode (pin 1). Cathode (pin 2) to Nano D1/TX, which sinks LED current when low. |
| EL817 emitter / collector | Emitter (pin 3) to Pi pin 9 (host GND). Collector (pin 4) to pin 21 / GPIO9 (UART3 RX). Connect 2.2 kΩ from that collector to Pi pin 1 (host 3.3 V). Confirm package orientation before soldering. |
| UART3 TX | Pin 24 / GPIO8 stays open. Check the UART3 overlay and SPI pin ownership. Confirm idle high, 9600 baud, 8N1 and three-byte frames at 125 samples/s from a known simulator trace. |

Keep copper, mounting hardware, programming USB and grounded instruments from bridging the two sides. Verify rail isolation with power off, then loaded voltages, timing, lead-off and missing-frame behavior. Continuity and waveform tests alone cannot establish patient leakage safety. [ECG interface](../architecture/HARDWARE_INTERFACES.md) · [December circuit draft, ECG parts and passives](../../archive/documentation/2026-12-09/Immortals_Circuit_Build_Guide.pdf)

## Proposed pressure bench and buzzer — electrical wiring

| Source terminal | Destination terminal(s) |
|---|---|
| Pressure board VCC / GND | Pi pin 1 (3.3 V) / pin 6 (host GND) if the identified board supports 3.3 V operation. For a board requiring another supply, qualify the level interface before connecting either signal. |
| HX710B OUT / SCK | OUT to pin 29 / GPIO5 (Pi input). Pin 31 / GPIO6 (Pi output) to SCK. Read raw counts and check the zero against the reference gauge. |
| Pump control | Pin 32 / GPIO12 to pump driver SIG through its qualified 3.3 V control interface. Fit 10 kΩ from the control input to host GND for default off. |
| Valve 1 control | Pin 36 / GPIO16 to valve 1 driver SIG. Same 3.3 V interface and one 10 kΩ pull-down to host GND. |
| Valve 2 control | Pin 37 / GPIO26 to valve 2 driver SIG. Same 3.3 V interface and one 10 kΩ pull-down to host GND. |
| All three low-side driver boards | Power VIN+ / VIN− to 12 V / 12 V return. Logic GND to host GND. Verify the markings and any logic VCC requirement on each carrier. A 12 V load terminal must never feed a Pi GPIO. |
| Driver load outputs | On each verified low-side board, load V+ supplies its device's positive terminal. Switched V− returns that same device's negative terminal. Wire one driver each to the pump, valve 1 coil and valve 2 coil. Confirm any marked coil polarity. |
| Flyback clamp at each load | Cathode to load +12 V, anode to that load's switched negative. Keep the three switched negatives separate. Check for a rated onboard clamp and verify each load path before applying power. |
| Buzzer driver | Pin 18 / GPIO24 through 1 kΩ to NPN base. Emitter to host GND. Collector to buzzer −. Buzzer + to Pi pin 2 (host 5 V), subject to the measured load. Verify transistor pinout, current and buzzer type. A magnetic buzzer needs a clamp, cathode to +5 V. |

The IRF520N part number does not establish full switching at 3.3 V. Check the complete driver at actual pump start and coil current, including voltage drop and temperature. Use 3.3 V-rated logic-level drivers or a suitable gate driver where necessary.

After allocating one MBR4045PT to each detachable unit, **one identified dual package remains**. If two loads share the same protected +12 V node, its outer anodes can each serve one switched negative. Put the common cathode (normally pin 2 and the live tab) on that shared positive. Verify pinout, wiring length, thermal and surge ratings. Check each driver for a suitable onboard clamp. For any uncovered load, select a suitably rated diode from the owner-confirmed stock. Separately protected positives require separate clamp paths. A magnetic buzzer has its own 5 V clamp.

## Pressure circuit — tubing from pump to bladder

Use one common pressure manifold. This proposed bench layout assigns Valve 1 to metered deflation and Valve 2 to rapid exhaust. The two valves occupy parallel branches. Verify the marked inlet, outlet and permitted flow direction of each actual valve. [Earlier circuit review](../../archive/documentation/2026-12-09/hardware/PROTOTYPE_REVIEW_2026-12-08.md)

```text
Room air -> pump IN     Pump OUT -> common pressure manifold
                                    |-- bladder port (vessel for bench test)
                                    |-- HX710B board's pressure-sensing port
                                    |-- reference pressure gauge
                                    |-- V1 IN -> V1 OUT -> restrictor -> air
                                    |-- V2 IN -> V2 OUT -------------> air
                                    +-- independent release ----------> air
```

| From | Tubing destination and port check |
|---|---|
| Pump outlet | To the manifold inlet. Leave the pump intake open to air. Check for reverse leakage on hold. If the pump requires a non-return valve, its allowed flow is from pump to manifold. |
| Bladder or test vessel | Connect the bladder port directly to a manifold branch. For initial testing, substitute the pressure-rated rigid vessel at this same port. Keep the pressure sensor and release on the vessel side of any pump check valve. |
| Pressure sensor and reference gauge | Use separate direct branches from the manifold. Connect the board's identified pressure/measuring port. If it has a differential reference port, leave that reference at atmosphere as specified by the fitted sensor. |
| Valve 1, normally closed, GPIO16 / physical 36 | Manifold to V1 IN. V1 OUT to a metering restrictor, then to atmosphere. A verified integral restriction can serve this function. |
| Valve 2, normally closed, GPIO26 / physical 37 | Manifold to V2 IN. V2 OUT directly to atmosphere through an unobstructed exhaust. Keep this outlet separate from Valve 1's restriction. |
| Owned pressure-release valve | Take a direct branch from the manifold to its inlet, with outlet to atmosphere. Identify whether the part is manual, opens at a pressure limit, or opens on power loss. Confirm it is distinct from V1/V2 before counting it as an independent release. |

## Pressure circuit — valve states and power loss

| Bench state | Pump, valves and expected pressure response |
|---|---|
| Inflate | Pump on. V1 and V2 de-energized and closed. The vessel, sensor and reference gauge see the same rising pressure. Establish an independent pressure limit first. |
| Hold | Pump off, both valves de-energized. Check for leakage and compare the sensor with the gauge. |
| Metered deflation | Pump off, V1 energized open, V2 closed. Air leaves through V1's restriction. Verify the pressure falls smoothly on the gauge. |
| Rapid exhaust | Pump off, V1 closed, V2 energized open. Verify the vessel returns to atmospheric pressure through V2. |
| Power loss | Pump stops and both stock valves close. Residual pressure can remain. On the vessel, verify that an independent path vents on loss of power and that manual release and overpressure protection work. A manual-only or overpressure-only valve does not establish automatic venting at ordinary pressure. |

Confirm the pressure range of the sensor, vessel, tubing and fittings before testing. Use the rigid vessel until the release functions have been demonstrated. Keep human cuff use pending separate safety and measurement validation.

## Battery-only power distribution

For portable use, disconnect the wall adapter, SMPS, external charger and other USB power sources. Use the **protected, fused, switched pack output** as the input to four parallel converter branches. Connect only converter inputs in parallel. Mark the positive and return on both halves of each two-pin dock.

| Source | Destination and return |
|---|---|
| Orange pack main leads and balance taps | Confirm chemistry, series count, connector and per-cell limits from the label. Follow the matching protection/BMS drawing, including any separate charge and load terminals. Conventional 3S and 4S LiPo reach 12.6 V and 16.8 V respectively. Provide verified cell-level low-voltage cutoff. |
| Protected load positive and negative | Load + through a fuse/holder adjacent to the pack, then the INA219 shunt if fitted, then the DC-rated toggle to the positive distribution point. Protected load − to the return point. Size the leads, fuse, switch and connectors for simultaneous loads and start-up current. |
| Branch 1, Pi and XBee | Switched + and protected return to dedicated buck IN+ and IN−. Use a regulated 5.1 V / 5 A-class Pi-compatible USB-C source and a 5 A-rated cable for the full profile. Source electronics must support the Pi's 5 V / 5 A negotiation. A bare buck plus a passive USB-C socket does not provide this. Feed the Pi USB-C socket. The Pi USB host then powers the CP2102/XBee and carries its data. |
| Branch 2, pump and valves | Same pack points to XL4015 IN+ and IN−. Set OUT+ / OUT− to 12.0 V for the three driver channels. A buck needs headroom above 12 V under load. At the lowest usable pack voltage, qualify regulation during pump start, or use a suitably rated buck-boost for the full range. |
| Branch 3, tab dock | Same pack points to tab LM2596 IN+ and IN−. OUT+ through its own rated current limiter to case contact 1. OUT− to contact 2. Across the mating pair, 1 feeds both tab TP4056 IN+ and the dock diode anode. Contact 2 goes to TP4056 IN−. |
| Branch 4, scale dock | Same pack points to scale LM2596 IN+ and IN−. OUT+ through its own rated current limiter to scale dock contact 1. OUT− to contact 2. On the scale, 1 feeds TP4056 IN+ and the dock diode anode. Contact 2 goes to TP4056 IN−. |

The blue buck is a candidate for branch 1. Verify its input range, continuous and transient output, Pi USB-C source profile, cable drop and heat. Include the XBee and host-powered accessories in that test. Each dock must carry its module's running input plus charge current. Size the branch limiter to the lowest-rated wire, connector or converter, and verify polarity on the **mated** faces, isolation between positive rails and absence of reverse feed. [Tab dock](MODULE2_TAB_WIRING.md) · [Scale dock](MODULE3_SCALE_WIRING.md)

For each of the four branches, divide its measured peak output watts by its converter efficiency. Add the four input powers, then divide by the lowest loaded pack voltage to estimate peak pack current. Compare this with measured pump-start and simultaneous dock current when qualifying the pack protection, switch, fuse and wire. For runtime, divide usable pack watt-hours by average measured pack watts and check the estimate with a timed run.

## Recharging the main pack

For the first battery demonstration, charge the pack externally with a matched balance charger and its specified main/balance leads, following the pack instructions with the case load disconnected. Locate the charger mentioned in the earlier build guide and check its ratings. The 24 V / 5 A SMPS can supply its DC input only if that charger explicitly accepts 24 V. A BMS provides protection. Charging requires a charger matched to the pack. [Earlier external charger reference](../../archive/documentation/2026-12-09/Immortals_Wiring_Guide.md)

For lid charging, connect the panel to a compatible lithium solar controller's PV terminals and the controller's charge output to the pack's designated charge terminals. Check panel Voc/Vmp against the full pack charge voltage, and qualify boost or buck-boost operation if needed. Keep the panel, SMPS and raw buck/boost outputs off the pack charge leads. Record load and charge current separately before claiming runtime or solar autonomy.

## Proposed main pack current monitor — INA219

The single INA219 module belongs to the main pack. It reports pack voltage and current on the host I²C bus, so it does not need the ADS1115 or the isolated-ECG change. The Module 1 software does not read 0x40 yet, so this is a wiring proposal, not a working telemetry channel.

| From | To | What to verify |
|---|---|---|
| Protected pack positive, after the fuse and before the DC switch | INA219 VIN+ | The board's high-side shunt must carry the whole discharge current. Keep the existing fuse between the pack and this terminal. |
| INA219 VIN− | DC switch input and the four converter branches | No parallel positive lead around the shunt, or the current reading is wrong. External balance charging is not measured. |
| Pi pin 1 (3.3 V) / pin 6 (GND) | INA219 VCC / GND | Logic supply only. The shunt terminals carry pack current separately. |
| Pi pin 3 (SDA) / pin 5 (SCL) | INA219 SDA / SCL | Shared bus 1. Address 0x40 with A0 and A1 strapped low. It does not clash with 0x48 or 0x57. |
| INA219 bus-voltage measurement | Pack positive | Reads up to 26 V, which covers 4S at 16.8 V. Compare it with a meter before trusting the current value. |

The board is marked R100 (0.1 Ω), 3.2 A maximum and 3–5 V logic. At 3.2 A that shunt drops about 0.32 V and dissipates about 1 W, and the four branches together may exceed 3.2 A: a 5 V / 5 A Pi branch, a 12 V pump and two 5 V / 2 A docks sum to roughly 4 A at 14.8 V before losses. Measure the real peak. If it approaches the limit, fit a lower-value shunt and recalculate, move the INA219 to one branch only, or use a higher-current INA226/INA228 module, and keep the divider below for pack voltage. Never measure charging current through the board's markings without checking it.

## Alternative pack-voltage divider — only after the ECG change

| From | To |
|---|---|
| Switched, fused pack positive | Through 68 kΩ to the sense junction. Connect 15 kΩ and 0.1 µF from the junction to host GND, referenced to protected pack return. |
| Sense junction | ADS1115 A0 through the verified power-off protection/disconnect. Keep VDD, GND, ADDR, SDA and SCL on the host bus. A1, A2, A3 and ALERT stay open in this revision. |

The INA219 section above gives pack voltage without waiting for the ECG change. Keep this divider for the case where the INA219 is not fitted or is moved to a single branch. With all supplies off, remove the direct AD8232-to-host wiring and fit the isolated circuit. Keep the divider disconnected while proving the Nano reader with a simulator, including loss of UART or a lead clearing the ECG reading. Enable separate battery telemetry. The nominal junction is 3.04 V at 16.8 V. Check resistor tolerance and worst-case input against ADC supply limits, including pack on/ADC off, before connecting A0. Compare reported pack volts (junction volts × 83/15) with a meter. Never apply pack voltage directly to A0.

## Bench bring-up order

| Step | Observation before advancing |
|---|---|
| 1. Power off | Identify each connector, polarity and board variant. Check rail-to-rail shorts and isolation. Leave pump, coils, battery and solar disconnected while setting and testing the converters. |
| 2. Module 1 on USB-C | Verify host 5 V and 3.3 V. With the sensor bus idle, run `i2cdetect -y 1`. Expect 0x48 and 0x57, 0x40 when the INA219 is fitted, plus any fitted legacy sensors. Check the original ECG channels with a simulator, optical quality and USB radio acknowledgement. |
| 3. Proposed UARTs | On the target Pi 5 image, verify `uart0-pi5` for GPS and `uart3-pi5` for ECG, pin mux and their distinct device nodes. Check GPS NMEA, ECG idle level and frame continuity. Run the battery-input change only after the ECG cutover checks above. |
| 4. Loaded branches | Exercise driver default-off/reset and flyback on dummy loads first. Run the pressure circuit's normal and fault-state checks on the vessel. Load-test both docks, then the protected portable supply separately, including worst-case voltage, current and temperature. |
| 5. Battery only, radio connected | Disconnect mains, charger, solar and external USB feeds. Cold-boot from the pack with the XBee plugged in. Confirm its CP2102 appears under `/dev/serial/by-id/`. Exercise processing, radio transmission and the pump on the vessel with both docks loaded. Record minimum rail voltages, currents and temperatures. Check `vcgencmd get_throttled` for current or past undervoltage (bits 0 and 16) and check for resets. |
| 6. Detached use and radio recovery | Run both accessories on their own cells. Undock and redock each under load while monitoring its 5 V rail and operation. With gateway internet off, use Send to Gateway on a synthetic record and verify a pending submission acknowledgement after durable gateway storage. Interrupt the radio link, release a second test record for sending, then restore the link and verify delivery with the original ID and capture time. Record elapsed runtime. |

The stock review establishes quantities and design connections. Pi bring-up, isolated ECG, pressure control, assembled docks, charging and battery runtime require measurements on the actual unit. [Master plan](../planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md) · [Hardware interfaces](../architecture/HARDWARE_INTERFACES.md)
