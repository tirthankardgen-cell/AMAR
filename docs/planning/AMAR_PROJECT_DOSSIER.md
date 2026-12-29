# AMAR — Automated Medical Assessment & Recording
## Consolidated project, prototype, architecture, software, hardware and validation dossier

> Historical context from 19 December 2026. Consult the [master plan](AMAR_MASTER_PROJECT_DOCUMENT_v2.md) and [implementation status](IMPLEMENTATION_STATUS.md) for current requirements. Private network and access details are omitted from this copy.

**Prepared:** 19 December 2026
**Repository:** <https://github.com/tirthankardgen-cell/AMAR>
**Primary branch:** `main`
**Website:** <https://amar-connect.vercel.app/>
**Companion website repository:** <https://github.com/tirthankardgen-cell/AMAR-Connect>
**Purpose:** Transferable context document for future engineering, debugging, prototype integration and project-planning chats.

> **How to use this document.** This dossier consolidates the project’s current architecture, requirements, code roots, interface contracts, prototype components, deployment layout, current evidence, and open work. It is a navigation and context document—not a replacement for source code, wiring schematics, raw validation evidence, clinical review, or a safety/regulatory assessment. Before changing a live component, read its current source and README, the master plan, the current implementation status, the relevant hardware guide, and the latest engineering-log entries.

## 1. Executive summary

AMAR is an **offline-first portable health-screening and patient-recording system** intended for health camps and remote locations where internet access may be absent or unreliable. A trained operator uses a detachable touchscreen tab to register/select a patient, start an encounter, collect available measurements, capture consented audio and images, review results, and save a record locally. The main Raspberry Pi 5 owns patient/session identity and local processing. A separate gateway receives data and is the **only device-side Firebase client**. Cloud records are then available to AMAR Connect for authorized review.

The system is made up of four numbered modules, but only three belong to a single portable **AMAR Field Unit**:

| Name | Physical/software role | Primary responsibility |
|---|---|---|
| **Module 1** | Raspberry Pi 5 main unit in the suitcase | Patient/session authority, sensor acquisition and aggregation, durable local records/outbox, local inference workflow, local tab networking, station integration, Zigbee transport to the gateway. |
| **Module 2** | Raspberry Pi Zero 2 W touchscreen tab | Native touchscreen/kiosk UI, patient intake interaction, local draft/recovery, camera images, stereo microphone audio, surface-temperature capture, notes and display of status/results. |
| **Module 3** | ESP32 weight/height station | Four-cell load measurement through HX711, distance/height sensing through VL53L0X, calibration persistence and station telemetry. The latest project documentation says the radio interface changed from BLE to Wi-Fi/TCP in December 2026. |
| **Module 0** | Separate Raspberry Pi 5 gateway | Durable gateway storage, validation, acknowledgements, patient-directory reconciliation, media inbox and Firebase/Cloud Firestore synchronization. It is not part of the detachable field-unit stack. |
| **AMAR Connect** | Separate Next.js website repository, deployed on Vercel | Public project pages, authenticated clinical/operator/admin portals, patient directory/history, image/report views and PDF/report access according to the website authorization rules. |

The existing device-to-cloud foundation has meaningful implementation and device evidence: durable patient-linked records, Zigbee delivery, a local gateway queue, Firebase sync, patient-directory updates/deletion tombstones, and a deployed website. The work is **not yet equivalent to an accepted medical product**. Several hardware integrations and combined acceptance tests remain open. The offline Hindi/Bengali speech tester is real and has Pi evidence, but the integrated patient-linked speech path still needs real model-on-device and end-to-end validation. English transcription, offline report understanding/VLM, and on-device Qwen summary generation are not yet fully implemented and accepted. Calibrated Module 3 weight/height is not yet available, and the ECG hardware/software is not a validated diagnostic ECG.

The December 2026 proof-of-concept milestone in the master plan was **15 December 2026**. That date has passed. The implementation status and development log dated through 17–18 December still identify integration, power, sensor calibration, camera, speech, and field-validation gaps. Do not infer that the milestone was fully achieved solely because the date passed or individual modules execute.

## 2. Project principles and non-negotiable constraints

1. **Offline-first at the point of care.** Patient selection/cache, local capture, local persistence, and recovery must continue without internet. Module 1 must continue acquiring and recording while the gateway, cellular link, AI worker or media transfer is unavailable.
2. **Module 1 owns patient/session identity and local record truth.** Every measurement, image, note, transcript and generated artifact must retain the correct patient ID, session ID, event identity, original capture time, units, quality labels and provenance. Reconnection must not assign old data to the currently selected patient.
3. **Module 0 alone accesses Firebase from the devices.** Do not add Firebase service-account credentials or direct Firestore/Storage uploads to Module 1 or Module 2. Module 1 → Module 0 is the gateway boundary.
4. **Capture, local save, gateway acceptance and cloud upload are separate states.** A radio ACK or local gateway commit does not prove that Firebase has received the record. UI and APIs must not merge these states into one vague “synced” label.
5. **No fabricated measurements or medical facts.** Missing, disconnected, stale, invalid and poor-quality readings remain explicitly unavailable and retain their quality/status. Never silently turn a null into zero, infer glucose from current optical sensors, or “repair” values with an LLM.
6. **Use persistent identity, idempotent retries and durable recovery.** Retry the same submission/event identity and unchanged payload. Detect conflicts, preserve immutable submissions and use deletion tombstones so old records cannot silently resurrect deleted patients.
7. **Keep responsibilities independent.** Sensor acquisition, touchscreen UI, local inference, original-media transfer, radio transport and cloud upload should use bounded work queues and separate workers. Slow inference or a broken connection must not freeze acquisition/UI or lose the original capture.
8. **AI is clinician decision support, not diagnosis.** Generated summaries/suggestions must cite or point back to transcript/document/measurement evidence, retain uncertainty and model metadata, be reviewable/correctable, and not replace a qualified clinician.
9. **Prototype evidence is not product certification.** Code tests, simulated signals, laptop-rendered screens, a single successful bench connection and an old schematic do not independently establish safety, accuracy, runtime, field suitability or clinical/regulatory acceptance.
10. **Follow repository governance.** Read `AGENTS.md`, the master plan, status, component docs and `docs/development/development.md` before significant changes. Every repository change must receive a dated, evidence-based append-only log entry; do not invent timestamps or validation results.

## 3. Repository map and how to work in it

Repository root: `tirthankardgen-cell/AMAR`, branch `main`.

```text
AMAR/
├── README.md
├── AGENTS.md
├── .gitmodules
├── Module1/                     preserved earlier main-unit release and versions
├── Module1_v2/                  active Module 1 Pi 5 headless service and tests
├── Module0/                     preserved earlier gateway release and versions
├── Module0_v2/                  active Module 0 gateway and tests
├── Module2_Tab/                 active Pi Zero 2 W touchscreen kiosk
├── Module3_Scale/               ESP32 weight/height firmware and bench tests
├── Speech_Test_Phase3/          standalone offline IndicConformer/Sherpa tester
├── AMAR-Connect/                standalone Git submodule and Vercel website
├── docs/
│   ├── README.md
│   ├── planning/                master plan, status, UI spec, connectivity and web plans
│   ├── architecture/            hardware/software interfaces and architecture drawings
│   ├── hardware/                three module wiring guides, PDFs, BOM, CAD and inventory
│   ├── development/             structure, full repository map and append-only log
│   └── research/patents/        dated patent-search brief/note/keyword artifacts
├── artifacts/                   dated screenshots, validation evidence, BOM evidence
├── archive/                     historical docs, legacy project report, old camera sources
└── tools/project/               workspace checker, repo map builder, wiring/PDF tools
```

### 3.1 Read order for a new AI agent or contributor

1. `AGENTS.md` — precedence, safety constraints, file placement, validation and log policy.
2. `docs/planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md` — governing project requirements, architecture and acceptance gates. It also embeds older requirements/upgrade-plan material; dated owner updates supersede earlier text.
3. `docs/planning/IMPLEMENTATION_STATUS.md` — latest consolidated implementation status (updated 17 December 2026).
4. The latest dated sections of `docs/development/development.md` — implementation, deployment, tests and bugs recorded through 18 December 2026.
5. `docs/development/PROJECT_STRUCTURE.md` and `docs/development/REPOSITORY_MAP.md` — source roots, deployment paths, exact files and preservation rules.
6. Relevant component README and interface/protocol docs, then actual source/tests.
7. The specific wiring guide and inventory for any electrical work.
8. `AMAR-Connect/AGENTS.md`, website README and website development log for changes in the separate website submodule.

### 3.2 Key links

- [Repository](https://github.com/tirthankardgen-cell/AMAR)
- [Master plan](https://github.com/tirthankardgen-cell/AMAR/blob/main/docs/planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md)
- [Implementation status](https://github.com/tirthankardgen-cell/AMAR/blob/main/docs/planning/IMPLEMENTATION_STATUS.md)
- [Docs index](https://github.com/tirthankardgen-cell/AMAR/blob/main/docs/README.md)
- [Architecture/hardware interface contract](https://github.com/tirthankardgen-cell/AMAR/blob/main/docs/architecture/HARDWARE_INTERFACES.md)
- [Module 1 wiring](https://github.com/tirthankardgen-cell/AMAR/blob/main/docs/hardware/MODULE1_MAIN_WIRING.md)
- [Module 2 tab wiring](https://github.com/tirthankardgen-cell/AMAR/blob/main/docs/hardware/MODULE2_TAB_WIRING.md)
- [Module 3 station wiring](https://github.com/tirthankardgen-cell/AMAR/blob/main/docs/hardware/MODULE3_SCALE_WIRING.md)
- [Hardware inventory](https://github.com/tirthankardgen-cell/AMAR/blob/main/docs/hardware/bom/Inventory.md)
- [Development log](https://github.com/tirthankardgen-cell/AMAR/blob/main/docs/development/development.md)
- [Module 1 v2](https://github.com/tirthankardgen-cell/AMAR/tree/main/Module1_v2)
- [Module 0 v2](https://github.com/tirthankardgen-cell/AMAR/tree/main/Module0_v2)
- [Module 2 Tab](https://github.com/tirthankardgen-cell/AMAR/tree/main/Module2_Tab)
- [Module 3 Scale](https://github.com/tirthankardgen-cell/AMAR/tree/main/Module3_Scale)
- [Offline speech tester](https://github.com/tirthankardgen-cell/AMAR/tree/main/Speech_Test_Phase3)
- [AMAR Connect site](https://amar-connect.vercel.app/)
- [AMAR Connect repository](https://github.com/tirthankardgen-cell/AMAR-Connect)

### 3.3 Parent repository versus the website submodule

`AMAR-Connect/` is a git submodule pointing to a separate Git repository with its own source history, AGENTS guidance, development log and Vercel deployment root. A complete checkout should use:

```sh
git clone --recurse-submodules https://github.com/tirthankardgen-cell/AMAR.git
# For an existing clone:
git submodule update --init --recursive
```

Do not accidentally replace or flatten the website submodule. Do not put private workstation materials under version control. `.work/` items such as `PI_ACCESS.md`, backups, cache, credentials and runtime patient data are local-only, ignored and must never be copied into a public artifact.

### 3.4 Workspace checks

From a repository clone:

```sh
python -B tools/project/check_workspace.py
# On Windows PowerShell:
./tools/project/run_checks.ps1
```

The repo map can be regenerated after a file move or addition with:

```sh
python -B tools/project/build_repo_map.py
```

Run the affected component tests and the full workspace checks after scoped changes. The latest deployment manifest (`source-sha256.json`) represents a specific synchronized source snapshot; do not change its hashes merely because local source changed. Update it only following a real source synchronization.

## 4. System architecture and data flow

### 4.1 Intended current architecture

```mermaid
flowchart TD
    OP[Trained field operator] --> TAB[Module 2: Pi Zero 2 W kiosk]
    TAB <--> |Authenticated local Wi-Fi/TLS; Bluetooth RFCOMM control fallback| MAIN[Module 1: Pi 5 main unit]
    SCALE[Module 3: ESP32 load cells + HX711 + VL53L0X] <--> |Current source: Wi-Fi/TCP station link; re-check deployed firmware/config| MAIN
    SENS[Module 1 directly connected sensors and isolated ECG sampler] --> MAIN
    MAIN --> LOCAL[SQLite patient/session store + durable outbox]
    LOCAL <--> |Zigbee patient protocol v3| GW[Module 0: gateway Pi 5]
    MAIN <--> |SFTP inbox for original media; checksum verification| GW
    GW --> Q[Durable gateway store + separate upload workers]
    Q <--> CLOUD[Firebase / Cloud Firestore + Storage]
    CLOUD <--> WEB[AMAR Connect / Vercel website]
```

The actual code roots and architecture are in flux in some areas, so this diagram is a concise guide, not a substitute for checking the current live service/config. In particular, `docs/architecture/HARDWARE_INTERFACES.md` and some M1 design text still mention Module 3 BLE, while the current `Module3_Scale/README.md` says the station firmware moved to Wi-Fi/TCP on 14 December and removed the BLE service. The development/status log later says the TCP station link was established on the Pi 5. Resolve this documentation/interface drift against the actual flashed firmware and deployed Module 1 configuration before editing it.

### 4.2 Offline behavior

- **Field unit with no internet:** Module 1 and Module 2 can locally save data. Module 0 may also be reachable by Zigbee even when Module 1 has no internet connection.
- **Gateway radio unavailable:** Module 1 keeps records in its local persistent outbox and retries; data acquisition and UI should keep working.
- **Gateway has no internet:** Module 0 durably accepts validated records and uploads them later. “Accepted by gateway” remains distinct from “Synced to cloud.”
- **Power loss/restart:** SQLite and the persistent outbox, fixed event IDs, acknowledgements and source media are intended to restore state. Validate this on hardware rather than treating mocked tests as field acceptance.
- **Local tab/main-unit disconnection:** Module 2 should preserve in-progress measurements/media as recoverable drafts with original patient/session/event identity and timestamps; no “current patient” reassignment on reconnect.
- **Deferred direct GSM/LTE path (adopted target architecture, 29 December 2026):** the owner adopted `AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md` as the target architecture. Zigbee remains the enabled primary transport today. The direct GSM/LTE-over-WireGuard fallback is disabled by configuration until modem/SIM/WireGuard/Module 0 reachability are provisioned; which must be publicly reachable by IPv4/port-forward or usable IPv6, with no cloud relay. Local software (Module 1 transport manager, disabled-by-default Module 0 direct-IP API on the same acceptance path, persistent prototype `device_id`) is implemented and tested synthetically only; no GSM/LTE hardware, tunnel, Pi deployment or field failure/failover has been verified.

## 5. Module 1 — Raspberry Pi 5 main unit

### 5.1 Ownership and runtime

Module 1 is the main field controller inside the portable case. It owns the authoritative patient ID/session context, sensor acquisition and aggregation, local data store, persistent patient submissions, local Module 2 network services, Module 3 station integration and Zigbee v3 sender/outbox. The latest v2 product runs the **headless service** through `Module1_v2/module1.py`. The older GUI dashboard `Module1_v2/main.py` and legacy `Module1/` baseline are retained for rollback/history; do not assume they are the active Pi runtime.

Module 1 systemd names have historical/compatibility differences; `Module1_v2/amar-module1.service` is the checked-in service source but the installed name is documented as retained until a deliberate redeploy. The AP supervisor/helper is separate. Confirm live service name and unit before running disruptive service commands.

Main source map:

| Path | Responsibility |
|---|---|
| `Module1_v2/module1.py` | Headless application, patient/session store, tab request surface, station receiver, radio/outbox orchestration and state/status endpoint. |
| `Module1_v2/module1_sensors.py` | Main-unit sensors and processing, including ECG sampling path, optical sensor and temperature/environment sources documented in config. |
| `Module1_v2/module1_links.py` | Authenticated tab links, original media transfer/SFTP worker and related request handling. |
| `Module1_v2/module1_speech.py` | Offline speech job queue, isolated subprocess worker, event/result association and recovery logic. |
| `Module1_v2/patient_common.py` | Shared schema/validation, identities, v3 framing, CRC, SQLite transaction and queue helpers. |
| `Module1_v2/patient_sender.py` | Patient record submission worker and durable delivery statuses. |
| `Module1_v2/patient_ui.py` | Preserved desktop UI for rollback; do not confuse it with the active Module 2 kiosk. |
| `Module1_v2/module1_config.json` | Hardware/radio/network/station/speech settings; check exact deployed file before changing. |
| `Module1_v2/zigbee_config.json` | Radio serial configuration and IDs. |
| `Module1_v2/sync.py` | Source-only Pi synchronization with hashes; runtime data/env/secrets stay on target. |
| `Module1_v2/tests/` | ECG processing, service, speech worker and patient-flow contract tests. |

### 5.2 Patient/encounter workflow

- Search the local/gateway-synchronized directory or register a patient, confirm identity and open a monitoring session.
- A fixed capture is tied to `patient_id`, `patient_uuid`, session UUID, device/event/request identities and original capture time.
- The Module 1 UI/flow supports auto-capture when required readings and waveforms meet configured quality/freshness conditions and remain stable for three seconds; a labelled partial capture is possible explicitly.
- Recording creates a local draft. An explicit **Send to Gateway** action releases it for delivery. **Record Again** cancels an unreleased draft and restarts the same patient’s measurement; a sent record remains in history. **Sync All Saved Data** releases drafts/retries saved submissions.
- A draft may remain local when the gateway is unreachable; operator-facing feedback must say so plainly.
- ECG can be switched off in the v2 main app when no valid electrode/ECG signal is available, and then is labelled skipped rather than fabricated. Other required sensors still have their own status/quality gates.
- Saved patient submissions retain the originally captured registration envelope. Later profile corrections are represented separately in the synced directory, not used to rewrite historical readings.

Configured quality thresholds such as optical quality ≥70% and qualified ECG quality/rate ≥50% are **software readiness rules**, not validated clinical criteria. They do not establish diagnostic accuracy.

### 5.3 M1-to-Module2 local link

The Module 1 documentation describes:

- A local WPA2 access point serves the authenticated TLS link to the tab.
- A paired private tab token and public TLS certificate in a protected config directory; private key remains on the main unit. Never check tokens/keys into Git.
- Optional Bluetooth Classic RFCOMM channel 7 for small control/status traffic. Wi-Fi carries larger payloads, waveforms and original media.
- Newline-delimited JSON requests capped at 16KiB, `op` + token, and canonical UUID `id` for mutations. Retrying the same request ID and payload is idempotent; reusing it with changed data is rejected.
- The tab retains unsent events until Module 1 acknowledges durable commit. Original images and audio are transferred separately from the compact control messages.

### 5.4 Sensors documented at Module 1

The current hardware/source documentation includes:

- **ECG:** AD8232 board and electrodes in the existing ECG front end, with legacy path through ADS1115 and new headless path expecting an isolated Arduino Nano serial sampler. The precise deployed electrical design must be confirmed.
- **Optical heart rate / estimated SpO₂:** MAX30102/MH-ET-type module. SpO₂ is expressly described as an uncalibrated estimate in this project material.
- **Surface/infrared temperature:** MLX90614/GY-906 is associated with Module 2 tab; stored value uses Celsius (`object_c`), while the tab UI converts for Fahrenheit display.
- **Environmental sensors:** BMP180 and DHT22 appear in the inherited connected/documented sensor baseline. The master document calls their retention into question because generic environmental readings are not central to the current screening target.
- **GPS:** NEO-6M/NMEA RMC input is documented; real indoor reception and quality/no-fix handling require checks.
- **Pressure/BP:** HX710B is recorded as raw pressure-bench acquisition only. A validated cuff interface and reliable automatic systolic/diastolic algorithm are not complete. The tab’s BP card remains unavailable until the interface is approved.
- **Module 3 readings:** current station guide says Wi-Fi/TCP; some older interface documentation still says BLE. Verify the live config, `station_bind`/`station_port`, station firmware and tests.
- **Battery current/voltage:** a single INA219 is allocated to the Module 1 main pack. M2 has no battery current/voltage monitor in the current allocation.

## 6. Module 2 — Pi Zero 2 W touchscreen tab

### 6.1 Purpose, UI and runtime

Module 2 is the detachable operator touchscreen, not the main AI processor. It runs a native GTK touchscreen kiosk on the Raspberry Pi Zero 2 W. The display is 1024×600 and the current physical mounting rotates UI and touch coordinates 180 degrees. The exact Waveshare 7-inch model/connector/power demand is still to be confirmed from stock and device labels.

Current interface direction: AMAR charcoal/white/teal brand; bundled Manrope and Lucide assets; app starts in kiosk mode with a centered splash that waits for initialization (minimum five seconds), then the home screen shows **Start Screening** and **Patient Records**. A taskbar carries the language selector, Main Unit/GPS/Cloud state and settings gear. It has dark theme and text-size options, a scrollable touch interface, and a native on-screen keyboard.

Read `Module2_Tab/README.md`, `docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md` and recent screenshots under `artifacts/screenshots/module2/` for details. Dated UI changes include redesigned home and splash, hardware diagnostics, camera permissions, Device & System Settings, Add New Patient, keyboard, language selector, and developer exit mode.

### 6.2 Patient flow and data capture

- Find a patient by name or full ID; add new patient with name, age and sex; phone is optional, patient portrait is optional.
- Confirm identity and session; on reconnect, request a permanent ID from Module 1. If Module 1 is unavailable, use clearly labelled local drafts/temporary internal identity and reconcile before exposing a permanent ID.
- Capture guided measurements when connected/approved; skip unavailable tests but show them as skipped/unavailable in final review. ECG, weight and height are gated by their device approval; BP remains unavailable until a valid cuff interface exists.
- A stable reading is recorded once automatically, guide can stay open, Save Reading/Retake paths are available according to test flow. Review and save a fixed encounter locally, then explicit Send to Gateway releases it. Data can persist for recovery after interruption.
- Patient edits affect the directory but do not rewrite previously submitted reading envelopes. Deleting an unreleased encounter is confirmed and queued to Module 1 when required; already released records remain represented in history.
- Shows a one-entry **Latest cloud history** summary from the gateway, not the complete cloud history, in the tab profile.

### 6.3 Camera

The legacy ESP32-CAM path has been archived; the current camera path uses a Raspberry Pi Camera Module connected to the Zero 2 W CSI port. The development log/status records the OV5647 being detected on 17 December 2026 and producing a 1600×1200 JPEG and a 480×320 preview at 10 fps, both rotated 180° for the physical mounting. This is positive camera-only evidence—not full patient-to-cloud image acceptance.

Current camera workflow includes separate app-level camera permission and per-subject/per-document consent, explicit Open Camera, actual hardware/error states, live preview and framing options, shutter, Retake/Use This Photo, original file preservation and camera release on exit. Test screenshots use `FixtureCamera` and do not by themselves prove physical touch-on-glass operation. The post-deployment tab had a camera preview but later lost its Wi-Fi connection and needed a power-cycle; physical integrated verification remains open.

### 6.4 Microphone/audio

Two INMP441 I²S MEMS microphones are documented for stereo capture. Audio is captured as original mono/stereo 16 kHz, 16-bit PCM WAV (the speech worker accepts ≤120 seconds per chunk; larger sessions are divided into bounded chunks). Module 2 keeps the original audio event/media and uploads it through the local Module 1 media path. Module 1 creates a separate offline transcription job. Preserve source audio and event IDs through retries and derived transcript events.

Microphone/audio quality, stereo channel mapping, simultaneous tab buzzer noise, live conversation throughput and real integrated language quality still need tests. The local speech tester’s use of an external USB microphone is different from acceptance of the physical tab’s two built-in microphones.

### 6.5 Surface temperature, buzzer, laser and settings

- GY-906 / MLX90614 surface-temperature sensor appears on I²C address `0x5A`. UI shows Fahrenheit and stores source `object_c` Celsius. A surface/infrared reading must not be relabelled as a validated core body temperature without appropriate measurement validation.
- Buzzer uses GPIO17 and a BC547 low-side switch with resistor/pull-down arrangement. One steady beep worked on the tab on 15 December. Named cue vocabulary, PWM volume, active/passive buzzer response, current/clamp safety and microphone bleed remain unverified on the hardware. Sound is supplementary; visible status remains required. Routine sounds must not contaminate the conversation audio recording.
- Red aiming laser on GPIO23 is specified for the temperature measurement screen with an NPN low-side switch and automatic release/timeout; guide says the circuit has **not yet been assembled or verified**. Do not connect an unidentified bare laser emitter before verifying its driver, wavelength, power, polarity and current limiting. Keep beam out of eyes.
- `Device & System Settings` has the integrated Field Unit panel, main-unit/station state, local free storage/date/time/version, Refresh Status, Run Diagnostics and System Settings. The app settings include language, theme, text size, sound, media, data, access and about categories, with the developer exit action behind confirmation.
- M2 has no onboard RTC. It estimates/persists a time offset from Module 1. Module 1 obtains cloud-derived time from Module 0 when available; later clock alignment adjusts unreleased tab events but preserves already-acknowledged data and IDempotent in-flight requests.

## 7. Module 3 — ESP32 weight and height station

### 7.1 Hardware and pinning

The latest build guide identifies a classic ESP32 Dev Module / ESP32-D0WD-V3, four three-wire half-bridge load cells arranged as a four-corner bridge, one HX711 and one VL53L0X time-of-flight sensor. The current build is **HX711 channel B at gain 32**; the default channel-A code is legacy and would use A/128 unless built with the B setting.

Documented wiring from `docs/hardware/MODULE3_SCALE_WIRING.md`:

| ESP32 pin | Connection |
|---|---|
| 3V3/GND | HX711 VCC/GND and 3.3V-compatible VL53L0X supply/GND |
| GPIO19 | HX711 DT/DOUT |
| GPIO18 | HX711 SCK/PD_SCK |
| GPIO21 | VL53L0X SDA |
| GPIO22 | VL53L0X SCL |
| USB | Flashing, serial diagnostics at 115200 baud; disconnect external boosted supply as the wiring guide requires during USB powering. |

The four load cells’ red wires are described as centre taps and are joined to the HX711 bridge in the wiring guide. Verify actual cell wiring/polarity/meter readings and isolate splices before repowering. `VL53L0X` expected I²C address is `0x29`; XSHUT/GPIO1 left open per guide; verify bus pull-ups and 3.3V logic.

### 7.2 Firmware, calibration and communication

Firmware path: `Module3_Scale/firmware/AMARScale/AMARScale.ino`. The documented Arduino ESP32 core is 2.0.17, with Pololu VL53L0X library 1.3.1. The build may be compiled from repo root with B/32 option:

```powershell
arduino-cli compile --fqbn esp32:esp32:esp32 --warnings all --build-property "compiler.cpp.extra_flags=-DAMAR_HX711_INPUT_B=1" --build-path .work/cache/module3-scale-b32-build Module3_Scale/firmware/AMARScale
arduino-cli upload -p COM7 --fqbn esp32:esp32:esp32 --input-dir .work/cache/module3-scale-b32-build Module3_Scale/firmware/AMARScale
```

`COM7` is a documented example/current development port, not a promise for any future PC.

Station calibration commands (serial or the current TCP link):

| Command | Meaning |
|---|---|
| `TARE` | Save empty-platform raw count as tare. |
| `CAL 5.000` | Calibrate with a **known 5.000 kg test mass only**; replace argument with the actual known mass in kilograms. Do not enter 5.000 for a 193g mass. |
| `MOUNT 2000` | Store measured sensor-face-to-platform distance in millimetres. |
| `INFO` | Show current tare/factor/mount and live status/raw readings. |
| `CLEAR` | Clear calibration. |
| `WIFI <ssid> <password>` / `WIFI` / `SCAN` | Configure and inspect station Wi-Fi connection. |

Height depends on fixture geometry: overhead mount uses `height_mm = mount_mm - d`; a zero mount reference means upward-facing sensor distance itself. Confirm the actual fixture orientation/reference before trusting the number. Distance gate is 30–1200 mm; stale/invalid measurements stay `NA`.

**Important interface drift:** The station guide says BLE was used until 14 December 2026, when the current firmware removed BLE and moved to a Wi-Fi client/TCP connection to Module 1. The 20-byte binary BLE layout in the README is historical/retired, useful only for old captures. Some architecture and Module 1 text still mention BLE. The newest implementation status says a station Wi-Fi/TCP link was established after fixes on 17 December, but full field capture and calibration remain unverified. Use the latest firmware/config and actual packet exchange, not an old BLE description.

### 7.3 Honest current status

- Raw HX711 counts and VL53L0X distances were captured over USB on 9 December; one note reports 36 consecutive readings with distance range 77–83 mm and median 80 mm.
- The empty tare could be saved, but the 193g reference load did not produce repeatable change; calibrated weight remains unavailable.
- The four-corner platform mount is still being completed; the five cells in inventory include one spare. Height sensor stand and reference geometry need a stable fixture.
- Battery operation, continuous sampling while docking/undocking, cell protection, charging, dock transitions and the **eight-hour runtime target** are not yet verified.
- Need verification with a second known mass, loading/unloading, each corner, a ruler/known-height target, stable reference, data/timestamp reset/wrap, and patient-bound capture on Module 1/2.

## 8. Module 0 — gateway

### 8.1 Runtime and responsibilities

Module 0 is a separate Raspberry Pi 5 gateway. The older code and service are preserved. Confirm the live deployment before administration.

Main code paths:

| Path | Role |
|---|---|
| `Module0_v2/main.py` | Service/dashboard entry point and gateway orchestration. |
| `Module0_v2/patient_gateway.py` | Patient protocol, directory, submit/history/acknowledgement and durable gateway records. |
| `Module0_v2/patient_common.py` | Shared v3 framing/schema/storage helpers. |
| `Module0_v2/patient_images.py` | Original-media inbox/storage/upload processing. |
| `Module0_v2/receiver_config.json` | Radio and gateway config; must be inspected before changes. |
| `Module0_v2/ZIGBEE_PROTOCOL.md` | Protocol and acceptance/ACK contract. |
| `Module0_v2/VALIDATION.md` | Dated device validation evidence and current gaps. |
| `Module0_v2/sync.py` | Source-only synchronization; does not ship credentials, env or runtime DB. |

The gateway validates sender/radio/session/patient ID, sensor groups, waveforms and capture times. It writes submissions to `gateway_data.sqlite3` **before acknowledging** them. Cloud uploads occur in an independent background worker and retry with backoff, so internet failure should not block radio reception. Submission UUID is the Firestore reading/event identity so retries are idempotent; the latest view only advances if the incoming captured record is not older than the saved latest record.

### 8.2 Gateway store, directory and media

- The current documented queue allows up to 500 pending records / 32MiB and retains up to 50 completed receipts. Capacity overflow must be explicitly surfaced; Module 1 retains its own copy.
- Directory records are reconciled by `profile_revision` and `updated_at`: newer copy wins, identical is a no-op, conflicts do not silently overwrite, and gateway copy wins an equal-revision conflict per current protocol.
- Deletions travel as durable tombstones sharing the directory cursor space with edits. A deleted ID cannot be silently recreated by stale messages.
- Staff profile corrections are stored apart from immutable registration envelopes and return to Module 1 during synchronization.
- Clinical text events include transcripts/care/notes/inputs; gateway projects patient/session/capture metadata but removes embedded original-base64 payload from history pages.
- Original files use UUID/hash-named blobs in a gateway SFTP inbox. Module 1 pins the gateway host key. Transfers verify file size and SHA-256, deduplicate and queue image originals for Firebase Storage. The 15 December record says a 20kB upload/fetch round-tripped with matching hash. The camera-to-cloud chain still needs physical field acceptance.
- The local dashboard provides read-only status and cached profiles for authorized staff.
- Keep the Firebase service account in protected gateway configuration outside version control.
- Gateway can report patient count, `directory_seq`, pending profiles/media, sync conflicts, Firebase state and unsaved count. Cloud sync and radio acceptance are separate statuses.

### 8.3 Device evidence and gaps

The 15 December device-validation record states the M0 Pi 5 service was active, 12 patient profiles remained after probe cleanup, the XBee pair was re-identified at AI=0 on PAN `0c001bee`, and a `PROBE → PONG` check succeeded both ways. Patient creation, gateway correction and deletion tombstone were verified through M1 across restart. A live Firestore profile edit propagated back, cloud deletion propagated through tombstone and a gateway deletion removed the Firestore doc. Later on 17 Dec, the gateway reconnected to Firebase with `directory_seq` 26, 12 patients, one tombstone and zero unsaved records after network/hotspot forwarding was restored.

These are strong but scoped results. They do not establish a complete camp trial, all large image cases, the physical camera-to-cloud chain, or the optional LTE path. Real staff access commissioning, patient grants/scopes, ongoing media and field acceptance remain.

## 9. Shared wire protocol and data integrity

### 9.1 Patient protocol v3 over Zigbee

The current v3 contract in `Module1_v2/ZIGBEE_PROTOCOL.md` and `Module0_v2/ZIGBEE_PROTOCOL.md` describes:

- 20-byte binary header `>2sBBIIHHI`: magic `IM`, version 3, compression flag, 32-bit transport session, sequence, fragment index/count and compressed CRC32.
- 115200 UART baud, maximum 84-byte RF payload per fragment, compressed message up to 64KiB, decoded JSON up to 256KiB, at most four incomplete assemblies, and 60-second assembly timeout.
- JSON event fields: `schema_version: 3`, `message_type`, `sender_id`, `session_id` matching the header, sequence and UUID `request_id`.
- Message families: directory pull (`patient_list_request/page`), directory push/ack (`patient_push/ack`), submit/ack (`patient_submit/submission_ack`), status polling (`submission_status_request/status`), history (`history_request/page`) and media manifest (`media_manifest_request/page`).
- A patient code such as `IMM-YYYYMMDD-DEVICE8-COUNTER` shown to the operator and used as `patient_id`/Firestore patient document ID, plus an internal UUID. Each submission has an immutable UUID, patient ID, session ID, original times and sensor/value metadata.
- `pending` ACK means the gateway stored the submission durably; `uploaded` is the cloud-complete state. The main unit polls receipts and retries the exact same ID and values.
- Original audio/media/image files are not sprayed over the tiny Zigbee payload path. Compact events/transcript text and metadata use the protocol; originals use the dedicated media inbox when implemented/configured.

### 9.2 Idempotency and time

A repeat message may be processed again to regenerate a lost ACK, but persistent stores must deduplicate by stable submission/event ID and reject changed payload under a reused ID. Original capture time—not upload time—determines freshness. Directory conflict/deletion semantics are critical; do not simplify into “last request wins.” Keep source events, derived events and their parent/source IDs explicitly linked.

The Pi Zero 2 W has no RTC. According to the 18 December work log, Module 0 reads cloud time from an HTTPS Date header and persists it; Module 1 serves it to the tab via `live.time`/`time` with a `cloud_synced` flag, and Module 2 aligns its local clock offset. Newly captured events use adjusted time; pending/released/acknowledged event rules preserve idempotent identity. Validate clock behavior across loss of gateway and restart.

## 10. Offline speech and AI roadmap

### 10.1 What actually exists: `Speech_Test_Phase3`

Standalone tester uses:

- AI4Bharat **IndicConformer 600M INT8 CTC** on CPU through ONNX Runtime 1.23.2.
- Sherpa-ONNX 2.0.1 for speaker/VAD pipeline, Pyannote segmentation 3.0 ONNX, CAMPPlus speaker embeddings, Silero VAD, uroman for Roman-letter display.
- Language support: **Hindi and Bengali only**, auto-choosing between these two according to its documented heuristic. Output can show Hindi/Hinglish or Bengali/Binglish. Romanization does not repair transcription errors.
- Speaker labels are anonymous `Speaker N` labels; no automatic claim that Speaker 1 is the patient or doctor. Overlapping, short, noisy or similar voices can be unclear.
- Audio for that tool is mono 16kHz 16-bit PCM in reference input files, with maximum 120s per WAV. Model uses a separate Pi virtual environment; installation needs internet but inference can be run offline.
- Actual Pi reference timing from 12 Nov: Hindi clip 22.68s, ASR 3.25s, diarization 5.37s, total processing 8.84s (RTF .390); Bengali clip 7.62s, ASR 0.95s, diarization 0.69s, total 1.72s (RTF .226); model startup 2.87s. These are reference-WAV benchmarks, not a guaranteed live throughput/accuracy promise.
- Validation notes report 21 regression tests, local inference without internet, microphone captures of 157,600 samples, and two-/four-speaker reference tests. Still needed: live people using the actual in-tab microphones, language/noise/accent/code-switching/overlap tests, thermal/CPU stability and user-reviewed language accuracy.

### 10.2 Module 1 integration state

On 16 December, `Module1_v2/module1_speech.py` gained a persistent job queue and isolated worker that invokes the tester in its own virtualenv. The worker preserves original audio, bounds WAV/job sizes, enforces timeouts/retries, cancels on discard/patient deletion and creates deterministic transcript event IDs linked to the audio event. A derived transcript carries language/model/timing/speaker labels and is released with source audio/Sync actions under draft/receipt semantics. Module 1 itself does not import ONNX/Sherpa runtime; it invokes a subprocess.

**Important status boundary:** Module 1 speech tests use a fake/model-free worker. The real model is not yet verified in the integrated flow from the physical tab microphones through Module 1 → Zigbee → Module 0 → Firestore → website. English is rejected/unsupported by the current model; English is still an explicit target.

### 10.3 Offline report understanding and LLM requirements

The master plan’s expanded target is:

1. Capture an explicitly consented conversation while the correct patient/session is open.
2. Transcribe locally; retain original audio and source timestamps, original script, conservative session-scoped speaker IDs and uncertainty. Do not infer identities/roles from diarization.
3. Capture previous prescriptions/lab reports/images; preserve the original image tied to patient/session/time, and distinguish camera capture from interpretation.
4. Run offline OCR/VLM on Module 1 Pi 5 to extract visible text/content and flag unreadable/uncertain fields. Keep visible evidence separate from model interpretation.
5. Check measured vitals, units, original timestamps, freshness and quality before including them in a patient summary. Keep optical HR and ECG-derived/candidate HR separate.
6. Run a small quantized offline **Qwen-family LLM** on the Pi 5 (exact variant/quantization not chosen/benchmarked in the project docs) to produce a concise, source-linked encounter summary and general next-step suggestions for clinician review.
7. Preserve model/version, prompt/schema where applicable, source references, language, review state, timestamps and uncertainty flags. Store and queue results locally; cloud upload is later and goes through Module 0.

The source calls all of VLM/OCR/LLM full integration **in progress or not started/planned**, not completed. It is not currently established that these models run on the Pi 5 with acceptable RAM, latency, heat, accuracy or safety. Do not report this feature as working just because a model candidate has been named.

## 11. AMAR Connect website and access model

The parent repo includes `AMAR-Connect/` as a separate repository/submodule; the site was deployed at **https://amar-connect.vercel.app/**, not merely the older legacy URL in embedded docs. Its architecture describes the following portals:

| Portal | Audience / status |
|---|---|
| **AMAR Clinical** | Clinicians/doctors: patient search and granted clinical records/history, transcripts, readings, media and authorized export. |
| **AMAR Centre** | Hospital/screening-centre operators: intake and assigned-site/device operational workflow. |
| **AMAR Command** | Super-admin account/site/device/access management and audited oversight. |
| **AMAR Public Health** | Public department entry/contact currently; departmental accounts/reporting are planned rather than complete. |

Website architecture says the app uses Firebase Authentication and server-side authorization for private records. Firestore/Storage rules are enabled; private patient images/reports are served only via authorized access. The project includes patient history and PDF/export contracts, visit records, readings, images, transcripts and care-event metadata. Production access has been tested with staging flows and retained patient records. However, full real-staff verification, patient authorization/grants and historical visit mappings must be verified before real clinical operations; implementation status calls the work implemented but not fully verified.

Website code and access updates must follow the site’s separate `AGENTS.md` and `docs/development.md`. Do not put patient names, credentials, Firebase service-account files, raw transcripts or real encounter images into the repo, screenshots or public tests.

## 12. User interface specification and screen flow

The primary reference is `docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md` (prepared 10 Dec and updated through 18 Dec). It is a touch-first operator application and not a generic Linux desktop dashboard. The page sequence is:

1. Startup/readiness screen with truthful main-unit/link state.
2. Home (`Start Screening`, `Patient Records`, local-save/pending-sync count, connection state and Settings gear).
3. Search/select existing patient or add new patient; on-screen keyboard and optional portrait.
4. Confirm patient and session, show consent/recording setup.
5. Encounter checklist and guided measurements.
6. Conversation/audio recording and transcript view/correction.
7. Medical documents/images/attachments, with camera permission and per-subject/document consent.
8. Encounter review.
9. Optional local AI summary/suggestions (target feature; not yet full implementation).
10. Save confirmation and separate sync states.
11. Patient records/history.
12. Device status/settings/diagnostics.

Current interface choices: 1024×600, 180° rotation, charcoal/white/teal, Manrope/Lucide bundled assets, 23 interface languages offline, RTL keyboard/input for relevant scripts, separate spoken-language selection, reduced/limited motion settings and protected exit route for technical staff. Native-speaker review of clinical translation is open. Do not equate UI localization support with speech recognition support.

The status bar should distinguish main unit, GPS, cloud status and station states; colours are not the only signal. The UI must clearly show saved locally, accepted by gateway and synced to cloud as different states. Data and in-progress form must survive Back, camera return, link loss and app restarts. Keep a visible audio-recording indicator, duration and stop control; never collect audio in background or without an active patient/session and consent/notice.

Recent UI screenshot references are under `artifacts/screenshots/module2/` with dated directories (10–18 Dec). Screens from WSL/Xvfb/fixture camera are useful layout evidence, not physical hardware acceptance. The December 18 registration/keyboard references in `docs/planning/ui/module2-tab/` are the latest design assets.

## 13. Hardware, packaging and BOM

### 13.1 Mechanical direction

The master plan specifies a portable toolbox/suitcase-style main case, with a lid-mounted solar panel oriented into daylight, Pi 5 main unit, main battery/power distribution, GPS, Zigbee and wired peripherals inside. The touchscreen Pi Zero 2 W is detachable; the ESP32 scale is a detachable lower station that is placed on the ground for measurement. Two magnetic pogo-pin mating pairs are used as charging docks, one for each detachable module. The station runtime target is eight hours. Case slots, tie-down/strain relief for cables, ECG leads, BP cuff/tubing and cleaning are design needs. The rough cardboard/prototyping-board layout is acceptable for the original prototype milestone; a final rugged case is a later product phase.

The target IP rating, seal/port design, impact/cleaning requirements, final material and production enclosure acceptance are **open**. CAD assets in `docs/hardware/cad/` include `MAIN CASE.stl`, `RING.stl` and `case3.gcode`; their presence is not proof that case is printed or water/dust tested.

### 13.2 Module 1 main case and power gaps

- Main pack described in historic BOM/master notes as Orange LiPo, possibly 3S or 4S, around 14V, 5200mAh and 40C in one old estimate—but **actual pack label/cell count/chemistry/capacity/protection are unconfirmed**. Do not use that description as design-final battery data.
- Requires protected, fused, switched power, pack-appropriate low-voltage cutoff/BMS, a matched charger, verified solar charge controller if solar charging remains in scope, two current-limited 5V dock feeds, and a Pi 5 supply capable of the required loaded 5.1V/5A-class delivery (the exact owned blue buck must be identified and tested).
- Pi 5 and USB Zigbee radio must operate on battery with both docks and radios active. The Pi’s wall adapter is test-only and does not prove battery acceptance.
- XL4015-style CC/CV buck/pump/valve branch and 12V actuators are present in historical BOM; the **current Module 1 headless service does not operate pump/valves**. Blood-pressure automation needs a validated interface/algorithm/safe actuation, not just a pressure sensor/pump.
- INA219 is assigned to the main pack; board label mentions 0–26V / up to 3.2A, but shunt/rating/real current adequacy must be verified.

### 13.3 Module 2 tab power and cabling

- Pi Zero 2 W, Waveshare 7-inch (model details to confirm) 1024×600 touch panel, mini-HDMI→HDMI IN, touch USB→OTG/USB data, camera CSI cable and two INMP441 microphones.
- One single-cell charger/protection arrangement (TP4056 candidate), MBR4045PT diode-selection path and MT3608-style boost converter are used in the proposed single-cell/docking design; exact protection/power path and voltage drop need measurement.
- Inventory indicates only one MT3608-style booster and it is allocated to Module 3; **Module 2 needs another suitable load-rated booster**. Do not assume a tiny MT3608 can maintain the full panel/Pi peak load at low cell voltage without testing.
- A flat single-cell 3000mAh tab battery was specified in a design note but is not present in inventory confirmation. A 21700 cell is available for a trial; cell size/holder/rated current and runtime need proper measurement. No battery telemetry on Module 2 currently.
- M2 sound/aiming circuits are as described above; do not energize the unverified laser. Confirm panel touch VBUS scheme so two separate sources do not feed each other.

### 13.4 Module 3 station power

- One PSSS POWER 21700 3.7V/4500mAh labelled cell is allocated in current inventory (confirm label, protection and continuous discharge capability), TP4056 module (protection variant unknown), one MT3608-style boost board, MBR4045PT and a two-contact dock.
- The case feeds regulated 5V and return to the detached station. Continuous reading during dock transition is a design goal but not accepted.
- Must verify booster 5.00V under maximum load/low cell, charger termination/current, protection trip, battery runtime, current, thermal state and backfeed. If stock charging circuit fails the acceptance test, use an appropriate protected 1S charging/power-path assembly.

### 13.5 Inventory and purchases

`docs/hardware/bom/Inventory.md` and `Inventory.xlsx` are the current allocation references (updated 10 Dec; INA219 reassigned 12 Dec). The Rana Electronics purchase register is 27 lines totaling **₹6,075**; recorded overall spend in the inventory narrative is **₹14,471**, but costs and allocations are dated estimates, not a verified manufacturing BOM. Separate historical/procurement totals must not be added together: a 17 Nov printed checklist is **₹11,408.40**; an editable workbook is **₹10,535.48**; a 16 Nov purchase-only estimate used different component choices. They are not interchangeable/current confirmed quotations.

Inventory highlights (verify all identification and ratings before buying/connecting):

- 2 Raspberry Pi 5 boards (M1 and M0); 1 Pi Zero 2 W (reported in use on another project in an inventory note); 1 ESP32 board; 2 XBee/Zigbee radios; 3× 64GB SD cards; one 7-inch touchscreen; one Pi Camera Module; 1 AD8232; Arduino Nano count pending; one ADS1115; one MAX30102; ECG electrode leads/pads.
- Four three-wire half-bridge load cells plus one spare; one HX711; one VL53L0X for M3. NEO-6M GPS. Two INMP441 microphones. GY-906 (likely MLX90614; exact variant not confirmed). HX710B-style pressure module (range/IC pending), 12V pump labelled “12V 555 high speed” (flow/current/pressure unknown), two 12V normally closed solenoids (coil current and orientation unknown), pressure tubing/cuff parts (ratings/interface unknown).
- 2× single-cell TP4056 modules, 2× labelled 21700 batteries (two units), 3× LM2596 converter modules, one MT3608-style board (assigned M3), one XL6009 (documented unsuitable to boost from a single cell if its minimum input exceeds 4.2V), one XL4015-style buck, 3× MBR4045PT, one INA219, one Hi-Link B0505S isolated DC/DC converter and one AMS1117-3.3 board; identification/ratings need actual board verification.
- One nominal 12V solar panel is listed but actual Voc/Vmp/current/power need label verification. Mains adapters/SMPS are bench equipment, not proof of portable power.
- Bare brass laser module on stock register is unidentified in wavelength, optical power and driver. Never connect until source/driver specs are confirmed.

Make sure any proposed BOM notes exact supplier SKU, package, rated input/output, continuous and transient current, connector and polarity, quantity, allocated stock and uncertainty. Do not infer a component’s actual rating from an unreadable board marking or a reseller title.

## 14. ECG, BP, safety and regulatory implications

### 14.1 ECG status

AMAR source/docs identify an AD8232 single-lead-like ECG front-end lineage, electrodes and an ADS1115 legacy path, plus a new isolated Nano serial sampler expected by the headless service (125Hz, 10-bit, 9600 baud, 8N1). The new hardware path and legacy code need to be reconciled physically and in the deployed config. Current filters/quality/rate logic are signal-processing/software behaviors, not a clinical calibration or diagnostic validation.

The supplied `ECG-Commercialization.txt` note states that the current chain should be considered heart-rate/rhythm-indication/screening only, not a diagnostic ECG. It specifically flags the older 0.5–35Hz bandpass, 125Hz sampling and 10-bit conversion, single lead, missing calibration to millivolts, and non-certified patient isolation. It recommends a pre-certified OEM ECG module or medical-grade analogue front end, full patient protection/isolation and external independent testing if diagnostic ECG commercialization is a goal. It also lists medical-software/risk/quality-system topics (IEC 60601-1, IEC 60601-1-2, IEC 60601-2-25, IEC 62304, ISO 14971, ISO 13485 and CDSCO path in India). Treat that note as engineering guidance requiring regulatory expert verification, not legal clearance.

**Do not describe AMAR as a diagnostic ECG or hospital 12-lead ECG** based on the present prototype. A single-lead/AD8232 prototype cannot be turned into a diagnostic device by software alone. Human-connected electrical design must be reviewed for patient leakage, protection, defibrillation/ESD exposure as applicable, isolation of power and signal paths and all ground connections. A battery or one optocoupler alone is not automatically a certified patient barrier. Do not perform human validation on an unevaluated electrical path.

### 14.2 Blood pressure

The repository contains prototype parts for pressure, pump and solenoid/cuff paths, but the pressure component is identified only as HX710B-style and its range/markings remain unclear. Pressure sensing alone does not calculate validated systolic/diastolic BP. A digital BP donor also cannot be assumed to expose a UART or suitable GPIO-safe interface. Need a chosen interface/method, full pneumatic/power schematic, rated cuff/tubing/relief, known-safe pressures, calibration/reference device, oscillometric processing or supported validated monitor, and human-factors acceptance. Module 2 correctly marks the BP card unavailable until the cuff interface is validated.

### 14.3 Medical product/clinical readiness

The project is currently a prototype/data-collection and decision-support system. The master explicitly prohibits diagnosis/prescriptions/“healthy” certification from AI output and requires clinical adviser review and defined escalation. Before any human/field deployment, resolve and document intended medical claims, user population, measurement calibration/reference studies, risk analysis, software lifecycle/testing, EMC/electrical safety, privacy/consent/data-retention and region-specific regulatory classification/licensing. The ECG note identifies India CDSCO and common standards as topics to discuss with a qualified medical-device regulatory consultant; this dossier does not make a licensing determination.

## 15. Dual connectivity / LTE target architecture (adopted 29 December 2026; GSM/LTE deferred)

`docs/planning/AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md`, prepared 16 December and adopted as the target architecture on 29 December, defines:

- Two direct alternative Module 1 → Module 0 transports: existing Zigbee (enabled today) or future GSM/LTE with WireGuard (designed now, disabled by configuration because the modem is not available); **no third application-level cloud relay**.
- Both transports must enter one Module 0 validation, durable-write, deduplication, ACK and cloud-sync path. Stable event IDs (`request_id`) and the current data schema must be preserved across failover. Module 1 retries via `TransportManager` after failures or unacknowledged attempts using the same event identity.
- Module 1 continues to work offline when neither link is available. Status distinguishes transport reachability, gateway acceptance and cloud sync; signal bars do not mean cloud sync.
- Module 0 must be reachable through an explicitly configured public IPv4 port-forward or globally reachable IPv6; the LTE SIM at Module 1 can be behind CGNAT because it initiates the outbound tunnel. If network admin cannot provide direct reachability, the no-relay path is blocked—do not silently substitute a hosted relay.
- Use a USB modem/carrier first, after exact Indian LTE bands/SKU/antenna/Linux driver/peak current/power-path are verified. Do not assume SIM7600 variants are interchangeable. Current Pi 5 supply/battery and XBee/USB coexistence must be qualified at the same time.
- Configure WireGuard addresses and keys privately. Keep gateway services inside the tunnel.
- Phases in the plan: identify live topology/services/power first; prove M0 external reachability; select/test modem/SIM under load; establish WireGuard; implement a minimal authenticated IP handler reusing the M0 store; add M1 transport coordination; test big files/two-way directory; perform field acceptance/rollback.

**Local implementation status (29 December 2026):** `Module1_v2/transport.py` adds `ZigbeeTransport` (priority 1, enabled) and disabled-by-default `DirectIpTransport` (priority 2) behind a priority/cooldown/fallback manager; `Module0_v2/gateway_api.py` adds the disabled-by-default authenticated direct-IP API feeding the same `PatientGateway.accept` path; Module 1 persists the prototype field-unit `device_id` (`AMAR-M1-PROTO-001`) in SQLite and propagates it through patients, readings and Firestore. WSL local tests pass with synthetic data. **Not started / planned:** Module 0 public reachability, LTE modem/SIM/power bench, WireGuard tunnel, media over the tunnel, Pi deployment and field failover acceptance. The direct-IP path stays disabled until those phases complete.

## 16. Verified evidence, implementation state and open work

### 16.1 Snapshot as of 19 December 2026, with 29 December dual-connectivity update

The implementation status document was updated 17 December (and 29 December for the dual-connectivity/prototype device-ID work); the development log has entries through 18 December and 29 December. The table below reconciles those docs and the component guides. Where source docs disagree or a status lacks field evidence, this table keeps the uncertainty explicit.

| Workstream | Current evidence | Status / next acceptance |
|---|---|---|
| Module 0 Zigbee gateway | Actual Pi service started and ran; XBee pair `AI=0`, bidirectional probe/pong; directory create/edit/delete tombstones propagated across Module 1/restart; Firestore profile edits/deletion round-trip; on 17 Dec cloud sync reports 12 profiles, `directory_seq=26`, one tombstone, zero unsaved records. | **Implemented but not fully verified.** Full camp outage/power/restart and real record/media field tests remain. |
| Module 1 patient store/outbox | v3 tests for durable drafts, fixed records, retries/ACK/CRC/replay, immutable captures, queue limits, restart/outage; headless service deployed/restarted; new fixes for auto-recorder exceptions and station TCP half-open clients. | **Implemented but not fully verified.** Complete physical sensor quality acceptance, battery-only run, safe ECG cutover, sustained soak and end-to-end field acceptance remain. |
| Module 2 UI/kiosk | Actual 1024×600 kiosk/touch trial 11 Dec; offline UI language selection/rendering; screenshot/GTK tests. New camera/settings/form/keyboard design added 17–18 Dec; OV5647 detector and still/preview capture tested 17 Dec. | **Implemented but not fully verified.** Physical post-release touch/camera flow, reconnect after reported Wi-Fi loss/power cycle, sensor integration, full encounter and cloud round-trip still need proof. Fixture/Xvfb render is not physical evidence. |
| Module 3 station | Raw USB counts/distance and early BLE reconnect evidence; current firmware is Wi-Fi/TCP; status/log notes M1 station TCP became established. | **In progress / not fully verified.** Calibrated weight not available (193g test failed), mount incomplete, height reference incomplete, battery/docking/runtime/field identity not accepted. |
| ECG | Legacy front end and new serial sampler described, signal-processing tests exist. | **Not accepted as diagnostic ECG.** Hardware wiring, actual calibration, isolated serial, patient electrical safety, simulator/reference validation remain open. Do not claim a hospital-quality ECG. |
| BP | Pressure module/pump/valves identified in inventory only; tab disables BP until valid cuff interface. | **Not started / not accepted.** Need selected method/interface, safely reviewed pneumatic/electrical design and validation against reference. |
| Standalone speech | IndicConformer Hindi/Bengali + Sherpa diarization/VAD, local/no-network inference evidence; 21 tests; Pi microphone bench; reference processing times. | **Implemented but not fully verified.** Native-user/noise/accent/overlap quality and sustained workload remain. Hindi/Bengali only. |
| Patient-linked speech | M1 background queue added 16 Dec, uses separate existing speech environment, model-free fake worker tests and persistence/retry/cancellation. | **Implemented but not fully verified.** Real worker/model, two physical M2 microphones, correct patient/session events through M1→M0→Firestore→website, English still missing. |
| Offline report VLM/OCR + Qwen summary | Product spec, architecture, UI planning and acceptance checklist exist. | **In progress / not started for integrated acceptance.** No proof of target Pi 5 memory/thermal/latency/accuracy, source grounding or clinician review acceptance. |
| Original image path | Real OV5647 still/preview on tab; SFTP 20KB upload/download hash match; code queues cloud images. | **Implemented in parts, not end-to-end verified.** Physical image capture associated to patient/session → gateway SFTP inbox → Firebase Storage → authorized website remains. |
| M2 buzzer / laser | One beep on buzzer hardware; software cues implemented locally. | **Partial.** Cue vocabulary/PWM/acoustic distinction/mic bleed unresolved; laser circuit not built or verified. |
| Battery/docks/solar/rugged case | Wiring/BOM/CAD and prototype arrangement documented. | **In progress.** Actual battery/panel label, BMS/cutoff/fuse/charge path, Pi supply, tab booster, loaded docks, hours/runtime, thermal, mechanical/IP testing remain. |
| AMAR Connect | Production site exists, Firebase auth/rules, server authorization, site pages, patient history/images/PDF work; hosted staging flows tested. | **Implemented but not fully verified.** Real staff/access-grant configuration, patient-history/site mapping, device commissioning, real-media chain and field acceptance remain. |
| Dual-connectivity target / LTE direct tunnel | Architecture adopted 29 Dec; local Module 1 transport manager (Zigbee enabled priority 1, direct IP disabled priority 2), disabled-by-default Module 0 authenticated direct-IP API on the same acceptance path, persistent prototype `device_id`, and local synthetic WSL tests (Module 1 85 tests / 3 skips, Module 0 27 tests). | **Implemented but not fully verified** for local software; **Not started / planned** for GSM/LTE modem/SIM/power, WireGuard, Module 0 public reachability, media-over-tunnel, Pi sync and field acceptance. |
| Patent search / ownership | Dated briefs and keywords are present. | **Research artifact only.** Not a clearance opinion; historical disclosure/filing/inventorship uncertainty remains. |

### 16.2 Next engineering priorities in practical order

1. **Freeze interface truth:** review actual deployed `module1_config.json`, `zigbee_config.json`, Module0 receiver config/systemd, Module3 firmware and TCP packet format; settle BLE-vs-Wi-Fi drift in docs/tests/status.
2. **Finish the physical Module 3 mount/calibration:** known empty tare, correct known calibration mass, repeatable second mass/corners/loading/unloading, height ruler target, stale/invalid status tests; then test battery/dock/runtime. Do not feed “calibrated” weight/height to the LLM before it is valid.
3. **Power and wiring review:** identify actual M1 pack, charger and converter labels; fuse/protection/cutoff, Pi 5 5.1V/5A-class rail, M2 and M3 loaded rails, cell protection, dock backfeed/charge behavior, thermal/current. Replace unverified parts rather than infer their ratings.
4. **ECG electrical/measurement gate:** reconcile AD8232/ADS1115/Arduino Nano interface; verify reference mV calibration and isolated signal path with simulator/appropriate bench validation. Keep diagnostic claim off the table unless a medical-grade path is developed and externally assessed.
5. **Physical Module 2 recovery round-trip:** cold boot, connect local AP, complete real touch-screen patient registration/edit, camera permission/consent/image capture, audio capture, disconnect/reconnect, restart app/Pi, preserve event identity/time, save/send/gateway/cloud status.
6. **Integrated speech validation:** first test actual stereo tab audio and local offline worker with real IndicConformer; then confirm source audio and derived transcript IDs/timing/speakers through durable M1 outbox → Zigbee gateway → Firestore/website. Log Hindi/Bengali separately; add English model only after benchmark/model/license/weight/thermal selection.
7. **Image original end-to-end chain:** use a synthetic patient first; verify image metadata, consent, patient/session ID, original file hash, SFTP interruption recovery, Firebase Storage object, authorization and website view. Verify cloud staff images also sync back via the documented manifest/inbox if required.
8. **Website security/operational gates:** check actual staff accounts/grants/sites, authorization of clinical pages/images/PDF, audit and revocation, then complete field device commissioning. Keep fictional staging data separate from real patient records.
9. **Offline VLM/Qwen vertical slice:** only after speech/media/vitals have stable contracts, benchmark the smallest fit model on the Pi 5; store exact model versions, test cases, source-linked outputs, uncertainty and no-hallucination checks, clinical review and output language. Do not make vital recording dependent on model completion.
10. **Full offline field simulation:** no internet, radio loss, gateway loss, Pi restart, storage full, source-media checksum error, clock correction, invalid/poor sensor signal, patient switch, retry/ACK loss, low battery/dock, microphone noise/overlap, screen/kiosk recovery, and authorized cloud sync. Keep a dated evidence log and list failures.
11. **Only then finalize commercial/prototype claims:** verify enclosure ingress/impact, cleaning and transport, power runtime, measurement performance, clinical review, intended claims and applicable regulatory/quality-system needs.

These are a recommended order based on the current project’s own open blockers; they do not replace the owner’s explicit prioritization or the master’s acceptance tests.

## 17. Open decisions and known project contradictions

Keep these visible until they are resolved by actual evidence and a dated log entry:

1. **Module 3 protocol drift:** legacy architecture/M1 docs say BLE, current `Module3_Scale/README.md` says Wi-Fi/TCP and retired BLE, newer status says TCP was established. Update interfaces to one verified current contract after testing target hardware.
2. **ECG implementation drift:** legacy code mentions AD8232→ADS1115; headless service expects Nano serial frames. Confirm which signals/boards/pins are physically connected on the deployed Pi and how the isolation barrier is implemented. Don’t mix pin maps from different revisions.
3. **Patient electrical safety and medical claim:** no approved diagnostic-grade ECG/isolation evidence shown; current material supports prototype/screening only.
4. **BP route:** HX710B-like pressure module versus consumer BP donor interface not selected, and pressure alone is not systolic/diastolic BP.
5. **Module 2 battery:** flat 1S/3000mAh target not confirmed in stock; one MT3608 belongs to M3; an additional tab booster and load-qualified battery power are outstanding.
6. **Main pack/solar:** 3S-versus-4S, battery condition/protection/charger, panel ratings/solar controller and low-voltage cutoff are not final; historic inventory is an identification lead, not verified electrical spec.
7. **Surface temperature interpretation:** MLX90614/GY-906 is surface/IR temperature. UI displays Fahrenheit; stored value Celsius. Do not call it a clinical core-body temperature without validation.
8. **Speech scope:** Hindi/Bengali are the installed transcription languages; English and broad Indian dialect/accents remain project requirements, not current verified features.
9. **Speaker labels:** anonymous, session-scoped similarity labels, not authenticated person identities.
10. **Offline VLM/LLM:** selected Qwen variant/quantization and vision model, RAM/CPU/thermal/latency, clinical factuality and multilingual generation are not accepted.
11. **Original images:** camera works in isolation, SFTP file test passed separately; complete camera-to-authorized-website path remains unverified.
12. **Power/runtime/IP rating:** final battery, docks, eight-hour scale target, main/tablet runtime, solar integration, rugged/IP enclosure tests not complete.
13. **LTE/direct IP:** adopted target architecture but deferred and disabled by default; Module 0 public reachability, WireGuard setup and exact modem/network power must be proven first.
14. **Patient access and consent:** website architecture and grant features exist, but real staff verification, historical visit/site mapping, retention/recovery and on-site authorization need commissioning.
15. **Patent ownership/disclosure history:** earlier 2025 report’s disclosure/publication/filed date and legal inventorship/ownership are unknown. Do not claim novelty or legal clearance from the dated keyword search.

## 18. Data privacy, safety and operational rules

- Do not commit secrets, local patient data, runtime databases, production exports, recordings or non-approved screenshots. Use fictional/synthetic patients in new testing until privacy access controls are confirmed.
- Consent/notice is required before conversation recording and appropriate images. The UI must show visible recording state and stop action, never capture silently in background, and preserve the original file and its identity.
- Keep logs to event IDs, component state, timing and reason codes; avoid raw transcript/audio/patient payloads, keys, passwords, Firebase credentials, SIM PIN or private tokens.
- Use protected filesystem permissions on local databases/media/config; establish data retention, secure deletion, backup and lost-device handling before production use.
- Every model-generated text should store model/version, generation time, language, prompt/schema version if used, source IDs, uncertainty and review status. Original source transcript/report/image data remains available to the authorized reviewer.
- Distinguish “Unavailable”, “Invalid”, “Stale”, “Poor quality”, “Skipped”, “Saved locally”, “Accepted by gateway” and “Synced to cloud”. Never show a green connected state solely because one network link works.
- Use human review and clinically approved escalation policy for urgent or potentially dangerous findings. Do not present AI suggestions as diagnoses, orders or prescriptions.
- Do not carry out patient-connected tests until the electrical path is reviewed and isolated appropriately; do not infer that an optocoupler/battery alone makes it safe.

## 19. Development log and source-preservation discipline

`docs/development/development.md` is an append-only engineering and decision log. Entries provide what changed, why, actual validation command/target/results/evidence, known gaps/risks and rollback/recovery. Recent December history includes source sync and service restarts, camera migration from ESP32-CAM to OV5647, UI/keyboard/settings revisions, Module 3 TCP station work, M1/M0 fixes and clock/image synchronization.

When making a future code change:

1. Establish exact current branch/commit and whether the component source matches the deployed target (`source-sha256.json`).
2. Read the component contract and tests; capture a safe version/config/database backup before device changes.
3. Make the narrow change in the correct component; do not repurpose legacy path or delete historical artifacts for convenience.
4. Add/adjust tests and run the exact component check plus workspace check.
5. If deploying, say which device, service, source count/hashes, restart and physical observations were verified. “Local test passed” is not “verified on Pi.”
6. Append an honest log entry in the same change/commit; never invent historical time or results.
7. Keep secrets and patient data out of the log.

## 20. Project provenance and patent research

The master plan notes a 13 February 2025 progress report under DSIR/PRISM/336/2023 and says Dr. Ayan Chakraborty (then Associate Professor at Techno International New Town, Kolkata) is identified as innovator on its cover. The current owner describes inheriting an unfinished project and restructuring/upgrading it. That is a project-history statement, **not** a determination of ownership, inventorship or legal rights.

`docs/research/patents/` contains the India patent-search brief (20 Nov 2026), principal’s search note and PDF print, and a December 2026 keyword expansion. The repository’s own notes say earlier disclosure/presentation and filing history are unknown, Indian public search access was CAPTCHA-limited, and those documents are not a fresh comprehensive claim search or a legal opinion. Obtain dated publication/confidentiality/filing records from the relevant originator/institution before drawing novelty/priority conclusions. Generic portability, multilingual UI and existing named models should not be advertised as independently novel based solely on the project narrative.

## 21. Document inventory under `docs/`

The following 60 tracked `docs/` entries were inventoried. The most important text specifications are summarized in the body of this dossier; consult the originals for authoritative details/diagrams and the binary assets for exact part numbers, wiring layouts, values and screens.

### Top-level index / architecture

- `docs/README.md`
- `docs/architecture/README.md`
- `docs/architecture/HARDWARE_INTERFACES.md`
- `docs/architecture/AMAR v2 Patient Monitoring Architecture.png`
- `docs/architecture/V2 architecture.jpeg`

### Planning specifications

- `docs/planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md`
- `docs/planning/IMPLEMENTATION_STATUS.md`
- `docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md`
- `docs/planning/AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md`
- `docs/planning/AMAR_WEBSITE_ARCHITECTURE.md`
- `docs/planning/MODULE2_TAB_AUDIBLE_FEEDBACK_PLAN.md`

### UI and brand references

- `docs/planning/ui/README.md`
- `docs/planning/ui/brand/amar-app-icon.png`
- `docs/planning/ui/brand/amar-lockup-ecg.png`
- `docs/planning/ui/brand/amar-wordmark.png`
- `docs/planning/ui/module2-tab/AMAR Add New Patient Keyboard Screen.png`
- `docs/planning/ui/module2-tab/AMAR Field Unit System Settings.png`
- `docs/planning/ui/module2-tab/Modern AMAR General Settings Interface.png`
- `docs/planning/ui/module2-tab/camera-permission.png`
- `docs/planning/ui/module2-tab/hardware-diagnostics.png`
- `docs/planning/ui/module2-tab/kiosk-dashboard.png`
- `docs/planning/ui/module2-tab/loading-screen.png`
- `docs/planning/ui/module2-tab/registration-camera-interface.png`

### Hardware, wiring, BOM and CAD

- `docs/hardware/README.md`
- `docs/hardware/MODULE1_MAIN_WIRING.md`
- `docs/hardware/MODULE2_TAB_WIRING.md`
- `docs/hardware/MODULE3_SCALE_WIRING.md`
- `docs/hardware/MODULE-1_WIRING_GUIDE.pdf`
- `docs/hardware/MODULE-2_WIRING_GUIDE.pdf`
- `docs/hardware/MODULE_WIRING_GUIDE.pdf`
- `docs/hardware/figures/pi5-module1-header.png`
- `docs/hardware/bom/Inventory.md`
- `docs/hardware/bom/Inventory.xlsx`
- `docs/hardware/bom/README.md`
- `docs/hardware/bom/Immortals_Purchase_BOM.xlsx`
- `docs/hardware/bom/Immortals_Purchase_BOM_Print.pdf`
- `docs/hardware/bom/Immortals_Rana_Electronics_Purchase_Register_UPDATED.md`
- `docs/hardware/bom/Immortals_Rana_Electronics_Purchase_Register_UPDATED.xlsx`
- `docs/hardware/bom/history/Immortals_Prototype_BOM_2026-11-16.xlsx`
- `docs/hardware/bom/history/Immortals_Purchase_Only_BOM_Dec15_2026-11-16.xlsx`
- `docs/hardware/cad/MAIN CASE.stl`
- `docs/hardware/cad/RING.stl`
- `docs/hardware/cad/case3.gcode`

### Development structure and move history

- `docs/development/PROJECT_STRUCTURE.md`
- `docs/development/REPOSITORY_MAP.md`
- `docs/development/development.md`
- `docs/development/organization/2026-11-17-moves.json`
- `docs/development/organization/2026-11-20-legacy-report-move.json`
- `docs/development/organization/2026-12-09-moves.json`
- `docs/development/organization/2026-12-10-dashboard-move.md`
- `docs/development/organization/2026-12-16-module-root-renames.json`
- `docs/development/organization/2026-12-16-module2-ui-additional-moves.json`
- `docs/development/organization/2026-12-16-moves.json`
- `docs/development/organization/2026-12-16-ui-brand-moves.json`
- `docs/development/organization/2026-12-17-esp32-camera-archive.json`

### Patent/research records

- `docs/research/patents/README.md`
- `docs/research/patents/IMMORTALS_PATENT_SEARCH_BRIEF_INDIA_2026-11-20.docx`
- `docs/research/patents/IMMORTALS_PATENT_SEARCH_NOTE_2026-11-20.pdf`
- `docs/research/patents/IMMORTALS_PATENT_SEARCH_NOTE_FOR_PRINCIPAL_2026-11-20.docx`
- `docs/research/patents/IMMORTALS_Patent_Search_Keyword_Expansion_Dec_2026.docx`

The image/PDF/workbook/CAD assets are original design or evidence artifacts; the Markdown specs and dated log describe when each was current, and not every binary format is text-searchable. For detailed pin-by-pin work, open the current wiring guide and directly inspect the actual board labels rather than relying on this high-level summary.

## 22. Handoff prompt for the next chat

Paste this paragraph into your next conversation after attaching this dossier:

> You are helping me with the AMAR — Automated Medical Assessment & Recording project. Read `AMAR_PROJECT_DOSSIER.md` first and treat it as consolidated context, but verify exact code/interfaces against the current public repository before making changes. The official repo is https://github.com/tirthankardgen-cell/AMAR. Module 1 is the Raspberry Pi 5 main unit; Module 2 is the Pi Zero 2 W touchscreen tab; Module 3 is the ESP32 weight/height station; Module 0 is the separate gateway and the only device-side Firebase client. The current architecture is offline-first and relies on SQLite/outboxes, Zigbee v3, local Wi-Fi/TLS plus Bluetooth control between Module 2 and Module 1, and the latest Module 3 source uses Wi-Fi/TCP despite stale BLE references elsewhere. English speech, integrated offline VLM/Qwen summaries, calibrated weight/height, BP, battery/runtime/docking and diagnostic ECG/medical-safety acceptance are not complete. Follow `AGENTS.md`, the master plan, `IMPLEMENTATION_STATUS.md`, component docs and the append-only `docs/development/development.md`. Preserve patient/session/event IDs, source media/timestamps/quality, use exact current source rather than guesses, run actual tests, and do not claim hardware or clinical acceptance without evidence. My specific next task is: [describe the task here].

---

## Final note

This file is intended to let a new chat understand AMAR’s overall system quickly, while pointing to the exact source of truth for every subsystem. If source code, live hardware, a newer dated status, or the owner’s current direction contradicts this summary, investigate the contradiction and update the dossier with evidence instead of treating this file as immutable truth.

## 23. Coverage note and what the dossier intentionally does not claim

The repository tree was inspected across the parent project and its module roots, and the 60 tracked paths inside `docs/` were inventoried. The primary Markdown specifications, including the master plan, dated status index, hardware interface contract, all three module wiring guides, website architecture, UI workflow, dual-connectivity plan, inventory/BOM notes, repository map/structure, and the append-only development log’s current entries were read as the basis of this summary. The repository also contains binary PDFs, Word documents, spreadsheets, images, CAD, firmware, source code and test suites that remain the canonical detailed artifacts for their specific task; this dossier does not claim that a prose handoff can replace direct review of every pin, workbook formula, patent reference, CAD geometry or every source-code line.

For a new code change, inspect the precise file and tests first. For a physical build, inspect the current wiring diagram, component labels, connector pinouts, source revision and actual board before powering the circuit. For commercial/regulatory claims, obtain current professional and laboratory review. This coverage note exists to make the scope of the handoff explicit, not to weaken the value of the consolidated technical map.
