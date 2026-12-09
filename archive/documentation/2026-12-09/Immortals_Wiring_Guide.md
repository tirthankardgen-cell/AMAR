# Immortals wiring guide: three modules

3 December 2026. **Draft from the inventory and project documents. Not yet verified on hardware.** Check every board's printed pin labels before applying power. Physical pin numbers refer to the Raspberry Pi 40-pin header.

> **8 December owner update.** Module 1 is the Pi 5, Module 2 is the Pi tab,
> and Module 3 is the ESP32 weight and height station. The draft below uses
> the earlier numbers. Follow the [current Module 3 circuit](hardware/MODULE3_SCALE_WIRING.md)
> and [firmware guide](../Module3_Scale/README.md) for the scale build, including
> the two-contact power-only dock. The earlier scale battery, cutoff and
> test-sketch instructions below are superseded.

## Read first

- Wire with power off. Set every converter output with a multimeter before connecting its load.
- All 3.3 V signals only on Pi and ESP32 GPIO. Join grounds within a module.
- **No electrodes on a person** in this setup. The B0505S isolates power only, not I2C or ground paths you add around it.
- **Do not inflate a cuff on a person.** Both owned valves are normally closed, so a power loss can leave the cuff inflated.
- **Do not seal or charge the 4S LiPo in the case yet.** It has no BMS. The 12 V solar panel cannot charge a 16.8 V pack directly.
- Do not aim the laser at anyone until its optical power is known.

## Parts still needed

| Part | Needed for |
|---|---|
| P-channel MOSFET AO3401 (or equivalent), 1k and 100k resistors | Module 2 off-when-docked switch |
| 1S power-path charger with 5 V, 3 A or higher boost | Module 3 (owned MT3608 is too small) |
| USB Wi-Fi and Bluetooth dongles | Module 3, only if using the Raspberry Pi 2 (it has neither) |
| Pi 2 camera cable (15-pin to the camera's connector) | Module 3 |
| NPN transistors (2N2222), 1k, 10k, 100k resistors | Laser, buzzer, sensing dividers |
| Logic-level N-MOSFET drivers (3) | Pump and valves, if IRF520N does not switch fully at 3.3 V |
| Normally open vent valve or fixed bleed, plus manual release | BP safety |
| 4S BMS with balancing, 4S charger, solar boost charger | Module 1 battery |
| 5 V, 5 A rated buck, fuse and holder | Module 1 Pi 5 on battery |

---

# Module 2: weight and height station

Assumes ESP32 DevKit (WROOM), HX711, three-wire load cells.

## 2.1 Signal wiring (same for test and battery)

| From | To |
|---|---|
| HX711 VCC | ESP32 3V3 |
| HX711 GND | ESP32 GND |
| HX711 DT | GPIO19 |
| HX711 SCK | GPIO18 |
| VL53L0X VIN | ESP32 3V3 |
| VL53L0X GND | GND |
| VL53L0X SDA | GPIO21 |
| VL53L0X SCL | GPIO22 |

**Load cells.** Find each centre tap with a multimeter (about half the resistance of the outer pair). Join outer wires in a ring: cell 1-2, 2-3, 3-4, 4-1. Centre taps: cell 1 to E+, cell 3 to E-, cell 2 to A+, cell 4 to A-. If the reading falls with load, swap A+ and A-.

## 2.2 Testing power

ESP32 USB cable to laptop. Leave the battery circuit disconnected.

## 2.3 Battery power

| From | To |
|---|---|
| 21700 cell + / - (cell no. 1, in a holder) | TP4056 B+ / B- |
| TP4056 OUT+ | Power switch, then AO3401 Source |
| AO3401 Drain | MT3608 VIN+ |
| TP4056 OUT- | MT3608 VIN- |
| MT3608 VOUT+ (set to 5.0 V first) | ESP32 5V/VIN |
| MT3608 VOUT- | ESP32 GND |
| AO3401 Drain | 100k, GPIO34, 100k, GND (battery sense, halves voltage) |

Confirm the TP4056 board has the protection circuit. Never connect USB and the MT3608 5 V to the ESP32 together.

## 2.4 Dock (4-pin pogo)

| Pogo pin | Station side | Case side |
|---|---|---|
| 1 | TP4056 IN+ | Dock 5 V |
| 2 | TP4056 IN- | Dock GND |
| 3 | 1k to AO3401 Gate; 100k from Gate to GND | Dock 5 V |
| 4 | Spare | Spare |

Docked: gate is high, station is off and the cell charges. Undocked: gate is pulled low and the station starts by itself (with the switch on).

## 2.5 Test and self-running sketch

Arduino libraries: **HX711** (bogde) and **VL53L0X** (Pololu). It starts on power-up, prints to serial and sends the same text over BLE. This is a test sketch, without pairing security or patient binding.

```cpp
#include <Wire.h>
#include <HX711.h>
#include <VL53L0X.h>
#include <BLEDevice.h>
#include <BLE2902.h>

HX711 scale; VL53L0X tof; bool tofOk;
BLECharacteristic *ch;

void setup() {
  Serial.begin(115200);
  scale.begin(19, 18);
  if (scale.wait_ready_timeout(2000)) scale.tare();  // empty platform
  Wire.begin(21, 22);
  tof.setTimeout(500);
  tofOk = tof.init();
  BLEDevice::init("IMM-SCALE");
  BLEServer *s = BLEDevice::createServer();
  BLEService *sv = s->createService("6e400001-b5a3-f393-e0a9-e50e24dcca9e");
  ch = sv->createCharacteristic("6e400003-b5a3-f393-e0a9-e50e24dcca9e",
        BLECharacteristic::PROPERTY_NOTIFY);
  ch->addDescriptor(new BLE2902());
  sv->start();
  BLEDevice::startAdvertising();
}

void loop() {
  String w = "NA", d = "NA";
  if (scale.wait_ready_timeout(500)) w = String(scale.read_average(5) - scale.get_offset());
  if (tofOk) {
    uint16_t mm = tof.readRangeSingleMillimeters();
    if (!tof.timeoutOccurred() && mm < 2000) d = String(mm);
  }
  String m = "w=" + w + " d=" + d;
  Serial.println(m);
  ch->setValue(m.c_str());
  ch->notify();   // short text; fits the default BLE packet when under 20 bytes
  delay(500);
}
```

`w` is a raw count, not kilograms. Calibration: factor = raw count with a known weight / that weight in kg. Height = sensor mounting height minus `d`.

**Pass:** raw value follows load and returns near zero; distance matches a ruler; BLE app (nRF Connect) shows updates on battery; station turns off when docked.

---

# Module 3: tab controller

Header pins are the same on Raspberry Pi 2 and Zero 2 W.

## 3.1 Signal wiring

| Device pin | Pi connection |
|---|---|
| GY-906 VIN / GND | Pin 1 (3V3) / pin 9 |
| GY-906 SDA / SCL | Pin 3 (GPIO2) / pin 5 (GPIO3) |
| Both INMP441 VDD / GND | Pin 17 (3V3) / pin 39 |
| Both INMP441 SCK | Pin 12 (GPIO18) |
| Both INMP441 WS | Pin 35 (GPIO19) |
| Both INMP441 SD | Pin 38 (GPIO20) |
| Mic 1 L/R | GND (left) |
| Mic 2 L/R | 3V3 (right) |
| Laser control | Pin 16 (GPIO23), 1k, 2N2222 base; 10k base to GND |
| Laser + / - | Supply matching its rating / 2N2222 collector; emitter to GND |
| Dock sense | Dock 5 V, 10k, pin 22 (GPIO25), 20k, GND |
| Camera | CSI port with ribbon cable |
| Display video / touch | HDMI / USB |
| Display power | Its USB power input from the 5 V rail |

Leave the laser unconnected until its voltage and current are known.

## 3.2 Testing power

Official or equivalent rated Pi supply. Power the display from its own 5 V USB supply.

## 3.3 Battery and dock

| From | To |
|---|---|
| 21700 cell no. 2 (in a holder) | Power-path board battery terminals |
| Power-path 5 V out | Pi 5 V input (power connector) and display power |
| Pogo 1 / 2 | Power-path charger input + / - |
| Pogo 3 | Dock sense divider |
| Pogo 4 | Spare |

A bare TP4056 plus boost is not suitable here because the Pi stays on while charging. Software should switch off display, camera and sensors when GPIO25 is high; that logic is not written yet. Estimated runtime on one cell is only about 1.5 to 2 hours (assumes a 6 to 7 W load).

Battery percentage needs a voltage monitor. A Pi has no analogue input, and the single INA219 cannot serve both Module 1 and this module.

## 3.4 Tests

```bash
sudo raspi-config            # enable I2C
i2cdetect -y 1               # expect 5a
# /boot/firmware/config.txt: add the next two lines, then reboot
#   dtparam=i2s=on
#   dtoverlay=googlevoicehat-soundcard
arecord -l
arecord -D plughw:CARD=sndrpigooglevoi -c2 -r48000 -f S32_LE -d5 mic.wav
rpicam-hello -t 5000
pinctrl get 25               # high when docked
```

---

# Module 1: main suitcase (Pi 5)

## 3V3 sensors and GPS

| Device pin | Pi 5 connection |
|---|---|
| ADS1115 VDD / GND | Pin 1 / pin 6 |
| ADS1115 SDA / SCL | Pin 3 / pin 5 |
| ADS1115 ADDR | GND |
| ADS1115 A0 | AD8232 OUTPUT |
| AD8232 3.3V / GND | Pin 1 / GND |
| AD8232 LO+ / LO- | Pin 11 (GPIO17) / pin 13 (GPIO27) |
| AD8232 SDN | 3V3 |
| MAX30102 VIN / GND | 3V3 / GND |
| MAX30102 SDA / SCL / INT | Pin 3 / pin 5 / pin 15 (GPIO22) |
| NEO-6M VCC / GND | Pin 17 (3V3, if the board accepts it) / pin 20 |
| NEO-6M TX | Pin 10 (GPIO15, Pi RX) |
| NEO-6M RX | Pin 8 (GPIO14, Pi TX) |
| Zigbee | Keep the existing working connection (not recorded in these documents) |

DHT22 and BMP180 are not in the inventory and are removal candidates. If still fitted, keep their existing wiring (DHT22 data on pin 7).

## BP bench circuit (rigid test volume only)

| Device pin | Connection |
|---|---|
| HX710B VCC / GND | 3V3 / GND |
| HX710B OUT / SCK | Pin 29 (GPIO5) / pin 31 (GPIO6) |
| Pump driver SIG | Pin 32 (GPIO12), 10k to GND |
| Valve 1 driver SIG | Pin 36 (GPIO16), 10k to GND |
| Valve 2 driver SIG | Pin 37 (GPIO26), 10k to GND |
| Driver GND | Pi GND and 12 V supply negative |
| Driver V+ / V- loads | 12 V supply to pump and valves through each driver |
| Flyback diode, one per load (MBR4045PT) | One anode on load negative, centre cathode on +12 V |
| Buzzer | Pin 18 (GPIO24), 1k, 2N2222 base; buzzer between 5 V and collector; emitter to GND |

Check the buzzer current and type. If it is inductive, add a diode across it.

## Testing power

Pi 5 on its 27 W USB-C supply. 12 V rail: 24 V SMPS to XL4015, set to 12.0 V with current limit set before connecting. Have a qualified person wire the SMPS mains side and enclose the terminals.

## Battery power (build only after the BMS and 5 A buck arrive)

| From | To |
|---|---|
| 4S pack and balance lead | 4S BMS, following its diagram |
| BMS output + | Fuse (rating chosen from measured load and wire), then main switch |
| Switched rail | 5 V 5 A buck, to Pi 5 |
| Switched rail | XL4015 set to 12.0 V, to pump and valves |
| Switched rail | LM2596 set to 5.0 V, to dock pogo pins 1 and 3 of both docks |
| All negatives | BMS output negative |

Check the toggle switch's DC current rating before using it as the main switch. Check the LM2596 can supply both docks (up to about 2 A); otherwise use one per dock. Do not use the XL4015 or XL6009 as a LiPo charger. Charge the pack with your external balance charger, removed from the case, until a proper charger is fitted.

## Tests and self-start

```bash
i2cdetect -y 1                # expect 48 and 57
# GPS: add dtparam=uart0=on to /boot/firmware/config.txt, disable serial console, reboot
cat /dev/ttyAMA0              # NMEA lines (9600 baud)
pinctrl set 12 op dh; sleep 1; pinctrl set 12 op dl   # pump, no cuff on a person
```

Pressure sensor raw test (`hx710.py`):

```python
from gpiozero import DigitalInputDevice, DigitalOutputDevice
from time import sleep, monotonic
out = DigitalInputDevice(5, pull_up=None, active_state=True)
sck = DigitalOutputDevice(6)
while True:
    t = monotonic()
    while out.value and monotonic() - t < 1: sleep(0.001)
    if out.value:
        print("NA"); continue
    v = 0
    for _ in range(24):
        sck.on(); sck.off(); v = (v << 1) | out.value
    sck.on(); sck.off()
    print(v - (1 << 24) if v & 0x800000 else v)
    sleep(0.2)
```

Python timing can occasionally corrupt a reading; use this only to confirm the wiring.

The existing monitor already has a desktop autostart. Confirm it by rebooting; do not add a second service. Pump and valves must stay off at boot.

---

# Sign-off checklist

| Check | Module 1 | Module 2 | Module 3 |
|---|---|---|---|
| No short between supply and GND | | | |
| Converter voltages set and recorded | | | |
| Each sensor passes alone | | | |
| All sensors pass together | | | |
| Starts by itself after power cycle | | | |
| Dock and undock behaviour | | | |
| Measured current and runtime | | | |
| No overheating after 30 minutes | | | |
