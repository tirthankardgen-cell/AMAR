# v2 delivery verification â€” 12 November 2026

- Sender and receiver source files are SHA-256 verified against their respective
  Pi v2 folders. Original folders/releases and pre-update archives remain saved.
- The new sender desktop startup and receiver systemd service are running.
- Thirteen cross-role tests pass: durable drafts, automatic complete/stable
  readiness, Record Again cancellation, Sync All patient association, ID counters
  after restart, fragmentation/CRC and replay ACKs, queue capacity, immutable
  captures, cloud outage recovery, stale restart restoration and receipt ordering.
- Two real patient recordings reached the gateway over Zigbee and were uploaded
  to Firestore. The sender received uploaded acknowledgements and has no pending
  or rejected captures at the final check. Patient ID matches the sender,
  Firestore document key and website (`IMM-20261112-408DF0F0-00001`).
- A temporary cloud integration check verified idempotent history, null handling
  and protection of newer latest captures against old uploads. Test cloud records
  were removed afterwards. The earlier pending upload recovered after gateway
  restart without losing the original recording.
- Actual screen captures verify organized controls, corrected fullscreen sizing,
  rounded popup corners, shadow/blur and the final bolder headings. Independent
  sensor acquisition continued with zero FIFO overflows in the final snapshot.
- Complete automatic readiness was checked with controlled sensor fixtures;
  actual missing/unstable finger/electrode signals remain labelled and keep
  automatic recording waiting. Record Available supports an explicit partial check.
- Website checks/build passed and production deployment is ready at
  `https://immortals-dashboard.vercel.app` with saved-capture display semantics.

Evidence: laptop `output/patient-v2-home-final.png`,
`output/patient-v2-rounded-popup-final.png`, `.work/patient-upgrade-backups.json`,
`.work/patient-id-reconciliation.json`, and each role's `source-sha256.json`.

Firebase credentials are on the gateway only. The sender app has no Firebase
library import, credential or internet upload path; gateway statuses arrive over
Zigbee. Runtime databases and platform environments are excluded from source sync.

## Module 0 gateway and two-way directory sync â€” 15 December 2026

- The gateway now runs on the Module 0 Raspberry Pi 5 (`module0.local`,
  `192.168.137.202`, user `module0`) from
  `/home/module0/Desktop/Immortals_Receiver_v2`. `sync.py --push` copied 14 source
  files with SHA-256 verification, `immortals-receiver-v2.service` is enabled and
  active, and the dashboard answers on port 8080. The on-device suite passed 15
  tests, exit 0.
- The Zigbee pair was re-identified after a radio swap: Module 1
  `0013A200408DF0F0`, gateway `0013A200408DF0CE`, both `AI=0` on PAN `0c001bee`,
  with a `PROBE â†’ PONG` round trip in both directions.
- The live directory round trip ran over those radios. A patient registered on the
  gateway appeared in Module 1 `patients` and `m1_directory`; a gateway correction
  (`Sync Probe` â†’ `Sync Probe Corrected`, age 42, revision 1) replaced the view on
  Module 1 while the stored registration copy stayed unchanged; deleting the
  patient on the gateway removed both of Module 1's rows, closed its directory
  presence and left tombstone revision 2, and the patient stayed gone after a
  further restart. The gateway queued one Firestore deletion for that tombstone.
  Each step was observed immediately after the Module 1 restart that triggers a
  pull, and `directory_cursor` advanced 13 â†’ 14 â†’ 15.
- The SFTP original path was provisioned and tested. A 20 kB upload through
  `Media.send_original` and a fetch through `Media.fetch_original` matched by
  SHA-256, and the gateway service user can write the inbox.
- The Firebase service-account file was installed at
  `/home/module0/.config/immortals/gateway-service-account.json` (mode 0600, project
  `immortals-3`), with `/home/module0/.config/immortals/firebase.json` pointing at it.
  The gateway then reported `Connected to Firebase`. A live cloud round trip ran:
  a probe registration reached Firestore; a staff edit written to `profile_edits`
  (name `Cloud Probe` to `Cloud Probe Edited`) was adopted by the gateway and
  appeared in Module 1's directory while its registered copy kept the original name;
  deleting the Firestore document as the console does left a gateway tombstone and
  removed the patient from Module 1 (directory and base rows, tombstone revision 2);
  and a gateway-side deletion removed its Firestore document and its Module 1 copy.
  Every probe row and tombstone was removed afterwards; both Pis and Firestore end
  with the 12 real patients.
- Two staff corrections previously missed by a cursor regression (TIRTHA to
  Tirthankar Dasgupta, Partha to Partha Pratim Chakrabarty) were re-delivered after
  the change-sequence fix and now show in the Module 1 directory.
- Module 1 now asks for `history_request` with `latest` and keeps one newest cloud
  history row per patient; the gateway answers with a single record and `more=false`.
- No camera has produced an original yet, so the camera-to-cloud image chain remains
  a field check.

## Dual-connectivity direct-IP API and device ID — 29 December 2026

- Local WSL Ubuntu tests with synthetic data only: `~/amar-wsl-venv/bin/python -m
  unittest discover -s tests` in `Module0_v2` passed 27 tests, including the new
  `tests/test_gateway_api.py` (API disabled by default, bearer-token auth on
  health and message endpoints, sender allowlist and `device_id` mismatch
  rejection, localhost DirectIpTransport round-trip, duplicate `request_id`
  idempotency and `device_id` persistence on patient, pending record and
  reading). Existing gateway sync tests passed after the expected patient merge
  assertion included the intentional `device_id` backfill.
- `receiver_config.json` keeps `gateway_api.enabled: false` with
  `bind_host: "10.88.0.1"`, port `8788` and a placeholder
  `token_file: "/etc/amar/gateway-token"`. No TLS certificate, token file,
  WireGuard tunnel, public reachability, real GSM/LTE traffic, Pi source sync or
  cloud/Firebase upload was tested. `source-sha256.json` was not changed.

## Optional blue OLED status display and touch/button input - 30 December 2026

- Local Windows Python 3.11 validation with synthetic gateway snapshots and fake
  I2C/GPIO hardware: `python -B -m unittest discover -s tests -p "test_*.py"` in
  `Module0_v2` passed 59 tests, including the new `tests/test_gateway_display.py`
  (disabled-by-default config and validation, six pages with one hero status and
  two tiles each, no patient names, truncated long text, eased slide transitions,
  animation frames and static mode, SSD1306 init/full/partial region writes,
  touch/button debounce and press edges, worker page cycling, transitions,
  missing-hardware retry and I2C/snapshot failure recovery).
- `gateway_display.py` adds the optional 128 x 64 SSD1306 worker (blue panel; the
  framebuffer is 1-bit so blue is the panel emission). It renders six calm,
  icon-led pages, plays smooth eased slide transitions and subtle icon/activity
  motion on an independent daemon thread, and writes only changed I2C columns
  between transitions. Missing `smbus2`/`lgpio`, an absent OLED, GPIO claim
  failure or a failed write logs a warning and retries (10 s after init failure,
  2 s after worker error) while radio, storage, cloud upload and the LAN
  dashboard continue. `main.py` validates `display` config and starts/stops the
  worker; `receiver_config.json` keeps `display.enabled: false` with a TTP223
  input on GPIO17 and `animation: true`; `requirements.txt` adds `smbus2==0.4.2`.
- Rendered previews generated from the real framebuffer with synthetic data are
  saved in [the 30 December gallery](../artifacts/screenshots/module0/2026-12-30/README.md)
  (six page PNGs, contact sheet and an animated loop GIF).
- **Not hardware verified:** no 0.96-inch blue SSD1306 OLED, TTP223 module or
  panel push button is in recorded stock; no Pi I2C bus scan, GPIO touch/button
  check, contrast/address check, bus-speed check, fitted circuit, source sync or
  `source-sha256.json` update was performed. `lgpio` comes from Raspberry Pi OS
  `python3-lgpio` and was only faked in tests. Pi/display/touch acceptance stays
  **Not started / planned**.

## OLED HOME screen and device-only vitals refinement - 30 December 2026

- Local Windows Python 3.11 validation with synthetic gateway snapshots, fake
  I2C/GPIO hardware and a temporary fake Linux procfs/sysfs tree:
  `python -B -m unittest discover -s tests -p "test_*.py"` in `Module0_v2`
  passed **65 tests** in 5.598 s. The updated `tests/test_gateway_display.py`
  covers seven pages, the HOME 12-hour clock/date (including 12:xx AM/PM and
  11:59 PM edges), LIVE/ONLINE/LISTEN/Ethernet-speed statuses, constant HOME
  data-flow animation vs. static `animation: false`, the DEVICE page's gateway
  CPU/RAM/board-temperature/network-rate values and malformed values, fake
  `/sys/class/thermal`, `/proc/stat`, `/proc/meminfo` and `/sys/class/net`
  sampling with CPU/network deltas and missing-file fallbacks, and asserts that
  adding patient names, patient sensor snapshots or changing patient sensor
  vitals never alters any page. `tests/test_gateway_sync.py` also checks
  `PatientGateway.status()['device_count']` counts distinct non-empty device IDs
  among cached patients.
- `gateway_display.py` now renders HOME first (date, 12-hour AM/PM time,
  LIVE/ONLINE/LISTEN/Ethernet status and continuously animated data packets),
  shows device and patient counts on GATEWAY, replaces the old patient VITALS
  page with a DEVICE page reading only the gateway's own board/CPU/RAM/network
  stats via `SystemStats`, removes all patient sensor rendering, and expands the
  header page indicator to seven dots. `patient_gateway.py` adds `device_count`
  to `status()` (and therefore the gateway snapshot `cloud` block) using
  distinct non-empty `device_id` values. Config defaults, pins, 50 ms debounce,
  disabled-by-default display and error retry behaviour are unchanged.
- Regenerated seven page PNGs (`01-home` through `07-system`), `all-pages.png`
  and `preview-loop.gif` (70 frames) in the 30 December gallery from the real
  framebuffer with synthetic fixture data (30 December 2026 02:12 PM local,
  3 devices, 12 patients, 48.2 C board, 23% CPU, 46% RAM, 1000 Mbps Ethernet).
  Deleted the obsolete six-page patient-vitals preview files.
- **Not hardware verified:** no 0.96-inch blue SSD1306 OLED, TTP223 module or
  panel push button is in recorded stock; no Pi I2C/GPIO check, real Pi
  thermal/procfs/sysfs sample, board temperature/CPU/RAM/network-rate comparison
  against the Pi, Ethernet-speed icon check on the physical panel, fitted
  circuit, source sync or `source-sha256.json` update was performed. The Pi
  local-time clock display and 12-hour rollover on real hardware remain untested.
  Pi/display/touch acceptance stays **Not started / planned**.

## OLED HOME in/out data-flow animation refinement - 30 December 2026

- Local Windows Python 3.11 and WSL Ubuntu 26.04 `~/amar-wsl-venv`
  (Python 3.14.4) validation with synthetic snapshots and fake hardware:
  `python -B -m unittest discover -s tests -p "test_*.py"` in `Module0_v2`
  passed **66 tests** on both targets (Windows 7.271 s; WSL 3.705 s), including
  a new `test_home_data_flow_uses_distinct_incoming_and_outgoing_styles` case
  covering the two sprite styles, opposite packet directions, left/right phase
  steps, static mode and clear bottom rows y=62/63. `py_compile` on the changed
  Python files passed in WSL.
- `gateway_display.py` replaces the old random-looking HOME dash lanes with two
  labelled single-colour streams in the same blue-on-black framebuffer: **IN**
  is a solid comet with trailing dots moving left toward the `IN` label, and
  **OUT** is a hollow ring moving right away from the `OUT` label. Packets clip
  cleanly at the lane edges (no split sprites across the 104/105 px lane widths),
  wrap invisibly, and advance by a shared 1.5 px/tick phase rounded to whole
  pixels for smooth constant motion at about 11 frames/s. `animation: false`
  leaves both streams static.
- Regenerated all seven page PNGs, `all-pages.png` and `preview-loop.gif`
  (70 rendered frames, adjacent duplicates merged by GIF optimisation) from the
  real framebuffer on Windows (the WSL venv has no Pillow/reportlab); inspected
  the HOME frames across consecutive ticks to confirm clean edge clipping and
  distinct IN/OUT shapes/directions. Gallery/fixture subtitles and docs updated
  for the two-style flow.
- **Not hardware verified:** no OLED, TTP223 or push button is fitted; real
  smoothness on a physical SSD1306 at 100/400 kHz I2C, contrast/appearance of
  1-bit solid-vs-hollow shapes and battery/CPU load from constant animation
  remain bench checks. `source-sha256.json` was not changed; Pi/display/touch
  acceptance stays **Not started / planned**.
