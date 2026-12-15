# AMAR — Module 2 touchscreen app

The Raspberry Pi Zero 2 W boots into a native GTK touchscreen kiosk. The home screen opens screening, patient records and device settings. The app uses the supplied AMAR icon and ECG logo with the same charcoal, white and teal palette as AMAR Connect. Manrope and Lucide assets are bundled for offline use. A dark variant and larger text are available in App Settings. Swipe the page or use a mouse wheel. A slim scroll indicator appears as you scroll. [Screenshots from the Pi](../artifacts/screenshots/module2/2026-12-11/README.md) · [Workflow specification](../docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md)

## Connect the display

Connect the Zero's **mini-HDMI** to **HDMI IN** on the Waveshare panel. Connect the panel's separate **TOUCH** port to the Zero's **USB** data port with a micro-USB OTG host adapter and a data cable. The Zero's **PWR IN** port supplies power. Follow the panel's specified power arrangement. The kiosk selects HDMI-A-1 at 1024 × 600 and rotates the interface 180° for this mounting. Labwc applies the matching rotation to USB touchscreen coordinates at connection. [Module 2 wiring](../docs/hardware/MODULE2_TAB_WIRING.md)

## Screen a patient offline

1. Choose **Start Screening**. Search the local directory or register a patient, then confirm their identity. With Module 1 offline, the tab labels new profiles and encounters as drafts.
2. Select the tests needed for the visit. Each guide shows placement, live quality and the conditions for saving. A stable reading is recorded once automatically; the guide stays open so **Save Reading** finishes the measurement and **Retake** arms another capture. The operator can skip a test, add notes, or take consented media with connected peripherals. ECG, weight and height require their corresponding hardware approvals. The BP card stays unavailable until a validated cuff interface exists.
3. Choose **Review encounter** and **Save Encounter**. A fixed review and its original events stay on the tab. **Send to Gateway** releases the encounter. The tab distinguishes local save, durable gateway acceptance and cloud confirmation. **Done** returns to the home screen for another patient.
4. After an interruption, reopen the unfinished encounter from the recovery screen. Earlier measurements, retakes, skipped tests and media keep their event IDs and capture times.

Open **Patient Records**, choose the patient and tap **Edit patient** to correct their name, age, sex or optional phone. **Save changes** updates the tab immediately. Corrections also update the Pi 5 directory when connected. Existing submissions and their gateway registration details retain the original values. The patient profile also shows **Latest cloud history**: the newest clinical entry the gateway holds for that patient, fetched from the Pi 5 as a single row rather than the whole history. Older cloud entries stay in the gateway and cloud; the tab never lists them.

On the active checklist or recovery screen, **Delete encounter** asks for confirmation. An offline visit disappears from the tab immediately. When the Pi 5 may already hold the encounter, the tab queues its removal and keeps the originals until the Pi 5 acknowledges. If a record was already released elsewhere, the visit is retained in history. The patient and other visits remain available.

The interface language selector covers English and all 22 Eighth Schedule languages. Catalogs and native-script keyboards work offline, including right-to-left input for Kashmiri, Sindhi and Urdu. The spoken-language control is separate and identifies English, Bengali or Hindi. Static UI translations include machine-assisted drafts from AI4Bharat IndicTrans2, with hand-authored Bengali and Hindi labels. Native-speaker review of clinical wording remains open. [IndicTrans2](https://github.com/AI4Bharat/IndicTrans2)

## Source and startup

The header uses `icons/amar-icon.png`, sized from the project favicon. Startup uses `icons/amar-logo.png`, cropped from the supplied ECG logo. Both PNGs ship in the offline release. The linked Pi screenshot galleries record the earlier and the synchronized AMAR device releases.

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

The Wi-Fi client uses Module 1's authenticated TLS API. A technician provisions the main unit's public `tab.crt` and private pairing `tab.token` into `~/.config/amar-tab/` and joins the Module 1 access point. The default endpoint is `10.73.1.1:8741` with certificate name `module1`. Optional `connection.json` fields are `host`, `port`, `server_name` and a paired `bluetooth_address` for an RFCOMM control fallback. Independent workers handle status, control and original media. [Module 1 protocol](../Sender_v2/MODULE1.md)

Module 1 issues permanent patient IDs and acknowledges sessions. Reconciliation matches the original registration request. If the main unit accepts a later session start, captures preceding that start remain recoverable on the tab with their original identity and timestamps. Fully offline, already-closed visits remain local drafts pending historical-session reconciliation. No current-patient substitution is performed.

An optional `device.json` can set the ALSA capture device through `alsa_device` and declare actual bench approvals through the boolean `approved.ecg`, `approved.weight` and `approved.height` fields. It also selects the camera: `camera_source` accepts `csi` (default, `rpicam-vid`/`rpicam-still`) or `esp32`, `esp32cam`, `esp32-cam` and `uart` for the camera board on the header UART, with `camera_device` (`/dev/serial0`) and an optional `camera_baud` (921600). The ESP32-CAM backend returns CRC32-checked JPEGs and adds a **Flash** control for the board's LED on GPIO4. [Camera component](../Module2_Camera/README.md) The MLX90614 supplies the body-temperature reading on I²C (0x5A) and the app shows it in Fahrenheit while the stored `object_c` value stays Celsius; while its test screen is open the tab switches the red aiming laser on GPIO23 through an NPN switch and releases it on any other screen, on skip/save, at shutdown and after 90 seconds. [Aiming circuit](../docs/hardware/MODULE2_TAB_WIRING.md#aiming-laser--gpio23-with-an-npn-low-side-switch) The tab has no battery monitor: the single INA219 was reallocated to the Module 1 pack on 12 December 2026, so the optional 0x40 probe stays empty. Real recordings and camera originals use ALSA and Raspberry Pi camera tools. The Speech and AI screens display session-bound results when a main-unit processor supplies them. Models run on the main unit.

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

**App Settings** has a master **Sound feedback** switch, a **Volume** choice (Low, Normal, High) and a checkbox for each function: taps, saves, encounter completion, errors, warnings, connections, measurements, recording, sync actions and deletion. Saves, completed encounters, sync actions and errors play at full output; the rest use the minimal level. Volume changes the duty cycle on a PWM-capable output; if the GPIO backend has no PWM, the tab shows that volume is fixed. Every routine cue stays silent while a conversation is recording or its file is still being written, because the microphones would capture it; only the error cue remains available. The start cue plays just before capture opens and the stop cue after the file is committed. The **Tab Hardware** page lists every cue with its mnemonic so an installer can audition it.

`device.json` accepts `"buzzer_type": "passive"` for a passive part; the default is `active`. A passive part uses the listed frequencies for pitch. A one-beep bench check passed on the tab on 15 December 2026, so GPIO17, the BC547 switch and the fitted buzzer are known to sound. The part's type, current, clamp, the new cue set, PWM volume and microphone bleed still require the bench checks in the [audible feedback plan](../docs/planning/MODULE2_TAB_AUDIBLE_FEEDBACK_PLAN.md); the named cues have not been auditioned on the physical tab.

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

It prints PASS/FAIL for the aiming laser, the temperature taken with the beam on, the body-temperature sensor, the buzzer, both microphones and the ESP32 camera, and exits non-zero on a failure. The station side is checked by [`Module3_Scale/tests/check_station.py`](../Module3_Scale/tests/check_station.py).

The [development log](../docs/development/development.md) records the physical panel, touch, Pi 5 link and camera checks. The bundled Manrope and Lucide licenses are included alongside their assets.
