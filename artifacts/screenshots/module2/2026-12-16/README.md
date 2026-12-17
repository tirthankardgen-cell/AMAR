# Module 2 AMAR tab — every screen, 16 December 2026

> **Historical set.** These 16 December captures predate the 17 December 2026
> camera permission/consent/live/review redesign and the Device & System
> Settings redesign. `settings.png`, `device-status.png` and the camera
> captures show the earlier UI; see the
> [17 December 2026 render](../2026-12-17/README.md) for the redesigned screens.

49 PNGs of the Module 2 touchscreen kiosk (`Module2_Tab`), captured in English at
the panel's own 1024 × 600 resolution after the home, startup and Tab Hardware
redesigns. The set covers the full workflow: startup splash, home before and
after a visit, patient directory, registration, encounter checklist, every
measurement guide, notes, media, conversation, transcript correction, AI review,
recovery, review, saved and queue, patient records, profile, edit, encounter
history, device status, weight and height station, tab hardware, app settings
and the interface language picker. Pages that still continue below the fold also
have a `-scrolled` capture.

The UI was driven end to end with an isolated temporary database and one
fictional patient ("Example Visitor"). No site database, patient record, Pi 5
link, gateway or cloud service was used or changed.

## What this set shows

- `startup.png` — the AMAR logo, tagline and ECG line from `icons/amar-logo.png`
  on a plain white ground (the logo PNG is opaque), with the live "Connecting to
  the main unit…" and "Preparing local records"
  lines. The taskbar, context bar and action bar are hidden for the whole
  splash, which is held for at least five seconds and leaves only when
  initialization reports ready.
- `home.png` — the charcoal taskbar with logo, language selector, Main unit,
  GPS and Cloud state and the settings gear; the greeting, local date and time;
  the two primary cards (**Start Screening**, **Patient Records**); and the
  **Saved locally** footer with the live pending-sync count.
- `tab-hardware.png` — five peripheral status cards (Camera, Microphone, Buzzer,
  Aiming Light, Body Temperature), the **Check Again** action with its last-checked
  time, the two Quick Test panels and the Back / Silence Buzzer / Beep Once /
  Beep Twice action bar. The page now fits the content area exactly, so it has no
  `-scrolled` companion. Hardware reads "Not detected" or "Unavailable" because
  this host has no camera, microphone card, GPIO or MLX90614; nothing was
  simulated.
- `settings.png`, `device-status.png`, `language-picker.png` — the unchanged
  Device & Settings, Device Status and language screens, now reached from the
  taskbar gear rather than a home tile.

## How these were captured

This set is an **offscreen render of the current source**, not a capture of the
physical panel. The tab (`module2.local` / `192.168.137.192`) was not powered or
on the laptop hotspot, so `grim` on the live labwc session was not possible.

- Host: Windows laptop, Ubuntu 24.04 under WSL2 with GTK 3.24 and PyGObject 3.48.
- Display: `Xvfb :99 -screen 0 1024x600x24`, GTK X11 backend
  (`GDK_BACKEND=x11`), no window manager.
- Driver: `tools/project/capture_module2_screens.py` (the English-only capture
  companion to `Module2_Tab/tests/kiosk_flow.py`).
- Capture: `--capture pixbuf` reads the 1024 × 600 root window after each screen
  settles; the window is asserted to be exactly 1024 × 600 before each save.
- Theme, text size and language are the defaults (Light, Standard, English).
  Bundled Manrope and Lucide assets and the installed Noto faces are used, as on
  the tab.

```sh
Xvfb :99 -screen 0 1024x600x24 &
cd /mnt/d/PROJECTS/Immortals
DISPLAY=:99 GDK_BACKEND=x11 python3 -B tools/project/capture_module2_screens.py \
    --out artifacts/screenshots/module2/2026-12-16 --capture pixbuf
```

## Limits

The render does not verify the touch panel, the 180° rotation, the Pi 5 link,
audio capture, the camera, the MLX90614, the aiming laser or the buzzer; the
hardware cards report the host's real state, which is "Not detected" or
"Unavailable". Font hinting may differ slightly from labwc. Re-capture with
`--capture grim` on the tab itself the next time the panel is powered.
