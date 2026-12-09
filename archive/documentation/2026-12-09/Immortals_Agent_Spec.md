# Immortals: hardware and firmware spec for the coding agent

4 December 2026. Companion to `Immortals_Circuit_Build_Guide.pdf` (the human wiring guide). **Draft. Hardware is not yet verified; treat pin maps as the intended design and confirm on the bench.**

> **8 December owner update.** Module 1 is the Pi 5, Module 2 is the Pi tab,
> and Module 3 is the ESP32 weight and height station. The draft below uses
> the earlier numbers. Use the [current Module 3 build](hardware/MODULE3_SCALE_WIRING.md)
> and [firmware](../Module3_Scale/README.md) for the scale's two-contact dock,
> pin map and BLE protocol. Those instructions supersede the draft scale
> cutoff, embedded test sketch and firmware path below.

## 1. Rules for the agent

1. Read first: `docs/planning/IMMORTALS_MASTER_PROJECT_DOCUMENT_v2.md`, `AGENTS.md`, `docs/development/development.md`, `Sender_v2/README.md`, `Sender_v2/ZIGBEE_PROTOCOL.md`.
2. Append a dated entry to `docs/development/development.md` for every repository change, in the same commit (format in that file). Never include credentials or patient data.
3. Never fabricate a reading. Missing, disconnected, stale or low-quality inputs stay `None` with a status string.
4. Keep acquisition, UI, radio and cloud work independent, bounded and non-blocking. A slow or failed link must not stop sampling.
5. Preserve patient ID, monitoring session, submission/event IDs and original capture times. Retries use the same IDs.
6. Keep optical heart rate (MAX30102) and ECG rate separate. IR temperature is a surface measurement, not core body temperature.
7. Safety defaults: pump, valves and laser are OFF at boot, on crash and on exit. The valves are normally closed, so a cuff must never be connected to a person until a power-loss vent exists. No BP result is reported as a validated blood pressure.
8. Only the receiver gateway holds Firebase credentials. Do not add Firebase code to the sender, tab or ESP32.
9. Do not edit original release folders (`Sender/`, `Receiver/`). Work in `Sender_v2/` and new component folders.
10. Report status with the master's four categories. Local or bench tests are not Pi, clinical or field acceptance.

## 2. Processors and roles

| Node | Hardware | Role | Language |
|---|---|---|---|
| M1 | Raspberry Pi 5 (sender) | Patient/session authority, sensors, UI, Zigbee outbox | Python (existing `Sender_v2`) |
| M1-ECG | Arduino Nano (5 V, ATmega328P) | Isolated ECG sampler | Arduino C++ |
| M2 | ESP32 DevKit | Weight and height station | Arduino C++ (ESP32 core) |
| M3 | Raspberry Pi 2 (or Pi Zero 2 W fallback) | Tab: touchscreen, camera, mics, IR temperature, laser | Python |
| Gateway | Raspberry Pi 5 | `Receiver_v2`, Firebase upload | Out of scope here |

Radio: sender XBee `0013A200408DF0F0`, gateway `0013A200408DF0CE`, via CP2102 USB adapter, port `/dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0`, 115200 baud, 84-byte packets (`Sender_v2/zigbee_config.json`).

## 3. Pin maps

### 3.1 M1 Raspberry Pi 5 (physical pin, BCM)

| Pin | BCM | Function | Device |
|---:|---|---|---|
| 1 | 3V3 | Power | ADS1115, MAX30102, HX710B, NEO-6M, ECG RX pull-up (2.2k) |
| 2 | 5V | Power | B0505S Vin, buzzer |
| 3 / 5 | GPIO2 / GPIO3 | I2C1 SDA / SCL | ADS1115 0x48, MAX30102 0x57 |
| 8 / 10 | GPIO14 / GPIO15 | UART0 TX / RX (`dtparam=uart0=on`, `/dev/ttyAMA0`, 9600) | NEO-6M RX / TX |
| 15 | GPIO22 | Input | MAX30102 INT (optional) |
| 18 | GPIO24 | Output | Buzzer (NPN driver) |
| 21 | GPIO9 | UART3 RX (`dtoverlay=uart3-pi5`, `/dev/ttyAMA3`, 9600 8N1) | ECG optocoupler (EL817 collector) |
| 24 | GPIO8 | UART3 TX | Unused |
| 29 / 31 | GPIO5 / GPIO6 | Input / Output | HX710B OUT / SCK |
| 32 | GPIO12 | Output, default LOW | Pump driver |
| 36 | GPIO16 | Output, default LOW | Valve 1 driver |
| 37 | GPIO26 | Output, default LOW | Valve 2 driver |

Not used any more: GPIO17 and GPIO27 (old AD8232 lead-off), GPIO4 (DHT22 not owned). ADS1115 channel A0 is the 4S battery monitor: 68k from battery + to A0, 15k from A0 to GND. Max input about 3.04 V at 16.8 V. Battery volts = reading x (68k + 15k) / 15k, then calibrate against a multimeter.

### 3.2 M1-ECG Arduino Nano

| Nano pin | Connected to |
|---|---|
| 5V | +5V_ISO (B0505S output) |
| GND | GND_ISO |
| A0 | AD8232 OUTPUT |
| D2 | AD8232 LO+ |
| D3 | AD8232 LO- |
| D1 (TX) | EL817 pin 2 (cathode); EL817 pin 1 through 470 ohm to +5V_ISO |

AD8232 powered from AMS1117 (+3V3_ISO), SDN tied to +3V3_ISO. The Nano's USB must not be connected while the patient side is in use.

### 3.3 M2 ESP32

| ESP32 pin | Connected to |
|---|---|
| VIN | MT3608 5.0 V output |
| 3V3 | HX711 VCC, VL53L0X VIN |
| GPIO19 | HX711 DT |
| GPIO18 | HX711 SCK |
| GPIO21 / GPIO22 | I2C SDA / SCL (VL53L0X 0x29) |
| GPIO34 | Battery sense: switched battery node through 100k / 100k divider, 0.1 uF to GND. Volts = reading x 2 |

The dock cut-off is hardware (AO3401 P-MOSFET): the ESP32 is unpowered while docked and boots when undocked. No dock GPIO is needed.

### 3.4 M3 Raspberry Pi 2 / Zero 2 W (same 40-pin header)

| Pin | BCM | Function | Device |
|---:|---|---|---|
| 1 | 3V3 | Power | GY-906, INA219 |
| 3 / 5 | GPIO2 / GPIO3 | I2C1 SDA / SCL | GY-906 0x5A, INA219 0x40 |
| 12 | GPIO18 | I2S BCLK | Both INMP441 SCK |
| 35 | GPIO19 | I2S LRCLK | Both INMP441 WS |
| 38 | GPIO20 | I2S DIN | Both INMP441 SD |
| 17 | 3V3 | Power | INMP441 VDD |
| 16 | GPIO23 | Output, default LOW | Laser NPN driver |
| 22 | GPIO25 | Input | Dock sense: HIGH = docked (10k / 20k divider from 5 V) |
| CSI | | Camera | OV5647 5 MP |
| HDMI + USB | | Display | Waveshare 7-inch |

Mic 1 L/R pin to GND (left), mic 2 L/R pin to 3V3 (right). Add `dtparam=i2c_arm=on`, `dtparam=i2s=on`, `dtoverlay=googlevoicehat-soundcard` to `/boot/firmware/config.txt`. The Pi 2 has no Wi-Fi or Bluetooth, so it needs USB dongles. INA219 sits between the cell + and the power-path board BAT+, and gives battery voltage and current.

## 4. Interfaces

### 4.1 ECG serial frame (Nano to Pi 5), version 1

9600 baud, 125 samples per second, 3 bytes per sample, no checksum.

| Byte | Bits |
|---|---|
| 0 | `1 0 s5 s4 s3 s2 s1 s0` (bit 7 set, 6-bit counter, bit 6 zero) |
| 1 | `0 LOP LON v9 v8 v7 v6 v5` (bit 7 clear; LOP/LON = AD8232 LO+/LO-, 1 = electrode off) |
| 2 | `0 0 0 v4 v3 v2 v1 v0` |

Sample `raw = ((b1 & 0x1F) << 5) | b2` (0..1023). Volts = `raw * ecg_vref / 1023`, where `ecg_vref` is the measured +5V_ISO, configurable (default 5.0). Resync by dropping bytes until byte 0 has bit 7 set and bytes 1 and 2 do not. Lost frames show as counter jumps: `lost = (seq - last - 1) & 0x3F`. Treat them as gaps, never interpolate silently.

Nano sketch (reference):

```cpp
unsigned long next; byte seq = 0;
void setup() { Serial.begin(9600); pinMode(2, INPUT); pinMode(3, INPUT); next = micros(); }
void loop() {
  if ((long)(micros() - next) < 0) return;
  next += 8000;
  int v = analogRead(A0);
  byte lop = digitalRead(2), lon = digitalRead(3);
  Serial.write(0x80 | (seq++ & 0x3F));
  Serial.write((lop << 6) | (lon << 5) | (v >> 5));
  Serial.write(v & 0x1F);
}
```

Pi parser (reference):

```python
import serial
def ecg_frames(port='/dev/ttyAMA3'):
    s = serial.Serial(port, 9600, timeout=0.2); buf = b''; last = None
    while True:
        buf += s.read(64)
        while len(buf) >= 3:
            if not buf[0] & 0x80 or buf[1] & 0x80 or buf[2] & 0x80:
                buf = buf[1:]; continue
            seq = buf[0] & 0x3F
            lop, lon = (buf[1] >> 6) & 1, (buf[1] >> 5) & 1
            raw = ((buf[1] & 0x1F) << 5) | buf[2]
            lost = 0 if last is None else (seq - last - 1) & 0x3F
            last = seq; buf = buf[3:]
            yield seq, lost, lop, lon, raw
```

### 4.2 M2 BLE (ESP32 peripheral)

Device name `IMM-SCALE`. Service `6e400001-b5a3-f393-e0a9-e50e24dcca9e`, notify characteristic `6e400003-b5a3-f393-e0a9-e50e24dcca9e`, text payload under 20 bytes, about 2 per second: `w=<raw int or NA> d=<mm or NA>`. Test version only: no pairing, patient binding or calibration. Production work: a calibration command (tare and scale factor stored in NVS), a battery field, a measurement sequence number and timestamp, quality flags, and an authenticated connection.

Calibration: `kg = (raw - offset) / factor`. Height = `mount_height_mm - d`. Preserve invalid readings (`NA`, out of range, timeouts) rather than clamping.

ESP32 test sketch (reference):

```cpp
#include <Wire.h>
#include <HX711.h>
#include <VL53L0X.h>
#include <BLEDevice.h>
#include <BLE2902.h>
HX711 scale; VL53L0X tof; bool tofOk; BLECharacteristic *ch;
void setup() {
  Serial.begin(115200);
  scale.begin(19, 18);
  if (scale.wait_ready_timeout(2000)) scale.tare();
  Wire.begin(21, 22); tof.setTimeout(500); tofOk = tof.init();
  BLEDevice::init("IMM-SCALE");
  BLEServer *s = BLEDevice::createServer();
  BLEService *sv = s->createService("6e400001-b5a3-f393-e0a9-e50e24dcca9e");
  ch = sv->createCharacteristic("6e400003-b5a3-f393-e0a9-e50e24dcca9e", BLECharacteristic::PROPERTY_NOTIFY);
  ch->addDescriptor(new BLE2902()); sv->start(); BLEDevice::startAdvertising();
}
void loop() {
  String w = "NA", d = "NA";
  if (scale.wait_ready_timeout(500)) w = String(scale.read_average(5) - scale.get_offset());
  if (tofOk) { uint16_t mm = tof.readRangeSingleMillimeters(); if (!tof.timeoutOccurred() && mm < 2000) d = String(mm); }
  String m = "w=" + w + " d=" + d;
  Serial.println(m); ch->setValue(m.c_str()); ch->notify(); delay(500);
}
```

### 4.3 M3 tab to Pi 5 (to be designed)

The architecture (master Section 3.4) says Bluetooth carries lightweight readings, notes, control and status; local Wi-Fi carries images and audio. Define before coding: pairing and authentication, patient/session binding, message schema with event ID and capture time, bounded queues, idempotent retries, reconnect without changing a capture's patient. The tab sends IR temperature (surface), laser state, dock state and battery (INA219 volts and amps) as lightweight readings. The Pi 5 owns patient registration and finalises records.

## 5. Existing code: integration points and gaps (`Sender_v2`)

| Item | Finding | Task |
|---|---|---|
| `main.py` `ecg_worker` | Reads ADS1115 A0 at about 125 Hz, appends `(monotonic, volts)` to `ecg_trace`, rejects volts outside -0.05 to 3.4 | Replace the source with the ECG serial reader. Keep the output shape and `filtered_ecg()`. Build timestamps from the arrival time of frames with counter gap handling. The 125 Hz rate matches the existing resampling grid. |
| ECG lead-off | Old design used GPIO17 and GPIO27 | Use LOP/LON from the frame. If either is 1, publish status `Electrode off - check leads` and no heart rate. |
| ECG voltage range | The sampler is 10-bit at about 4.9 mV per count | Keep `voltage_v` field and the rail checks (below 0.03 V or above 3.23 V). Document the lower resolution. Make `ecg_vref` configurable. |
| `patient_sender.readiness()` | Requires pulse, mlx, dht, bmp and ecg values | **DHT22 and BMP180 are not owned, and the IR sensor moves to the tab.** Auto-record will never trigger. Make the required-sensor set configurable and update tests. |
| Sensor groups | `pulse`, `ecg`, `bmp`, `mlx`, `dht` | Add groups for weight, height, GPS, BP pressure and battery. Keep old keys for history. Extend `ZIGBEE_FIELDS` in `main.py` and the protocol doc with version bump and test for 84-byte fragmentation. |
| Gateway | Validates `sensors` against a fixed list (`receiver_app.SENSORS`) | Update `Receiver_v2` together with the sender. Run the cross-role tests in `Sender_v2/tests`. |
| `bmp_worker`, `dht_worker` | Run and raise errors when absent | Make them optional by config. |
| ADS1115 | Now free of the ECG path | Add a battery monitor reading (A0) with status and calibration. |
| New drivers | None exist | Add GPS (NMEA parse, fix age and quality), HX710B pressure reader, pump and valve control with a hard timeout and fail-safe state, buzzer. |

## 6. Tasks and acceptance

| Task | Where | Acceptance |
|---|---|---|
| T1 Nano ECG firmware | `Sender_v2/firmware/ecg_nano/` | Counter test: zero errors in 5 minutes on the real optocoupler. Reports lead-off bits. |
| T2 Pi ECG reader and `ecg_worker` swap | `Sender_v2/main.py` or new module | Unit test with recorded frames, including loss and resync. Existing ECG tests still pass. |
| T3 Readiness configuration | `patient_sender.py`, tests | Auto-record works with the real sensor set. Tests cover required-set changes. |
| T4 ESP32 scale firmware | `Module2_Scale/firmware/` | Tare, calibrate, notify over BLE, runs from battery, stable readings, handles missing sensors. |
| T5 Pi 5 BLE client for the scale | `Sender_v2/` | Preserves invalid values and capture times. Reconnects. Never blocks acquisition. |
| T6 Tab app | `Module3_Tab/` | Display UI, camera capture, two-channel audio, IR temperature, dock detection, laser fail-safe off. |
| T7 Tab to Pi 5 link | Both | Defined schema and security (section 4.3), idempotent, tested with disconnects. |
| T8 GPS, BP, battery drivers | `Sender_v2/` | Bench tests with logged evidence. BP shown only as raw pressure until the method is validated. |
| T9 Documentation and log | `docs/` | Wiring docs match code. `development.md` entries added. |

Bench tests for each task go in the component's `tests/` folder. Hardware-dependent tests must be skippable on a laptop.

## 7. Open items (ask the owner, do not guess)

- ESP32 variant, load cell wiring type, HX711 or other amplifier.
- Laser rating; pogo pin count and current; IRF520N behaviour at 3.3 V.
- Power-path board for the tab; a vent that opens on power loss for the BP cuff.
- B0505S and EL817 package pinouts (verify from printed labels).
- Whether ECG isolation is acceptable for human use: not claimed. Bench simulator use only until reviewed.
