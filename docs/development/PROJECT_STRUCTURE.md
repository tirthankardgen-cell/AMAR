# Project structure and development guide

The [master project plan](../planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md) governs
the project. Folder conventions below preserve its established source roots
and deployment boundaries.

```text
AMAR/
├── README.md                              project entry point
├── AGENTS.md                              project-wide working guidance
├── .gitmodules                            independent website repository mapping
├── .gitattributes                         binary preservation of PDF/Office documents
├── Module1_v2/                             current Module 1 application
├── Module0_v2/                             current Module 0 gateway
├── AMAR-Connect/                               standalone website Git repository
├── Speech_Test_Phase3/                     standalone offline speech tester
├── Module2_Tab/                            Zero 2 W touchscreen app, kiosk and sync
├── Module2_Camera/                         Module 2 ESP32-CAM firmware and UART protocol
├── Module3_Scale/                          ESP32 weight and height firmware
├── Module1/                                preserved Module 1 baseline/versions
├── Module0/                                preserved Module 0 baseline/versions
├── docs/
│   ├── planning/                          master requirements and implementation status
│   ├── architecture/                      module interfaces and system drawings
│   ├── hardware/                          wiring, prototype decisions, bom/ and dated BOM history
│   ├── research/patents/                  patent briefs, principal's note and keyword expansion
│   └── development/                       development.md, structure, organization/move records
├── tools/project/                         repository checks and wiring PDF generator
├── artifacts/                             local evidence, browser captures, logs
├── archive/                               retired guides, sessions, snapshots and original sources
└── .work/                                 private access note, backups, caches
```

## Component and deployment boundaries

| Local component | Documented deployment | Role |
|---|---|---|
| `Module1_v2/` | `/home/pi/Desktop/Immortals_Monitor_v2` | Module 1 Raspberry Pi 5 main unit, offline patient workflow and Zigbee radio |
| `Module0_v2/` | `/home/module0/Desktop/Immortals_Receiver_v2` | Module 0 gateway and Firebase uploader |
| `Speech_Test_Phase3/` | `/home/pi/Desktop/Immortals_Speech_Test_Phase3` | Standalone local speech tester |
| `Module3_Scale/` | ESP32 DevKit flash | Module 3 ESP32 weight and height station |
| `Module2_Camera/` | ESP32-CAM flash | Module 2 camera board: JPEG stills and flash LED over the tab's GPIO UART |
| `Module2_Tab/` | `/home/pi/Desktop/AMAR_Tab` | Module 2 touchscreen kiosk and recoverable local encounter drafts |
| `Module1/` | `/home/pi/Desktop/Immortals_Monitor` | Preserved Module 1 sensor/Zigbee release |
| `Module0/` | `/home/pi/Desktop/Immortals_Receiver` | Preserved Module 0 release |
| `AMAR-Connect/` | Its own Git repository/Vercel root | Cloud patient dashboard |

Component `main.py`, launchers, service files, configs, requirements, tests,
documentation and `sync.py` remain beside their application. Use each component's
documented environment; Pi environments and website dependencies are retained.
The Module 0 v2 service is `immortals-receiver-v2.service`. Source synchronization
is available from [Module 1 v2 sync](../../Module1_v2/sync.py) and
[gateway v2 sync](../../Module0_v2/sync.py).

The Pi 5 boots `immortals-module1.service` from the existing Module 1 checkout;
the source unit is `amar-module1.service` and installed names stay as recorded in the
[15 December access-point entry](development.md#2026-12-15---stabilize-the-module-1-access-point-and-deploy-the-current-tab-release)
until the next deliberate redeployment.
The [Module 1 guide](../../Module1_v2/MODULE1.md) describes its headless entry
point, private tab AP, accessory protocol and gateway delivery.

Module 2 runs the [touchscreen kiosk](../../Module2_Tab/README.md). Its
[wiring guide](../hardware/MODULE2_TAB_WIRING.md) identifies the separate HDMI and USB touch connections.

From a computer on the same local network, connect to Module 2 with `ssh pi@module2.local`.
At the password prompt, use the Module 2 entry in the project laptop's private `.work/PI_ACCESS.md`.

The [10 December move record](organization/2026-12-10-dashboard-move.md) records the dashboard rename. The root `.gitmodules` maps `AMAR-Connect/` to its standalone GitHub repository. A
complete fresh checkout uses `git clone --recurse-submodules`; an existing clone
can run `git submodule update --init --recursive`. Keep the recorded website
commit and its independent Git/Vercel root together when publishing changes.

## Preserved releases

- `Module1/versions/01_sensor_only/`: original sensor-only snapshot.
- `Module1/versions/02_latest_zigbee/`: sensor/Zigbee release snapshot.
- `Module1/versions/03_next_upgrade/`: independent upgrade-ready snapshot.
- `Module0/versions/01_live_zigbee/`: Module 0 release snapshot.
- Component `reference/` folders retain original supplied sources.

These are dated baselines. Active patient development belongs in the v2
components; future integration follows the [master/status mapping](../planning/IMPLEMENTATION_STATUS.md).

## Placing new files

| File type | Location |
|---|---|
| Application code, app tests/config/docs | Corresponding component |
| Cross-component specification or status | `docs/planning/` |
| Architecture drawings and diagrams | `docs/architecture/` |
| Wiring, hardware references | `docs/hardware/` |
| Enclosure CAD, STL exports and slicer project files | `docs/hardware/cad/` |
| Supplied UI reference renders | `docs/planning/ui/<module>/` (current renders in `docs/planning/ui/module2-tab/`) |
| Brand source artwork | `docs/planning/ui/brand/` |
| Current patent research and principal's handoff | `docs/research/patents/` |
| Current purchase workbook and print checklist | `docs/hardware/bom/` |
| Distinct superseded BOM research | `docs/hardware/bom/history/` |
| Mandatory append-only development log | `docs/development/development.md` |
| Complete tracked-file inventory and purposes | `docs/development/REPOSITORY_MAP.md` (generated by `tools/project/build_repo_map.py`) |
| Development/structure guidance | `docs/development/` |
| Reusable workspace checks | `tools/project/` |
| Screenshots and browser evidence | `artifacts/screenshots/`, `artifacts/browser/` |
| Captured validation and logs | `artifacts/validation/`, `artifacts/logs/` |
| Original module photos | `artifacts/validation/module3/2026-12-09/photos/` (local evidence) |
| Superseded published guides and planning sources | `archive/documentation/2026-12-09/` |
| Historical one-off scripts and session notes | `archive/work-sessions/` |
| Previous source snapshots / reference downloads | `archive/source-snapshots/`, `archive/references/` |
| Private access, Pi backups, download/model cache | `.work/PI_ACCESS.md`, `.work/backups/`, `.work/cache/` |

Private local material and generated evidence are excluded by the root
`.gitignore`, except the archive/evidence indexes and the two explicitly tracked
16 November BOM validation summaries, the 2025 project report and the tracked
December documentation archive. The [20 November move record](organization/2026-11-20-legacy-report-move.json)
records the original report. `AMAR-Connect/.gitignore` governs its separate repository.
Keep runtime patient databases/results and gateway credentials on their intended
devices and outside source synchronization.

## Local verification

From the project root:

```powershell
python -B tools/project/check_workspace.py
./tools/project/run_checks.ps1
```

The runner launches each Python suite in its own component process, avoiding
cross-component `main` import collisions. It covers the legacy Module 1 and
Module 0 test suites, the v2 cross-module suite in `Module1_v2/tests`, and both
model-free speech suites. The Module 1 baseline imports Linux-only `fcntl`; on Windows the runner
reports that suite as skipped, with its Linux/Pi environment requirement. It then
runs the website's `npm run check` using its existing portable
Node runtime when present. Hardware/model inference and deployment use the
component guides and the master acceptance plan.

The pinned local romanizer can be installed into a private test-only cache:

```powershell
python -m pip install --target .work/cache/test-dependencies uroman==1.3.1.1
./tools/project/run_checks.ps1 -Only speech
```

The runner uses this cache for speech tests and restores the calling environment
afterward. `-Only` accepts the runner labels `workspace`, `sender`, `receiver`,
`patient`, `speech`, or `website` (the legacy script names) for a focused recheck.

To verify the recorded 13 November organization snapshot explicitly:

```powershell
python -B tools/project/check_workspace.py --record archive/organization/2026-11-13/manifest.json
```

The historical record checks file preservation against that date's baseline.
Later intentional feature changes can differ from that snapshot; routine
structure/link checks use the command without `--record`.

## Document history

The [documentation index](../README.md) links active module guides, procurement,
research and software manuals. The [repository map](REPOSITORY_MAP.md) lists every
tracked file in this repository and in the `AMAR-Connect` website with its purpose;
an AI agent should read it before searching the source tree. The
[9 December move record](organization/2026-12-09-moves.json) maps the retired
guides, relocated research files and local photographs.
The [16 December organization record](organization/2026-12-16-moves.json) maps the loose root
implementation plan, enclosure CAD exports, slicer project and supplied UI reference renders
into `docs/planning/` and `docs/hardware/cad/`; its same-day
[UI and brand move record](organization/2026-12-16-ui-brand-moves.json) nests the Module 2
renders under `docs/planning/ui/module2-tab/` and the brand source PNGs under
`docs/planning/ui/brand/`; the [Module 2 UI supplement record](organization/2026-12-16-module2-ui-additional-moves.json)
records the two additional camera-reference renders renamed in the same folder.
Earlier consolidation is recorded in the [17 November manifest](organization/2026-11-17-moves.json).
Append each new change to [development.md](development.md).
