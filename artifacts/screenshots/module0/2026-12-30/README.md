# Module 0 gateway OLED previews - 30 December 2026

Renderer previews of the optional 0.96-inch blue 128 x 64 SSD1306 I2C OLED
status display for the Module 0 gateway. Every image is drawn by
`Module0_v2/gateway_display.py`'s real 1-bit framebuffer and SSD1306 page
renderer using synthetic fixture data; these are **not photographs of physical
hardware** and no hardware was connected.

The panel is a monochrome blue OLED, so the blue colour comes from the display
module itself; the framebuffer is 1-bit on/off only.

## Pages

| File | Page | Shows |
|---|---|---|
| `01-home.png` | HOME | Current date, 12-hour time with AM/PM, LIVE radio state, cloud ONLINE, Zigbee LISTEN and Ethernet link speed, plus two single-colour animated streams: solid incoming comets trailing dots moving left toward `IN`, and hollow outgoing rings moving right from `OUT` |
| `02-gateway.png` | GATEWAY | Radio status, live state/capture age, distinct device count and patient count |
| `03-radio.png` | ZIGBEE | Radio status, message/lost counts, received frames and invalid frames |
| `04-cloud.png` | CLOUD | Firebase status, last upload or error/warning, pending and uploaded counts |
| `05-data.png` | DATA | Cached patient count, directory sequence/conflicts, pending patient pushes and images |
| `06-device.png` | DEVICE | Gateway device vitals only: CPU usage, combined network rate, RAM usage and board temperature |
| `07-system.png` | SYSTEM | Hostname, LAN port/input hint, uptime and gateway API state |
| `all-pages.png` | Contact sheet | All seven pages with captions |
| `preview-loop.gif` | Animation loop | HOME IN/OUT data flow, eased horizontal page slides, sliding page indicator and subtle icon/status motion |

No patient names, patient details or patient sensor vitals are rendered. Only
counts of devices and patients appear. The DEVICE page reads the gateway's own
Linux stats (`/sys/class/thermal`, `/proc/stat`, `/proc/meminfo`,
`/sys/class/net`), not patient measurements.

## Regenerate

From the repository root with Pillow and reportlab installed:

```sh
python -B tools/project/render_module0_display_screens.py
```

The fixture uses 30 December 2026, 02:12 PM local time, 3 devices, 12 patients,
48.2 C board temperature, 23% CPU, 46% RAM, 1000 Mbps Ethernet and synthetic
radio/cloud counters. The loop GIF is built from 70 rendered frames at about
90 ms per frame (identical adjacent frames are merged by GIF optimisation).
