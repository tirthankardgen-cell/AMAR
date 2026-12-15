# AMAR — Module 2 camera board (ESP32-CAM)

The tab's CSI camera socket on the Pi Zero 2 W is damaged, so this ESP32-CAM
serves the tab's document and patient photos. It speaks a small ASCII protocol
over **UART0 on the Pi's GPIO header** and returns JPEG stills with a CRC32
check. No Wi-Fi credentials and no USB data path are used: the tab's single
micro-USB data port stays with the touch panel.

The firmware is `firmware/AmarCam/AmarCam.ino`; the Pi-side backend is
`Esp32Camera` in [`Module2_Tab/media.py`](../Module2_Tab/media.py). The Pi is not
available for bench work at the moment, so the link is verified on the laptop
over the board's USB programmer at the same UART0 pins. **Status: implemented,
not yet verified on the Zero.**

## Wiring

| Pi Zero 2 W | ESP32-CAM | Carries |
|---|---|---|
| Physical pin 2 — 5 V | **5V** | Supply. The tab's regulated 5 V rail. |
| Physical pin 6 — GND | **GND** | Common return. Required; the link will not work without it. |
| Physical pin 8 — GPIO14 (TXD) | **U0R** (RX) | Command bytes, Pi → camera. |
| Physical pin 10 — GPIO15 (RXD) | **U0T** (TX) | JPEG and reply bytes, camera → Pi. |

*TX crosses over to RX at both ends.* Both sides are 3.3 V, so no level shifter
is used. Do not connect the Pi's 3.3 V pin. Unplug the USB programmer while the
board is powered from the Pi: the two 5 V sources must never be joined.

An AI Thinker board draws about 200–300 mA and the flash LED adds roughly
120 mA. If the tab rail dips when the flash fires, fit a 470 µF electrolytic
across 5V and GND near the camera.

## UART setup on the Zero

The PL011 stays on GPIO14/15 and Bluetooth moves to the mini UART, so the
RFCOMM control fallback still works. `Module2_Tab/install_kiosk.py` writes this
for you:

```text
[all]
enable_uart=1
dtoverlay=miniuart-bt
```

It also removes `console=serial0,` and `console=ttyAMA0,` from `cmdline.txt`.
Disable the login prompt that would otherwise answer on the same wire:

```sh
sudo systemctl disable --now serial-getty@ttyAMA0.service
```

Check the device and the handshake:

```sh
ls -l /dev/serial0
python3 -c "import serial;s=serial.Serial('/dev/serial0',921600,timeout=1);s.write(b'PING\n');print(s.readline());s.write(b'LAMP 1\n');print(s.readline());s.write(b'LAMP 0\n');print(s.readline())"
```

## Tab configuration

`~/.config/immortals-tab/device.json`:

```json
{"camera_source": "esp32", "camera_device": "/dev/serial0", "camera_baud": 921600}
```

`camera_source` accepts `esp32`, `esp32cam`, `esp32-cam` or `uart`. With `csi`
or no file at all, the original `rpicam` backend runs unchanged. `camera_baud`
is optional and defaults to 921600. The camera screen then shows a **Flash**
button that switches the board's white LED (GPIO4) on and off; the state is
confirmed by reading the pin back, not just by the request.

## Protocol

One ASCII command per line, `\n` terminated. Every image is preceded by a
header and checked with CRC32.

| Command | Reply |
|---|---|
| `PING` | `PONG 1.1.0` |
| `INFO` | `INFO fw= mac= sensor=0x psram= heap= ready= size= quality= lamp= gpio=` |
| `CAP <size> <quality>` | `IMG <len> <width> <height> <crc32-hex>` then `<len>` raw JPEG bytes |
| `LAMP <0\|1\|on\|off\|toggle>` | `LAMP <0\|1> gpio=<0\|1>` |
| `LAMP` | Report the current state |
| `RESET` | `RESETTING`, then reboot |
| anything else | `ERR unknown <token>` |

Sizes: `qvga` 320×240, `vga` 640×480, `svga` 800×600, `uxga` 1600×1200,
`qxga` 2048×1536. Quality is the sensor's 0–63 scale, lower is better; the tab
uses 10 for High, 14 for Standard and 18 for the preview stream.

Boot output arrives on the same wire, so the Pi searches each line for a reply
token instead of assuming the first line is the answer. The frame buffers are
allocated once at the largest size, so changing resolution is a sensor register
write; a frame queued before that change is discarded so a still is never
saved at the previous geometry.

## Build and flash

The ESP32 core is `esp32:esp32 2.0.17`, board `esp32:esp32:esp32cam`. From the
project root on Windows:

```powershell
$env:ARDUINO_DIRECTORIES_DATA='D:\DevData\HP\Arduino15'
& 'D:\Arduino\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe' compile --fqbn esp32:esp32:esp32cam Module2_Camera\firmware\AmarCam
& 'D:\Arduino\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe' upload -p COM15 --fqbn esp32:esp32:esp32cam Module2_Camera\firmware\AmarCam
```

Re-scan the ports before flashing: the CH340 bridge re-enumerates. The USB
bridge asserts DTR/RTS when a port opens and resets the board, so a client must
resend its first command rather than assume the first send is lost.

## Bench record — 13 December 2026

| Check | Result |
|---|---|
| Board identity | ESP32-D0WD-V3 rev 3.0, 4 MB flash, PSRAM, MAC `a8:42:e3:56:90:b0` |
| Sensor | PID `0x3660` (OV3660, 3 MP) |
| Full flash backup | `.work/cache/esp32cam-20261212/backup-4mb.bin` |
| Handshake and status | `PONG 1.1.0`, `INFO` reports the sensor, PSRAM, heap and flash state |
| Stills | 320×240 through 2048×1536, every payload CRC32-clean with `FFD8`…`FFD9` markers |
| Resolution switching | 24 consecutive `qvga`/`uxga`/`qxga` captures, zero geometry mismatches |
| Flash LED | GPIO4 high is read back as `gpio=1`; the white LED was visually confirmed on, and off again |

## Rollback

Reflash the stock 4 MB image, or reset the board and leave `camera_source` at
`csi`. The firmware holds nothing but code; removing it loses no data. Restore
the Pi's original `config.txt` and `cmdline.txt` from
`/var/backups/immortals-tab/` and re-enable `serial-getty@ttyAMA0` to return the
UART to a console.
