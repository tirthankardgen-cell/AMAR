# Zigbee XBee to Raspberry Pi 5 GPIO UART connection plan

**Plan date:** 29 December 2026; indexed for all agents on 1 January 2027.

This is the shared quick-reference plan for connecting a **Digi XBee PRO S2B** Zigbee radio to a **Raspberry Pi 5** on both AMAR radios. The detailed per-module guides remain authoritative for complete circuits and bench checks: [Module 1 main-unit wiring](MODULE1_MAIN_WIRING.md) and [Module 0 gateway wiring](MODULE0_GATEWAY_WIRING.md).

**Status:** the pin plan, overlays and local code/configuration are implemented locally; **no physical GPIO-UART circuit has been built, and nothing here is Pi-verified**. Zigbee is the enabled primary transport. GSM/LTE direct IP stays disabled until the modem, SIM, WireGuard tunnel and gateway reachability are provisioned. No credentials or patient data belong in wiring documents.

## Connection summary

Both radios use a four-wire, 3.3 V TTL GPIO UART instead of a USB/CP2102 carrier. The XBee hardware settings (PAN, channel, addresses and 115200 baud) are unchanged by the carrier swap; verify them in Digi XCTU or the service radio check.

| Item | Module 1 — Raspberry Pi 5 main unit | Module 0 — Raspberry Pi 5 gateway |
|---|---|---|
| Pi 5 UART | UART4 | UART0 |
| `/boot/firmware/config.txt` overlay | `dtoverlay=uart4-pi5` | `dtoverlay=uart0-pi5` (or `dtparam=uart0=on`) |
| Linux serial device | `/dev/ttyAMA4` | `/dev/ttyAMA0` |
| Pi TX → XBee DIN / CONFIG pin 3 | Physical pin 32, GPIO12 | Physical pin 8, GPIO14 |
| Pi RX ← XBee DOUT pin 2 | Physical pin 33, GPIO13 | Physical pin 10, GPIO15 |
| Pi GND → XBee GND pin 10 | Any Pi GND (for example pin 34 or 39), common with radio supply return | Any Pi GND (for example pin 6, 9 or 14), common with radio supply return |
| Software configuration | `Module1_v2/zigbee_config.json`: `"port": "/dev/ttyAMA4"`, `"baud_rate": 115200`; `main.py` default matches | `Module0_v2/receiver_config.json`: `"port": "/dev/ttyAMA0"`, `"baud_rate": 115200`; `main.py` default matches |
| Radio addresses | `sender_address` / field unit `0013A200408DF0F0` | `receiver_address` `0013A200408DF0CE`, accepted sender `0013A200408DF0F0` |

Both links use **115200 baud, 8N1, hardware flow control off**. On Raspberry Pi 5, do **not** use `/dev/serial0`: it points to the debug-connector UART (`/dev/ttyAMA10`). Use the explicit `/dev/ttyAMA4` or `/dev/ttyAMA0` node. Remove or comment out `console=serial0,115200` in `/boot/firmware/cmdline.txt` and disable any serial getty on the radio UART so the Linux console does not attach to the radio.

## XBee PRO S2B pin rules

The XBee PRO S2B is a 20-pin, 2.0 mm-pitch module. Verify the pin-1 mark on the actual module and adapter before wiring.

| XBee pin | Name | Connection |
|---:|---|---|
| 1 | VCC | Regulated **3.3 V only** from a supply sized for PRO transmit peaks; a separate 3.3 V supply is recommended so radio current does not load the Pi header or USB port. Never connect 5 V. |
| 2 | DOUT | Pi UART RX: Module 1 pin 33 / GPIO13; Module 0 pin 10 / GPIO15. |
| 3 | DIN / CONFIG | Pi UART TX: Module 1 pin 32 / GPIO12; Module 0 pin 8 / GPIO14. |
| 10 | GND | Pi GND and the radio supply negative; one common ground reference. |
| 5 | RESET | Leave unconnected. Do not tie to 3.3 V without a designed reset circuit. |
| 8 | RESERVED | Leave unconnected. |
| 9 | DTR / SLEEP | Leave unconnected. |
| 12 | CTS | Leave unconnected; hardware flow control off. |
| 16 | RTS | Leave unconnected; hardware flow control off. |

Attach the matching 2.0 mm-pitch antenna before enabling the radio. Cross-check direction: **Pi TX goes to XBee DIN pin 3; XBee DOUT pin 2 goes to Pi RX**. Never apply 5 V to any XBee pin. The two radios must share PAN/channel and both report joined (`AI=0`) during bench bring-up.

## Module 0 gateway: conflicts and optional parts

On Module 0, the XBee owns UART0 GPIO14/15. The optional 0.96-inch SSD1306 OLED uses I2C1 on physical pins 3/5 (GPIO2/3, 3.3 V only), and the optional TTP223/push-button input uses GPIO17 (physical pin 11; optional second button GPIO27, pin 13). Input GPIOs must not be GPIO0/1, GPIO2/3 or GPIO14/15. The OLED display block and the direct-IP gateway API are both disabled by default in `receiver_config.json`. Keep the gateway's own supply separate from the field unit.

## Module 1: conflicting pins already relocated

To free UART4 (GPIO12/13) and reserve UART2 (GPIO4/5), the local Module 1 pin plan and code moved:

| Function | Earlier pin | Current pin and configuration |
|---|---|---|
| DHT22 DATA | GPIO4, pin 7 | **GPIO25, pin 22** (`Module1_v2/main.py` uses `board.D25`) |
| HX710B OUT | GPIO5, pin 29 | **GPIO27, pin 13**; SCK remains GPIO6, pin 31 (`module1_config.json`: `pressure_input_gpio` 27, `pressure_clock_gpio` 6) |
| Pump driver input | GPIO12, pin 32 | **GPIO18, pin 12** (driver reserved; service does not operate the pump) |

Unchanged Module 1 assignments: Valve 1 GPIO16 (pin 36), Valve 2 GPIO26 (pin 37), buzzer GPIO24 (pin 18), MAX30102 INT GPIO22 (pin 15), shared I2C GPIO2/3 (pins 3/5), GPS UART0 GPIO14/15 (`/dev/ttyAMA0`), and isolated ECG UART3 GPIO8/9 (`/dev/ttyAMA3`). The XBee uses UART4 GPIO12/13 (`/dev/ttyAMA4`) and its own regulated 3.3 V supply with common ground.

## Module 1: reserved A7670C 4G LTE pins (not connected)

These pins are reserved, unconnected and disabled in `Module1_v2/module1_config.json` (`gsm.enabled: false`) for a future Robocraze/SIMCom A7670C 4G LTE modem. The LTE/direct-IP path remains disabled (`zigbee_config.json` `transports.direct_ip.enabled: false`; Module 0 `gateway_api.enabled: false`).

| Function | Module 1 assignment |
|---|---|
| UART2 TX → modem RXD | GPIO4, physical pin 7; `dtoverlay=uart2-pi5`, `/dev/ttyAMA2` |
| UART2 RX ← modem TXD | GPIO5, physical pin 29 |
| PWRKEY output | GPIO23, physical pin 16 (`pwrkey_gpio: 23`) |
| DTR output | GPIO21, physical pin 40 (`dtr_gpio: 21`) |
| RI input | GPIO20, physical pin 38 (`ri_gpio: 20`) |
| NET status input | GPIO19, physical pin 35 (`net_gpio: 19`) |

A bare SIMCom A7670C core UART is **1.8 V**. Do not wire it directly to the 3.3 V Pi GPIOs. The actual breakout must provide verified 3.3 V-safe UART levels and a dedicated high-current supply with margin for transmit peaks (about 2 A). Verify the board schematic/datasheet before buying or connecting it. Do not enable the LTE/direct-IP path until the modem, SIM, Linux PPP, WireGuard tunnel and Module 0 public reachability are provisioned and tested. See the [reserved LTE section](MODULE1_MAIN_WIRING.md#reserved-4g-lte-modem--module-1-not-connected-on-29-december-2026).

## Agent guardrails and bench status

- Keep Zigbee enabled and priority 1; do not present GSM/LTE as active or provisioned.
- Do not change `source-sha256.json` manifests unless an actual source synchronization to the Pi was performed; they still describe the prior Pi deployment snapshot.
- Before powering, verify XBee pin 1 orientation, regulated 3.3 V only, common ground, correct TX/RX crossing and antenna fit. Verify `/dev/ttyAMA4` on Module 1 and `/dev/ttyAMA0` on Module 0 after applying the overlays.
- Detailed wiring, software settings and bench checklists: [Module 1 wiring guide](MODULE1_MAIN_WIRING.md), [Module 0 gateway wiring guide](MODULE0_GATEWAY_WIRING.md), [hardware guides index](README.md), [implementation status](../planning/IMPLEMENTATION_STATUS.md) and the [dual-connectivity plan](../planning/AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md).
