# AMAR — Module 2 touchscreen app

The Raspberry Pi Zero 2 W boots into a native GTK touchscreen kiosk. A centred AMAR logo splash holds for at least five seconds and leaves only when initialization has finished. The home screen then offers two large actions, **Start Screening** and **Patient Records**, under a charcoal taskbar carrying the language selector, main-unit/GPS/cloud state and the settings gear. The app uses the supplied AMAR icon and ECG logo with the same charcoal, white and teal palette as AMAR Connect. Manrope and Lucide assets are bundled for offline use. A dark variant and larger text are available in App Settings. Swipe the page or use a mouse wheel. A slim scroll indicator appears as you scroll. [Screenshots from the Pi](../artifacts/screenshots/module2/2026-12-11/README.md) · [17 December 1024 × 600 render](../artifacts/screenshots/module2/2026-12-17/README.md) · [Workflow specification](../docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md)

## Connect the display

Connect the Zero's **mini-HDMI** to **HDMI IN** on the Waveshare panel. Connect the panel's separate **TOUCH** port to the Zero's **USB** data port with a micro-USB OTG host adapter and a data cable. The Zero's **PWR IN** port supplies power. Follow the panel's specified power arrangement. The kiosk selects HDMI-A-1 at 1024 × 600 and rotates the interface 180° for this mounting. Labwc applies the matching rotation to USB touchscreen coordinates at connection. [Module 2 wiring](../docs/hardware/MODULE2_TAB_WIRING.md)

## Screen a patient offline

1. Choose **Start Screening**. Search the local directory or register a patient, then confirm their identity. With Module 1 offline, the tab labels new profiles and encounters as drafts.
2. Select the tests needed for the visit. Each guide shows placement, live quality and the conditions for saving. A stable reading is recorded once automatically; the guide stays open so **Save Reading** finishes the measurement and **Retake** arms another capture. The operator can skip a test, add notes, or take consented media with connected peripherals. ECG, weight and height require their corresponding hardware approvals. The BP card stays unavailable until a validated cuff interface exists.
3. Choose **Review encounter** and **Save Encounter**. A fixed review and its original events stay on the tab. **Send to Gateway** releases the encounter. The tab distinguishes local save, durable gateway acceptance and cloud confirmation. **Done** returns to the home screen for another patient.
4. After an interruption, reopen the unfinished encounter from the recovery screen. Earlier measurements, retakes, skipped tests and media keep their event IDs and capture times.

Open **Patient Records**, choose the patient and tap **Edit patient** to correct their name, age, sex or optional phone. **Save changes** updates the tab immediately. Corrections also update the Pi 5 directory when connected. Existing submissions and their gateway registration details retain the original values. The patient profile also shows **Latest cloud history**: the newest clinical entry the gateway holds for that patient, fetched from the Pi 5 as a single row rather than the whole history. Older cloud entries stay in the gateway and cloud; the tab never lists them.

On the active checklist or recovery screen, **Delete encounter** asks for confirmation. An offline visit disappears from the tab immediately. When the Pi 5 may already hold the encounter, the tab queues its removal and keeps the originals until the Pi 5 acknowledges. If a record was already released elsewhere, the visit is retained in history. The patient and other visits remain available.

**Home** greets the operator with a time-of-day greeting, the device-local date and 12-hour time with AM/PM, and two large actions: **Start Screening** and **Patient Records**. While an encounter is open the same card resumes it instead of starting a parallel visit, and the context bar keeps **Return to Encounter** visible. The footer shows **Saved locally** with the live count of records waiting for gateway sync and opens that queue; it never claims cloud delivery. **Device & System Settings** opens from the taskbar gear, and the taskbar language selector opens the full list of all 23 languages and applies the selected language immediately; System Settings keeps the full picker. Visible timestamps use 12-hour AM/PM time, and the System Date & Time on **Device & System Settings** ticks automatically while the page is open.

The interface language selector covers English and all 22 Eighth Schedule languages. Catalogs and native-script keyboards work offline, including right-to-left input for Kashmiri, Sindhi and Urdu. The spoken-language control is separate and identifies English, Bengali or Hindi. Static UI translations include machine-assisted drafts from AI4Bharat IndicTrans2, with hand-authored Bengali and Hindi labels. Native-speaker review of clinical wording remains open. [IndicTrans2](https://github.com/AI4Bharat/IndicTrans2)

## Source and startup

The header uses `icons/amar-icon.png`, sized from the project favicon, with the language selector, main-unit/GPS/cloud state and a settings gear. The three status icons show real link state: green when connected/available/online, amber while connecting or waiting for a GPS fix, and red with a diagonal strike on the main-unit monitor when disconnected or when GPS/cloud are unavailable. There is no separate status dot. Startup shows `icons/amar-logo.png` — the supplied logo with its own tagline and ECG line — at 520 px wide on a white ground, with the live "Connecting to the main unit…" and local-record status lines beneath it; the taskbar, context bar, keyboard and action bar stay hidden until the splash ends. `STARTUP_MIN_SECONDS` holds that splash for at least five seconds and a 100 ms gate leaves only when initialization reports ready, so the timer never advances past unfinished startup. Both PNGs ship in the offline release. The linked Pi screenshot galleries record the earlier and the synchronized AMAR device releases.

The laptop source is `Module2_Tab/`. The Pi launches the matching release through `/home/pi/Desktop/AMAR_Tab`. Private local SQLite data, original media and preferences are under `~/.local/share/amar-tab` with owner-only directory access. Site configuration lives in `~/.config/amar-tab`. Operator identity fields are reserved. The protected maintenance route uses SSH and sudo.

From the laptop, connect with `ssh pi@module2.local`. The password is in the laptop's Git-ignored `.work/PI_ACCESS.md`. From the project root, use that note for synchronization or omit `--access-note` for a password prompt. OpenSSH's trusted host entry for `module2.local` is used for deployment.

```powershell
python -B Module2_Tab/sync.py --push --access-note .work/PI_ACCESS.md
python -B Module2_Tab/sync.py --access-note .work/PI_ACCESS.md
```

The sync tool verifies each source file using SHA-256, switches the release symlink atomically, then reads the active tree back. Earlier releases are kept under `~/.local/share/amar-tab-releases/`. Restart the kiosk after switching the release. A firmware or display-session configuration change requires the installer and a reboot.

On a Raspberry Pi OS desktop image with LightDM and labwc, install the following with SSH as `pi`.

```sh
sudo apt-get install python3-gi python3-gi-cairo gir1.2-gtk-3.0 python3-smbus python3-lgpio fonts-noto-core labwc wlr-randr libinput-tools alsa-utils
cd ~/Desktop/AMAR_Tab
sudo python3 -B install_kiosk.py
sudo systemctl reboot
```

The installer backs up each changed configuration file under `/var/backups/amar-tab/` and prints the exact `restore.sh` command. Restore that backup and reboot to recover the previous display session. For an app-only rollback, point the application symlink at the previous verified release and restart LightDM over SSH.

## Local interfaces and commissioning

The Wi-Fi client uses Module 1's authenticated TLS API. A technician provisions the main unit's public `tab.crt` and private pairing `tab.token` into `~/.config/amar-tab/` and joins the Module 1 access point. The default endpoint is `10.73.1.1:8741` with certificate name `module1`. Optional `connection.json` fields are `host`, `port`, `server_name` and a paired `bluetooth_address` for an RFCOMM control fallback. Independent workers handle status, control and original media. [Module 1 protocol](../Module1_v2/MODULE1.md)

Module 1 issues permanent patient IDs and acknowledges sessions. Reconciliation matches the original registration request. If the main unit accepts a later session start, captures preceding that start remain recoverable on the tab with their original identity and timestamps. Fully offline, already-closed visits remain local drafts pending historical-session reconciliation. No current-patient substitution is performed.

The tab has no real-time clock, so it aligns its timestamps to the main unit's `live.time` once per boot or connection and persists the measured offset for use while offline. Module 1 obtains cloud time from Module 0 when available and marks its reply with `time_cloud_synced`; the tab retries alignment when a local fallback is replaced by cloud time. New sessions, events, audio chunks, photos and surface-temperature readings use the aligned time. When a measured clock offset changes by at least one second, unreleased local records and pending capture requests are shifted to the corrected time and captures that now fall inside the Module 1 session are requeued automatically; already acknowledged captures, released visits and Module 1 sensor timestamps are preserved. An in-flight capture is corrected on the next sync so its idempotent request digest is not changed mid-flight.

An optional `device.json` can set the ALSA capture device through `alsa_device` and declare actual bench approvals through the boolean `approved.ecg`, `approved.weight` and `approved.height` fields. The tab uses the Raspberry Pi Camera Module over CSI with `rpicam-hello`, `rpicam-vid` (480 × 320 MJPEG preview at 10 fps, quality 75) and `rpicam-still` (1600 × 1200 original at the operator-selected quality); both pass `--rotation 180` for the inverted mounting; the retired ESP32-CAM `camera_*` keys are ignored and removed by `install_kiosk.py`. The MLX90614 supplies the body-temperature reading on I²C (0x5A) and the app shows it in Fahrenheit while the stored `object_c` value stays Celsius; while its test screen is open the tab switches the red aiming laser on GPIO23 through an NPN switch and releases it on any other screen, on skip/save, at shutdown and after 90 seconds. [Aiming circuit](../docs/hardware/MODULE2_TAB_WIRING.md#aiming-laser--gpio23-with-an-npn-low-side-switch) The tab has no battery monitor: the single INA219 was reallocated to the Module 1 pack on 12 December 2026, so the optional 0x40 probe stays empty. Real recordings and camera originals use ALSA and Raspberry Pi camera tools. The Speech and AI screens display session-bound results when a main-unit processor supplies them. Models run on the main unit.

## Sound feedback

The buzzer on GPIO17 confirms operator actions without replacing any visible state. Every cue has a different rhythm so an active buzzer, which cannot change pitch, still sounds distinct:

| Cue | Rhythm | Meaning |
|---|---|---|
| Tap | one tick | a touch was accepted |
| Record start | two quick ticks | conversation recording is about to start |
| Record stop | one longer tick | recording stopped and the file was committed |
| Saved | two short | a patient, note, transcript or setting was stored |
| Encounter complete | short, short, long | the visit was finalised |
| Error | two long, low | an action failed; read the message |
| Warning | three medium | a device or state needs attention |
| Link up / lost | three ticks / long then short | the main unit or station appeared or disappeared |
| Measurement | one medium | a reading or photo was captured |
| Send | two medium | saved work was released for sync |
| Removal | three short | a visit was deleted |

**App Settings** keeps a master **Sound Feedback** switch in **General**, with the **Volume** choice (Low, Normal, High) and a switch for each function under **Notifications & Alerts**: taps, saves, encounter completion, errors, warnings, connections, measurements, recording, sync actions and deletion. Saves, completed encounters, sync actions and errors play at full output; the rest use the minimal level. Volume changes the duty cycle on a PWM-capable output; if the GPIO backend has no PWM, the tab shows that volume is fixed. Every routine cue stays silent while a conversation is recording or its file is still being written, because the microphones would capture it; only the error cue remains available. The start cue plays just before capture opens and the stop cue after the file is committed. **Tab Hardware** keeps the full cue list under a collapsed **Feedback tones** panel so an installer can audition each mnemonic. A collapsed **Developer options** panel under **About** in App Settings holds **Exit kiosk mode**: tapping anywhere on its full-width header expands the panel and scrolls its content into view; **Exit kiosk mode** asks for confirmation, leaves full-screen kiosk mode with the window's title-bar controls until **Return to kiosk mode** is chosen, and restores kiosk mode on the next launch, so the normal operator workflow has no accidental desktop-exit button.

`device.json` accepts `"buzzer_type": "passive"` for a passive part; the default is `active`. A passive part uses the listed frequencies for pitch. A one-beep bench check passed on the tab on 15 December 2026, so GPIO17, the BC547 switch and the fitted buzzer are known to sound. The part's type, current, clamp, the new cue set, PWM volume and microphone bleed still require the bench checks in the [audible feedback plan](../docs/planning/MODULE2_TAB_AUDIBLE_FEEDBACK_PLAN.md); the named cues have not been auditioned on the physical tab.

## Tab Hardware diagnostics

**Tab Hardware** is the tab's own diagnostic page, opened from **Run Diagnostics** on **Device & System Settings**. Five status cards — Camera, Microphone, Buzzer, Aiming Light and Body Temperature — read the same `Hardware` state the poll loop collects, and each shows a readable label beside a state dot rather than relying on colour alone: teal for detected or ready, amber for unavailable or still checking, and pale red for a confirmed missing device. **Check Again** sets `Hardware.probe_signal`, so the poll thread re-runs exactly the detection it uses every fifteen cycles and the chip shows when that check finished. There is no simulated detection: an unplugged sensor stays "Unavailable".

Below the cards, **Microphone Test** records a two-second sample through the existing `media.mic_test()` and reports peak/RMS per channel with the resolved ALSA device; **Body Temperature Test** switches the aiming laser on, waits five seconds and reports the MLX90614 reading, releasing the beam afterwards. Failures keep their existing messages, including "sensor unavailable, check I2C". **Test Camera** and **Aim Light 3 Seconds** stay in the page header with their existing confirmations. The action bar keeps **Back** on the left and **Silence Buzzer**, **Beep Once** and **Beep Twice** on the right. The page fits 1024 × 600 without scrolling in the default theme; a `compact-footer` rule narrows the action bar type instead of clipping it in larger text or long translations.

## Device & System Settings and camera

**Device & System Settings** presents the integrated AMAR Field Unit rather than a technical status list. The two balanced panels (which stack on a narrower window) are a pale-teal **AMAR Field Unit** panel with a bundled vector product illustration and three module rows — **Main Control (Tab)** (`Module 2 — Operator Display`), **Core Unit** (`Module 1 — Data & Peripherals`) and **Weight & Height Station** (`Module 3 — Measurements`) — and a white **System Information** card. Module 2 reads **Active**; Module 1 follows the real main-unit link (`Connected` / `Offline`); Module 3 follows the live station state (`Connected` / `Offline` / `Unavailable`). Offline or unknown rows use a neutral minus badge, not a green check. System Information shows the display unit (`AMAR Tab v1.0`), real local free space as `NNN.N GB available` from `Hardware.local["storage"]` (or `Unavailable`), the device-local date and time refreshed on the app tick, and the application version from `VERSION = "1.0"`. There are no battery, thermal, environmental, BLE/Zigbee, GPS/cloud or camera/microphone duplicates on this page; the taskbar already carries GPS and cloud state. The footer offers **Back**, **Refresh Status** (the existing `worker.refresh()` and `Hardware.probe_signal`), **Run Diagnostics** (Tab Hardware) and the primary teal **System Settings** (App Settings, whose General category links to **Weight & Height Station**). The supplied reference lives at [`docs/planning/ui/module2-tab/AMAR Field Unit System Settings.png`](../docs/planning/ui/module2-tab/AMAR%20Field%20Unit%20System%20Settings.png).

**App Settings** follows [`Modern AMAR General Settings Interface.png`](../docs/planning/ui/module2-tab/Modern%20AMAR%20General%20Settings%20Interface.png): a **Settings** heading and subtitle above a pale fixed sidebar with six categories (**General**, **Notifications & Alerts**, **Media**, **Data & Records**, **Users & Access**, **About**) and **Back** anchored at the sidebar bottom. The shared taskbar is unchanged and the only scrolling area is the white rounded right content card, which owns its vertical scrollbar; the outer page does not scroll. **General** opens with a compact full-width teal **General Settings** banner (pale-teal icon container, white title, description and subtle tonal wave accent) followed by five individually separated white preference cards with pale-teal icon containers, teal outline icons and right-aligned controls: **Weight & Height Station** / **Configure**, **Display Theme** (System / Light / Dark segments), **Interface Language**, **Text Size** and the **Sound Feedback** switch. Existing controls move without loss into **Notifications & Alerts** (volume and ten function switches), **Media** (camera quality and audio language), **Data & Records** (**Open Patient Records** and the local-records note), **Users & Access** (consent and reserved operator-accounts note) and **About** (real `VERSION` and the **Developer options** disclosure). No mockup-only setting is fabricated. CSS transitions on controls and the category cross-fade are short (160-240 ms) and are omitted when `gtk-enable-animations` is false.

**Add New Patient** follows [`AMAR Add New Patient Keyboard Screen.png`](../docs/planning/ui/module2-tab/AMAR%20Add%20New%20Patient%20Keyboard%20Screen.png): the right content panel shows a left-chevron **Back** beside the **Add New Patient** heading, then **Full name** with a user icon and `Enter patient name` hint, side-by-side **Age in years** (calendar icon, `Enter age`) and **Phone (optional)** (phone icon, `Enter phone number`), and **Sex** as three equal rounded option cards - **Male**, **Female** and **Other** - with outline icons and a pale-teal selected **Male** state. The existing **Patient photo** camera action and optional portrait preview remain below the sex row, and **Edit patient** reuses the same form with **Save changes**. Field labels, accessible names, draft persistence, validation, camera return and Back/Save routing are unchanged. The on-screen keyboard uses Gboard-style rows of separated rounded near-white keys: `q w e r t y u i o p` with **Backspace**, indented `a s d f g h j k l` with teal **Enter**, **Shift** + `z x c v b n m` + `.` + **Hide keyboard**, and `?123`, comma, a wide **Space** key labelled with the active language, a punctuation/symbols key and teal **Done**. There is no suggestion bar or predictive chip row. Age and phone fields open a numeric layout with digits, `+`, **Backspace**, **Enter** and **Done**; **Shift**, `?123` / `ABC`, punctuation, **Backspace**, **Space**, **Enter** (advance to the next entry or hide), **Done** and **Hide keyboard** work on the active entry without stealing focus, and the other 22 languages keep their native-script rows. Focusing a field scrolls it clear of the keyboard while keeping the footer **Save patient** action visible. The reference keyboard artwork has no footer; the app retains the real save action for the operator workflow.

Patient photo capture and **Images & Documents** share a redesigned camera flow. Opening the camera first checks the app's persisted camera-access permission, stored separately from the per-subject or per-document consent; **Not Now** or **Back** keeps the registration draft and the photo stays optional. The permission page distinguishes required, denied and granted states and requests access only on an explicit action; the optional `device.json` key `camera_permission: "denied"` can record a device-level refusal. On the camera page, subject/document consent must be checked before **Open Camera** starts the single rear-camera preview. Hardware absence, disconnection and capture failure remain explicit states with **Retry** and **Tab Hardware** actions; no fake feed, source-flip, document-scan or gallery placeholder ships in the app. When live, supported controls (**Grid**, and the backend's real ratio set, `4:3` on the Pi Camera Module; the Pi camera has no lamp, so no **Flash** control appears) sit on the right; the shutter is bottom-right and **Back** is bottom-left. Review offers only **Retake** and **Use This Photo**. Retake deletes the rejected JPEG and restarts preview; accepting stores the original against the patient registration draft or encounter and releases the camera when leaving the screen. Tests use the deterministic `FixtureCamera` in `tests/kiosk_flow.py`; it is not part of the shipped app.

## Checks

```powershell
.\tools\project\run_checks.ps1 -Only workspace,tab
```

On the Zero, the following command exercises the GTK workflow using an isolated fictional patient database and can capture full-size PNGs from the running compositor.

```sh
cd ~/Desktop/AMAR_Tab
XDG_RUNTIME_DIR=/run/user/1000 WAYLAND_DISPLAY=wayland-0 GDK_BACKEND=wayland python3 -B tests/kiosk_flow.py --captures /tmp/amar-tab-screens
```

The peripherals are checked with the kiosk's own drivers, so the kiosk releases the GPIO pins first:

```sh
sudo systemctl stop lightdm
python3 -B tests/bench_hardware.py
sudo systemctl start lightdm
```

It prints PASS/FAIL for the aiming laser, the temperature taken with the beam on, the body-temperature sensor, the buzzer, both microphones and the Pi camera, and exits non-zero on a failure. The station side is checked by [`Module3_Scale/tests/check_station.py`](../Module3_Scale/tests/check_station.py).

The [development log](../docs/development/development.md) records the physical panel, touch, Pi 5 link and camera checks. The bundled Manrope and Lucide licenses are included alongside their assets.
