# Module 3 — ESP32 weight and height station

The current station uses four three-wire load cells, one HX711 and a VL53L0X. The ESP32-D0WD-V3 bench image reads HX711 channel B at gain 32. Laptop USB supplied the recorded tests. Weight calibration is paused while the four-cell mount is being made. [Firmware and build options](../../Module3_Scale/README.md)

## Module 3 — required parts missing from inventory

The controller, measurement boards, cell, charger, booster and magnetic dock are allocated. The remaining build items below have no separate stock entry. [Station stock allocation](bom/Inventory.md)

| Item and quantity | When it is needed |
|---|---|
| 21700 holder — 1 | For the detached station if a suitable holder is not already fitted. Check retention and contact rating. Verify the TP4056 protection before fitting the cell. |
| Four-cell mounting platform and supports — 1 assembly | The mount is being made. Finish the fixture so each corner transfers load repeatably before calibrating. The green board is the temporary platform. |
| Telescopic height stand and sensor bracket — 1 assembly | For the planned height measurement. Make or locate a fixture that holds the sensor perpendicular to the platform at a repeatable reference. |

For calibration, locate a second known mass and a ruler or known-height target. The 193 g reference was already used on the bench. A different protected 1S power-path assembly is needed only if the stock circuit fails its battery/dock tests.

## Sensor wiring

| ESP32 connection | Sensor connection |
|---|---|
| 3V3 and GND | HX711 VCC and GND. VL53L0X 3.3 V-compatible VIN and GND. |
| GPIO19 and GPIO18 | HX711 DT (DOUT) and SCK (PD_SCK), respectively. |
| GPIO21 and GPIO22 | VL53L0X SDA and SCL, respectively. Expected I²C address 0x29. |
| USB data socket | Laptop for flashing and serial at 115200 baud. Disconnect external boost power from VIN when using USB. |

The VL53L0X board uses its enable pull-up. Leave XSHUT and GPIO1 open. Confirm the bus idles at 3.3 V. Fit a 4.7 kΩ pull-up on each bus line only if the breakout lacks pull-ups. GPIO34 is unused.

## Four-cell bridge

Number the corners 1 through 4 clockwise. On the owner's cells, red is the centre tap. Red to black and red to white each measured about 1 kΩ, and black to white about 2 kΩ. Keep cell 5 as a spare. Disconnect all power when moving leads.

| Cell | Red lead to HX711 | Separate outer-lead splice |
|---|---|---|
| 1 | E+ | White 1 to white 2 |
| 2 | B+ | Black 2 to black 3 |
| 3 | E− | White 3 to white 4 |
| 4 | B− | Black 4 to black 1 |

Insulate the four splices separately. Leave A+ and A− open. Viewed from the component side with P2 at the top, this board's P2 pads read B+, B−, A+, A−, E−, E+. With excitation connected, both B inputs measured 1.34 V to E−. The repository also supports A/128 for a bridge wired to channel A. Rebuilding for the present hardware requires the B/32 option.

## Single-cell supply and two-pin dock

Module 3 receives one of the two complete magnetic pairs, one 21700 cell, one TP4056, one MBR4045PT and the one MT3608 already owned. Its case contacts get 5.0 V and return from the scale's own current-limited LM2596 branch on the Module 1 battery. Battery operation, charging and dock transitions await bench verification. Confirm the TP4056 variant has suitable cell protection, charge current and a common IN− / OUT− on this board. Keep B− dedicated to cell negative. Verify the MBR4045PT pinout and insulate its live metal tab. [Case distribution](MODULE1_MAIN_WIRING.md)

| From | To |
|---|---|
| 21700 cell positive and negative | TP4056 B+ and B−, respectively |
| Pogo contact 1, regulated and current-limited case 5 V | TP4056 IN+ and MBR4045PT pin 1 (anode) |
| Pogo contact 2, case return | TP4056 IN− |
| Protected TP4056 OUT+ | MBR4045PT pin 3 (other anode) |
| MBR4045PT pin 2 (common cathode) | MT3608 IN+ |
| Protected TP4056 OUT− | MT3608 IN− |
| MT3608 OUT+ and OUT− | ESP32 5V/VIN and GND after checking the output |

The two contacts supply 5 V and return. The station is intended to keep sampling through docking. This revision has no dock-sense or cutoff lead. Set the booster to 5.00 V with the ESP32 disconnected. Check both supply states, polarity, loaded rail, backfeed, charge current and termination. A protected charger with a true system power path remains an alternative if the stock circuit fails acceptance. [Stock allocation](bom/Inventory.md)

## Bench status and calibration

On 9 December the laptop received raw bridge counts and LiDAR distances. BLE reconnect also worked. The empty tare was saved, but the 193 g reference failed to give a repeatable change, so calibrated weight is unavailable. Once the final mount is ready, tare the empty platform again, check reference loading and unloading, then verify a second mass and all four corners. Set the height reference from the sensor face to the platform and check a ruler target. Verify uninterrupted sampling on battery through docking, with laptop USB disconnected, and measure runtime against the eight-hour target. [Recorded bench checks](../../Module3_Scale/tests/BENCH.md)
