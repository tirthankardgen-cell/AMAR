# Module 2 — Raspberry Pi Zero 2 W touchscreen tab

One detachable tab provides the operator display, document camera, stereo microphones and infrared surface-temperature reading. Module 1 owns the patient record and the sender Zigbee radio. The tab runs on one cell away from the case. The parts below reflect the owner's 10 December 2026 stock update. On 12 December 2026 the owner reallocated the single INA219 current monitor to the Module 1 main pack, so the tab no longer carries a current or pack-voltage sensor. **Hardware design is in progress.** Battery operation, docking and the integrated tab application await bench verification. [Stock ledger](bom/Inventory.md) · [Editable inventory](bom/Inventory.xlsx) · [Master plan, sections 3.4–3.5](../planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md)

```text
Dock pin 1 (+5 V) -> TP4056 IN+ and MBR anode 1
Cell + -> TP4056 B+                       TP4056 OUT+ -> MBR anode 3
Dock pin 2 (return) -> TP4056 IN-         Cell - -> TP4056 B- only
MBR common cathode -> MT3608 IN+          TP4056 OUT- -> MT3608 IN-
MT3608 OUT+ / OUT- -> Zero header pins 2 and 6, and display power
```

## Module 2 — required parts missing from inventory

| Item and quantity | When it is needed |
|---|---|
| 1S-to-5 V booster — 1 additional | Confirmed shortage. The only MT3608 is allocated to Module 3. Choose a second MT3608-style board only if its continuous rating covers the measured tab load at low cell voltage. Otherwise choose a higher-current model. |
| 21700 holder — 1 for the cylindrical trial | The second 21700 cell is available. A suitable holder has no stock entry. Check fit, contact-current rating and cell protection. |
| Protected flat 1S, 3,000 mAh pack — 1 for the specified flat tab | No stock entry for the flat pack. This is the alternative to the cylindrical trial assembly. |

**Only if the fitted hardware requires it.** A bare Zero may need one 2 × 20 header. Use a suitable offcut for the carrier or add one small prototyping board. Replace the 1S power assembly only if the existing charger/protection fails its load and charging checks. The owner plans a CDIL BC547 as the buzzer switch; it is not in the recorded stock, so confirm the part on hand. The aiming laser uses the owner's BC547, a 1 kΩ, a 10 kΩ and a 150–220 Ω series resistor for the bare red diode; the dock-status input needs one 3.3 V-safe presence detector.

## Parts to pick from inventory

| Part | Needed / recorded | Pick note |
|---|---|---|
| Raspberry Pi Zero 2 W | 1 / 1 | Last reported in use on another project. Confirm it is free. The Pi 2 was an earlier trial. |
| Boot card | 1 microSD / 3 cards listed as 64 GB SD | Check that one is microSD and available. |
| Waveshare 7-inch touchscreen | 1 / 1 | Read the model on the back. Identify video, touch and power ports before choosing cables. |
| Pi camera with cable | 1 / 1 fixed-focus 5 MP | Use for the prototype. Check the supplied ribbon ends. Autofocus is the final-product target. |
| INMP441 microphones | 2 / 2 | One left and one right. Identify VDD, GND, SCK, WS, SD and L/R on both boards. |
| GY-906 IR breakout | 1 / 1 | Surface temperature. Verify the sensor variant, supply and pull-up voltage. |
| 5 V buzzer | 1 / 2 | The second owned buzzer is allocated to the tab. Identify active or passive type, polarity and current rating before fitting. |
| Brass aiming emitter | 1 / 1 | Set aside unpowered. Voltage, driver type, wavelength and optical output are unidentified, so this is not the red aiming laser; the owner's separate red diode with wires is used instead. |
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
| Aiming laser | Owner's BC547, 1 × 1 kΩ, 1 × 10 kΩ, 1 × 150–220 Ω and the bare red diode | The 1 kΩ sets base current from GPIO23 and the 10 kΩ holds the laser off during boot. The diode's only current limit is the series resistor, so measure the current before trusting it. Test with an LED first. |
| Buzzer driver | 1 BC547, 1 × 1 kΩ, 1 × 10 kΩ, 1 × 1N5819 if magnetic | The 1 kΩ sets base current from GPIO17. The 10 kΩ base-to-emitter resistor holds the transistor off during boot. The clamp is only needed for a magnetic buzzer. A TIP41C with a 470 Ω base resistor is the alternative above about 50 mA. |

The owner confirms cables are on hand. Match the actual plugs, data connections and current ratings to the display and Pi before assembly. The TP4056 charges one cell. The two diode paths below select the higher supply, and the booster provides the tab's 5 V rail. The spare XL6009E1 starts at 5 V input, above a full conventional 1S cell (4.2 V). The LM2596 can only step down.

## Pi ports, display and camera

| From | To | What the connection carries |
|---|---|---|
| Rated 5 V and return | Zero header **pin 2 (5 V)** and **pin 6 (GND)** | Pi power. The prototype feeds these pins from the tab booster's regulated output, so the micro-USB PWR IN socket stays unplugged. |
| Zero **mini-HDMI** | Waveshare **HDMI IN** | Video. Confirm the panel has an HDMI controller. A DSI-only panel cannot use this connection on the Zero. |
| Zero micro-USB **USB** (OTG host) | Waveshare **TOUCH / USB** | USB D+ and D− carry touch events, with USB ground and VBUS as specified by the panel. A charge-only lead cannot carry touch. |
| Rated 5 V and return | Waveshare **POWER** input, if separate | For a combined touch/power port, use the manufacturer's single-feed scheme. Check for a path from display 5 V back to Pi USB VBUS before joining separately powered units. Avoid paralleling supplies. |
| Zero **CSI** camera socket | Camera ribbon socket | Seat and latch the ribbon at both ends with power off. CSI carries camera power, return, control and image data. The fitted CSI socket is damaged, so the tab uses the ESP32-CAM section below. |

## ESP32-CAM document camera over the GPIO UART

The tab's CSI socket no longer produces frames, so an ESP32-CAM on the header
UART takes over document and patient photos. It returns JPEG stills to the tab
and needs no Wi-Fi credentials. The firmware is
[`Module2_Camera`](../../Module2_Camera/README.md). **Implemented, not yet
verified on the Zero.**

| Physical pin / BCM | ESP32-CAM pad | What it carries |
|---|---|---|
| 2 / 5 V | **5V** | Supply from the tab's regulated 5 V rail. Never feed the 3.3 V pin. |
| 6 / GND | **GND** | Common return. The link stays silent without it. |
| 8 / GPIO14 (TXD) | **U0R** (RX) | Command bytes, Pi to camera. |
| 10 / GPIO15 (RXD) | **U0T** (TX) | Reply and JPEG bytes, camera to Pi. |

TX and RX cross over at both ends. Both sides are 3.3 V, so there is no level
shifter. Unplug the ESP32-CAM USB programmer while the board is powered from the
Pi. Expect about 200–300 mA, plus roughly 120 mA while the white flash LED is
lit; if the rail dips, fit a 470 µF electrolytic across 5V and GND at the board.

The Pi keeps the PL011 on GPIO14/15 and moves Bluetooth to the mini UART, so
the RFCOMM control fallback continues to work:

```text
[all]
enable_uart=1
dtoverlay=miniuart-bt
```

Remove `console=serial0,` and `console=ttyAMA0,` from `cmdline.txt`, and disable
the login prompt that would answer on the same wire:

```sh
sudo systemctl disable --now serial-getty@ttyAMA0.service
```

`Module2_Tab/install_kiosk.py` applies the configuration changes. Select the
camera in `~/.config/amar-tab/device.json`:

```json
{"camera_source": "esp32", "camera_device": "/dev/serial0", "camera_baud": 921600}
```

| Check | Expected result |
|---|---|
| `ls -l /dev/serial0` and the `PING` handshake from the component README | `PONG 1.1.0` within a second, and `INFO` reporting the sensor and PSRAM. |
| Press **Flash** on the tab's camera screen, then press it again. | The white LED beside the lens lights and goes out, and the button label follows it. |
| Take a High photo with the camera about 30 cm from a document. | A legible 2048 × 1536 image in the encounter, stored with the original capture time. |
| Run the preview for a minute and watch the link. | Continuous 320 × 240 frames with no CRC or timeout errors. If errors appear, shorten the leads and keep them off the display ribbon; at 460800 baud change `LINK_BAUD` in the firmware and `camera_baud` in `device.json` together. |

The flash is the AI Thinker white LED on GPIO4. A board without a fitted LED
still answers the command, and the read-back in `INFO` shows the pin state.
| 64 GB microSD, once identified | Zero **microSD** slot | Boot and local capture storage. Each of these ports uses its own fitted cable or socket. |

## Zero 2 W header — bench wiring card

Find the pin 1 mark on the Zero. Each row below is one physical pair across the header. BCM numbers identify GPIOs. The tab's 5 V rail enters through **pin 2 (5 V)** and **pin 6 (GND)** from the MT3608, as built. Never connect the micro-USB PWR IN while the header feed is live. GPIO23 carries the aiming laser; the dock-sense pin stays open during initial bring-up.

| Physical pins | Odd-numbered pin | Even-numbered pin |
|---|---|---|
| 1 / 2 | 3.3 V to GY-906 VIN if compatible | 5 V from MT3608 OUT+, and to the ESP32-CAM 5V pad |
| 3 / 4 | GPIO2, SDA to GY-906 | 5 V, open |
| 5 / 6 | GPIO3, SCL to GY-906 | GND, MT3608 OUT−, buzzer-driver return and ESP32-CAM GND |
| 7 / 8 | GPIO4, open | GPIO14, ESP32-CAM UART TX |
| 9 / 10 | GND to GY-906 | GPIO15, ESP32-CAM UART RX |
| 11 / 12 | GPIO17, buzzer driver control | GPIO18, bit clock to both microphones |
| 13 / 14 | GPIO27, open | GND, spare |
| 15 / 16 | GPIO22, open | GPIO23, aiming-laser switch |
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

## Header wiring for the sensor, two microphones and buzzer

Use physical pin numbers on the 40-pin header. GPIO numbers below are Broadcom (BCM) numbers. Orient the header from its pin 1 mark. Pi GPIO signals are 3.3 V. [Zero 2 W schematic](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-reduced-schematics.pdf) · [Pi port and power specifications](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf)

| Physical pin / BCM | Connect to | Power or signal direction |
|---|---|---|
| 1 / 3V3 | GY-906 VCC/VIN if rated for 3.3 V | Logic power. Confirm the GY-906 operates at this input and that SDA/SCL idle at 3.3 V. Resolve any 5 V pull-ups or incompatible breakout before connecting the bus. |
| 9 / GND | GY-906 GND | Logic return for the sensor. |
| 3 / GPIO2 (SDA1) | GY-906 SDA | Bidirectional I²C data. Expected 7-bit address is 0x5A for the IR sensor. |
| 5 / GPIO3 (SCL1) | GY-906 SCL | Shared I²C clock from the Pi. |
| 17 / 3V3 | Both INMP441 VDD and **right** mic L/R | Powers both mics. High selects the right I²S slot. |
| 39 / GND | Both INMP441 GND and **left** mic L/R | Common return. Low selects the left slot. Check for existing L/R straps before tying either pin. |
| 12 / GPIO18 (PCM_CLK) | Both mic SCK / BCLK | Bit clock from the Pi to both mics. |
| 35 / GPIO19 (PCM_FS) | Both mic WS / LRCLK | Word-select clock from the Pi to both mics. |
| 38 / GPIO20 (PCM_DIN) | Left mic SD and right mic SD | Both mic outputs share the Pi input. Each mic drives its selected slot and releases the line in the other. |

## Buzzer — GPIO17 with a BC547 low-side switch

The owner plans a CDIL BC547 in a TO-92 package instead of the TIP41C. With the printed face toward you and the legs pointing down, the pins are Collector, Base, Emitter from left to right. Power off and confirm this pinout with a meter before soldering.

| From | To | What it carries |
|---|---|---|
| 11 / GPIO17 | 1 kΩ to BC547 base | Control. GPIO17 high turns an active buzzer on. |
| BC547 base | 10 kΩ to emitter / GND | Pull-down. Holds the buzzer off during boot and shutdown. |
| BC547 emitter | Pin 6 / GND | Switched return, common with MT3608 OUT−. |
| BC547 collector | Buzzer − | Switched low side. |
| Buzzer + | 5 V rail (pin 2) | Buzzer supply. |
| Buzzer terminals, only if magnetic | 1N5819 across the buzzer, striped end to +5 V | Clamp. Not needed for a piezo type. |

The BC547 is rated at 100 mA collector current, so keep the buzzer at about 50 mA or less; a 5 V active buzzer typically draws 20–30 mA. The 1 kΩ base resistor passes about 2.6 mA from a 3.3 V GPIO, which is ample at that load, and the 10 kΩ keeps it off at boot. For a larger buzzer use the TIP41C with the 470 Ω base resistor instead. Never connect a buzzer directly to a GPIO or to the 12 V rail. A passive buzzer needs a PWM tone on GPIO17 instead of a steady high. The tab application now plays named cues on GPIO17, and uses PWM for pitch and volume when the lgpio backend supports it. A steady beep passed the bench check on the tab on 15 December 2026, so the pin, switch and buzzer are known to sound; the part type, polarity, current, the new cue rhythms and PWM volume still need the checks below before the tones are accepted.

## Battery, dock and 5 V distribution

Use the same dock/cell selection circuit as Module 3, without a battery shunt on the tab. Use one protected 1S pack, or a suitable single cell with verified protection on the TP4056 board. Confirm on this board that IN− and protected OUT− are common, with B− on the cell side of the protection switch. Use a different protected power-path assembly if the board differs. Verify the MBR4045PT pinout on the actual package. [Scale circuit](MODULE3_SCALE_WIRING.md)

| From | To | What to verify |
|---|---|---|
| Dock contact 1, regulated +5 V from the tab's protected case branch | TP4056 IN+ and MBR4045PT pin 1 (outer anode) | The dock supplies the charger and, through the diode, the running load. Leave the charger USB-C input unplugged. Verify polarity before docking. |
| Dock contact 2, case return | TP4056 IN− | Use the protected system return below. The two magnetic contacts carry power only. |
| Pack + (cell + with verified board protection) | TP4056 B+ | The single INA219 belongs to Module 1, so the tab has no current or pack-voltage monitor. Keep the positive lead short and check the protection trip levels for the fitted cell. |
| Pack − (cell − with board protection) | TP4056 B− only | Keep the raw negative off Pi, display and dock grounds. A bypass here can defeat low-voltage and overcurrent protection. |
| TP4056 protected OUT+ | MBR4045PT pin 3 (other outer anode) | The battery supplies this branch when detached. Check the board's protection trip levels for the fitted cell. |
| MBR4045PT common cathode, pin 2 and live metal tab | Additional MT3608 IN+ | Insulate the tab. Confirm that the higher post-diode voltage feeds the booster. |
| TP4056 protected OUT− | MT3608 IN− | Return for the boost converter. Pi-side logic ground and the display return must stay on the protected side. |
| MT3608 OUT+ and OUT− | 5 V and return to Zero header pins 2 and 6, and to the screen's specified power input | Set to 5.0 V before fitting either load. Never connect the micro-USB PWR IN at the same time. Run a positive and return for each branch. Check the touch-port VBUS scheme against the screen model. Use one 5 V source. |

At an example load of 5 V and 2 A, a 3.2 V cell at an assumed 85% converter efficiency would supply **3.68 A** from the cell. Measure the actual tab load and check that figure against the cell, holder, protection switch, booster input and wiring. Use the booster's continuous 5 V output rating at the lowest loaded input voltage.

Measure the cell voltage and charge termination with a meter. During docking, the dock branch must stay above the battery branch under combined running and charging load. A sagging dock can leave the battery supplying the tab during charging. The booster cannot step down an excessive dock input. Check the 5 V rail at both extremes and through contact bounce. If these checks fail, use a properly rated protected 1S charger with a dedicated system power path and regulated 5 V.

## Aiming laser — GPIO23 with an NPN low-side switch

The IR thermometer reads whatever is in front of it, so a red aiming dot shows
the operator which surface is being measured. The tab switches it on only while
the **Body temperature** test is open and releases it on every
other screen, on skip/save, at shutdown, and after 90 seconds in case the
screen stops updating. **Implemented in `Module2_Tab/instruments.py`
(`Aim`); not yet built or verified on the Zero.**

| From | To | What it carries |
|---|---|---|
| Physical 16 / GPIO23 | 1 kΩ to BC547 base | Control. High turns the laser on. |
| BC547 base | 10 kΩ to emitter / GND | Pull-down. Holds the laser off during boot and shutdown. |
| BC547 emitter | Pin 6 / GND | Switched return, common with MT3608 OUT−. |
| BC547 collector | The laser's return leg, through its series resistor | Low side. |

A BC547 is more than enough for a 5 mW diode. Its TO-92 pinout, flat printed
face toward you with the legs down, is **Collector – Base – Emitter** from left
to right. The 1 kΩ supplies roughly 2.6 mA of base current, and the 10 kΩ keeps
the transistor off while the Pi boots before GPIO23 is configured.

A three-pin module marked **S / +5V / −** (a KY-008 style board) is wired the
same way: join **S** to 5 V, leave the middle pin unused, and switch the **−**
pin with the transistor. That keeps the board's own series resistor in circuit
and avoids asking a 3.3 V GPIO to drive a 5 V module directly.

**Module or bare diode.** A 650 nm module rated **≤5 mW (Class 3R) or ≤1 mW
(Class 2)** with its own constant-current driver switches exactly as above.
The owner's part is a bare diode with red (+) and black (−) wires and no
driver, so it needs a series resistor as its only current limit:

| From | To |
|---|---|
| 5 V (pin 2) | laser **red** (+) |
| laser **black** (−) | 150 Ω, 1/4 W |
| 150 Ω | BC547 collector |
| BC547 emitter | GND (pin 6) |

A 5 mW red diode drops about 2.0–2.5 V and wants 20–25 mA, so 150 Ω gives
roughly 18 mA. Fit **220 Ω (about 12 mA) for the first power-up** and go down
to 150 Ω only if it is too dim; never go below 100 Ω and never run the diode
without a resistor. Verify the polarity with a meter in diode mode before
connecting it — reversed polarity destroys a bare diode immediately.

**Laser safety.** Mount the diode alongside the GY-906 so its dot shows the
measured spot. Keep the beam out of the operator's and the patient's eyes,
never point it at a mirror or a shiny instrument, keep it below eye level, fit
the laser warning label, and leave GPIO23 unconnected until the aiming circuit
is fitted and tested. The stock brass emitter is not identified; leave it
unpowered until its wavelength and driver are known.

| Check | Expected result |
|---|---|
| Before fitting the laser, connect an LED and its series resistor from 5 V to the NPN collector. | The LED is dark at boot, lights while the temperature test is open, and goes out on **Back**, **Skip measurement**, **Save Reading** or after 90 seconds. |
| Fit the diode and its resistor and repeat the test at working distance. | The dot lands on the measured spot, the current stays under 25 mA, and the reading on screen does not change while the beam is on. |
| Close the app (`systemctl restart lightdm` or exit the kiosk) with the laser lit. | The beam goes out. |

On Bookworm the Pi needs a GPIO backend: `sudo apt-get install python3-lgpio`.
The `pi` user is in the `gpio` group, so no extra permission is required. The
driver falls back to `RPi.GPIO`, then to `/sys/class/gpio`, and reports
"Aim light unavailable" instead of failing when none of them work.

The dock-state input stays as proposed below. Never connect dock 5 V directly
to GPIO25. The earlier 10 kΩ / 20 kΩ divider reaches 3.50 V at a 5.25 V dock
input. Sense the **dock input** through a qualified interface, since the
regulated tab output also stays live on battery.

| Connection | Proposed path | Condition before connection |
|---|---|---|
| Physical 22 / GPIO25, input | Sense TP4056 IN+ using a separate 5 V-tolerant presence detector with a 3.3 V-safe output and protected common ground. An open-drain output may use a pull-up to Pi 3V3. | The stock TP4056 has charge-status outputs, with no dedicated input-present output. Check Pi-off behavior and polarity. Leave pin 22 open until qualified. |

## Bench bring-up and link to Module 1

| Check | Expected result |
|---|---|
| With power off, check pin 1, continuity, connector polarity and shorts. Power the Pi and panel first. | Stable 5 V at the loads, HDMI image at working brightness, touch coordinates follow a finger. Keep battery, dock sense and the laser disconnected for this check. |
| Enable I²C and run `i2cdetect -y 1`. | Only 0x5A responds, from the GY-906. Compare its surface reading with a known reference. No 0x40 device is fitted. |
| Open the temperature test with the aiming circuit fitted. | The laser lights only on that screen, the dot marks the measured spot, and the beam goes out on **Back**, **Skip measurement**, **Save Reading** or after 90 seconds. |
| Toggle GPIO17 with the buzzer driver on 5 V, then boot and shut down. | The buzzer sounds only while GPIO17 is high and stays silent during boot and shutdown. Check the BC547 temperature. A steady beep passed this check on 15 December 2026; named cues and PWM volume remain to be auditioned. |
| Enable the image's stereo I²S input overlay. Run `arecord -l` and record two channels. | With the card and device numbers substituted for N and D, run `arecord -D plughw:N,D -c 2 -r 48000 -f S32_LE -d 5 tab.wav`. Speak near each mic in turn and check left and right separately. |
| Run `rpicam-hello -t 5000`, then capture a document image. | The Zero detects the camera and the saved image is legible at the working distance. With the damaged CSI socket, run the ESP32-CAM checks above instead. |
| Test both power states on a dummy load, then boot the complete tab on its cell with external USB power removed. | At low cell, test full brightness, camera and audio together. Record current, minimum 5 V rail, temperature and runtime. Dock and undock under load. Check reset/undervoltage, reverse feed to the case, actual cell charge termination and low-cell cutoff. |
| Pair the Zero with the Pi 5 on the local links. Use built-in Bluetooth for controls, notes, status and small readings, and local Wi-Fi for audio/images and large replies. | Disconnect and reconnect during a test capture. Verify the original patient, session, event ID and capture time survive retry. Module 1 finalizes the record. [Interface contract](../architecture/HARDWARE_INTERFACES.md) |
