# Module 2 AMAR tab — every screen, 17 December 2026

52 PNGs of the Module 2 touchscreen kiosk (`Module2_Tab`), captured in English
at 1024 × 600 after the 17 December camera permission/consent/live/review
redesign and the **Device & System Settings** redesign. The set covers the full
workflow: startup splash, home before and after a visit, patient directory,
registration, camera permission, camera consent, live preview, photo review,
patient portrait review, documents with a saved photo, encounter checklist,
every measurement guide, notes, conversation, transcript correction, AI review,
recovery, review, saved and queue, patient records, profile, edit, encounter
history, **Device & System Settings**, weight and height station, tab hardware,
app settings and the interface language picker. Pages that continue below the
fold have a `-scrolled` companion.

The UI was driven end to end with an isolated temporary database and one
fictional patient ("Example Visitor"). No site database, patient record, Pi 5
link, gateway or cloud service was used or changed.

## What this set shows

- `device-settings.png` — **Device & System Settings** at 1024 × 600: the
  `AMAR FIELD UNIT` eyebrow, heading and subtitle; the pale-teal **AMAR Field
  Unit** panel with the bundled vector illustration and three integrated module
  rows (Main Control (Tab), Core Unit, Weight & Height Station) showing real
  availability; the white **System Information** card with Display Unit, live
  Local Storage, device-local System Date & Time and Application Version; and
  the Back / Refresh Status / Run Diagnostics / System Settings footer. It fits
  without scrolling, so there is no `-scrolled` companion.
- `camera-permission.png`, `camera-consent.png`, `camera-live.png`,
  `camera-review.png` — the redesigned camera flow. The permission page is
  separate from the subject/document consent checkbox; live preview shows the
  right-side Flash/Grid/Ratio controls, bottom-left Back and bottom-right
  shutter; review offers only Retake and Use This Photo. `documents-with-photo.png`
  shows the saved image in the encounter documents list.
- `settings.png`, `settings-scrolled.png`, `tab-hardware.png` — App Settings
  (including the Weight & Height Station link) and the Tab Hardware diagnostics
  page.
- `startup.png`, `home.png`, `home-after-visit.png` — the five-second minimum
  splash, the 16 December home layout and its post-visit state.
- The remaining captures cover the existing registration, encounter,
  measurement-guide, transcript, review, queue, records, profile, edit,
  history, weight-station and language-picker screens.

## How these were captured

This set is an **offscreen render of the current source**, not a capture of the
physical panel.

- Host: Windows laptop, Ubuntu under WSL2 with GTK 3.24.52, PyGObject 3.56.2,
  Python 3.14.4 and Noto fonts (including the Indian-script faces).
- Display: `Xvfb :99 -screen 0 1024x600x24`, GTK X11 backend
  (`GDK_BACKEND=x11`), no window manager.
- Driver: `tools/project/capture_module2_screens.py` (the English-only capture
  companion to `Module2_Tab/tests/kiosk_flow.py`). `kiosk_flow.py` also passed
  in the same Xvfb environment.
- Capture: `--capture pixbuf` reads the 1024 × 600 root window after each screen
  settles; the window is asserted to be exactly 1024 × 600 before each save.
- Theme, text size and language are the defaults (Light, Standard, English).

```sh
Xvfb :99 -screen 0 1024x600x24 -nolisten local -listen tcp &
cd /mnt/d/PROJECTS/Immortals
DISPLAY=127.0.0.1:99 GDK_BACKEND=x11 python3 -B \
    tools/project/capture_module2_screens.py \
    --out artifacts/screenshots/module2/2026-12-17 --capture pixbuf
```

The camera permission, consent, live preview, review and saved-photo screens
use the deterministic `FixtureCamera` from `Module2_Tab/tests/kiosk_flow.py`.
Its teal test frame is synthetic test input, not a camera feed from the shipped
app. The taskbar fields in these captures show the Xvfb host's real offline
state (Main unit Disconnected, GPS Unavailable, Cloud Offline).

## Limits

The render does not verify the physical touch panel, the 180° rotation, the Pi 5
link, audio capture, the camera module, the MLX90614, the aiming laser or the
buzzer; hardware cards report the host's real state. Font hinting may differ
slightly from labwc. Re-capture with `--capture grim` on the tab itself when the
panel is next powered.
