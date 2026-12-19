# Module 2 App Settings and Add New Patient - 18 December 2026

Eleven offscreen 1024 x 600 captures of the redesigned **App Settings**
(`Module2_Tab/app.py::page_preferences`) and the redesigned **Add New Patient**
form and touch keyboard driven by `tools/project/capture_module2_screens.py`.

## App Settings

The shared taskbar is unchanged; the page adds the fixed six-category sidebar
with **Back** at its bottom and the independently scrolling right content card.

- `settings.png` - **General** category (default): compact teal **General
  Settings** banner with pale-teal icon container, white title/description and
  tonal wave accent, followed by five separated white cards for **Weight &
  Height Station** with **Configure**, **Display Theme** (System / Light / Dark),
  **Interface Language**, **Text Size** and **Sound Feedback**. The General
  content fits without scrolling at 1024 x 600.
- `settings-alerts.png` - **Notifications & Alerts**: volume and the ten
  existing sound-function switches; saves and errors always use full output.
- `settings-media.png` - **Media**: existing camera quality and audio language
  controls.
- `settings-data.png` - **Data & Records**: the existing **Open Patient Records**
  action and local-records note.
- `settings-access.png` - **Users & Access**: the existing consent and reserved
  operator-accounts note.
- `settings-about.png` - **About**: real application version and the collapsed
  **Developer options** disclosure.
- `settings-about-expanded.png` - **About** with **Developer options** expanded
  to show **Exit kiosk mode**.

## Add New Patient and keyboard

- `registration.png` - **Add New Patient** with top-left **Back**, **Full name**
  (`Enter patient name`), side-by-side **Age in years** (`Enter age`) and
  **Phone (optional)** (`Enter phone number`) with leading outline icons, three
  equal **Sex** option cards (**Male**, **Female**, **Other**) and the existing
  **Patient photo** action. The footer keeps **Save patient**.
- `letter-keyboard.png` - touch keyboard opened on **Full name** with
  Gboard-style letter rows (`qwertyuiop` + Backspace, indented `asdfghjkl` +
  teal Enter, Shift + `zxcvbnm` + `.` + Hide keyboard) and bottom `?123`, comma,
  wide **English** Space key, smiley punctuation key and teal **Done**. There is
  no suggestion bar or predictive chips.
- `keyboard.png` - **Phone (optional)** focused with the numeric layout (digits
  1-0, `+`, Backspace, Enter and Done), **Male** selected in pale teal and the
  footer **Save patient** still visible.
- `edit-patient.png` - **Edit patient** reusing the same form with top Back,
  draft identity line and **Save changes**.

## How these were captured

Offscreen render of the current source under WSL2 Ubuntu 26.04, GTK 3.24.52,
PyGObject 3.56.2, Python 3.14.4 and Noto fonts, using
`Xvfb :99 -screen 0 1024x600x24` and `GDK_BACKEND=x11` with no window manager.
The full capture driver run (58 PNGs to a temporary directory) asserted
1024 x 600 before every save; the focused gallery retains these eleven captures.
Defaults were Light theme, Standard text and English, and the registration,
keyboard and edit captures use the driver's fictional test patient. The taskbar
shows the Xvfb host's real offline state. No Pi 5, gateway, cloud service or
site database was used.

The driver moves the pointer away and closes any tooltip before the expanded
About capture. WSL probes rendered the dark theme, Larger text and
reduced-motion (`gtk-enable-animations=false`) states; the dark/Larger patient
form with numeric keyboard and General settings was inspected without clipping,
and a 1024 x 560 window check confirmed the Alerts card gains its own vertical
scrollbar while the outer page does not scroll.

## Limits

This is an offscreen render, not a physical panel capture. Touch glass, Pi 5
sync, audio capture, the camera and the buzzer remain unverified for this
revision.
