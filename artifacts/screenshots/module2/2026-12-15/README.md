# Module 2 AMAR tab — every screen in English, 15 December 2026

51 PNGs of the Module 2 touchscreen kiosk (`Module2_Tab`), captured in English at
the panel's own 1024 × 600 resolution, covering the full workflow: startup, home,
patient directory, registration, encounter checklist, every measurement guide,
notes, media, conversation, transcript correction, AI review, recovery, review,
save and release, saved/sync queue, patient records, profile, edit, encounter
history, device status, weight and height station, tab hardware, app settings and
the interface language picker. Long pages have a matching `-scrolled` capture of
the part below the fold.

The UI was driven end to end with an isolated temporary database and one
fictional patient ("Example Visitor"). No site database, patient record, Pi 5
link, gateway or cloud service was used or changed.

## How these were captured

This set is an **offscreen render of the current source**, not a capture of the
physical panel. The tab (`module2.local` / `192.168.137.192`) was not powered or
on the laptop hotspot, so `grim` on the live labwc session was not possible.

- Host: Windows laptop, Ubuntu 24.04 under WSL2 with GTK 3.24 and PyGObject 3.48.
- Display: `Xvfb :99 -screen 0 1024x600x24`, GTK X11 backend, no window manager.
- Driver: `tools/project/capture_module2_screens.py` (the English-only capture
  companion to `Module2_Tab/tests/kiosk_flow.py`).
- Capture: `--capture pixbuf` reads the 1024 × 600 root window after each screen
  settles; the window is asserted to be exactly 1024 × 600 before each save.
- Theme, text size and language are the defaults (Light, Standard, English).
  Bundled Manrope and Lucide assets and the installed Noto faces are used, as on
  the tab.

```sh
Xvfb :99 -screen 0 1024x600x24 &
DISPLAY=:99 python3 -B tools/project/capture_module2_screens.py \
    --out artifacts/screenshots/module2/2026-12-15
```

## Screens

### Startup and home

| File | Screen |
|---|---|
| [startup.png](startup.png) | Startup splash with the AMAR logo and its two status lines |
| [home.png](home.png) | Screening station home: Start Screening, Patient Records, Device & Settings |
| [home-after-visit.png](home-after-visit.png) | Home again after the visit was saved and released |

### Screening, registration and consent

| File | Screen |
|---|---|
| [choose-patient.png](choose-patient.png) | Local directory search with **Add New Patient** |
| [registration.png](registration.png) | New patient form with the patient-photo action |
| [patient-photo.png](patient-photo.png) | Photo step while the camera is unavailable |
| [letter-keyboard.png](letter-keyboard.png) | On-screen letter keyboard over the name field |
| [letter-keyboard-scrolled.png](letter-keyboard-scrolled.png) | Letter keyboard with the form scrolled to the actions |
| [keyboard.png](keyboard.png) | Numeric keyboard for the optional phone number |
| [keyboard-scrolled.png](keyboard-scrolled.png) | Same screen with the keyboard open, scrolled to the actions |
| [identity-and-consent.png](identity-and-consent.png) | Confirm patient with the conversation-consent checkbox |

### Encounter checklist and dialogs

| File | Screen |
|---|---|
| [checklist.png](checklist.png) | Measurement checklist with the notes, media, conversation and AI actions |
| [delete-encounter.png](delete-encounter.png) | **Delete encounter?** confirmation over the checklist |
| [leave-encounter.png](leave-encounter.png) | Leave-encounter confirmation for an unfinished visit |

### Measurement guides

| File | Screen |
|---|---|
| [ecg-gate.png](ecg-gate.png) | ECG guide with the save button gated on hardware approval |
| [guide.png](guide.png) | Optical heart rate guide and placement diagram |
| [guide-spo2.png](guide-spo2.png) | Estimated SpO₂ guide |
| [guide-temp.png](guide-temp.png) | Body temperature guide with the aiming beam |
| [guide-bp.png](guide-bp.png) | Blood pressure guide, unavailable until a validated cuff exists |
| [guide-weight.png](guide-weight.png) | Weight guide |
| [guide-height.png](guide-height.png) | Height guide |

### Notes, media, conversation and AI review

| File | Screen |
|---|---|
| [notes.png](notes.png) | Encounter note editor with a sample note |
| [documents.png](documents.png) | Images & Documents list with **Take Photo** |
| [camera-permission.png](camera-permission.png) | Camera permission dialog while no camera is attached |
| [camera-connected.png](camera-connected.png) | Same page with the link reporting a live station |
| [conversation.png](conversation.png) | Conversation recording screen, consent-gated |
| [transcript-correction.png](transcript-correction.png) | Transcript editor with a fictional segment |
| [ai-review.png](ai-review.png) | AI-Assisted Summary, review-only wording with no model result |

### Recovery, review, save and release

| File | Screen |
|---|---|
| [recovery.png](recovery.png) | Recovery screen for the unfinished encounter |
| [review.png](review.png) | Fixed review of every test, reason and note |
| [saved.png](saved.png) | Saved on device with local, gateway and cloud states |
| [record-again.png](record-again.png) | **Record again?** confirmation |
| [queue.png](queue.png) | Saved / Sync queue before release |

### Patient records

| File | Screen |
|---|---|
| [patient-records.png](patient-records.png) | Patient directory search result |
| [patient-profile.png](patient-profile.png) | Patient profile with cloud history and this device's encounters |
| [edit-patient.png](edit-patient.png) | Edit patient form |
| [encounter-history.png](encounter-history.png) | Encounter history for the patient |
| [encounter-history-scrolled.png](encounter-history-scrolled.png) | Encounter history, lower half |

### Device status and station

| File | Screen |
|---|---|
| [device-status.png](device-status.png) | Device & Settings status list |
| [device-status-scrolled.png](device-status-scrolled.png) | Device status, lower half |
| [weight-station-offline.png](weight-station-offline.png) | Weight & Height Station with the station offline |
| [weight-station-offline-scrolled.png](weight-station-offline-scrolled.png) | Offline station page, lower half |
| [weight-station-live.png](weight-station-live.png) | Live station: 72.4 kg and 170.5 cm / 67.1 in / 5 ft 7.1 in |
| [weight-station-live-scrolled.png](weight-station-live-scrolled.png) | Live station page, lower half |

### Tab hardware, settings and language

| File | Screen |
|---|---|
| [tab-hardware.png](tab-hardware.png) | Tab Hardware: peripherals, microphone and temperature tests |
| [tab-hardware-scrolled.png](tab-hardware-scrolled.png) | Tab Hardware, lower half with the feedback-tone list |
| [aim-light-confirm.png](aim-light-confirm.png) | **Switch on the aiming light?** confirmation |
| [settings.png](settings.png) | App Settings: theme, interface language, text size, sound feedback |
| [settings-scrolled.png](settings-scrolled.png) | App Settings, lower half with the per-function sound switches |
| [language-picker.png](language-picker.png) | Interface language picker, English and the 22 Eighth Schedule languages |
| [language-picker-scrolled.png](language-picker-scrolled.png) | Language picker, lower rows |

## What these captures do and do not show

- They show the current source's layout and copy in English at the real panel
  resolution, so they are suitable for review and documentation.
- They do **not** verify the Module 2 hardware, the touch panel, the Pi 5 link,
  audio capture, camera, sensors or buzzer, and they are not a substitute for the
  panel screenshots recorded in
  [2026-12-11](../2026-12-11/README.md) and
  [2026-12-12](../2026-12-12/README.md).
- Unavailable hardware reads as unavailable (camera, microphones, buzzer, aim
  light, I²C temperature) and the link shows offline, because the render host has
  no peripherals. Those states are the app's normal offline presentation, not a
  fault recorded here.
- No patient data is present. "Example Visitor" is fictional and lives only in
  the temporary database used for the run.
