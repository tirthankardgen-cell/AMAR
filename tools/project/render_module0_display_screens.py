"""Render the Module 0 gateway OLED pages to blue-OLED screenshots.

The bitmaps come directly from Module0_v2/gateway_display.render_page() and
render_transition() using synthetic gateway data, so this is a reproducible
renderer preview rather than a photograph of a physical OLED. No patient data
or patient vitals are included in the fixture. Run:
    python -B tools/project/render_module0_display_screens.py
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont
import reportlab

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts/screenshots/module0/2026-12-30"
sys.path.insert(0, str(ROOT / "Module0_v2"))
import gateway_display as display  # noqa: E402

FONTS = Path(reportlab.__file__).parent / "fonts"
BACKGROUND = (6, 10, 16)
PANEL_BORDER = (24, 46, 68)
CAPTION = (231, 244, 255)
ACCENT = (84, 172, 255)
MUTED = (126, 154, 180)
OLED_ON = (72, 168, 255)
SCALE = 6
GIF_SCALE = 4
SCREEN = (128 * SCALE, 64 * SCALE)
GIF_SCREEN = (128 * GIF_SCALE, 64 * GIF_SCALE)

SUBTITLES = (
    "Date, 12-hour time, live links, Ethernet speed and IN/OUT data flow",
    "Radio link, live state and device/patient counts",
    "Zigbee frame and assembly health at a glance",
    "Firebase status and upload queue",
    "Cached patient directory and pending sync counts",
    "Gateway board, CPU, RAM and network vitals",
    "Host, LAN, input hint, uptime and API state",
)


def snapshot():
    """Synthetic gateway snapshot representing a healthy field unit."""
    return {
        "schema_version": 1,
        "timestamp": "2026-12-30T08:15:00+00:00",
        "receiver": {
            "radio_status": "Listening",
            "state": "receiving",
            "capture_age_seconds": 0.4,
            "delivery_latency_ms": {
                "samples": 256,
                "minimum": 92,
                "median": 180,
                "p95": 310,
                "maximum": 640,
            },
            "rejected_snapshots": 0,
            "snapshots_received": 123,
            "receiver_address": "0013A200408DF0CE",
            "sender_address": "0013A200408DF0F0",
            "frames_received": 4821,
            "completed_messages": 402,
            "invalid_frames": 3,
            "duplicate_frames": 7,
            "reconnects": 1,
            "expired_assemblies": 2,
            "incomplete_assemblies": 0,
        },
        "cloud": {
            "status": "Connected to Firebase",
            "last_error": None,
            "last_uploaded_at": "2026-12-30T08:15:00+00:00",
            "project_id": "immortals-3",
            "uploaded_count": 398,
            "unsaved_count": 0,
            "patient_count": 12,
            "device_count": 3,
            "directory_seq": 31,
            "conflicts": 0,
            "pending_patients": 0,
            "pending_images": 0,
            "media_pending": 0,
            "uploaded_patients": 12,
            "queue": {"uploaded": 398, "pending": 2, "rejected": 0},
        },
        "gateway_api": {
            "enabled": False,
            "state": "disabled",
            "requests": 0,
            "rejected": 0,
        },
    }


def context():
    return {
        "hostname": "module0",
        "http_port": 8080,
        "hint": "TOUCH",
        "uptime_seconds": 135840,
        "now": datetime(2026, 12, 30, 14, 12,
                       tzinfo=timezone(timedelta(hours=5, minutes=30))),
        "system": {
            "board_c": 48.2,
            "cpu_percent": 23.4,
            "ram_percent": 46.0,
            "ram_used_mb": 1843.0,
            "ram_total_mb": 4000.0,
            "net_rx_bps": 9200.0,
            "net_tx_bps": 3100.0,
            "eth_speed_mbps": 1000,
            "eth_up": True,
            "interface": "eth0",
        },
    }


def frame_on(frame, x, y):
    return (frame[x + (y // 8) * display.WIDTH] >> (y % 8)) & 1


def screen_image(frame, size, colour=OLED_ON):
    image = Image.new("RGB", (display.WIDTH, display.HEIGHT), (0, 0, 0))
    pixels = image.load()
    for y in range(display.HEIGHT):
        for x in range(display.WIDTH):
            if frame_on(frame, x, y):
                pixels[x, y] = colour
    return image.resize(size, Image.Resampling.NEAREST)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def build_contact_sheet(images):
    margin, gap, card_title, header = 40, 36, 42, 92
    rows = (len(images) + 1) // 2
    width = margin * 2 + SCREEN[0] * 2 + gap
    height = header + margin + (SCREEN[1] + card_title) * rows + gap * (rows - 1) + 58
    sheet = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(sheet)
    title_font = font("VeraBd.ttf", 32)
    small_font = font("Vera.ttf", 17)
    card_font = font("VeraBd.ttf", 19)
    sub_font = font("Vera.ttf", 15)
    draw.text((margin, 26), "AMAR Gateway OLED", font=title_font, fill=CAPTION)
    spec = "Blue SSD1306 128 \u00d7 64  \u00b7  seven calm status pages, no patient data"
    draw.text((width - margin, 38), spec, font=small_font, fill=MUTED, anchor="ra")
    draw.line((margin, 76, width - margin, 76), fill=ACCENT, width=1)

    for index, ((name, frame), subtitle) in enumerate(zip(images, SUBTITLES)):
        column, row = index % 2, index // 2
        x = margin + column * (SCREEN[0] + gap)
        y = header + margin + row * (SCREEN[1] + card_title + gap)
        draw.text((x, y), f"{index + 1:02d}  {display.PAGE_TITLES[index]}",
                  font=card_font, fill=CAPTION)
        draw.text((x + SCREEN[0], y + 4), subtitle, font=sub_font, fill=MUTED, anchor="ra")
        panel_y = y + card_title - 10
        draw.rectangle((x - 6, panel_y - 6, x + SCREEN[0] + 5, panel_y + SCREEN[1] + 5),
                       fill=(0, 0, 0), outline=PANEL_BORDER, width=2)
        sheet.paste(screen_image(frame, SCREEN), (x, panel_y))
    footer = ("Rendered from Module0_v2/gateway_display.py with synthetic fixture data "
              "\u00b7 blue OLED preview, not a hardware photograph")
    draw.text((margin, height - 34), footer, font=sub_font, fill=MUTED)
    return sheet


def build_preview_gif():
    """Blue OLED animation loop: home flow, page slides, pulse and blinks."""
    data = snapshot()
    ctx = context()
    frames = []
    tick = 0
    idle_frames = 5
    steps = 5
    for page in range(len(display.PAGE_NAMES)):
        following = (page + 1) % len(display.PAGE_NAMES)
        for _ in range(idle_frames):
            frames.append(display.render_page(page, data, ctx, tick=tick, animate=True))
            tick += 1
        for step in range(1, steps + 1):
            progress = step / (steps + 1)
            frames.append(display.render_transition(page, following, progress, data, ctx,
                                                    tick=tick, animate=True))
            tick += 1
    palette = [0, 0, 0, OLED_ON[0], OLED_ON[1], OLED_ON[2]] + [0, 0, 0] * 84
    images = []
    for frame in frames:
        image = Image.new("P", (display.WIDTH, display.HEIGHT), 0)
        pixels = image.load()
        for y in range(display.HEIGHT):
            for x in range(display.WIDTH):
                if frame_on(frame, x, y):
                    pixels[x, y] = 1
        image.putpalette(palette)
        images.append(image.resize(GIF_SCREEN, Image.Resampling.NEAREST))
    return images


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = snapshot()
    ctx = context()
    images = []
    for index, name in enumerate(display.PAGE_NAMES):
        frame = display.render_page(index, data, ctx, tick=1, animate=True)
        images.append((name, frame))
        target = OUT / f"{index + 1:02d}-{name}.png"
        screen_image(frame, SCREEN).save(target, optimize=True)
        print(f"wrote {target.relative_to(ROOT)}")
    sheet_path = OUT / "all-pages.png"
    build_contact_sheet(images).save(sheet_path, optimize=True)
    print(f"wrote {sheet_path.relative_to(ROOT)}")
    gif_frames = build_preview_gif()
    gif_path = OUT / "preview-loop.gif"
    gif_frames[0].save(gif_path, save_all=True, append_images=gif_frames[1:],
                       duration=90, loop=0, optimize=True, disposal=1)
    print(f"wrote {gif_path.relative_to(ROOT)} ({len(gif_frames)} frames)")


if __name__ == "__main__":
    main()
