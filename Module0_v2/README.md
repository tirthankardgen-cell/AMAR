# AMAR Module 0 gateway v2 — Zigbee/Firebase gateway

Updated 15 December 2026. Laptop: `D:\PROJECTS\Immortals\Module0_v2`.
Pi: `/home/module0/Desktop/Immortals_Receiver_v2`.
The current gateway is the Module 0 Raspberry Pi 5, reachable as `module0.local`
(user `module0`). The preserved Module 0 baseline folder `Module0` and
`/home/pi/Desktop/Immortals_Receiver` remain preserved. The enabled service is
`immortals-receiver-v2.service`; the old gateway service is retained but disabled.
The private SSH password is kept in the laptop's `.work/PI_ACCESS.md` note and is
never part of this source tree.

## Purpose and architecture

The system supports health checkups in remote places. Module 1 near the patient
does not need internet. It records vitals and sends patient-associated captures
over Zigbee. **Only this gateway connects to Firebase**, using its internet link.
The website reads those records from Firebase, without a direct
connection to either Pi.

The Module 0 gateway continues to understand the earlier v1/v2 live sensor protocol and
adds v3 patient-list requests, recorded submissions, durable acknowledgements,
and submission status. Patient records, clinical history and image originals are
synchronized with Module 1 in both directions over Zigbee and the SFTP inbox;
no Firebase credential or cloud connection is on Module 1.

**Target dual-connectivity and device identity (29 December 2026).** The
[dual-connectivity plan](../docs/planning/AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md)
is the target architecture: Module 1 reaches this gateway directly over Zigbee
today and, once provisioned, over a GSM/LTE + WireGuard path, with Module 0
remaining the only Firebase gateway and no application relay. `gateway_api.py`
adds the optional authenticated direct-IP API, **disabled by default** in
`receiver_config.json`. When enabled, `GET /api/gateway/v1/health` checks the
gateway and `POST /api/gateway/v1/message` accepts `{"message": <v3 event>}`
after bearer-token authentication, optional TLS, sender allowlist and body-size
checks; the request runs through the same `validate_event` →
`PatientGateway.accept` validation, durable outbox, `request_id` idempotency and
cloud-upload path as Zigbee and returns the v3 response synchronously. The
Zigbee response queue and receiver are unchanged, and `gateway_api` status
appears in the `/api/readings` snapshot. Module 1 carries a persistent
field-unit `device_id` (prototype `AMAR-M1-PROTO-001`); patient profiles,
latest readings, sessions and history records keep it alongside the radio
`sender_id`, and legacy records without `device_id` default to that radio
address. Local synthetic-data tests pass; Pi sync, WireGuard and real GSM/LTE
operation remain unverified. Enable `gateway_api` only after the reachability,
modem/SIM and tunnel phases are complete, and bind it to the private/VPN
interface.

**GPIO UART radio — 29 December 2026.** The gateway XBee now uses Raspberry Pi 5 UART0 on GPIO14/15 at 3.3 V TTL instead of a USB/CP2102 carrier. `receiver_config.json` and the `main.py` default use `"port": "/dev/ttyAMA0"`, enabled on Pi 5 with `dtoverlay=uart0-pi5`; `/dev/serial0` is the debug UART and must not be used. XBee PRO S2B wiring is pin 1 VCC from a regulated 3.3 V supply, pin 10 GND common with the Pi, pin 3 DIN to GPIO14, pin 2 DOUT to GPIO15; leave pins 5/8/9/12/16 unconnected. The XBee's stored radio address/PAN/baud are unchanged. No gateway circuit is built yet; see the [Module 0 gateway wiring](../docs/hardware/MODULE0_GATEWAY_WIRING.md). Local code/config and tests pass; Pi/UART/radio validation remains pending.

**Optional blue OLED status display — 30 December 2026.** `gateway_display.py` adds an optional 0.96-inch blue 128 x 64 SSD1306 I2C OLED and a TTP223 touch sensor or push button on GPIO17 (optional second input GPIO27). Touch/button cycles seven calm, icon-led pages: **HOME** (current date, 12-hour time with AM/PM, LIVE radio state, cloud ONLINE, Zigbee LISTEN, Ethernet link speed and two single-colour data streams — solid incoming comets moving left toward IN and hollow outgoing rings moving right from OUT), **GATEWAY** (radio/live state and distinct device/patient counts), **ZIGBEE** (radio, messages/lost, frames and invalid frames), **CLOUD** (Firebase status, last upload or error/warning, pending and uploaded), **DATA** (patient count, directory sequence/conflicts, pending pushes and images), **DEVICE** (the gateway's own board temperature, CPU, RAM and network rate — no patient sensor vitals) and **SYSTEM** (hostname, LAN/input hint, uptime and API state). Patient names, patient details and patient sensor vitals are never shown; only device and patient counts. Page changes play a smooth eased horizontal slide with a sliding page indicator; active states add subtle icon/activity motion at about 11 frames/s (`display.animation` disables motion) and the HOME data flow keeps animating without waiting for new snapshots, while the SSD1306 driver sends only changed columns between transitions. The worker renders `receiver.snapshot()`, samples Linux thermal/procfs/sysfs device stats independently and reads the Pi's local wall clock on a daemon thread; missing `smbus2`/`lgpio`, an absent OLED, missing stats files or a failed read/write logs a warning and retries without affecting radio, storage, cloud upload or the LAN dashboard. `receiver_config.json` keeps `display.enabled: false` (and `main.py` defaults it off) until hardware is fitted; fixed pins are OLED VCC 3.3 V pin 1, GND pin 6/9/14/20, SDA pin 3 (GPIO2), SCL pin 5 (GPIO3), input GPIO17 pin 11. `smbus2==0.4.2` is in `requirements.txt`; `lgpio` comes from Raspberry Pi OS `python3-lgpio`. Wiring, I2C/GPIO setup and bench checks are in the [Module 0 gateway wiring guide](../docs/hardware/MODULE0_GATEWAY_WIRING.md), and rendered blue previews of all seven pages plus an animation loop GIF are in the [OLED gallery](../artifacts/screenshots/module0/2026-12-30/README.md). The 1-bit framebuffer cannot change panel colour; the blue is the module's own OLED emission. **Implemented locally, not Pi-verified:** no blue OLED/input hardware is recorded in stock or fitted, and real Pi display/touch validation remains pending.

## Gateway responsibilities

- Validate source radio, CRC, patient ID, monitoring session, capture time, sensor
  groups and waveforms. A name alone never identifies a patient.
- Save complete submissions to `gateway_data.sqlite3` before acknowledging them.
- Upload through an independent worker, with bounded requests and retry backoff
  from 2 to 60 seconds. Internet failures do not block radio reception or the UI.
- Keep original patient association, units, null/quality labels and capture time.
- Use the submission UUID as the Firestore reading key, so retrying is idempotent.
- Update latest data atomically only when its capture is at least as new as the
  saved latest capture. Old offline uploads do not become fresh measurements.
- Synchronize a local cloud patient cache. Radio list pages contain ten patients;
  Module 1 can use its cache during gateway/cloud outages.

## Two-way synchronization

Both modules keep a patient directory and reconcile it by `profile_revision` plus
`updated_at`. A strictly newer copy replaces an older one; identical copies
are a no-op; equal revisions with different details are reported as a conflict and
the gateway keeps its own copy. The gateway never silently overwrites a correction.

- **Module 1 → gateway.** `patient_push` carries up to eight profiles (new
  registrations and operator corrections). Registration envelopes on the gateway
  remain immutable, so a later correction travels only through this directory
  message; the original submission keeps the details captured at registration.
  Each push is acknowledged with `patient_push_ack` (`saved`, `same`, `stale`,
  `conflict` or `rejected`). An unacknowledged batch is retried and eventually
  reported instead of blocking the rest of the directory.
- **Gateway → Module 1.** `patient_list_request` with `since` returns
  `patient_list_page` pages in change order plus a `cursor`. A page carries both
  changed profiles and `deleted` tombstones, sharing one cursor. Module 1 stores
  the cursor durably, so a pull resumes after a restart. A legacy `offset` request is
  still answered for an older Module 1, and an older Module 1 also still works against
  this gateway.
- **Edits and deletions.** A staff change in Firestore (`profile_edits`) is adopted
  into the gateway cache with the next local revision, so Module 1 replaces its copy
  on the next pull. If a patient disappears from the Firestore `patients`
  collection, the gateway removes its copy, records a tombstone and Module 1 deletes
  the patient, its projected history and any queued correction. A tombstone also
  rejects a late profile push, so a stale device copy cannot recreate the patient;
  only a fresh registration with a new patient ID returns that person. A deletion
  made on the gateway is queued for Firestore and cleared there with bounded
  retries. The cache only treats a missing document as a deletion when the listing
  was complete; a truncated or partly invalid listing never deletes anything.
- **Cloud profiles.** A patient registered on a module is created once in
  Firestore. Existing `name`/`age`/`sex` are never overwritten, because staff
  registration and audit data are authoritative. Staff corrections live in
  `profile_edits`; the gateway applies them to its cache with a higher local
  revision so they reach Module 1 on the next pull.
- **Clinical history.** `history_request`/`history_page` return a patient's
  transcript, care, note and input captures from the gateway outbox, oldest first,
  without `original_base64`. A request with `latest` returns only the newest
  capture (`more=false`). Module 1 keeps that single latest row per patient in
  `m1_history` and serves it through the `history_remote` op. Module 2 caches
  the newest cloud entry per patient and shows it on the patient profile.
- **Clock synchronization.** The gateway reads the HTTPS `Date` header from
  `time_url` (default `https://firestore.googleapis.com/`), persists it in
  `sync_state` as `cloud_time`, refreshes it periodically, and answers Module 1's
  `time_request` with `time_response` carrying `time` and `cloud_synced`. Module 1
  persists the measured offset and serves it through `live.time` and the
  authenticated `time` op; if the gateway has no cloud time yet, it reports the
  local fallback with `cloud_synced=false` so Module 1 keeps retrying.
- **Images both ways.** Module 1 uploads originals through the SFTP inbox.
  The gateway publishes cloud originals (device and staff uploads) into the same
  inbox and lists them with `media_manifest_request`/`media_manifest_page`; Module 1
  pulls each file over SFTP, verifies size and SHA-256, and deduplicates by name.
  Items are only listed once the file is finalized in the inbox.

Sync state is visible in `status()` (`directory_seq`, `patient_count`,
`pending_patients`, `media_pending`, `conflicts`) and in the Module 1 status payload
(`patient_sync`).

The queue allows 500 pending records / 32 MiB and retains up to 50 completed
receipts. If storage is full, reject explicitly and expose an unsaved count;
Module 1 retains its local capture. Reception and uploads use separate workers.

## Patient IDs and Firestore

`IMM-YYYYMMDD-DEVICE8-COUNTER` is the exact displayed and stored `patient_id`.
For example, `IMM-20261112-408DF0F0-00001` has this database structure:

```text
patients/IMM-20261112-408DF0F0-00001
    patient_id = IMM-20261112-408DF0F0-00001
    patient_code = IMM-20261112-408DF0F0-00001
    patient_uuid, name, age, sex, created_at, age_recorded_at
    monitoring/latest
    readings/{submission_uuid}
    sessions/{monitoring_session_uuid}
    transcripts/{event_uuid}
    care_events/{event_uuid}
```

The 10 December clinical-event extension accepts partial patient snapshots. `transcript` and `care` captures from the tab use the immutable submission UUID as the Firestore event document ID. The gateway projects their text, original capture time, session and source metadata. Text-only captures can create a visit without replacing measured vitals. Registrations can carry `mobile_number`. See the [patient history contract](../AMAR-Connect/docs/PATIENT_HISTORY.md) for fields and the browser report.

Every capture carries the same patient ID and a separate monitoring-session UUID,
device ID, transport session/sequence and original capture time. The device ID is
the persisted field-unit identity such as `AMAR-M1-PROTO-001`; older records
without it resolve to the radio sender address. Existing v2
records initially stored under UUID patient keys were reconciled to the matching
display ID, with their history retained and a reconciliation backup saved.

Project: `immortals-3`. Firebase service account: `immortals-gateway` with
`roles/datastore.user`. Credentials exist only under
`~/.config/immortals/firebase.json` for the service user (Module 0: user
`module0`); the older `/home/pi/.config/immortals` path is still read as a
fallback. They stay outside both source folders and website assets (directory mode
0700, files 0600). `firebase.json` holds the project ID, credential path, timeout,
and buffer limits. Never copy credential contents into this repository.

## Dashboard and startup

LAN dashboard: `http://module0.local:8080` (the older gateway answered as
`immortals-recv.local`).
`/api/readings` exposes radio/cloud state, the last recorded capture and the
`gateway_api` enabled/state/counter summary.
`/api/patients` lists the cached profiles. The API is read-only.

Live cards expire; the separately labelled recorded-capture section preserves
the last submitted values. Restart restores saved capture context while keeping
it stale. Firebase status and pending/rejected/unsaved counts remain visible.

Start/service:

```sh
sudo systemctl status immortals-receiver-v2.service
sudo systemctl restart immortals-receiver-v2.service
```

The gateway starts automatically at power-on, even when the internet is
temporarily unavailable. If it is stopped, use
`sudo systemctl start immortals-receiver-v2.service`. The manual application file
is `/home/module0/Desktop/Immortals_Receiver_v2/main.py`; it can also be started with
`/home/module0/Desktop/Immortals_Receiver_v2/.venv/bin/python -B main.py` after
stopping the service.

The Module 0 `.venv` holds `firebase-admin`, the radio/gateway dependencies and
`smbus2` for the optional OLED; the input uses the Pi OS `python3-lgpio`
package. A missing display package or hardware only affects the optional
display worker and does not stop the gateway.
The hardware-owner lock is shared with the preserved original release.
`sync.py` copies only source files and verifies hashes; databases, runtime logs,
environments and credentials remain device-local.

### Image originals and operator attribution

The Module 0 gateway preserves `created_by` on the registration and `operator` on each submitted reading, care event and transcript. A vitals submission forwards the Module 1 GPS status, coordinates and original timing as captured. Website profile corrections live in Firestore's `profile_edits` map so outstanding offline submissions still match their original registration.

For an image capture, the Module 0 gateway commits the clinical manifest and queues its original in `gateway_data.sqlite3`. A separate worker uploads the original to `patients/{patientId}/images/device-{eventUuid}` in the project's Firebase Storage bucket. It verifies size, format and SHA-256, preserves the session, image type, caption, original time and operator, and uses a generation precondition on creation. A duplicate delivery checks the existing digest. Pending originals survive a restart. The gateway status field `pending_images` counts those awaiting upload. A Firestore receipt confirms the manifest.

Production uses the default Firestore database and the `{project_id}.firebasestorage.app` bucket. A fictional staging gateway can set `database_id` to `staff-staging` and `storage_bucket` to `immortals-3-staff-staging` with staging-only credentials. Keep the field gateway on its existing production configuration. Originals carry capture metadata and are served by the authorized website. The gateway uploads them without a bearer download token.

Set `image_inbox` in the private gateway Firebase configuration to the finalized SFTP directory (default `/home/immortals-media/originals`). Grant the gateway service account object access to its bucket and file read access to this inbox. Small inline originals use the existing radio path. Audio continues through the existing media transport. Physical camera, SFTP and gateway service commissioning remain field checks.

Module 0 now hosts that inbox on behalf of Module 1. The SFTP account `immortals-media` owns `/home/immortals-media` and writes only `originals/` through a forced `sftp-server` command; the directory is mode 2770 with group `immortals-media`, and the gateway service user `module0` is a member. Module 1 sets each staged upload to mode `0640` before renaming it into `originals/`, and the gateway sets cloud-published inbox files to `0640`, so the gateway can publish cloud originals and read uploaded device originals. Module 1 pins the Module 0 host key in `~/.config/immortals-module1/gateway_known_hosts` and addresses the inbox as `immortals-media@module0.local`. A 20 kB upload and read-back through the Module 1 media functions matched by SHA-256 on 15 December 2026.

Module 1's recording popup distinguishes **recorded locally**, **sending**,
**saved on gateway**, and **saved in Firebase**. Failure to reach this gateway
returns the operator to the Module 1 main screen after confirming local storage;
the original record is retried automatically. Module 1 automatically records
stable complete readings, supports Record Again before sending and Sync All
Saved Data to release earlier drafts. Module 1 displays gateway status only.
