"""Install the Module 2 hardware/kiosk configuration with a versioned rollback directory."""

from datetime import datetime
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile

BOOT = Path("/boot/firmware")
LIGHTDM = Path("/etc/lightdm/lightdm.conf")
SESSION = Path("/usr/share/wayland-sessions/amar-tab.desktop")
BASE = Path(__file__).resolve().parent
TAB_USER = "pi"
DEVICE_CONFIG = Path("/home") / TAB_USER / ".config/amar-tab/device.json"
DEVICE_DEFAULTS = {}
LEGACY_CAMERA_KEYS = ("camera_source", "camera_device", "camera_baud")
ESP32_UART_LINES = {
    "# AMAR Module 2 ESP32-CAM UART on GPIO14 (TXD) and GPIO15 (RXD)",
    "enable_uart=1",
    "dtoverlay=miniuart-bt",
}


def seat_config(text):
    sections = re.split(r"(?m)(?=^\[)", text)
    for i, part in enumerate(sections):
        if part.splitlines()[:1] == ["[Seat:*]"]:
            part = re.sub(
                r"(?m)^(autologin-session|user-session|autologin-user)=.*\n?", "", part
            )
            sections[i] = (
                part.rstrip()
                + "\nuser-session=amar-tab\nautologin-session=amar-tab\nautologin-user=pi\n\n"
            )
            return "".join(sections)
    raise ValueError("LightDM seat configuration missing")


def merge_settings(text, lines, comment):
    """Append settings to an `[all]` block, skipping any the file already has."""
    present = {x.strip() for x in text.splitlines()}
    missing = [line for line in lines if line not in present]
    if not missing:
        return text
    head = comment + "\n" if comment else ""
    return text.rstrip() + "\n[all]\n" + head + "\n".join(missing) + "\n"


def kernel_command(text):
    """Keep the panel mode and free the header UART from a login console."""
    words = text.strip().split()
    words = [
        w
        for w in words
        if not w.startswith(
            ("video=HDMI-A-1:", "console=serial0,", "console=ttyAMA0,")
        )
    ]
    words = ["console=tty3" if w == "console=tty1" else w for w in words]
    words.append("video=HDMI-A-1:1024x600@60D")
    return " ".join(words) + "\n"


def device_config(path, defaults):
    """Merge hardware defaults and drop retired ESP32-CAM keys."""
    current = json.loads(path.read_text()) if path.exists() else {}
    for key in LEGACY_CAMERA_KEYS:
        current.pop(key, None)
    merged = {**defaults, **current}
    return json.dumps(merged, indent=2, sort_keys=True) + "\n"


def remove_esp32_uart(text):
    """Remove the GPIO UART settings installed for the retired ESP32-CAM."""
    kept = [
        line for line in text.splitlines() if line.strip() not in ESP32_UART_LINES
    ]
    return "\n".join(kept).rstrip() + "\n"


def main():
    if (
        os.geteuid() != 0
        or "Pi Zero 2 W" not in Path("/proc/device-tree/model").read_text()
    ):
        raise SystemExit("Run with sudo on the target Raspberry Pi Zero 2 W.")
    import gi

    gi.require_version("Gtk", "3.0")
    import gi._gi_cairo

    if not shutil.which("labwc") or not shutil.which("wlr-randr"):
        raise SystemExit("Install labwc and wlr-randr before enabling the kiosk.")
    config = BOOT / "config.txt"
    cmdline = BOOT / "cmdline.txt"
    # Earlier installs use the previous product name in this managed comment.
    original = config.read_text().replace(
        "# Immortals Module 2 host USB data port and local sensor bus",
        "# AMAR Module 2 host USB data port and local sensor bus",
    )
    hardware = "\n[all]\n# AMAR Module 2 host USB data port and local sensor bus\ndtoverlay=dwc2,dr_mode=host\ndtparam=i2c_arm=on\n"
    # The ESP32-CAM UART occupied GPIO14/15; restore the stock Bluetooth UART
    # assignment now that the Pi Camera Module on CSI is the camera source.
    board = remove_esp32_uart(original)
    board = (
        board
        if hardware.strip() in board
        else board.rstrip() + "\n" + hardware
    )
    if (BOOT / "overlays/adau7002-simple.dtbo").exists():
        # A plain I2S capture source: the two INMP441 microphones on
        # GPIO18 (BCLK), GPIO19 (LRCLK) and GPIO20 (DIN).
        board = merge_settings(
            board,
            ("dtoverlay=adau7002-simple",),
            "# AMAR Module 2 stereo microphones on I2S GPIO18/19/20",
        )
    desired = {
        config: board,
        cmdline: kernel_command(cmdline.read_text()),
        LIGHTDM: seat_config(LIGHTDM.read_text()),
        SESSION: (BASE / "kiosk" / SESSION.name).read_text(),
    }
    if DEVICE_CONFIG.exists() or DEVICE_DEFAULTS:
        desired[DEVICE_CONFIG] = device_config(DEVICE_CONFIG, DEVICE_DEFAULTS)
    changes = {
        p: data
        for p, data in desired.items()
        if not p.exists() or p.read_text() != data
    }
    if not changes:
        print("Kiosk configuration already installed.")
        return
    backup = Path("/var/backups/amar-tab") / datetime.now().astimezone().strftime(
        "%Y%m%dT%H%M%S%z"
    )
    backup.mkdir(parents=True, mode=0o700)
    restore = ["#!/bin/sh", "set -eu"]
    for p in changes:
        if p.exists():
            target = backup / p.relative_to("/")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
            restore.append(f"cp -p '{target}' '{p}'")
        else:
            restore.append(f"rm -f '{p}'")
    (backup / "restore.sh").write_text("\n".join(restore) + "\n")
    for p, data in changes.items():
        mode = stat.S_IMODE(p.stat().st_mode) if p.exists() else 0o644
        p.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as tmp:
            tmp.write(data.encode())
            tmp.flush()
            os.fsync(tmp.fileno())
            tmp_path = Path(tmp.name)
        tmp_path.chmod(mode)
        tmp_path.replace(p)
        if p == DEVICE_CONFIG:
            shutil.chown(p, TAB_USER, TAB_USER)
            shutil.chown(p.parent, TAB_USER, TAB_USER)
    print("Installed. Recovery: sudo sh", backup / "restore.sh")
    print("Reboot to activate the HDMI mode, USB host and kiosk session.")


if __name__ == "__main__":
    main()
