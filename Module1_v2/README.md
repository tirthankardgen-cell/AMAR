# AMAR Module 1 v2 — remote health checkups

**10 December 2026.** The Pi 5 now boots the [headless Module 1 service](MODULE1.md).
It reuses Module 1's sensor processing, patient store and Zigbee protocol.
The desktop release described below is preserved for rollback.

Updated 12 November 2026. This is the new Module 1 release. The preserved Module 1 baseline folder `Module1`
folder and the deployed `/home/pi/Desktop/Immortals_Monitor` remain preserved.

AMAR is intended for health checkups in remote places. The touch-only Module 1
application collects readings near the patient without an internet connection. Zigbee carries
patient records to a separate gateway. Only the gateway has Firebase access.

**Target dual-connectivity and device identity (29 December 2026).** The
[dual-connectivity plan](../docs/planning/AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md)
is the target architecture: Module 1 chooses automatically between direct
transports to Module 0 in configured priority order. Zigbee is priority 1 and
enabled today; an authenticated direct GSM/LTE path to Module 0 over a private
WireGuard tunnel is priority 2 and **disabled** in `zigbee_config.json` until
the modem, SIM and network are provisioned. `transport.py` owns connections,
cooldowns and fallback; the durable outbox keeps the same `request_id` across
retries, and after two unacknowledged attempts an event prefers the alternate
enabled transport. Module 1 also persists a fixed `device_id` once in SQLite
`sync_state` (`AMAR-M1-PROTO-001` for the prototype) and attaches it to events,
patients, readings and Firestore records; the radio address remains
`sender_id`. See [MODULE1.md](MODULE1.md) for the implementation notes. Local
tests only; Pi deployment and the deferred GSM/LTE path are not verified.

The headless Module 1 service now also runs the offline speech queue: microphone
audio captured by Module 2 remains an ordinary original audio capture and draft
event, while a separate bounded worker invokes the existing
[Speech_Test_Phase3](../Speech_Test_Phase3/README.md) models in their own Python
environment and saves conservative, patient/session-linked transcript events.
See [MODULE1.md](MODULE1.md#offline-speech-processing--16-december-2026) for the
queue, draft/release behavior and configuration. It currently supports the
installed Hindi/Bengali model only; English is not implemented, and Module 1
inference on the Pi is not yet verified.

**GPIO UART radio and reserved LTE — 29 December 2026.** Module 1 now talks to its XBee PRO S2B over Raspberry Pi 5 UART4 (GPIO12/13, `/dev/ttyAMA4`, `dtoverlay=uart4-pi5`, 3.3 V TTL) instead of a USB/CP2102 carrier; `zigbee_config.json` and the `main.py` default use `"port": "/dev/ttyAMA4"`. Conflicting pins moved: DHT22 DATA is GPIO25 (`board.D25`), HX710B OUT is GPIO27 with SCK GPIO6, and the pump driver is GPIO18. UART2 (GPIO4/5, `/dev/ttyAMA2`) and GPIO23/20/21/19 are reserved, unconnected, for a future SIMCom A7670C 4G LTE modem, recorded in the disabled `gsm` section of `module1_config.json`; the LTE/direct-IP path stays disabled until modem, SIM, PPP/WireGuard and gateway provisioning are verified. No Module 1 circuit is built yet; see the [current wiring guide](../docs/hardware/MODULE1_MAIN_WIRING.md). Local tests only; Pi hardware is not verified.

## Operator flow

**ECG available: ON/OFF** is on the main and monitoring screens. Turn it OFF
when ECG/electrodes are unavailable or failing. ECG is then marked skipped and
does not block automatic stable recording of the other sensors, the recording
popup, or sending to the gateway. Turn it ON to require ECG again. The setting
is saved on Module 1 and retained after restart; saved recordings do not change.

1. Choose Patient or Add Patient. Search by name or the full patient ID using the
   built-in keyboard. Registration requires name, whole-number age 0–130, and sex.
2. Confirm the patient. A new monitoring session starts. Check the sensor values
   and both graphs; the initial optical collection window takes about 8 seconds.
3. Recording happens **automatically** after all required readings and both
   waveforms are ready and stable for three seconds. Optical quality must be at
   least 70%; qualified ECG quality/rate at least 50% is required. Heart rate,
   SpO2, surface/ambient temperature, room temperature/humidity, pressure and
   board temperature must be fresh. Poor contact keeps acquisition running.
   **Record Available** can explicitly capture a labelled partial check.
4. A **Data recorded successfully** popup shows that fixed recording. Tap
   **Send to Gateway** to release it for transmission. Recording alone does not send.
5. The same popup shows sending and saved by gateway from acknowledgements.
   **Record Again** discards an unsent draft and restarts the same patient's
   check. Already sent records stay saved; New Check starts another check.
   Done returns to the main screen.
6. If the gateway cannot be reached, the popup confirms that the record is saved on
   this device and will sync automatically when the gateway returns. After 4.5
   seconds it closes and returns to the main screen. Background retries continue.

Use Review Saved Record to reopen an unsent or pending capture. A recorded draft
needs an explicit Send action; captures already released for sending retry
automatically. Changing patient never reassigns earlier records.
**Sync All Saved Data** releases prior drafts, retries pending/rejected records and
pends every stored patient profile for the gateway.
Every record retains its patient ID, monitoring session and original capture.
The main screen separates patient actions, gateway/device status and saved-data
controls. Popups have rounded surfaces, soft shadows and a blurred/dimmed
backdrop, verified on the actual display. Headings are slightly bolder.

Missing or poor-quality readings remain unavailable, with their original labels.
Check finger/electrode contact before recording. The software does not manufacture
values for missing sensors. The MLX90614 reading is a surface measurement that
the tab displays as body temperature in Fahrenheit; SpO2 is an uncalibrated
estimate; qualified and provisional ECG rates remain separate.

## Patient ID nomenclature

Example: **IMM-20261112-408DF0F0-00001**

- `IMM`: persistent patient ID prefix used across AMAR devices and saved records.
- `20261112`: registration date in India time (`Asia/Kolkata`).
- `408DF0F0`: last eight hexadecimal digits of the configured Module 1 radio address.
- `00001`: daily device counter, saved in SQLite and continued after restart.

This exact string is `patient_id`, `patient_code`, the searchable patient ID, the
Firestore patient document key, and the website patient ID. A separate
`patient_uuid` retains a globally unique internal identity. Names need not be
unique. Existing codes received from the gateway are also checked before a new
code is allocated. This release supports the one configured Module 1/gateway pair.

## Communication and persistence

```text
Module 1 + sensors (no internet / no Firebase credentials)
       ⇅ Zigbee (enabled, priority 1): directory push/pull, submissions, acknowledgements/status
       ⇅ Direct IP over WireGuard (disabled until provisioned, priority 2): same v3 events via Module 0 gateway API
       ⇅ SFTP: image originals both ways via the gateway media inbox
Gateway Pi with internet ⇄ Firebase Firestore ⇄ website
```

`patient_data.sqlite3` is device-local runtime data. It contains the patient cache,
ID counters, recorded drafts, immutable outgoing captures, saved receipts and the
directory synchronization state. Pending storage is bounded to 500 records /
32 MiB; up to 50 completed receipts are retained. A full buffer is reported and
records are not silently discarded. Module 1's UI, sensor workers, disk
snapshots, and Zigbee worker remain separate.

### Two-way directory, history and images

The patient directory is merged by `updated_at` and `profile_revision`: a strictly
newer copy replaces an older one, identical copies are ignored, and an equal
revision with different `name`/`age`/`sex`/`mobile_number` is reported as a
conflict. The gateway's copy wins a conflict. A registration or edit is queued in
`patient_sync` and pushed as `patient_push`; the immutable registration envelope is
kept for submissions, so an earlier capture never changes when a profile is
corrected later.

A directory page also carries `deleted` tombstones. When a patient is removed on
the gateway or in Firestore, this module deletes the patient from `patients`, drops
its projected `m1_history`, its queued correction and any pending push, and closes
an open encounter for that patient. Tombstones persist locally, so a delayed page
cannot recreate the patient and a late push is rejected rather than resurrected.

Pulls use a durable `directory_cursor` saved in SQLite, so a restart resumes where
it stopped. Module 1 also pulls the latest cloud history entry per patient into
`m1_history` (served by the `history_remote` op, one newest row per patient) and image
manifests for the stored directory. Originals move
over the provisioned SFTP link: Module 1 uploads its own captures and fetches
cloud/staff originals from the shared gateway inbox, verifying size and SHA-256 and
keeping one file per `{event UUID}-{sha256}.blob`.

The local directory view is `m1_directory`: `m1_profile_edits` shadows the base
`patients` row. That keeps the original registration intact for submissions while
the operator and the tab see the latest agreed profile.

Zigbee v3 keeps the existing 115200 baud and 84-byte RF cap. Larger recordings
are compressed, fragmented, CRC checked, and reconstructed within a 60-second
assembly window. Sending a whole waveform recording takes longer than a compact
live batch. Gateway acceptance means a durable local commit; Firebase completion
is a separate status. Retries retain the same submission ID and capture time.
An unacknowledged profile batch is retried four times, then reported as failed so
the rest of the directory keeps moving.

## Files and deployment

Laptop: `D:\PROJECTS\Immortals\Module1_v2`

Pi: `/home/pi/Desktop/Immortals_Monitor_v2`

Start: `/home/pi/Desktop/Immortals_Monitor_v2/.venv/bin/python /home/pi/Desktop/Immortals_Monitor_v2/main.py`

It opens automatically when the Module 1 Pi boots into its desktop. If the window
does not open, tap **Immortals Patient Monitor v2.desktop** on the desktop, or run:

```sh
python3 /home/pi/Desktop/Immortals_Monitor_v2/main.py
```

Tap **Close** at the top right of the main, patient-selection, registration,
confirmation or monitoring screen to exit the app. Ctrl+Q and Alt+F4 also exit.
The window closes immediately while existing cleanup stops the workers and
releases the hardware lock. Saved records remain on the device. Popups keep
their existing Main Screen controls and do not show an app-close button.
Use the desktop launcher to reopen the monitor after closing it.

The file to open in Thonny or run manually is `main.py` in this v2 folder. It
automatically selects the existing Pi virtual environment.

The v2 desktop/autostart entry is `immortals-monitor-v2.desktop`. The earlier entry
is retained as `immortals-monitor.desktop.disabled`. The Pi `.venv` links to the
existing Module 1 environment; environments and runtime databases stay on that Pi.
Both releases use the same hardware-owner lock and must not run together.

- `main.py`: preserved sensor processing and main vitals dashboard.
- `patient_ui.py`: rounded touch controls, keyboard, patient screens and delivery popup.
- `patient_sender.py`: session context, recording, durable outbox, device identity and sync scheduler.
- `transport.py`: Zigbee and disabled-by-default direct-IP adapters plus the automatic transport manager.
- `patient_common.py`: shared v3 schema, framing, device-ID validation and SQLite storage.
- `module1.py`: tab command surface, session/capture store, directory merge and history projection.
- `module1_links.py`: TLS tab links and the gateway SFTP media worker.
- `module1_speech.py`: persistent offline speech queue and isolated speech-tester worker for Module 1 audio captures.
- `module1_sensors.py`: ESP32 scale/height station and sensor acquisition.
- `zigbee_config.json`: serial/radio configuration, persistent prototype `device_id` and per-transport enable/priority settings.
- `sync.py`: source-only synchronization and SHA-256 verification.

Firebase libraries, credentials and cloud calls are not used by this application.
Its patient directory comes from the gateway over Zigbee (or the future direct-IP
path once enabled) and is cached for offline use. Image originals move over the provisioned SFTP link to and from the gateway's
shared inbox; Module 1 still never contacts Firebase directly.
