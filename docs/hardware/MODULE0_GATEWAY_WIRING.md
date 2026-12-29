# Module 0 — Raspberry Pi 5 gateway wiring

Pin map and wiring for the **Module 0 gateway**, updated 29 December 2026 to move its Zigbee (Digi XBee PRO S2B) radio from a USB/CP2102 carrier to the Raspberry Pi 5 GPIO UART. **No physical circuit has been built yet**; this document and the local software/configuration are ready for bench assembly. It is not Pi-verified on hardware.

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

## Pi 5 header pins used by the gateway

| Physical pin | BCM / function | Connection |
|---:|---|---|
| 6, 9, 14 or another GND | GND | XBee GND pin 10 and radio supply return |
| 8 | GPIO14 / UART0 TX | XBee DIN / CONFIG pin 3 |
| 10 | GPIO15 / UART0 RX | XBee DOUT pin 2 |
| — | 3.3 V supply | XBee VCC pin 1 from a regulated 3.3 V source, not the Pi 5 V pins and not a USB CP2102 carrier |

All other header pins stay unused in this gateway circuit. Keep the XBee supply and Pi ground common at one point.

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

The optional direct-IP gateway API stays **disabled** by default in `receiver_config.json` (`"gateway_api": {"enabled": false, ...}`). Zigbee is the primary transport. Enable the API only after the Module 1 LTE modem, WireGuard tunnel, token file, TLS certificate/key and reachability are provisioned; bind it to the private/VPN interface. See the [dual-connectivity plan](../planning/AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md) and the [reserved LTE section](MODULE1_MAIN_WIRING.md#reserved-4g-lte-modem--module-1-not-connected-on-29-december-2026).

## Bench bring-up checklist (when the circuit is built)

1. With power off, verify XBee pin-1 orientation, that pin 1 sees only the regulated 3.3 V supply, pin 10 is common with Pi GND, and pins 8/10 connect correctly to XBee DIN/DOUT. Confirm no 5 V is present on any XBee pin.
2. Before connecting the XBee data lines, verify the 3.3 V supply voltage and polarity under a dummy load; confirm the Pi 5 boots normally and `/dev/ttyAMA0` exists with `dtoverlay=uart0-pi5`.
3. Attach antennas to both radios. Verify in software or XCTU that the gateway XBee is `0013A200408DF0CE`, the Module 1 XBee is `0013A200408DF0F0`, both use the same PAN/channel and 115200 baud, and both report joined (`AI=0`).
4. Start the gateway service; confirm `radio_status` becomes `Listening` on the dashboard/`/api/readings` and no radio error repeats.
5. From Module 1 on its own GPIO UART (`/dev/ttyAMA4`), send a synthetic probe/record and confirm durable gateway acceptance and acknowledgement. Only after that repeat with battery power and loaded docks.

## Status and gaps

- **Implemented locally, not Pi-verified:** `Module0_v2/receiver_config.json` and `main.py` default to `/dev/ttyAMA0`; radio error/lock wording no longer assumes USB; this pin map is documented.
- **Not built or measured:** no Module 0 XBee-to-GPIO circuit exists yet; powered XBee current, 3.3 V supply sizing, UART signal integrity, antenna/RF range, battery/gateway supply behaviour and Pi boot overlay checks remain bench work.
- **Not started / planned:** no GSM/LTE hardware is installed on either module; the Module 0 direct-IP API remains disabled.
