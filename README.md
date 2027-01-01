# AMAR — Automated Medical Assessment & Recording

<img src="docs/planning/ui/brand/amar-wordmark.png" alt="AMAR logo" width="420">

AMAR is an offline-first Raspberry Pi system for multilingual health screening and patient monitoring. Module 1 records encounters locally as part of the AMAR Field Unit. A separate Module 0 gateway queues uploads to Firebase when connectivity returns.

## Hardware and software

| Hardware | Responsibility | Build and implementation |
|---|---|---|
| Module 1 — Raspberry Pi 5 main unit | Owns patient sessions, acquisition, module connections and the Zigbee outbox. Hosts the planned offline inference workflow. | [Main-unit wiring](docs/hardware/MODULE1_MAIN_WIRING.md) and [headless Module 1](Module1_v2/MODULE1.md) |
| Module 2 — Raspberry Pi Zero 2 W touchscreen tab | Fullscreen operator kiosk with offline registration, encounter drafts, guided measurements and review. | [Touchscreen app](Module2_Tab/README.md), [Pi screenshots](artifacts/screenshots/module2/2026-12-10/README.md) and [tab wiring](docs/hardware/MODULE2_TAB_WIRING.md) |
| Module 3 — ESP32 weight and height station | Four load cells, HX711 and VL53L0X. Bench firmware streams over USB and BLE. Weight calibration awaits the mount. | [Station wiring](docs/hardware/MODULE3_SCALE_WIRING.md) and [ESP32 firmware](Module3_Scale/README.md) |
| Module 0 — gateway | Receives Zigbee records from the AMAR Field Unit (Modules 1–3), persists them and owns Firebase uploads. | [Gateway guide](Module0_v2/README.md) |
| AMAR Connect | Continuous patient directory, full encounter histories, ECG strips, transcripts and PDF reports. Independent Git/Vercel checkout in `AMAR-Connect/`. | [Open AMAR Connect](https://amar-connect.vercel.app/) · [Website guide](https://github.com/tirthankardgen-cell/AMAR-Connect/blob/main/README.md) |

The [master project plan](docs/planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md) defines requirements and acceptance. The [implementation status](docs/planning/IMPLEMENTATION_STATUS.md) identifies what has been demonstrated. Start a build with the [hardware guides](docs/hardware/README.md) and [current stock inventory](docs/hardware/bom/Inventory.md).

## Repository layout

| Folder | Contents |
|---|---|
| `Module1_v2/`, `Module0_v2/` | Current Module 1 main-unit and Module 0 gateway applications |
| `Module2_Tab/`, `Module3_Scale/` | Touchscreen kiosk and ESP32 weight/height firmware |
| `Speech_Test_Phase3/` | Standalone offline Hindi/Bengali speech tester |
| `Module1/`, `Module0/` | Preserved earlier Module 1 and Module 0 releases |
| `AMAR-Connect/` | Independent website and patient-dashboard Git submodule |
| `docs/` | Master plan, status, hardware, architecture, research and development records |
| `tools/project/` | Repository checks, file-map generator and wiring/screenshot tools |
| `artifacts/` | Tracked evidence indexes and local captures |
| `archive/` | Superseded documents, source snapshots and historical material |
| `.work/` | Private laptop notes, credentials, backups and caches (ignored) |

The [structure guide](docs/development/PROJECT_STRUCTURE.md) gives deployment paths and placement rules; the [repository map](docs/development/REPOSITORY_MAP.md) lists every tracked file and purpose.

## Working with the repository

Clone with the website submodule, or run `git submodule update --init --recursive` in an existing clone.

```sh
git clone --recurse-submodules https://github.com/tirthankardgen-cell/AMAR.git
```

Run the workspace checker from the repository root. On Windows the project runner also executes the component suites using their documented environments.

```powershell
python -B tools/project/check_workspace.py
./tools/project/run_checks.ps1
```

The [documentation index](docs/README.md) covers the hardware, interface contracts, component manuals and patent research. The [repository map](docs/development/REPOSITORY_MAP.md) lists every tracked file, its location and its purpose. The [structure guide](docs/development/PROJECT_STRUCTURE.md) lists active source roots, deployment paths and preserved releases. Record changes in the [development log](docs/development/development.md).
