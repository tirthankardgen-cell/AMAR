# Module 0 — Raspberry Pi 5 gateway wiring

Pin map and wiring for the **Module 0 gateway**, updated 30 December 2026 to add an optional 0.96-inch blue I2C OLED status display, smooth slide/icon animation and touch/button page control alongside the Zigbee (Digi XBee PRO S2B) radio on Raspberry Pi 5 GPIO UART. **No physical circuit has been built yet**; this document and the local software/configuration are ready for bench assembly. It is not Pi-verified on hardware.

The gateway is a separate Raspberry Pi 5 with its own supply and internet link. It owns the Firebase credentials, receives Module 1 submissions over Zigbee (and later the authenticated direct-IP path over WireGuard), stores them in `gateway_data.sqlite3` before acknowledging, and uploads to Firebase independently. [Module 1 wiring](MODULE1_MAIN_WIRING.md) · [Gateway source](../../Module0_v2/README.md)

## Changed from the earlier USB carrier

| Item | Earlier | 29 December 2026 |
|---|---|---|
| XBee serial link | USB/CP2102 carrier on a Pi USB port | Pi 5 UART0 on GPIO14/15, 3.3 V TTL, no USB serial adapter |
| Serial device | `/dev/serial/by-id/usb-Silicon_Labs_CP2102_...` | `/dev/ttyAMA0` (do **not** use `/dev/serial0`) |
| Config default | `Module0_v2/receiver_config.json` and `main.py` CP2102 path | `"port": "/dev/ttyAMA0"`, 115200 baud |
| Radio pairing | XBee on carrier | XBee wired to header pins 8/10/2/6; gateway address `0013A200408DF0CE`, Module 1 `0013A200408DF0F0` |

## XBee PRO S2B pin connections

The XBee PRO S2B is a 20-pin, 2.0 mm-pitch module. Verify the pin-1 mark on the actual module and its adapter before wiring. Only four wires are required: power, ground and the two 3.3 V TTL UART data lines.

| XBee pin | Name | Connect to | Notes |
|---:|---|---|---|
| 1 | VCC | Regulated 3.3 V supply positive | 3.3 V only. Never connect 5 V. Use a regulated 3.3 V supply with margin for PRO transmit peaks; a separate supply is recommended rather than loading the Pi header or USB port. |
| 2 | DOUT | Pi physical pin 10 / GPIO15 (UART0 RX) | XBee data out → Pi RX. 3.3 V TTL. |
| 3 | DIN / CONFIG | Pi physical pin 8 / GPIO14 (UART0 TX) | Pi TX → XBee data in. 3.3 V TTL. |
| 10 | GND | Pi GND (physical pin 6, 9, 14 or another GND) and supply negative | Common ground is required between the XBee supply and the Pi. |
| 5 | RESET | Leave unconnected | Do not tie to 3.3 V unless a reset circuit is specifically designed. |
| 8 | RESERVED | Leave unconnected | |
| 9 | DTR / SLEEP | Leave unconnected | |
| 12 | CTS | Leave unconnected | Hardware flow control stays off. |
| 16 | RTS | Leave unconnected | Hardware flow control stays off. |

Attach the matching antenna before enabling the radio. The module's stored radio parameters (PAN, channel, addresses, serial baud rate) are configured on the XBee hardware and are unchanged by replacing the USB carrier with GPIO UART; verify them with Digi XCTU or the gateway check during bench bring-up. Cross-check the DIN/DOUT direction: Pi TX (pin 8, GPIO14) goes to XBee DIN (pin 3); XBee DOUT (pin 2) goes to Pi RX (pin 10, GPIO15).

## Optional OLED status display and input

An optional **0.96-inch blue 128 x 64 SSD1306 I2C OLED** and one **TTP223 touch sensor or momentary push button** let the gateway show live status pages without the LAN dashboard. Touch/button cycles seven calm, icon-led pages: a **HOME** screen with the current date, 12-hour time with AM/PM, live/online/Zigbee/Ethernet-speed status and two single-colour data-flow streams (solid incoming comets with trailing dots moving left, hollow outgoing rings moving right), followed by **GATEWAY** (radio/live state plus distinct device and patient counts), **ZIGBEE**, **CLOUD**, **DATA** (directory counts and sync queue), **DEVICE** (the gateway's own board temperature, CPU, RAM and network vitals) and **SYSTEM** (hostname, LAN/input hint, uptime and API state). No patient names, patient details or patient sensor vitals are shown; only device and patient counts. Page changes use eased slide transitions, active states have subtle motion and the page indicator slides. The feature is **disabled by default** in `receiver_config.json` until the parts are fitted; if the OLED, GPIO input, or Linux device-stat reads fail, the worker logs a warning and retries without blocking radio, storage, cloud upload or the dashboard.

### OLED module (SSD1306, 128 x 64, I2C)

Verify the pin order printed on the actual 4-pin module; common modules order the pins differently. Connect by signal name:

| OLED pin | Pi physical pin | BCM / function | Notes |
|---|---:|---|---|
| VCC | 1 | 3.3 V | Use **3.3 V only**. Some modules accept 5 V, but 3.3 V keeps the I2C lines at Pi-safe levels. |
| GND | 6, 9, 14 or another GND | GND | Common ground with the Pi. |
| SDA | 3 | GPIO2 / I2C1 SDA | Shared I2C1 data; no other Module 0 device uses I2C1. |
| SCL | 5 | GPIO3 / I2C1 SCL | Shared I2C1 clock. |

Most SSD1306 breakouts include I2C pull-ups. Default address is `0x3C`; some modules have a 0x3D solder jumper. Both addresses are configurable. I2C1 uses GPIO2/3, so it does not conflict with the XBee UART0 on GPIO14/15.

### Touch sensor or push button

Use **one** input; optionally fit a second button on GPIO27 (`action: "previous"`) to step backwards.

| Option | Wiring | `receiver_config.json` input |
|---|---|---|
| TTP223 capacitive touch module | VCC to 3.3 V (pin 1 or 17), GND to a GND pin, OUT to **GPIO17, physical pin 11**. Leave the module in default momentary mode and do **not** bridge the `TOG` pads. | `"gpio": 17, "active_high": true, "pull": "down"` (module output is high on touch) |
| Momentary push button | One side to **GPIO17, physical pin 11**, other side to GND. Internal pull-up is used; an optional 100 nF capacitor across the button adds hardware debounce. | `"gpio": 17, "active_high": false, "pull": "up"` (button pulls low) |
| Optional second input | Same circuit on **GPIO27, physical pin 13**. | Add a second input with `"action": "previous"`. |

Software debounce is 50 ms by default. Input GPIOs must not be GPIO0/1 (physical pins 27/28, HAT ID EEPROM), GPIO2/3 (I2C1 OLED), GPIO14/15 (XBee UART0) or duplicated. The display worker rejects those assignments at startup.

## Pi 5 header pins used by the gateway

| Physical pin | BCM / function | Connection |
|---:|---|---|
| 1 | 3.3 V | Optional OLED VCC (3.3 V only) and TTP223 VCC |
| 3 | GPIO2 / I2C1 SDA | Optional OLED SDA |
| 5 | GPIO3 / I2C1 SCL | Optional OLED SCL |
| 6, 9, 14 or another GND | GND | XBee GND pin 10, radio supply return, OLED/input GND |
| 8 | GPIO14 / UART0 TX | XBee DIN / CONFIG pin 3 |
| 10 | GPIO15 / UART0 RX | XBee DOUT pin 2 |
| 11 | GPIO17 | Optional TTP223 OUT or push button to GND (page next) |
| 13 | GPIO27 | Optional second push button to GND (page previous) |
| — | 3.3 V supply | XBee VCC pin 1 from a regulated 3.3 V source, not the Pi 5 V pins and not a USB CP2102 carrier |

All other header pins stay unused in this gateway circuit. Keep the XBee supply and Pi ground common at one point. Do not use physical pins 27/28 (GPIO0/1) for the display input.

## Raspberry Pi 5 UART0 configuration

Add the UART0 overlay to `/boot/firmware/config.txt` on the gateway Pi 5:

```ini
dtoverlay=uart0-pi5
```

`dtparam=uart0=on` is an equivalent alternative on Raspberry Pi 5 firmware that supports it. After reboot the GPIO14/15 UART appears as **`/dev/ttyAMA0`**. On Pi 5 `/dev/serial0` points to the debug connector UART (`/dev/ttyAMA10`), so keep the explicit `/dev/ttyAMA0` path in `receiver_config.json`.

Remove or comment out any `console=serial0,115200` entry in `/boot/firmware/cmdline.txt` and disable any serial getty targeting `ttyAMA0`, so the Linux console does not attach to the radio UART. Leave hardware flow control off. Verify:

```sh
ls -l /dev/ttyAMA0
grep -n "uart0" /boot/firmware/config.txt
grep -n "console=" /boot/firmware/cmdline.txt
```

### Raspberry Pi 5 I2C and GPIO packages

On the gateway Pi 5, enable I2C1 (`dtparam=i2c_arm=on` in `/boot/firmware/config.txt`, or `sudo raspi-config`) and install the I2C/GPIO tools and Python bindings:

```sh
sudo apt-get update
sudo apt-get install -y i2c-tools python3-lgpio
ls -l /dev/i2c-1
i2cdetect -y 1
```

`i2cdetect -y 1` should list `3c` (or `3d` if the module address jumper is changed) when the OLED is connected. The gateway's own `.venv` needs `smbus2` (listed in `Module0_v2/requirements.txt`); `lgpio` comes from the system `python3-lgpio` package. If the virtual environment does not see the system `lgpio`, recreate it with `--system-site-packages` or copy the `lgpio` module into the venv. A missing `smbus2`/`lgpio` or an absent OLED only logs a display warning and retries; the gateway still runs.

## Module 0 software configuration

`Module0_v2/receiver_config.json` (and the `DEFAULTS['port']` fallback in `Module0_v2/main.py`) now use:

```json
{
  "port": "/dev/ttyAMA0",
  "baud_rate": 115200,
  "receiver_address": "0013A200408DF0CE",
  "sender_address": "0013A200408DF0F0"
}
```

Start or restart the gateway service after installing the source and overlay. The gateway checks that the opened radio's 64-bit address matches `receiver_address` and that it has joined its Zigbee network (`AI=0`); a wrong port, wiring or PAN shows a radio error and retries.

The optional display block is **disabled by default** until the OLED and input are fitted:

```json
{
  "display": {
    "enabled": false,
    "i2c_bus": 1,
    "i2c_address": "0x3C",
    "gpio_chip": 0,
    "contrast": 207,
    "refresh_seconds": 1.0,
    "debounce_seconds": 0.05,
    "animation": true,
    "inputs": [
      {"gpio": 17, "active_high": true, "pull": "down", "action": "next"}
    ]
  }
}
```

Set `"display": {"enabled": true, ...}` after fitting the hardware. Use a **blue** monochrome 0.96-inch SSD1306 module if matching the rendered previews; the framebuffer is 1-bit so the blue colour is the panel's own emission, not software-controlled. `animation` enables eased slide transitions, the sliding page indicator, the HOME single-colour IN/OUT data streams (solid incoming comets left, hollow outgoing rings right) and subtle status motion (radio pulse, upload notch, device chip core, server LED and activity dot) paced at about 11 frames/s with partial I2C updates of only the changed columns; set it to false for static refreshes only. The HOME clock/date uses the Pi's local system time and refreshes with the display loop, and its data-flow animation keeps moving even when no new radio snapshot has arrived. Device vitals are sampled locally from Linux thermal/procfs/sysfs with missing values shown as `--`; no patient sensor data is read for display. A 400 kHz I2C clock (`dtparam=i2c_arm_baudrate=400000`) makes full-page transitions snappier; default 100 kHz still works with slightly slower transitions. Change `i2c_address` to `"0x3D"` or `60`/`61` if required. For a push button instead of TTP223 use `"active_high": false, "pull": "up"`; for a TTP223 use `"active_high": true, "pull": "down"`. `gpio_chip` is passed to `lgpio.gpiochip_open` (0 matches the other AMAR modules; use the chip number reported on the Pi if different). Keep `inputs` within GPIO17 and optionally GPIO27.

Rendered previews of all seven display pages are in the [30 December 2026 OLED screenshot gallery](../../artifacts/screenshots/module0/2026-12-30/README.md); they are generated from the real framebuffer code with synthetic data, not photographed from hardware.

The optional direct-IP gateway API stays **disabled** by default in `receiver_config.json` (`"gateway_api": {"enabled": false, ...}`). Zigbee is the primary transport. Enable the API only after the Module 1 LTE modem, WireGuard tunnel, token file, TLS certificate/key and reachability are provisioned; bind it to the private/VPN interface. See the [dual-connectivity plan](../planning/AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md) and the [reserved LTE section](MODULE1_MAIN_WIRING.md#reserved-4g-lte-modem--module-1-not-connected-on-29-december-2026).

## Bench bring-up checklist (when the circuit is built)

1. With power off, verify XBee pin-1 orientation, that pin 1 sees only the regulated 3.3 V supply, pin 10 is common with Pi GND, and pins 8/10 connect correctly to XBee DIN/DOUT. Confirm no 5 V is present on any XBee pin.
2. Before connecting the XBee data lines, verify the 3.3 V supply voltage and polarity under a dummy load; confirm the Pi 5 boots normally and `/dev/ttyAMA0` exists with `dtoverlay=uart0-pi5`.
3. Attach antennas to both radios. Verify in software or XCTU that the gateway XBee is `0013A200408DF0CE`, the Module 1 XBee is `0013A200408DF0F0`, both use the same PAN/channel and 115200 baud, and both report joined (`AI=0`).
4. Start the gateway service; confirm `radio_status` becomes `Listening` on the dashboard/`/api/readings` and no radio error repeats.
5. From Module 1 on its own GPIO UART (`/dev/ttyAMA4`), send a synthetic probe/record and confirm durable gateway acceptance and acknowledgement. Only after that repeat with battery power and loaded docks.
6. With power off, verify the OLED VCC is on 3.3 V, GND common, SDA on physical pin 3 and SCL on pin 5, and the TTP223 OUT or button on GPIO17 (physical pin 11). Confirm no 5 V reaches any OLED or input pin.
7. Power on with `display.enabled` still false first, confirm the gateway starts normally, then set `display.enabled` true (or edit `receiver_config.json` and restart `immortals-receiver-v2.service`). Verify `i2cdetect -y 1` shows the OLED address and `/api/readings` continues updating.
8. Confirm the OLED shows the HOME page with the local date/time in 12-hour AM/PM format, live status, Zigbee state, Ethernet speed and the moving data stream, then touch the TTP223 or press the button through all seven pages (GATEWAY, ZIGBEE, CLOUD, DATA, DEVICE, SYSTEM, back to HOME) and check that gateway Zigbee/cloud counts, device/patient counts and the DEVICE page's board temperature/CPU/RAM/network values agree with the Pi and LAN dashboard.
9. Unplug or disturb the OLED/I2C connection while the gateway runs and confirm radio, storage, cloud upload and the dashboard continue; reconnecting the OLED should recover display updates after the worker retry interval (about 10 seconds).

## Status and gaps

- **Implemented locally, not Pi-verified:** `Module0_v2/receiver_config.json` and `main.py` default to `/dev/ttyAMA0`; radio error/lock wording no longer assumes USB; the optional OLED status display worker (`Module0_v2/gateway_display.py`), seven-page renderer (HOME clock/data flow, gateway/device/patient counts and gateway device-only vitals), touch/button debounce, disabled-by-default config and this pin map are implemented and locally tested. Rendered previews are in the [screenshot gallery](../../artifacts/screenshots/module0/2026-12-30/README.md).
- **Not built or measured:** no Module 0 XBee-to-GPIO circuit or OLED/input circuit exists yet; no 0.96-inch SSD1306 OLED, TTP223 or panel push button is recorded in the project stock/inventory, and they must be obtained before fitting. Powered XBee current, 3.3 V supply sizing, UART/I2C signal integrity, OLED address/contrast, touch sensitivity, button bounce, antenna/RF range, battery/gateway supply behaviour and Pi boot overlay checks remain bench work.
- **Not started / planned:** no GSM/LTE hardware is installed on either module; the Module 0 direct-IP API remains disabled.
