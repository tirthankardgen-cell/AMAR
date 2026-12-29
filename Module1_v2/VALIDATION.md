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

## Close control â€” 12 November 2026

- Native Close controls added to the screen headers and monitoring view;
  app-close buttons are absent from popups, as requested.
- Ctrl+Q and Alt+F4 work across the app, including focused form fields.
- All 15 existing patient-flow tests passed. Both modified Python files compile
  in the deployed Pi environment. AST comparison confirms that code outside
  Dashboard in main.py is unchanged.
- A real pointer click on the fullscreen Close button exited the deployed app,
  released its hardware-owner lock and cleared live sensor values. The installed
  desktop launcher then reopened the app successfully.
- Original UI files are retained under
  `/home/pi/.local/share/amar-backups/sender-close-20261112-131521`.
  Display evidence is `output/patient-v2-close-home.png` and
  `output/patient-v2-closed.png` on the laptop.

## Two-way directory and gateway media â€” 15 December 2026

- Module 1 (`192.168.137.88`, `/home/pi/Desktop/Immortals_Monitor_v2`,
  `immortals-module1.service`) received the v3 directory work with
  `sync.py --push` (23 source files, SHA-256 verified). With the service stopped,
  the deployed suite passed 52 tests with 22 skipped, exit 0. The service restarted
  active and logged `Module 1 ready for tab connections and sensor acquisition`;
  the patient database holds 12 directory profiles and the new `deleted` table.
- Live round trip over the shared Zigbee link to Module 0: a patient created on
  the gateway arrived here, a gateway correction replaced the local directory copy
  while the stored registration copy kept its original name, and a gateway deletion
  removed the patient and left a tombstone. The deletion survived a further
  restart. See the gateway validation record
  ([`Module0_v2/VALIDATION.md`](../Module0_v2/VALIDATION.md)) for the same run
  from the other side.
- The gateway original-media link is provisioned: `gateway_sftp` is
  `immortals-media@module0.local`, the pinned host key is
  `~/.config/immortals-module1/gateway_known_hosts`, and a 20 kB upload plus fetch
  through `Media.send_original`/`Media.fetch_original` matched by SHA-256.
- The cloud leg now works on the device: a Firestore staff edit reached this
  directory, and a Firestore deletion removed the patient here (both rows plus a
  tombstone) without reappearing after a restart. Two earlier missed corrections
  were re-delivered after a change-sequence fix.
- Clinical history is kept as one latest cloud entry per patient: the sender requests
  `latest`, the gateway returns a single record with `more=false`, and an older page
  arriving late does not replace it.
- No camera capture has produced a real original yet, so the tab-to-gateway image
  chain is proven in code and transport only.

## Offline speech integration — 16 December 2026

- Local model-free validation only: `Module1_v2/tests` (73 tests, 4 platform
  skips) includes the new speech tests, which use a fake `_serve` worker and
  never import ONNX Runtime or Sherpa. `Speech_Test_Phase3` tests remain 21
  passing. `python -B tools/project/check_workspace.py` passes.
- The new source module is `Module1_v2/module1_speech.py` with configured
  `speech` settings in `module1_config.json`. Original stereo/mono 16 kHz audio
  stays unchanged; validated transcript captures are derived draft events with
  deterministic IDs, linked to their source audio and released by `send`/`sync`.
  `discard` and gateway deletion cancel jobs and remove per-session speaker
  registries.
- Not validated on the Pi, against the real IndicConformer/Sherpa models, from
  the physical tab microphone, through Zigbee to the gateway/Firestore, or in the
  field. The installed model covers Hindi/Bengali only; English remains an open
  master-plan requirement. `source-sha256.json` was not edited; synchronize the
  sender source and keep the speech tester's existing environment/models in place
  before expecting live inference.

## Dual-connectivity software and prototype device ID — 29 December 2026

- Local WSL Ubuntu tests with synthetic data only: `~/amar-wsl-venv/bin/python -m
  unittest discover -s tests` in `Module1_v2` passed 85 tests with 3 platform
  skips, including `tests/test_dual_connectivity.py` (device ID persisted once in
  SQLite, propagated to events/patients/readings, legacy validation compatibility,
  transport priority, failure cooldown, alternate-transport retry preserving
  `request_id`, direct IP disabled by default). The cross-module suite also passed.
- Not validated on the Pi or over real hardware/network. `zigbee_config.json`
  holds `device_id: "AMAR-M1-PROTO-001"` and `transports.direct_ip.enabled: false`;
  the GSM/LTE modem, SIM, WireGuard tunnel and Module 0 direct-IP endpoint are not
  provisioned. `source-sha256.json` was not changed; Pi source synchronization is
  still required before the device uses this work. See the
  [dual-connectivity plan](../docs/planning/AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md).
