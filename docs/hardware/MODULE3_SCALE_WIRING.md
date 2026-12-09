# Module 3 weight and height station wiring

8 December 2026. Module 1 is the main Pi 5, Module 2 is the Pi tab, and Module 3 is the
ESP32 scale. This revision supersedes the scale power and dock wiring in the 4 December
guide, where the scale was called Module 2. The station stays powered through docking.
[December circuit build guide, p. 8](../Immortals_Circuit_Build_Guide.pdf) ·
[ESP32 firmware](../../Module3_Scale/README.md)

## 1. Build and test the sensor circuit on USB

The pin map assumes a classic ESP32-WROOM DevKit, a 3.3 V-compatible HX711 breakout
and a VL53L0X breakout with a 3.3 V-compatible VIN and I²C interface. Check the
printed board names and pin labels. Use ESP32 GPIO numbers, which may differ
from the connector position. Make changes with power disconnected.

| ESP32 | Connect to |
|---|---|
| 3V3 | HX711 `VCC` and VL53L0X `VIN` |
| GND | HX711 `GND` and VL53L0X `GND` |
| GPIO19 | HX711 `DT` / `DOUT` |
| GPIO18 | HX711 `SCK` / `PD_SCK` |
| GPIO21 | VL53L0X `SDA` |
| GPIO22 | VL53L0X `SCL` |
| USB | USB data cable to laptop for initial power, programming and Serial Monitor |

The firmware uses HX711 channel A at gain 128 and looks for the VL53L0X at
`0x29`. Leave VL53L0X `XSHUT` and `GPIO1` open for a breakout with its own
enable pull-up. Confirm SDA and SCL idle near 3.3 V. If the ToF breakout lacks
I²C pull-ups, use 4.7 kΩ from each line to 3V3. Leave GPIO34 open for this build.
Keep the HX711 and bridge leads short.

### Four three-wire half-bridge load cells

Use four matching cells, one at each corner, and keep the fifth as a spare.
The owner's 8 December photos show red, black and white leads. With the
cells disconnected, measure resistance between all three pairs on each one.
The pair with the highest resistance is the outer pair. The third wire is
the centre tap and should measure roughly half that resistance to each
outer lead. If black to white is the highest on all four, red is the tap.
Use the colour map below after confirming that pattern.

Number the cells clockwise around the platform.

| Red centre tap | HX711 terminal |
|---|---|
| Cell 1 | `E+` |
| Cell 2 | `A+` |
| Cell 3 | `E−` |
| Cell 4 | `A−` |

Make these four separate splices between the outer leads.

```text
White 1 ── White 2
Black 2 ── Black 3
White 3 ── White 4
Black 4 ── Black 1
```

Before connecting the HX711, measure across the completed bridge's
`E+`/`E−` leads and then its `A+`/`A−` leads. For matched cells with
roughly equal arms, both readings should be near the black-to-white
resistance of one cell. This check catches open joints and shorts. The
corner-load test checks that all four cells respond in the same direction.

Check for clean, insulated joints and mount all four cells in the same intended
load direction. Start with a rigid bench platform and known test weights.
Confirm centre and corner loading before finalising the fixture. Leave the
`B+`/`B−` terminals open for the standard channel A build. To test channel B
on the photographed board, move red 2 to `B+` and red 4 to `B−` with power
disconnected, keeping the same excitation and four splices. Use the channel B
[firmware build](../../Module3_Scale/README.md) for readings on those pads.
If the cells have four
signal/excitation leads each, identify the full-bridge model before wiring.
Multiple full bridges share one HX711 input through a summing junction.
Size the excitation supply for the combined current and calibrate the
assembled platform.

## 2. Battery and two-pin pogo dock

Complete USB bring-up first. A battery-only trial can use the existing MT3608
and a confirmed protected TP4056 board. With the charge input physically
disconnected, connect the cell to the board's `B+`/`B−`, its protected
`OUT+`/`OUT−` to boost `IN+`/`IN−`, and the boost output to ESP32
`5V/VIN` and GND. Check the protection and pad mapping for your board. Keep the
module load disconnected when using the TP4056 to charge.

For **continuous operation while charging**, use a 1S 4.2 V Li-ion charger
with a true power path, a charge input rated for 5 V and a protected cell
or pack. Use the charger board's separate system output to supply the
station. For example, a BQ24074-based breakout can feed a boost converter
from `OUT`/`LOAD`, nominally 4.4 V when docked and within the board's power
budget. Set the boost output to 5.0 V with a multimeter before it feeds
the ESP32. Verify the boost holds 5.0 V under load over the full range of
charger system output voltages. [BQ24074 datasheet](https://www.ti.com/lit/ds/symlink/bq24074.pdf)

| From | To |
|---|---|
| Case regulated, current-limited 5 V | Pogo contact 1 → charger `IN+` |
| Case supply return | Pogo contact 2 → charger input GND |
| Protected 1S 21700 pack +/− | Charger `BAT+`/`BAT−` according to the board pinout |
| Charger `SYS`/`LOAD` and system GND | Input of regulator set to 5.0 V and its return |
| Regulated 5.0 V and return | ESP32 board's `5V`/`VIN` and GND |

```text
Case 5 V ── pogo 1 ── IN+      1S power-path charger
Case GND ── pogo 2 ── IN−     BAT +/− ── protected 1S cell
                               SYS +/− ── 5.0 V regulator ── ESP32 5V/VIN + GND
```

Check polarity on both connector halves and whether the magnets allow reversed
mating. Limit the input current to the connector, case supply and charger
ratings. Confirm charge settings against the cell label, that the open
contacts cannot be driven by the battery, and that 5.0 V remains stable across
load peaks and dock transitions. A verified 5 V power-path board with its own
regulated 5 V system output can feed the ESP32 directly. Disconnect the laptop
USB cable before connecting an external supply to the DevKit's 5V/VIN pin.

The pogo contacts are power only. Omit the AO3401 gate/cutoff circuit from the
older drawing. There is no dock-sense lead or firmware shutdown step in this
revision.

## 3. First bench run

1. Confirm 3.3 V at the sensors while on USB. With the platform empty, check
   that the serial raw count settles. Add a test weight and check that counts
   change and return near the starting value after removal.
2. Aim the ToF sensor straight down at a flat target. Check a few positions
   with a ruler between 30 and 1200 mm. Lock the stand and measure from the
   sensor face to the platform reference before setting the mount height.
3. Follow the upload, tare, calibration and BLE steps in the
   [firmware guide](../../Module3_Scale/README.md).
4. After selecting the power-path board, check docking and undocking while
   viewing BLE. Verify the ESP32 keeps sampling without rebooting, the cell
   charges and terminates properly, and the supply stays within tolerance.
   Record dock current, temperature and battery runtime against the eight-hour
   target.
