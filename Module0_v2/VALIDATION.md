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
