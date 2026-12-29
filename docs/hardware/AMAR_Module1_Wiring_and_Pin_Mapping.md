# AMAR / Immortals — Module 1 Wiring and Pin-Mapping Guide

> Supporting proposal only. Follow the [current Module 1 wiring guide](MODULE1_MAIN_WIRING.md) when checking assignments and bench requirements.
>
> **29 December 2026 superseding pin changes:** the tables below retain the earlier proposal. The current guide moves the DHT22 DATA to GPIO25 (pin 22), HX710B OUT to GPIO27 (pin 13), the pump driver to GPIO18 (pin 12), and replaces the CP2102 USB Zigbee carrier with the XBee on UART4 GPIO12/13 (pins 32/33, `/dev/ttyAMA4`). UART2 GPIO4/5 (pins 7/29) and GPIO23/20/19/21 (pins 16/38/35/40) are reserved, unconnected, for a future A7670C 4G LTE modem. The current guide also documents the Raspberry Pi 5 UART overlays and device nodes.

**Document status:** Proposed integration guide — verify hardware labels, electrical limits, and sensor identity before powering the assembled system.
**Host:** Raspberry Pi 5, 40-pin GPIO header
**Scope:** Power distribution, sensors, BP pump and valves, GPIO mapping, battery monitoring, isolated ECG interface, buzzer, and Zigbee carrier.

> **Important:** This is a wiring plan, not a validated medical-device design. The pressure-sensor module in the supplied photo is labelled `VCC`, `OUT`, `SCK`, and `GND`; its exact IC must be identified before finalizing its interface. Do not use the system on a person until the BP measurement and electrical safety have been independently validated.

---

## 1. Core electrical rules

1. Raspberry Pi 5 GPIO uses **3.3 V logic**. Do not apply 5 V to a GPIO.
2. The **12 V actuator bus** is for the pump and solenoid valves, not for the pressure sensor.
3. Power each sensor from a regulated rail matching its board's specifications.
4. I²C devices share SDA/SCL only when their voltage levels and addresses are compatible.
5. Keep the isolated ECG circuit's isolated-side ground separate from Pi ground across the isolation barrier. Do not bypass the isolation barrier with signal, ground, USB, or test equipment connections.
6. Pump and valve coils must not be powered directly from Pi GPIO. Use one driver channel per load, default-OFF control, and correctly rated inductive-load suppression.
7. Select fuse ratings from measured continuous, startup, and fault currents; the values in this guide are provisional design targets, not confirmed final ratings.
8. Use a certified enclosed AC supply/charger arrangement and protective earth. Do not work on exposed mains wiring.

## 2. Raspberry Pi 5 physical pin reference

Physical pin numbers are the positions on the 40-pin header. BCM numbers are used by GPIO software.

| Physical pin | BCM / function | Planned assignment |
|---:|---|---|
| 1 | 3.3 V | 3.3 V-compatible sensors and logic |
| 2 | 5 V | Approved 5 V peripherals / isolated converter input |
| 3 | GPIO2 / SDA1 | Shared I²C SDA |
| 4 | 5 V | Spare 5 V pin |
| 5 | GPIO3 / SCL1 | Shared I²C SCL |
| 6 | GND | Main low-voltage ground |
| 7 | GPIO4 | DHT22 DATA, if fitted |
| 8 | GPIO14 / UART TX | Optional GPS configuration output |
| 9 | GND | Main low-voltage ground |
| 10 | GPIO15 / UART RX | GPS TX input |
| 11 | GPIO17 | Spare in this proposed mapping |
| 12 | GPIO18 | Spare |
| 13 | GPIO27 | Spare in this proposed mapping |
| 15 | GPIO22 | Optional MAX30102 interrupt |
| 18 | GPIO24 | Buzzer driver control |
| 19 | GPIO10 | Spare |
| 21 | GPIO9 | Isolated ECG serial input, only for the isolated-serial revision |
| 22 | GPIO25 | Spare |
| 29 | GPIO5 | Pressure-module OUT/DOUT, only after interface/voltage verification |
| 31 | GPIO6 | Pressure-module SCK, only after interface verification |
| 32 | GPIO12 | Pump driver control |
| 36 | GPIO16 | Valve 1 driver control |
| 37 | GPIO26 | Valve 2 driver control |
| 39 | GND | Main low-voltage ground |
| 40 | GPIO21 | Spare |

All Pi GND header pins are internally common. The isolated ECG side is the exception: preserve its separate isolation boundary.

---

## 3. Main power distribution

### 3.1 Proposed architecture

```text
                         ENCLOSED AC INPUT
                                |
                     Main fuse + DPST switch
                                |
                         AC distribution
                          /             \
              4S 16.8 V CC/CV        24 V / 5 A
                charger               DC SMPS
                    |                    |
             charger DC fuse        DC branch fuse
                    |                    |
               BMS P+ / P-          D1 anode (OR diode)
                    |                    |
       4S battery -- BMS             MBR4045PT
                    |                D1/D2 common
              BMS P+ fuse                 |
                    |                    BUS+
                 INA219                   |
                    |                     +-- Pi-rated wide-input DC/DC
                DC switch                 |      -> 5.1 V / suitable USB-C
                    |                     |      -> Raspberry Pi 5
              D2 anode (OR diode)         |
                                          +-- Actuator fuse
                                          |      -> 12 V converter
                                          |      -> pump driver + pump
                                          |      -> valve 1 driver + valve
                                          |      -> valve 2 driver + valve
                                          |
                                          +-- Tab-dock branch fuse
                                          |      -> LM2596 set to 5 V
                                          |      -> current limit/protection
                                          |      -> tab dock
                                          |
                                          +-- Scale-dock branch fuse
                                                 -> LM2596 set to 5 V
                                                 -> current limit/protection
                                                 -> scale dock

SMPS 0 V ------------------------------- BUS-
BMS P- --------------------------------- BUS-
All converter input negatives ---------- BUS-
```

**The drawing above is conceptual.** Do not connect the battery and SMPS positive outputs directly together. The MBR4045PT source-OR arrangement is proposed but not yet qualified; confirm exact package pinout, diode current, reverse-current behavior, heat dissipation, and the full bus voltage range before assembly.

### 3.2 Battery and charging branch

| Component / terminal | Proposed connection | Notes |
|---|---|---|
| Battery pack | 4S lithium pack, 14.8 V nominal, 16.8 V full, 5,200 mAh as recorded | Confirm chemistry and pack label |
| Cell pack leads | B−, B1, B2, B3, B+ to matching BMS balance terminals | Follow the fitted BMS's exact wiring diagram; wrong sequence can destroy the BMS or pack |
| BMS P+ | Protected pack positive | Confirm common-port BMS labels |
| BMS P− | Protected pack negative / BUS− return | Do not substitute B− for P− |
| Charger | 4S-compatible 16.8 V CC/CV charger to the BMS's specified charge terminals | Confirm current limit and charger compatibility |
| F_BAT | BMS P+ to INA219 VIN+ | Provisional 15 A in the draft; finalize after current and wire sizing |
| INA219 VIN+ | Protected battery positive after fuse | Shunt input |
| INA219 VIN− | To DC master switch, then D2 anode | Discharge-current path; no bypass wire |
| F_PS_DC | +24 V SMPS to D1 anode | Provisional 5 A in the draft |
| SMPS 0 V | BUS− | Common low-voltage return |
| MBR4045PT D1/D2 | Each anode gets one source; common cathode feeds BUS+ | Verify pinout and heatsink; diode drop causes heat |
| DC master switch | Between INA219 VIN− and D2 anode | Must be rated for DC current/voltage |

The proposed INA219 location measures battery discharge current, not charging current, because charger positive joins at BMS P+ before the shunt.

### 3.3 DC output branches

| Branch | Input | Conversion / protection | Output / load |
|---|---|---|---|
| Pi 5 | BUS+ / BUS− (roughly battery range to 24 V source range) | Wide-input converter with suitable current capability and compliant USB-C source arrangement | 5.1 V, up to Pi 5 requirements |
| BP actuators | BUS+ / BUS− | Properly rated 12 V converter; buck-boost if 12 V must be maintained down to battery cutoff | Pump and two valves, each with separate driver |
| Tab dock | BUS+ / BUS− | LM2596 adjusted and tested at 5 V, branch current limit | Two-pin tab dock |
| Scale dock | BUS+ / BUS− | Separate LM2596 adjusted and tested at 5 V, branch current limit | Two-pin scale dock |

- The XL4015 is buck-only. It cannot maintain a 12 V output once its input is too close to or below 12 V; use a suitably rated buck-boost converter if stable 12 V is required across the battery discharge range.
- A generic buck module alone does not guarantee a compliant 5.1 V / 5 A USB-C source for the Pi 5.
- Keep the tab and scale dock outputs separately current-limited and verify polarity before attaching devices.

---

## 4. GPS — u-blox NEO-6M V2

**Interface:** UART serial.

| NEO-6M pin | Raspberry Pi 5 destination | Physical pin | Notes |
|---|---|---:|---|
| VCC | 3.3 V only if the breakout explicitly accepts it; otherwise use its specified input | 1 or qualified supply | Do not assume all breakouts have the same regulator |
| GND | Pi GND | 20 or another GND | Common low-voltage reference |
| TX | GPIO15 / UART RX | 10 | GPS data to Pi |
| RX | GPIO14 / UART TX | 8 | Optional for configuration; leave open for receive-only |
| Antenna | Matching GPS antenna connector | — | Fit suitable antenna |

Suggested initial serial settings are **9600 baud, 8N1**, but verify the receiver's configured baud rate and UART overlay/device-node setup. Pi GPIO must never receive a 5 V UART signal.

---

## 5. BP cuff pressure sensor — red four-pin module

The supplied photo shows the labels `VCC`, `OUT`, `SCK`, and `GND`. This is **not the usual I²C SDA/SCL pinout**. It may be an HX710-family or similar clocked pressure interface, but the chip marking must be identified first.

| Sensor pin | Proposed destination | Physical pin | Must verify |
|---|---|---:|---|
| VCC | Dedicated regulated 5 V rail only if the board supports 5 V | 2 or 4 | Board input voltage |
| GND | Pi low-voltage GND | 6 | Only if this is a non-isolated sensor interface |
| OUT | GPIO5 through a level shifter if required | 29 | Output logic high voltage and timing |
| SCK | GPIO6, if compatible with 3.3 V logic | 31 | Input threshold and protocol |

**Do not connect the 12 V actuator bus to VCC.** A 5 V-rated sensor supply does not prove its digital output is safe for Pi GPIO. Identify the IC, check the datasheet, and measure/verify the output voltage before connecting it. The sensor's calibrated pressure range must also be suitable for the BP cuff system.

This pressure sensor is separate from the BMP180 ambient pressure/temperature sensor listed later.

---

## 6. Humidity and room temperature — DHT22 (if fitted)

| DHT22 pin | Raspberry Pi 5 connection | Physical pin | Notes |
|---|---|---:|---|
| VCC | 3.3 V for compatible part | 1 | Check module rating |
| DATA | GPIO4 | 7 | Single-wire digital interface |
| NC | Leave open | — | No connection |
| GND | Pi GND | 6 | Main ground |

For a bare DHT22, use a 4.7–10 kΩ pull-up from DATA to 3.3 V unless already fitted on the breakout. Keep the DATA high level at 3.3 V.

---

## 7. Heart rate and SpO₂ — MAX30102

**Interface:** I²C; common address `0x57`.

| MAX30102 pin | Raspberry Pi 5 connection | Physical pin | Notes |
|---|---|---:|---|
| VIN | 3.3 V if supported by breakout | 1 | Check exact board supply range |
| GND | Pi GND | 6 | Main ground |
| SDA | GPIO2 / SDA1 | 3 | Shared I²C bus |
| SCL | GPIO3 / SCL1 | 5 | Shared I²C bus |
| INT | GPIO22, optional | 15 | Polling can be used without INT |
| RD / IRD | Leave open unless board documentation says otherwise | — | Do not guess at undocumented pins |

Use the MAX30102 for optical pulse rate and estimated SpO₂. Do not treat its values as clinically validated without testing and appropriate validation.

---

## 8. Battery voltage/current monitor — INA219

**Interface:** I²C plus high-side current shunt; common address `0x40`.

### Logic pins

| INA219 pin | Raspberry Pi 5 connection | Physical pin |
|---|---|---:|
| VCC | 3.3 V | 1 |
| GND | Pi GND | 6 |
| SDA | GPIO2 / SDA1 | 3 |
| SCL | GPIO3 / SCL1 | 5 |
| A0 / A1 address straps | GND for the default address if supported by that board | — |

### High-current terminals

| INA219 terminal | Connection |
|---|---|
| VIN+ | Protected battery positive, after F_BAT |
| VIN− | DC switch input / downstream battery-discharge path |

The complete battery discharge current must flow through the shunt. Confirm the module's shunt rating, current limit, and terminal layout before use. With the proposed arrangement, charging current is not measured because the charger connects upstream at BMS P+.

---

## 9. ECG module — do not mix the two project revisions

The project has notes for an older ADS1115-based ECG setup and a newer isolated ECG setup. Choose the actual implemented revision; **do not wire both as if they were the same circuit**.

### A. Isolated ECG with optocoupler serial output

| Pi-side interface | Raspberry Pi 5 connection | Physical pin | Notes |
|---|---|---:|---|
| Optocoupler-transistor output | GPIO9 / UART RX | 21 | Only after the isolated serial interface is verified |
| Pi-side interface GND | Pi GND | 9 | Pi side only |
| Pi-side pull-up | 3.3 V through the approved interface | 1 | Confirm circuit resistor and output topology |

Keep the ECG-side isolated ground and supply separate from Pi ground. Do not bridge the isolation barrier through an extra signal, cable shield, USB connection, or grounded test instrument. Use a simulator for bench testing.

### B. Legacy direct ADS1115 ECG revision (only if that is still the actual circuit)

| Module pin | Connection |
|---|---|
| ADS1115 VDD / GND | Pi 3.3 V / Pi GND, if compatible with the assembled circuit |
| ADS1115 SDA / SCL | GPIO2 / GPIO3 |
| ADS1115 ADDR | GND for address `0x48` |
| AD8232 OUTPUT | ADS1115 A0 |
| AD8232 LO+ | ADS1115 A1 |
| AD8232 LO− | ADS1115 A2 |

This direct-ADC arrangement is **not a substitute for the isolated ECG revision**. If the AD8232 has been moved to an isolated Nano circuit, do not reconnect its isolated signal or ground to the Pi's ADS1115 inputs.

---

## 10. Ambient pressure and temperature — BMP180 (if fitted)

This is an ambient environmental sensor, not the BP cuff pressure transducer.

| BMP180 pin | Raspberry Pi 5 connection | Physical pin | Typical address |
|---|---|---:|---|
| VCC | 3.3 V, if supported | 1 | `0x77` |
| GND | Pi GND | 6 | |
| SDA | GPIO2 / SDA1 | 3 | |
| SCL | GPIO3 / SCL1 | 5 | |

---

## 11. Surface temperature — HW-691 / MLX90614 (if fitted)

| Module pin | Raspberry Pi 5 connection | Physical pin | Typical address |
|---|---|---:|---|
| VIN | Supply supported by that breakout | 1 only if 3.3 V-compatible | `0x5A` |
| GND | Pi GND | 6 | |
| SDA | GPIO2 / SDA1 | 3 | |
| SCL | GPIO3 / SCL1 | 5 | |

Verify the fitted module identity and voltage compatibility. The project notes indicate this sensor may instead belong on Module 2.

---

## 12. BP pump and two valves — IRF520 driver modules

Use one driver module per actuator. Pi GPIO must drive only the module's control input; the 12 V pump and valve coils use the actuator power rail.

| Channel | Driver | Control signal | Pi physical pin | Load |
|---|---|---|---:|---|
| Pump | IRF520 module 1 | SIG / IN | 32 — GPIO12 | 12 V air pump |
| Valve 1 | IRF520 module 2 | SIG / IN | 36 — GPIO16 | Normally closed inflation valve |
| Valve 2 | IRF520 module 3 | SIG / IN | 37 — GPIO26 | Normally closed deflation valve |

### Driver power and load wiring

| Driver terminal / function | Connection |
|---|---|
| Actuator supply positive | Regulated 12 V actuator rail, if module/load rating supports it |
| Actuator supply negative | 12 V supply negative |
| Logic ground | Pi GND for a non-isolated driver; verify the board's actual terminal labels |
| SIG / IN | Assigned GPIO through a compatible 3.3 V control interface |
| Load terminals | Follow the specific module's printed wiring labels and topology |
| Default state | Pull-down or equivalent default-OFF arrangement; verify during Pi boot/reset |
| Inductive protection | One correctly rated flyback/clamp path per pump/valve load unless verified onboard protection is present |

**IRF520 caution:** IRF520 is not guaranteed to switch fully from a 3.3 V GPIO. Verify load current, voltage drop, and heating. Use a properly rated logic-level MOSFET driver if needed. Never let 12 V reach a Pi GPIO. A safe BP system also needs independent overpressure protection and a reliable pressure-release path.

---

## 13. Buzzer

| Buzzer connection | Destination | Notes |
|---|---|---|
| Buzzer positive | Rated buzzer supply, usually 5 V only if specified | Do not assume voltage/current |
| Buzzer negative | Transistor/driver output | Do not drive a high-current buzzer directly from GPIO |
| Driver control | GPIO24, physical pin 18 | Add suitable base/gate resistor as appropriate |
| Driver ground | Pi GND | For non-isolated low-side driver |
| Clamp | Flyback diode if magnetic buzzer requires it | Cathode to positive supply |

---

## 14. Shared I²C device table

| Device | SDA | SCL | Typical address | Notes |
|---|---|---|---|---|
| ADS1115 | GPIO2 / pin 3 | GPIO3 / pin 5 | `0x48` | Only for the legacy/direct ECG configuration or other ADC channels |
| MAX30102 | GPIO2 / pin 3 | GPIO3 / pin 5 | `0x57` | Optical pulse / SpO₂ |
| INA219 | GPIO2 / pin 3 | GPIO3 / pin 5 | `0x40` | Battery monitor |
| BMP180 | GPIO2 / pin 3 | GPIO3 / pin 5 | `0x77` | Ambient pressure/temperature |
| MLX90614 | GPIO2 / pin 3 | GPIO3 / pin 5 | `0x5A` | If fitted |
| Red BP pressure module | Not assigned to I²C yet | Not assigned to I²C yet | Unknown | Labelled OUT/SCK; identify IC first |

All devices on the I²C bus must have compatible voltage levels and pull-ups. Scan the bus after assembly; actual addresses may differ by board configuration.

---

## 15. Zigbee radio — XBee on CP2102 USB carrier

| Connection | Destination | Notes |
|---|---|---|
| CP2102 carrier USB plug | Raspberry Pi 5 USB host port | Uses USB data and carrier power |
| CP2102 TXD | XBee DIN | Usually already routed on carrier |
| XBee DOUT | CP2102 RXD | Usually already routed on carrier |
| GND | Carrier common ground | Check board design |
| Radio VCC | Carrier's regulated supply | Do not apply USB 5 V directly to bare XBee VCC |
| Antenna | Matching XBee antenna | Required for radio link |

This USB carrier avoids consuming Pi header UART pins, leaving UART0 available for GPS and the optional isolated ECG serial interface.

---

## 16. Consolidated GPIO allocation

| GPIO / rail | Assignment |
|---|---|
| GPIO2 / SDA1 | Shared I²C SDA |
| GPIO3 / SCL1 | Shared I²C SCL |
| GPIO4 | DHT22 DATA |
| GPIO5 | BP sensor OUT/DOUT, pending interface verification |
| GPIO6 | BP sensor SCK, pending interface verification |
| GPIO9 / UART RX | Isolated ECG serial input, only for that revision |
| GPIO14 / UART TX | Optional GPS configuration |
| GPIO15 / UART RX | GPS TX |
| GPIO12 | Pump driver |
| GPIO16 | Valve 1 driver |
| GPIO26 | Valve 2 driver |
| GPIO22 | Optional MAX30102 INT |
| GPIO24 | Buzzer driver |
| 3.3 V | Compatible sensor power and logic |
| 5 V | Approved 5 V modules / converter input as specified |
| GND | Main low-voltage reference; do not cross the ECG isolation barrier |

The XBee carrier uses USB and does not consume these GPIO assignments.

---

## 17. Pre-power checklist

- [ ] Confirm the battery chemistry, 4S pack label, BMS pin labels, and correct balance-lead order.
- [ ] Verify the charger is a compatible 16.8 V CC/CV charger with suitable current limit and correct BMS terminals.
- [ ] Verify the SMPS and battery source-OR circuit, diode package pinout, reverse-current behavior, and heatsinking.
- [ ] Measure all converter outputs before connecting the Pi, sensors, or docked devices.
- [ ] Verify the Pi's supply can provide the required voltage/current and appropriate USB-C source behavior.
- [ ] Confirm each sensor's exact board revision, pin labels, supply range, and signal levels.
- [ ] Identify the IC on the red BP pressure module before finalizing OUT/SCK wiring.
- [ ] Verify every I²C address and scan the bus with power applied only to the low-voltage logic.
- [ ] Test each IRF520 channel separately with a current-limited supply and a safe dummy load before attaching the pump/valves.
- [ ] Verify default-OFF behavior at boot, reset, and software crash.
- [ ] Check the flyback clamp on each inductive load and verify the actuator rail's current capability.
- [ ] Keep the ECG isolation barrier intact and bench-test with an ECG simulator.
- [ ] Test BP plumbing for leaks, pressure limits, and fail-safe deflation using a pressure-rated test setup before any human-connected evaluation.
- [ ] Keep all mains wiring enclosed and properly earthed.

## 18. Known unresolved items

1. **BP pressure module identity:** the image labels VCC/OUT/SCK/GND, but the exact IC and logic levels remain unconfirmed.
2. **ECG revision:** choose either the isolated serial-output design or the legacy ADS1115 design; do not merge their signal/ground wiring.
3. **IRF520 at 3.3 V:** suitability for actual pump/valve currents must be tested; a logic-level replacement may be necessary.
4. **Power converters:** verify the complete input-voltage range, current ratings, thermal performance, and Pi 5 USB-C supply compliance.
5. **Fuse ratings:** finalize from measured load startup and fault currents, conductor size, and module limits.
6. **Medical validation:** the prototype's sensor accuracy, BP algorithm, pressure relief, and electrical safety are not established by this wiring document.

---

**Reference note:** The pin assignments consolidate the current Module 1 wiring-guide proposal and the user's latest correction that the BP pressure sensor must not be powered from the 12 V actuator bus. Verify every connection against the actual hardware before assembly.
