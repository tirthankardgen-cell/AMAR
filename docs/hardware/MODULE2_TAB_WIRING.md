# Module 2 — Raspberry Pi Zero 2 W touchscreen tab

One detachable tab provides the operator display, document camera, stereo microphones and infrared surface-temperature reading. Module 1 owns the patient record and the sender Zigbee radio. The tab runs on one cell away from the case. The parts below reflect the owner's 10 December 2026 stock update. **Hardware design is in progress.** Battery operation, docking and the integrated tab application await bench verification. [Stock ledger](bom/Inventory.md) · [Editable inventory](bom/Inventory.xlsx) · [Master plan, sections 3.4–3.5](../planning/IMMORTALS_MASTER_PROJECT_DOCUMENT_v2.md)

```text
Dock pin 1 (+5 V) -> TP4056 IN+ and MBR anode 1
Cell + -> INA219 shunt -> TP4056 B+       TP4056 OUT+ -> MBR anode 3
Dock pin 2 (return) -> TP4056 IN-         Cell - -> TP4056 B- only
MBR common cathode -> MT3608 IN+          TP4056 OUT- -> MT3608 IN-
MT3608 OUT+ / OUT- -> Zero PWR IN and display power, 5 V and return
```

## Module 2 — required parts missing from inventory

| Item and quantity | When it is needed |
|---|---|
| 1S-to-5 V booster — 1 additional | Confirmed shortage. The only MT3608 is allocated to Module 3. Choose a second MT3608-style board only if its continuous rating covers the measured tab load at low cell voltage. Otherwise choose a higher-current model. |
| 21700 holder — 1 for the cylindrical trial | The second 21700 cell is available. A suitable holder has no stock entry. Check fit, contact-current rating and cell protection. |
| Protected flat 1S, 3,000 mAh pack — 1 for the specified flat tab | No stock entry for the flat pack. This is the alternative to the cylindrical trial assembly. |

**Only if the fitted hardware requires it.** A bare Zero may need one 2 × 20 header. Use a suitable offcut for the carrier or add one small prototyping board. Replace the 1S power assembly or current monitor only if the existing charger/protection or INA219 fails its load and charging checks. For the optional aiming and dock-status functions, the unlisted parts are one NPN switch, a rated emitter driver if the identified emitter requires it, and one 3.3 V-safe dock-presence detector.

## Parts to pick from inventory

| Part | Needed / recorded | Pick note |
|---|---|---|
| Raspberry Pi Zero 2 W | 1 / 1 | Last reported in use on another project. Confirm it is free. The Pi 2 was an earlier trial. |
| Boot card | 1 microSD / 3 cards listed as 64 GB SD | Check that one is microSD and available. |
| Waveshare 7-inch touchscreen | 1 / 1 | Read the model on the back. Identify video, touch and power ports before choosing cables. |
| Pi camera with cable | 1 / 1 fixed-focus 5 MP | Use for the prototype. Check the supplied ribbon ends. Autofocus is the final-product target. |
| INMP441 microphones | 2 / 2 | One left and one right. Identify VDD, GND, SCK, WS, SD and L/R on both boards. |
| GY-906 IR breakout | 1 / 1 | Surface temperature. Verify the sensor variant, supply and pull-up voltage. |
| INA219 monitor | 1 / 1 | Proposed tab battery monitor. The board is marked R100 (0.1 ohm) and 3.2 A maximum. |
| Brass aiming emitter | 1 / 1 | Set aside unpowered. Voltage, driver type, wavelength and optical output are unidentified. |
| Green perforated board | 1 carrier if needed / 2 boards | One serves as the Module 3 platform. Module 1 calls for the remaining board. Measure any offcut before counting it as the tab carrier. |
| PSSS POWER 21700 cell | 1 for prototype trial / 2 | One cell is reserved for the scale. Use the other for a tab trial if its holder, protection and current rating qualify. Label 3.7 V, 4,500 mAh. |
| Magnetic pogo dock | 1 complete two-pin mating pair / 2 pairs | One case half and one tab half. The other pair belongs to the scale. Verify polarity on the mated faces and the contact current rating. |
| TP4056 USB-C 1S charger | 1 / 2 | Use the second board. Verify its protection circuitry, ground paths and charge current setting. One is reserved for the scale. |
| MBR4045PT dual Schottky | 1 / 3 | One for the tab's dock/battery selection, one for the scale, one remaining for Module 1. Verify the common cathode and insulate the live tab. |

## Pick list — connections and workshop stock

| Function | Quantity for one tab | Specification or condition |
|---|---|---|
| GPIO wiring | 1 header if absent and 1 wiring set | From the owned wiring, select short signal jumpers and rated power leads. Use a 2 × 20, 2.54 mm header on the Zero, insulated joints and strain relief. |
| Display and touch | 1 mini-HDMI cable/adapter and 1 USB data connection | Match the screen end. Use a micro-USB OTG host adapter plus a data cable, or one equivalent OTG cable. |
| Camera | 1 Zero CSI ribbon if the supplied one does not fit | Zero end is 22-pin, 0.5 mm pitch. A standard 15-pin camera end takes a 15-pin, 1 mm to 22-pin ribbon. Inspect the actual camera. |
| Bench power | Regulated 5 V feed and the required leads | The Zero's recommended micro-USB supply is 5 V, 2.5 A. Check the screen rating and connector. An existing 5 V test source can be used after verifying its capacity for both loads and fitting the right leads. |
| Optional controls | 1 NPN, 1 × 1 kΩ, 1 × 10 kΩ for the aiming switch | Select the two resistor values from owner-confirmed stock. Leave the optional controls disconnected until their parts are identified and tested. |

The owner confirms cables are on hand. Match the actual plugs, data connections and current ratings to the display and Pi before assembly. The TP4056 charges one cell. The two diode paths below select the higher supply, and the booster provides the tab's 5 V rail. The spare XL6009E1 starts at 5 V input, above a full conventional 1S cell (4.2 V). The LM2596 can only step down.

## Pi ports, display and camera

| From | To | What the connection carries |
|---|---|---|
| Rated 5 V and return | Zero micro-USB **PWR IN** | Pi power. In the prototype this comes from the tab booster's regulated output. |
| Zero **mini-HDMI** | Waveshare **HDMI IN** | Video. Confirm the panel has an HDMI controller. A DSI-only panel cannot use this connection on the Zero. |
| Zero micro-USB **USB** (OTG host) | Waveshare **TOUCH / USB** | USB D+ and D− carry touch events, with USB ground and VBUS as specified by the panel. A charge-only lead cannot carry touch. |
| Rated 5 V and return | Waveshare **POWER** input, if separate | For a combined touch/power port, use the manufacturer's single-feed scheme. Check for a path from display 5 V back to Pi USB VBUS before joining separately powered units. Avoid paralleling supplies. |
| Zero **CSI** camera socket | Camera ribbon socket | Seat and latch the ribbon at both ends with power off. CSI carries camera power, return, control and image data. |
| 64 GB microSD, once identified | Zero **microSD** slot | Boot and local capture storage. Each of these ports uses its own fitted cable or socket. |

## Zero 2 W header — bench wiring card

Find the pin 1 mark on the Zero. Each row below is one physical pair across the header. BCM numbers identify GPIOs. Here the Pi receives power through micro-USB PWR IN. Its two header 5 V pins stay open. The proposed aiming and dock-sense pins stay open during initial bring-up.

| Physical pins | Odd-numbered pin | Even-numbered pin |
|---|---|---|
| 1 / 2 | 3.3 V to INA219 VCC and to GY-906 VIN if compatible | 5 V, open |
| 3 / 4 | GPIO2, SDA to both I²C boards | 5 V, open |
| 5 / 6 | GPIO3, SCL to both I²C boards | GND, spare |
| 7 / 8 | GPIO4, open | GPIO14, open |
| 9 / 10 | GND to both I²C boards | GPIO15, open |
| 11 / 12 | GPIO17, open | GPIO18, bit clock to both microphones |
| 13 / 14 | GPIO27, open | GND, spare |
| 15 / 16 | GPIO22, open | GPIO23, proposed aiming-driver control |
| 17 / 18 | 3.3 V to both mic VDD pins and right mic L/R | GPIO24, open |
| 19 / 20 | GPIO10, open | GND, spare |
| 21 / 22 | GPIO9, open | GPIO25, reserved dock-presence input |
| 23 / 24 | GPIO11, open | GPIO8, open |
| 25 / 26 | GND, spare | GPIO7, open |
| 27 / 28 | ID_SD, reserved and open | ID_SC, reserved and open |
| 29 / 30 | GPIO5, open | GND, spare |
| 31 / 32 | GPIO6, open | GPIO12, open |
| 33 / 34 | GPIO13, open | GND, spare |
| 35 / 36 | GPIO19, word select to both microphones | GPIO16, open |
| 37 / 38 | GPIO26, open | GPIO20, audio data from both microphones |
| 39 / 40 | GND to both mic GND pins and left mic L/R | GPIO21, open |

## Header wiring for the two sensors and two microphones

Use physical pin numbers on the 40-pin header. GPIO numbers below are Broadcom (BCM) numbers. Orient the header from its pin 1 mark. Fan each shared connection out to **both** named boards. Pi GPIO signals are 3.3 V. [Zero 2 W schematic](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-reduced-schematics.pdf) · [Pi port and power specifications](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf)

| Physical pin / BCM | Connect to | Power or signal direction |
|---|---|---|
| 1 / 3V3 | INA219 VCC and GY-906 VCC/VIN if rated for 3.3 V | Logic power. Confirm the GY-906 operates at this input and that SDA/SCL idle at 3.3 V. Resolve any 5 V pull-ups or incompatible breakout before connecting the bus. |
| 9 / GND | INA219 GND and GY-906 GND | Logic return for both I²C boards. The INA219 shunt terminals below carry battery current separately. |
| 3 / GPIO2 (SDA1) | GY-906 SDA and INA219 SDA | Bidirectional I²C data. Expected 7-bit addresses are 0x5A for the IR sensor and 0x40 for the default INA219. |
| 5 / GPIO3 (SCL1) | GY-906 SCL and INA219 SCL | Shared I²C clock from the Pi. Keep INA219 address jumpers at the verified 0x40 setting. |
| 17 / 3V3 | Both INMP441 VDD and **right** mic L/R | Powers both mics. High selects the right I²S slot. |
| 39 / GND | Both INMP441 GND and **left** mic L/R | Common return. Low selects the left slot. Check for existing L/R straps before tying either pin. |
| 12 / GPIO18 (PCM_CLK) | Both mic SCK / BCLK | Bit clock from the Pi to both mics. |
| 35 / GPIO19 (PCM_FS) | Both mic WS / LRCLK | Word-select clock from the Pi to both mics. |
| 38 / GPIO20 (PCM_DIN) | Left mic SD and right mic SD | Both mic outputs share the Pi input. Each mic drives its selected slot and releases the line in the other. |

## Battery, dock and 5 V distribution

Use the same dock/cell selection circuit as Module 3, with a high-side battery shunt on the tab. Use one protected 1S pack, or a suitable single cell with verified protection on the TP4056 board. Confirm on this board that IN− and protected OUT− are common, with B− on the cell side of the protection switch. Use a different protected power-path assembly if the board differs. Verify the MBR4045PT pinout on the actual package. [Scale circuit](MODULE3_SCALE_WIRING.md)

| From | To | What to verify |
|---|---|---|
| Dock contact 1, regulated +5 V from the tab's protected case branch | TP4056 IN+ and MBR4045PT pin 1 (outer anode) | The dock supplies the charger and, through the diode, the running load. Leave the charger USB-C input unplugged. Verify polarity before docking. |
| Dock contact 2, case return | TP4056 IN− | Use the protected system return below. The two magnetic contacts carry power only. |
| Pack + (cell + with verified board protection) | INA219 shunt VIN+, then VIN− to TP4056 B+ | Route all charge and discharge current through the shunt. Discharge reads positive and charge reads negative. No parallel positive lead around it. Measure voltage at the cell and B+ under load and during charging. |
| Pack − (cell − with board protection) | TP4056 B− only | Keep the raw negative off Pi, display and dock grounds. A bypass here can defeat low-voltage and overcurrent protection. |
| TP4056 protected OUT+ | MBR4045PT pin 3 (other outer anode) | The battery supplies this branch when detached. Check the board's protection trip levels for the fitted cell. |
| MBR4045PT common cathode, pin 2 and live metal tab | Additional MT3608 IN+ | Insulate the tab. Confirm that the higher post-diode voltage feeds the booster. |
| TP4056 protected OUT− | MT3608 IN− | Return for the boost converter. Pi-side logic ground and the display return must stay on the protected side. |
| MT3608 OUT+ and OUT− | 5 V and return to Zero micro-USB PWR IN and to the screen's specified power input | Set to 5.0 V before fitting either load. Run a positive and return for each branch. Check the touch-port VBUS scheme against the screen model. Use one 5 V source. |

At an example load of 5 V and 2 A, a 3.2 V cell at an assumed 85% converter efficiency would supply **3.68 A before diode and shunt losses**. That exceeds the INA219 board's marked 3.2 A. Measure the actual tab load. Check shunt drop and dissipation, cell/holder current, protection threshold and the booster's continuous input and output capabilities. Use the board's continuous 5 V output rating at the lowest loaded input voltage.

Measure both sides of the shunt and confirm charge voltage and termination at the cell. During docking, the dock branch must stay above the battery branch under combined running and charging load. A sagging dock can leave the battery supplying the tab during charging. The booster cannot step down an excessive dock input. Check the 5 V rail at both extremes and through contact bounce. If these checks fail, use a properly rated protected 1S charger with a dedicated system power path and regulated 5 V, and uprate the shunt or protection as needed.

## Aiming control and dock-state input

| Connection | Proposed path | Condition before connection |
|---|---|---|
| Physical 16 / GPIO23, output | GPIO23 through 1 kΩ to NPN base. 10 kΩ from base to emitter. Emitter to Pi GND. | Verify the NPN's actual base/collector/emitter pinout. Test default-off at boot and shutdown with an LED and its series resistor as the load. |
| NPN collector, switched return | For a documented, current-limited emitter module only, module − to collector and module + to its rated supply. Supply return to emitter/Pi GND. | Leave the stock emitter disconnected. Confirm polarity, current limiting, optical class and safe intended use. A bare diode needs its specified current driver. The IR sensor works with the emitter off. |
| Physical 22 / GPIO25, input | Optional. Sense TP4056 IN+ using a separate 5 V-tolerant presence detector with a 3.3 V-safe output and protected common ground. An open-drain output may use a pull-up to Pi 3V3. | The stock TP4056 has charge-status outputs, with no dedicated input-present output. Check Pi-off behavior and polarity. Leave pin 22 open until qualified. |

Never connect dock 5 V directly to GPIO25. The earlier 10 kΩ / 20 kΩ divider reaches 3.50 V at a 5.25 V dock input. Sense the **dock input** through a qualified interface, since the regulated tab output also stays live on battery.

## Bench bring-up and link to Module 1

| Check | Expected result |
|---|---|
| With power off, check pin 1, continuity, connector polarity and shorts. Power the Pi and panel first. | Stable 5 V at the loads, HDMI image at working brightness, touch coordinates follow a finger. Keep battery, dock sense and emitter disconnected for this check. |
| Enable I²C and run `i2cdetect -y 1`. | Both 0x5A and 0x40 respond with the expected wiring. Read surface temperature and compare INA219 voltage/current with a meter. |
| Enable the image's stereo I²S input overlay. Run `arecord -l` and record two channels. | With the card and device numbers substituted for N and D, run `arecord -D plughw:N,D -c 2 -r 48000 -f S32_LE -d 5 tab.wav`. Speak near each mic in turn and check left and right separately. |
| Run `rpicam-hello -t 5000`, then capture a document image. | The Zero detects the camera and the saved image is legible at the working distance. |
| Test both power states on a dummy load, then boot the complete tab on its cell with external USB power removed. | At low cell, test full brightness, camera and audio together. Record current, minimum 5 V rail, temperature and runtime. Dock and undock under load. Check reset/undervoltage, reverse feed to the case, actual cell charge termination and low-cell cutoff. |
| Pair the Zero with the Pi 5 on the local links. Use built-in Bluetooth for controls, notes, status and small readings, and local Wi-Fi for audio/images and large replies. | Disconnect and reconnect during a test capture. Verify the original patient, session, event ID and capture time survive retry. Module 1 finalizes the record. [Interface contract](../architecture/HARDWARE_INTERFACES.md) |
