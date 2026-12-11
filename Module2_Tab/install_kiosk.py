"""Install the Module 2 hardware/kiosk configuration with a versioned rollback directory."""

from datetime import datetime
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile

BOOT = Path("/boot/firmware")
LIGHTDM = Path("/etc/lightdm/lightdm.conf")
SESSION = Path("/usr/share/wayland-sessions/immortals-tab.desktop")
BASE = Path(__file__).resolve().parent


def seat_config(text):
    sections = re.split(r"(?m)(?=^\[)", text)
    for i, part in enumerate(sections):
        if part.splitlines()[:1] == ["[Seat:*]"]:
            part = re.sub(
                r"(?m)^(autologin-session|user-session|autologin-user)=.*\n?", "", part
            )
            sections[i] = (
                part.rstrip()
                + "\nuser-session=immortals-tab\nautologin-session=immortals-tab\nautologin-user=pi\n\n"
            )
            return "".join(sections)
    raise ValueError("LightDM seat configuration missing")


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
    words = cmdline.read_text().strip().split()
    words = [w for w in words if not w.startswith("video=HDMI-A-1:")]
    words = ["console=tty3" if w == "console=tty1" else w for w in words]
    words.append("video=HDMI-A-1:1024x600@60D")
    desired = {
        config: original
        if hardware.strip() in original
        else original.rstrip() + "\n" + hardware,
        cmdline: " ".join(words) + "\n",
        LIGHTDM: seat_config(LIGHTDM.read_text()),
        SESSION: (BASE / "kiosk" / SESSION.name).read_text(),
    }
    changes = {
        p: data
        for p, data in desired.items()
        if not p.exists() or p.read_text() != data
    }
    if not changes:
        print("Kiosk configuration already installed.")
        return
    backup = Path("/var/backups/immortals-tab") / datetime.now().astimezone().strftime(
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
        with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as tmp:
            tmp.write(data.encode())
            tmp.flush()
            os.fsync(tmp.fileno())
            tmp_path = Path(tmp.name)
        tmp_path.chmod(mode)
        tmp_path.replace(p)
    print("Installed. Recovery: sudo sh", backup / "restore.sh")
    print("Reboot to activate the HDMI mode, USB host and kiosk session.")


if __name__ == "__main__":
    main()
