"""Generate docs/development/REPOSITORY_MAP.md from the tracked file list.

Run from anywhere:

    python -B tools/project/build_repo_map.py

Every tracked file in the parent repository and in the AMAR-Connect website
submodule must have one purpose entry below. When a file is added, renamed or
removed, update DESCRIPTIONS and run this tool again. `--check` fails when the
committed document is stale or a tracked file has no description.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
WEBSITE = ROOT / "AMAR-Connect"
OUTPUT = ROOT / "docs/development/REPOSITORY_MAP.md"


def tracked(cwd: Path) -> list[str]:
    result = subprocess.run(
        ["git", "-c", "core.quotepath=false", "ls-files", "-z"],
        cwd=cwd,
        capture_output=True,
        check=True,
    )
    return sorted(path for path in result.stdout.decode("utf-8").split("\0") if path)


def sha_free(text: str) -> str:
    return text.replace("|", "\\|")


SCREEN_PURPOSE = {
    "ai-review": "AI-assisted review/suggestions screen",
    "aim-light-confirm": "aiming-light confirmation dialog",
    "amar-tab-home": "home screen after the 12 December theme revision",
    "bengali-dark": "Bengali interface in the dark theme",
    "camera-connected": "camera peripheral connected state",
    "camera-consent": "camera subject-consent step before live preview",
    "camera-live": "camera live preview with framing controls",
    "camera-permission": "camera consent/permission request screen",
    "camera-permission-denied": "camera permission denied instructions",
    "camera-review": "captured photo review screen (Retake / Use This Photo)",
    "checklist": "test selection checklist",
    "choose-patient": "patient search and selection screen",
    "conversation": "speech conversation/transcript screen",
    "delete-encounter": "delete-encounter confirmation",
    "delete-recovered-encounter": "delete confirmation from a recovered encounter",
    "device-settings": "Device & System Settings screen",
    "device-settings-scrolled": "scrolled Device & System Settings screen",
    "device-status": "device and peripheral status screen",
    "device-status-scrolled": "scrolled device and peripheral status screen",
    "documents": "documents capture and viewing screen",
    "documents-with-photo": "documents screen after saving a captured photo",
    "ecg-gate": "ECG readiness/quality gate",
    "edit-patient": "patient edit form",
    "edit-patient-photo": "patient edit form with a pending circular portrait preview",
    "edit-patient-photo-review": "portrait review captured from the patient edit form",
    "encounter-history": "encounter history view",
    "encounter-history-scrolled": "scrolled encounter history view",
    "exit-kiosk-confirm": "developer exit-kiosk-mode confirmation dialog",
    "guide": "measurement guide page (default test overview)",
    "guide-bp": "blood-pressure guide card (proposed cuff test)",
    "guide-height": "height measurement guide",
    "guide-spo2": "SpO2 measurement guide",
    "guide-temp": "body-temperature measurement guide",
    "guide-weight": "weight measurement guide",
    "home": "home screen (10-11 December layout)",
    "home-after-visit": "home screen after a completed visit",
    "identity-and-consent": "patient identity confirmation and consent",
    "keyboard": "on-screen keyboard",
    "keyboard-scrolled": "scrolled on-screen keyboard",
    "keyboard-ta": "Tamil on-screen keyboard layout",
    "keyboard-ur": "Urdu on-screen keyboard layout",
    "language-list-scrolled": "scrolled language list",
    "language-picker": "interface language picker",
    "language-picker-scrolled": "scrolled language picker",
    "leave-encounter": "leave-encounter confirmation",
    "letter-keyboard": "letter keyboard layout",
    "letter-keyboard-scrolled": "scrolled letter keyboard layout",
    "notes": "operator notes entry screen",
    "patient-photo": "patient photo capture screen",
    "patient-photo-review": "patient portrait review screen",
    "patient-profile": "patient profile page",
    "patient-profile-photo": "patient profile page with a circular portrait avatar",
    "patient-records": "patient records directory",
    "patient-records-grid": "patient records directory in Grid view",
    "patient-records-photo": "patient records directory showing a saved circular portrait",
    "patient-records-scrolled": "scrolled patient records directory",
    "patient-records-search": "patient records directory filtered by search",
    "queue": "saved-records queue awaiting sync",
    "record-again": "start/record-again action screen",
    "recovery": "unfinished encounter recovery screen",
    "registration": "patient registration form",
    "review": "encounter review screen",
    "review-scrolled": "scrolled encounter review screen",
    "saved": "saved encounter confirmation",
    "settings": "app settings screen",
    "settings-about": "app settings About category",
    "settings-about-expanded": "app settings About category with Developer options expanded",
    "settings-access": "app settings Users & Access category",
    "settings-alerts": "app settings Notifications & Alerts category",
    "settings-data": "app settings Data & Records category",
    "settings-media": "app settings Media category",
    "settings-scrolled": "scrolled app settings screen",
    "startup": "startup splash screen",
    "tab-hardware": "Tab Hardware diagnostics page",
    "tab-hardware-scrolled": "scrolled Tab Hardware diagnostics page",
    "transcript-correction": "transcript correction screen",
    "weight-station-live": "live weight station screen",
    "weight-station-live-scrolled": "scrolled live weight station screen",
    "weight-station-offline": "offline weight station screen",
    "weight-station-offline-scrolled": "scrolled offline weight station screen",
}

SCREENSHOT_DATES = {
    "2026-12-10": "10 December 2026",
    "2026-12-11": "11 December 2026",
    "2026-12-12": "12 December 2026",
    "2026-12-15": "15 December 2026",
    "2026-12-16": "16 December 2026",
    "2026-12-17": "17 December 2026",
    "2026-12-18": "18 December 2026",
    "2026-12-26": "26 December 2026",
}

LOCALE_NAMES = {
    "as": "Assamese",
    "bn": "Bengali",
    "brx": "Bodo",
    "doi": "Dogri",
    "en": "English",
    "gu": "Gujarati",
    "hi": "Hindi",
    "kn": "Kannada",
    "kok": "Konkani",
    "ks": "Kashmiri",
    "mai": "Maithili",
    "ml": "Malayalam",
    "mni": "Meitei (Manipuri)",
    "mr": "Marathi",
    "ne": "Nepali",
    "or": "Odia",
    "pa": "Punjabi",
    "sa": "Sanskrit",
    "sat": "Santali",
    "sd": "Sindhi",
    "ta": "Tamil",
    "te": "Telugu",
    "ur": "Urdu",
}

ICON_PURPOSE = {
    "activity": "activity/history and diagnostics marker",
    "back": "back navigation arrow",
    "bell": "notifications and alerts settings category",
    "bp": "blood-pressure test card",
    "calendar": "calendar and record-again action",
    "camera": "camera capture action",
    "check": "confirmation / saved state",
    "chevron": "navigation chevron",
    "chevron-down": "dropdown chevron and hide-keyboard action",
    "chevron-right": "forward navigation chevron on settings actions",
    "circle": "other sex option icon",
    "clock": "time and history",
    "cloud": "cloud sync state",
    "database": "local storage and system information",
    "delete": "delete action",
    "enter": "keyboard enter key",
    "female": "female sex option icon",
    "file-text": "document capture permission row",
    "flask": "laboratory result / measurement",
    "folder-user": "patient records directory",
    "gear": "settings gear",
    "globe": "language and network",
    "grid": "camera framing grid overlay and directory Grid view switch",
    "height": "height measurement",
    "hr": "heart-rate measurement",
    "info": "about and information settings category",
    "keyboard": "on-screen keyboard and language input",
    "layers": "layers / summary card and system information",
    "list": "directory List view switch",
    "map-pin": "location and GPS state",
    "mic": "microphone input",
    "minus": "unavailable / neutral module status",
    "monitor": "main-unit monitoring and display-unit status",
    "monitor-off": "disconnected main-unit status with diagonal strike",
    "moon": "dark display theme choice",
    "notes": "operator notes",
    "phone": "phone number field icon",
    "play": "start recording / resume",
    "records": "patient records",
    "screening": "start screening action",
    "search": "directory search field",
    "settings": "app settings / system settings",
    "shield-check": "camera privacy assurance row",
    "shift": "next/previous navigation and keyboard shift key",
    "smile": "keyboard punctuation/symbols key",
    "spo2": "SpO2 measurement",
    "sun": "light and display appearance theme choice",
    "sync": "synchronization and refresh state",
    "users": "users and access settings category",
    "target": "aiming light and calibration target",
    "temp": "temperature measurement",
    "user": "patient name field and selected sex option icon",
    "volume-2": "buzzer/audio on",
    "volume-x": "buzzer/audio muted",
    "weight": "weight measurement",
    "zap": "camera flash control",
}


MODULE0_SCREENS = {
    "01-home": "HOME page (date, 12-hour AM/PM time, live/cloud/Zigbee/Ethernet status and two-style IN/OUT data flow)",
    "02-gateway": "GATEWAY page (radio status, live state and device/patient counts)",
    "03-radio": "ZIGBEE page (radio status, messages/lost and frame/invalid counters)",
    "04-cloud": "CLOUD page (Firebase status, upload time, pending and uploaded counts)",
    "05-data": "DATA page (patient count, directory sequence/conflicts and pending sync/images)",
    "06-device": "DEVICE page (gateway board temperature, CPU, RAM and network rate only)",
    "07-system": "SYSTEM page (hostname, LAN hint, uptime and gateway API state)",
    "all-pages": "contact sheet of all seven blue OLED status pages",
    "preview-loop": "animated preview loop (home data flow, eased page slides and live icon motion)",
}


def describe_module0_screenshot(path: str) -> str:
    parts = path.split("/")
    date, name = parts[3], parts[4]
    if name == "README.md":
        return f"Gallery notes and rendering details for the Module 0 blue OLED previews generated on {date}."
    stem = name.rsplit(".", 1)[0]
    purpose = MODULE0_SCREENS.get(stem)
    if not purpose:
        raise KeyError(f"No screenshot purpose for {path}")
    return f"Module 0 blue OLED preview ({date}) of the {purpose}; rendered from the real framebuffer with synthetic data."


def describe_screenshot(path: str) -> str:
    parts = path.split("/")
    date = parts[3]
    name = parts[4]
    day = SCREENSHOT_DATES.get(date, date)
    if name == "README.md":
        if date < "2026-12-26":
            return f"Link to the original Module 2 gallery and notes for {day} at revision d4e9344."
        return f"Gallery notes and capture details for the Module 2 screenshots taken on {day}."
    stem = name[:-4]
    purpose = SCREEN_PURPOSE.get(stem)
    if not purpose:
        raise KeyError(f"No screenshot purpose for {path}")
    return f"Module 2 kiosk capture ({day}) of the {purpose}."


def run_label(run: str) -> str:
    try:
        moment = datetime.strptime(run, "%Y%m%d-%H%M%S")
    except ValueError:
        return run
    return f"{moment.day} Nov {moment.year} {moment:%H:%M:%S}"


VALIDATION_FILE = {
    "audio.wav": "input WAV audio",
    "processed.json": "worker completion record (status and worker PID)",
    "recognition.json": "raw IndicConformer recognition JSON (language scores and words)",
    "session.json": "case options (language, speakers, threshold, threads, test-only markers)",
    "speaker_turns.json": "diarization speaker-turn time ranges",
    "transcript.json": "structured transcript segments with times, speakers and text",
    "transcript.txt": "human-readable transcript (native and Roman lines)",
    "transcript_native.txt": "native-script transcript text",
    "transcript_roman.txt": "romanized transcript text",
    "evidence.json": "run evidence index listing reference cases, transcripts and expected attributes",
    "registry.json": "persisted speaker-embedding registry for this test run",
    "model_ready.json": "marker that the run's speech models finished loading",
    "live_session.json": "live microphone streaming session record (device, mode, chunk counts, status)",
}


def describe_validation(path: str) -> str:
    rel = path[len("Speech_Test_Phase3/validation_indic/"):]
    parts = rel.split("/")
    label = run_label(parts[0])
    rest = parts[1:]
    if len(rest) == 1:
        purpose = VALIDATION_FILE.get(rest[0])
    elif rest[0] == "microphone" and len(rest) == 3:
        purpose = VALIDATION_FILE.get(rest[2])
        purpose = f"microphone live-test {purpose}" if purpose else None
    elif rest[0] == "mic-level" and len(rest) == 3:
        purpose = VALIDATION_FILE.get(rest[2])
        purpose = f"microphone level-test {purpose}" if purpose else None
    else:
        case = {
            "hi_in-pcm": "Hindi offline PCM reference case",
            "bn_in-pcm": "Bengali offline PCM reference case",
            "silence": "silence/noise handling case",
        }.get(rest[0])
        purpose = VALIDATION_FILE.get(rest[-1])
        if case and purpose:
            purpose = f"{case} — {purpose}"
        else:
            purpose = None
    if not purpose:
        raise KeyError(f"No validation purpose for {path}")
    return f"Recorded validation evidence ({label} run): {purpose}."


def describe_module2(path: str) -> str:
    if path.startswith("Module2_Tab/icons/") and path.endswith(".svg"):
        stem = Path(path).stem
        return f"SVG UI icon: {ICON_PURPOSE[stem]} (Lucide, bundled offline)."
    if path.startswith("Module2_Tab/locales/") and path.endswith(".json"):
        code = Path(path).stem
        return f"Offline interface translation catalog for {LOCALE_NAMES[code]}."
    raise KeyError(path)


EXPLICIT = {
    # Repository root
    ".gitattributes": "Git attributes: treats PDF/Office documents, fonts and PNG assets as binary and keeps Module 2 source/text files at LF line endings.",
    ".gitignore": "Git exclusions for private laptop material, credentials, runtime patient data, caches, and unallowlisted captures; see the Local-only material section.",
    ".gitmodules": "Submodule mapping: logical name Website, path AMAR-Connect, canonical GitHub URL https://github.com/tirthankardgen-cell/AMAR-Connect.git.",
    "AGENTS.md": "Project-wide instructions for AI agents: master plan precedence, architecture constraints, file placement, mandatory dated development log, and validation rules.",
    "README.md": "Project entry point: module responsibilities, hardware/software links, clone-with-submodule command, workspace checks, and documentation links.",
    "AMAR-Connect": "Gitlink recording the standalone website commit checked out under AMAR-Connect/ (its own Git repository; see the AMAR-Connect section).",
    # docs
    "docs/README.md": "Documentation index: module build guides, planning/architecture/gateway/speech/website references, research, maintenance and evidence.",
    "docs/architecture/AMAR v2 Patient Monitoring Architecture.png": "Supplied system architecture drawing for the v2 patient-monitoring workflow.",
    "docs/architecture/HARDWARE_INTERFACES.md": "Hardware and software interface contracts for the modules, radio/TLS/SFTP links, and capture boundaries.",
    "docs/architecture/README.md": "Architecture index linking the interface contract and supplied system drawings.",
    "docs/architecture/V2 architecture.jpeg": "Supplied v2 architecture illustration (JPEG copy).",
    "docs/development/development.md": "Mandatory append-only dated development log for the whole AMAR workspace (date/time, author, paths, what/why, validation, gaps, rollback).",
    "docs/development/PROJECT_STRUCTURE.md": "Structure guide: established component roots, documented deployment paths/services, file placement rules, preserved releases, and local verification commands.",
    "docs/development/REPOSITORY_MAP.md": "This complete file inventory — every tracked file in the parent repo and AMAR-Connect with its location and purpose; read before searching the repository.",
    "docs/development/organization/2026-11-17-moves.json": "Move record for the 17 November 2026 file organization pass.",
    "docs/development/organization/2026-11-20-legacy-report-move.json": "Move record for relocating the 2025 legacy project report into archive/references/.",
    "docs/development/organization/2026-12-09-moves.json": "Move record mapping retired guides, relocated research files and local bench photos from the 9 December 2026 organization.",
    "docs/development/organization/2026-12-10-dashboard-move.md": "Record of the 10 December 2026 dashboard/website folder rename.",
    "docs/development/organization/2026-12-16-moves.json": "Move record for the 16 December 2026 consolidation of loose root planning, CAD and UI files (targets updated after the same-day UI/brand nesting); also records the two superseded STL exports.",
    "docs/development/organization/2026-12-16-ui-brand-moves.json": "Move record for nesting the Module 2 UI renders into docs/planning/ui/module2-tab/ and moving the three brand source PNGs out of the root into docs/planning/ui/brand/.",
    "docs/development/organization/2026-12-16-module2-ui-additional-moves.json": "Move record for the two additional supplied Module 2 camera-reference renders renamed to role-based names in docs/planning/ui/module2-tab/.",
    "docs/development/organization/2026-12-16-module-root-renames.json": "Move record for renaming the component roots Sender, Receiver, Sender_v2 and Receiver_v2 to Module1, Module0, Module1_v2 and Module0_v2.",
    "docs/development/organization/2026-12-17-esp32-camera-archive.json": "Verified archive record for preserving the retired ESP32-CAM firmware and guide under archive/source-snapshots/module2-esp32-camera/.",
    "docs/development/organization/2026-12-24-supporting-documents.json": "Placement record and checksums for the supporting project dossier and proposed pin map.",
    "docs/planning/AMAR_PROJECT_DOSSIER.md": "19 December supporting context for engineering and planning, with local access details removed.",
    "docs/hardware/AMAR_Module1_Wiring_and_Pin_Mapping.md": "Supplementary proposed Module 1 pin assignments. Check the current Module 1 wiring guide before use.",
    "docs/hardware/README.md": "Hardware guide index: module status table, printable wiring guides, CAD/bench links and BOM pointer.",
    "docs/hardware/MODULE0_GATEWAY_WIRING.md": "Module 0 (Pi 5 gateway) XBee GPIO UART0 pin map, overlay/config notes, build status and bench checklist.",
    "docs/hardware/MODULE1_MAIN_WIRING.md": "Module 1 (Pi 5 main unit) wiring, GPIO UART pin map/overlays, reserved A7670C LTE pins, power/sensor connections and build notes.",
    "docs/hardware/ZIGBEE_PI5_CONNECTION_PLAN.md": "Shared agent/bench plan for wiring both XBee PRO S2B radios to Pi 5 GPIO UARTs: pin map, 3.3 V rules, overlays, relocated and reserved pins.",
    "docs/hardware/MODULE2_TAB_WIRING.md": "Module 2 (Pi Zero 2 W touchscreen tab) display, touch, camera, microphone, sensor and power wiring.",
    "docs/hardware/MODULE3_SCALE_WIRING.md": "Module 3 (ESP32 weight/height station) load-cell, HX711, VL53L0X and power wiring.",
    "docs/hardware/MODULE_WIRING_GUIDE.pdf": "Printable combined wiring manual for all three modules (parts lists, Pi 5 pin map, pump-to-bladder tubing diagram).",
    "docs/hardware/MODULE-1_WIRING_GUIDE.pdf": "Printable standalone wiring guide for Module 1.",
    "docs/hardware/MODULE-2_WIRING_GUIDE.pdf": "Printable standalone wiring guide for Module 2.",
    "docs/hardware/figures/pi5-module1-header.png": "Pi 5 GPIO header diagram used by the Module 1 wiring documents.",
    "docs/hardware/cad/MAIN CASE.stl": "Enclosure main-case STL export for 3D printing; supersedes the older root load-cell case STL.",
    "docs/hardware/cad/RING.stl": "Enclosure ring STL export; supersedes the older root load-cell ring STL.",
    "docs/hardware/cad/amar-deboss-icon.svg": "Single-colour filled-outline AMAR A-plus SVG for cutting a deboss icon into 3D-printed casings in Fusion 360.",
    "docs/hardware/cad/case3.gcode": "Slicer project/print file for the enclosure case.",
    "docs/hardware/bom/README.md": "BOM and purchasing index: current inventory, supplier register, purchase costing and historical workbooks.",
    "docs/hardware/bom/Inventory.md": "Owner-confirmed stock and battery/power allocations by module (companion to Inventory.xlsx).",
    "docs/hardware/bom/Inventory.xlsx": "Editable inventory workbook; filter Module 3 qty for the scale pick list.",
    "docs/hardware/bom/Immortals_Rana_Electronics_Purchase_Register_UPDATED.md": "Record of supplier purchase lines and totals (companion notes to the workbook).",
    "docs/hardware/bom/Immortals_Rana_Electronics_Purchase_Register_UPDATED.xlsx": "Rana Electronics supplier purchase register workbook.",
    "docs/hardware/bom/Immortals_Purchase_BOM.xlsx": "Editable purchase costing workbook with BP/camera options and battery calculations.",
    "docs/hardware/bom/Immortals_Purchase_BOM_Print.pdf": "Printed purchase checklist/costing for procurement.",
    "docs/hardware/bom/history/Immortals_Prototype_BOM_2026-11-16.xlsx": "Superseded 16 November 2026 prototype BOM research workbook.",
    "docs/hardware/bom/history/Immortals_Purchase_Only_BOM_Dec15_2026-11-16.xlsx": "Superseded 16 November 2026 purchase-only costing workbook.",
    "docs/planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md": "Governing master project plan: requirements, architecture, modules, acceptance and appendices. Read before planning or changing work.",
    "docs/planning/IMPLEMENTATION_STATUS.md": "Implementation status mapping requirements to Done and verified / Implemented but not fully verified / In progress / Not started, with evidence gaps.",
    "docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md": "Device UI workflow specification and the supplied-reference alignment notes for the Module 2 kiosk screens.",
    "docs/planning/AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md": "Adopted target architecture for direct Module 1 to Module 0 Zigbee/GSM-LTE synchronization (GSM/LTE direct IP deferred and disabled by default) with dated local implementation status.",
    "docs/planning/AMAR_WEBSITE_ARCHITECTURE.md": "Website architecture, roles, data access and deployment plan for AMAR Connect.",
    "docs/planning/MODULE2_TAB_AUDIBLE_FEEDBACK_PLAN.md": "Plan for Module 2 tab audible cues/buzzer feedback.",
    "docs/planning/ui/README.md": "Index explaining the supplied UI and brand reference images, their original names and placement rules by module.",
    "docs/planning/ui/module2-tab/kiosk-dashboard.png": "Supplied Module 2 kiosk home-screen reference render (original: AMAR Screening Kiosk Dashboard.png).",
    "docs/planning/ui/module2-tab/loading-screen.png": "Supplied Module 2 startup splash reference render (original: AMAR⁺ Medical Loading Screen.png).",
    "docs/planning/ui/module2-tab/hardware-diagnostics.png": "Supplied Module 2 Tab Hardware diagnostics reference render (original: Tab Hardware Diagnostics Dashboard.png).",
    "docs/planning/ui/module2-tab/camera-permission.png": "Supplied Module 2 camera permission/consent screen reference render (original: AMAR Camera Permission Screen.png).",
    "docs/planning/ui/module2-tab/registration-camera-interface.png": "Supplied Module 2 patient-registration camera interface reference render (original: AMAR Registration Camera Interface.png).",
    "docs/planning/ui/module2-tab/AMAR Field Unit System Settings.png": "Supplied Module 2 Device & System Settings reference render (AMAR Field Unit panel, System Information card and bottom action bar).",
    "docs/planning/ui/module2-tab/Modern AMAR General Settings Interface.png": "Supplied Module 2 General Settings reference render (section sidebar, compact teal General Settings banner and five preference cards with station, display theme, interface language, text size and sound feedback controls).",
    "docs/planning/ui/module2-tab/AMAR Add New Patient Keyboard Screen.png": "Supplied Module 2 Add New Patient form and on-screen keyboard reference render (Full name, side-by-side Age and Phone fields, Sex option cards and Gboard-style keyboard rows).",
    "docs/planning/ui/brand/amar-wordmark.png": "Source AMAR+ Medical Technology wordmark with cross; input to AMAR-Connect scripts/generate-brand-assets.mjs and the root README logo (original: AMAR+ Medical Technology Logo.png).",
    "docs/planning/ui/brand/amar-lockup-ecg.png": "Source AMAR name lockup with ECG accent; input to brand assets and social preview (original: AMAR Medical Logo with ECG Accent.png).",
    "docs/planning/ui/brand/amar-app-icon.png": "Original square AMAR app icon retained as a reference for the compact mark (original: amar-favicon.png).",
    "docs/research/patents/README.md": "Index of patent-search briefs, the principal's note and keyword expansion, with archive pointers.",
    "docs/research/patents/IMMORTALS_PATENT_SEARCH_BRIEF_INDIA_2026-11-20.docx": "India patent-search brief (20 November 2026) in editable form.",
    "docs/research/patents/IMMORTALS_Patent_Search_Keyword_Expansion_Dec_2026.docx": "December 2026 patent-search keyword expansion notes.",
    "docs/research/patents/IMMORTALS_PATENT_SEARCH_NOTE_2026-11-20.pdf": "Print copy of the principal's patent-search note.",
    "docs/research/patents/IMMORTALS_PATENT_SEARCH_NOTE_FOR_PRINCIPAL_2026-11-20.docx": "Editable principal handoff note (abstract, keywords, proposed innovation).",
    # Module 1 v2
    "Module1_v2/README.md": "Module 1 v2 overview: operator flow, ECG availability handling, release notes and file roles.",
    "Module1_v2/MODULE1.md": "Module 1 headless service guide: connections (AP, Bluetooth, Module 3 BLE, gateway SFTP), TLS tab protocol operations and module configuration.",
    "Module1_v2/VALIDATION.md": "Recorded Module 1 v2 validation evidence, targets, dates and remaining gaps.",
    "Module1_v2/main.py": "Desktop Module 1 v2 entry point (live sensor dashboard window); retained for rollback while the Pi boots the headless Module 1 service.",
    "Module1_v2/module1.py": "Headless Module 1 application: owns both module links, sensor acquisition and Zigbee outbox; tab command surface, patient store, capture/session state, directory merge and history projection.",
    "Module1_v2/module1_ap.py": "Private 2.4 GHz tab access-point helper kept alongside the Pi's development Wi-Fi station; follows the station channel.",
    "Module1_v2/module1_links.py": "Authenticated TLS tab connection handlers and durable original audio/image delivery worker to the gateway SFTP inbox.",
    "Module1_v2/module1_sensors.py": "Acquisition for the suitcase wiring: ADS1115 ECG, MAX30102/HR, MLX90614, Module 3 BLE scale station and other sensors; bounded workers, no actuator outputs.",
    "Module1_v2/module1_speech.py": "Offline speech queue and isolated Speech_Test_Phase3 worker for Module 1 audio captures (added 16 December 2026; derived transcript drafts, retries, cancellation).",
    "Module1_v2/module1_config.json": "Module 1 runtime configuration: GPIO/sensor flags, BLE station address, gateway SFTP target and the speech worker section when enabled.",
    "Module1_v2/amar-module1.service": "Systemd unit source for the headless Module 1 service; the installed Pi unit keeps its recorded name until deliberately redeployed.",
    "Module1_v2/amar-module1-ap.service": "Systemd unit source for the tab access-point helper; installed name remains as recorded until redeployment.",
    "Module1_v2/patient_common.py": "Shared patient submission protocol v3: framing/CRC, identifiers, schema validation, durable bounded SQLite storage and profile merge helpers (no hardware imports).",
    "Module1_v2/patient_sender.py": "Manual snapshot submission worker: persistent device identity, durable outbox and transport-managed sync scheduler without making sensor/UI workers wait on delivery.",
    "Module1_v2/transport.py": "Module 1 transport abstraction and automatic manager: enabled Zigbee primary, disabled-by-default direct-IP gateway adapter, priority ordering, failure cooldown and ACK-loss fallback preserving event identity.",
    "Module1_v2/patient_ui.py": "Touch-only Module 1 v2 patient selection, registration, recording and delivery popup UI.",
    "Module1_v2/touch_theme.py": "Native X11 rounded window and locally captured blurred modal backdrop styling for the touch UI.",
    "Module1_v2/pi5_sensor_monitor.py": "Compatibility launcher that starts main.py for the original command name.",
    "Module1_v2/sync.py": "Source-only synchronization of the Module 1 v2 tree to its Pi, verifying source hashes; runtime data and environments stay local.",
    "Module1_v2/source-sha256.json": "Manifest of the last synchronized deployed source snapshot; update only after an actual Pi source sync.",
    "Module1_v2/requirements.txt": "Python dependency list for Module 1 v2.",
    "Module1_v2/zigbee_config.json": "XBee serial port, Module 1/gateway radio addresses, baud and packet timing configuration for Module 1 v2.",
    "Module1_v2/ZIGBEE_PROTOCOL.md": "Zigbee packet contract, controls, v2/v3 framing and Module 1/gateway behavior.",
    "Module1_v2/tests/test_ecg_processing.py": "Model/hardware-free ECG signal qualification tests with simulated ADC data.",
    "Module1_v2/tests/test_module1.py": "Module 1 bench substitutes and tests: no radio, hardware access or patient database.",
    "Module1_v2/tests/test_patient_flow.py": "Cross-module patient flow contracts: immutable captures, durability, ACK, outage recovery, WAV/transcript batches and fake speech worker integration.",
    "Module1_v2/tests/test_module1_speech.py": "Module 1 offline speech queue tests (enqueue, labels, retries/timeouts, cancel/restart cleanup, disabled mode; fake subprocess).",
    "Module1_v2/tests/test_dual_connectivity.py": "Prototype device-ID persistence/validation and automatic dual-transport priority, fallback, cooldown and default-disabled direct-IP tests.",
    # Module 0 gateway v2
    "Module0_v2/README.md": "Module 0 gateway v2 guide: deployment paths, Firebase ownership, gateway responsibilities, synchronization and service details.",
    "Module0_v2/VALIDATION.md": "Recorded Module 0 gateway v2 validation evidence and open gaps.",
    "Module0_v2/ZIGBEE_PROTOCOL.md": "Gateway-side copy of the Zigbee packet/protocol contract used by the Module 0 gateway v2.",
    "Module0_v2/main.py": "Module 0 gateway v2 entry point: Zigbee receive path, read-only LAN dashboard and gateway supervisor.",
    "Module0_v2/receiver.py": "Compatibility launcher for the original receiver.py command on the Module 0 gateway Pi.",
    "Module0_v2/patient_common.py": "Shared patient submission protocol v3 and durable bounded SQLite storage for the gateway role (copy of the shared module, no hardware imports).",
    "Module0_v2/patient_gateway.py": "Durable patient submissions and independent Firebase/Firestore worker: directory, history and image synchronization in both directions, with synchronous direct-IP response support.",
    "Module0_v2/gateway_api.py": "Optional authenticated direct-IP gateway API (disabled by default) with bearer token, sender allowlist and optional TLS, feeding the same validation/durable store/idempotency path as Zigbee.",
    "Module0_v2/gateway_display.py": "Optional Module 0 0.96-inch blue SSD1306 I2C OLED status worker and 1-bit renderer: seven calm pages (HOME clock plus single-colour IN/OUT flow, gateway counts, device-only vitals), touch/push-button debounce, eased slide transitions, partial I2C updates and non-blocking retries.",
    "Module0_v2/tests/test_gateway_display.py": "Module 0 OLED display tests with synthetic snapshots, fake I2C/GPIO hardware and fake Linux procfs/sysfs: disabled-by-default config, validation, HOME clock and IN/OUT data-flow styles, device-only vitals, no patient data, page layout/animations, SSD1306 partial updates, button debounce and worker resilience.",
    "Module0_v2/patient_images.py": "Moves patient-bound image originals from the gateway SFTP inbox into Firebase Storage.",
    "Module0_v2/dashboard.html": "Read-only LAN dashboard page served by the Module 0 gateway.",
    "Module0_v2/immortals-receiver-v2.service": "Systemd unit for the Module 0 gateway v2 service on the Module 0 Pi.",
    "Module0_v2/receiver_config.json": "Gateway runtime configuration: serial/Zigbee settings, LAN dashboard, disabled-by-default OLED display/input block, SFTP inbox and Firebase credential path.",
    "Module0_v2/sync.py": "Source-only synchronization of the Module 0 gateway v2 tree to its gateway Pi.",
    "Module0_v2/source-sha256.json": "Manifest of the last synchronized deployed Module 0 gateway v2 source snapshot.",
    "Module0_v2/requirements.txt": "Python dependency list for Module 0 gateway v2.",
    "Module0_v2/tests/test_gateway_sync.py": "Module 0 gateway synchronization tests using substitutes (directory, history, images, staff corrections, deletion, cursors).",
    "Module0_v2/tests/test_gateway_api.py": "Direct-IP gateway API tests: disabled default, bearer auth, sender/device-ID rejection, transport round-trip, idempotent duplicate delivery and device-ID persistence.",
    "Module0_v2/tests/test_receiver_config.py": "Module 0 gateway radio config test: `/dev/ttyAMA0` GPIO UART0 default/file port, baud and disabled gateway API.",
    # Module2_Tab
    "Module2_Tab/README.md": "Module 2 touchscreen app guide: screens, offline workflow, kiosk/hardware setup, diagnostics, i18n and check commands.",
    "Module2_Tab/app.py": "GTK 3 kiosk application shell: startup splash, state store, link/hardware polling, screen navigation and developer kiosk exit.",
    "Module2_Tab/encounters.py": "Touchscreen encounter, acquisition, review and delivery pages.",
    "Module2_Tab/instruments.py": "Display capabilities and measurement quality checks; results require a fresh source observation.",
    "Module2_Tab/install_kiosk.py": "Installs the Module 2 hardware/kiosk configuration with a versioned rollback directory.",
    "Module2_Tab/languages.py": "Offline interface languages, native-script keyboard layouts and language identifiers.",
    "Module2_Tab/link.py": "Bounded, certificate-verified Module 1 requests over TLS, with a separate worker for bulk transfers.",
    "Module2_Tab/locale_ui.py": "Offline operator copy lookup; identifiers, patient input and source observations keep their original language.",
    "Module2_Tab/media.py": "Explicit, session-owned peripheral captures (Raspberry Pi CSI camera, microphone, aiming light and other media); original files stay private on the tab.",
    "Module2_Tab/store.py": "Private, crash-recoverable local tab records (encounter drafts, media metadata, preferences) in SQLite.",
    "Module2_Tab/sync.py": "Verifies or atomically deploys the Module 2 source tree over authenticated SSH.",
    "Module2_Tab/tones.py": "Named buzzer cue registry and preference/priority/guard rules.",
    "Module2_Tab/widgets.py": "GTK 3 kiosk components, touch keyboard, placement diagrams and shared visual styling.",
    "Module2_Tab/tests/bench_hardware.py": "On-device bench check for every Module 2 peripheral (aim light, temperature, buzzer, microphones, Pi camera).",
    "Module2_Tab/tests/kiosk_flow.py": "Drives the real GTK client on the kiosk compositor with an isolated temporary database (optional PNG captures).",
    "Module2_Tab/tests/test_aim.py": "Aiming-laser driver tests without a Raspberry Pi or real beam.",
    "Module2_Tab/tests/test_camera.py": "Raspberry Pi CSI camera backend tests without a sensor.",
    "Module2_Tab/tests/test_hardware.py": "Tab hardware driver and ALSA discovery tests without a Raspberry Pi.",
    "Module2_Tab/tests/test_kiosk_config.py": "Kiosk boot configuration tests without a Pi.",
    "Module2_Tab/tests/test_tab.py": "Durable tab workflow tests (registration, encounters, drafts, queue, media, history) using temporary fictional data.",
    "Module2_Tab/tests/test_tones.py": "Buzzer cue registry and preference/priority/guard tests.",
    "Module2_Tab/fonts/Manrope.ttf": "Bundled Manrope variable font for offline kiosk text.",
    "Module2_Tab/fonts/Manrope-Bold.ttf": "Bundled Manrope Bold font for offline kiosk headings.",
    "Module2_Tab/fonts/Manrope-LICENSE.txt": "SIL Open Font License for the bundled Manrope fonts.",
    "Module2_Tab/icons/LICENSE.txt": "ISC license notice for the bundled Lucide icon set.",
    "Module2_Tab/icons/amar-icon.png": "AMAR cross app icon used in the kiosk header, derived from the project favicon.",
    "Module2_Tab/icons/amar-logo.png": "AMAR logo with tagline and ECG line shown on the startup splash.",
    "Module2_Tab/icons/activity.svg": "SVG UI icon: activity/history marker (Lucide, bundled offline).",
    "Module2_Tab/kiosk/amar-tab.desktop": "Desktop entry that launches the AMAR touchscreen kiosk through kiosk/session.sh.",
    "Module2_Tab/kiosk/autostart": "Autostart marker/script indicating the compositor starts the single kiosk client with its session command.",
    "Module2_Tab/kiosk/menu.xml": "Empty labwc root menu so no desktop menu is shown.",
    "Module2_Tab/kiosk/rc.xml": "Labwc configuration: server-side decoration, disabled close/root mouse bindings and touch mapped to HDMI-A-1.",
    "Module2_Tab/kiosk/session.sh": "Starts labwc with the kiosk config and start-app.sh on the tab.",
    "Module2_Tab/kiosk/start-app.sh": "Forces the 1024x600 rotated HDMI mode and restarts app.py in a loop on the kiosk.",
    # Module3_Scale
    "Module3_Scale/README.md": "Module 3 ESP32 weight/height firmware guide: wiring notes, Arduino build/upload commands, serial telemetry and static Wi-Fi fallback.",
    "Module3_Scale/firmware/AMARScale/AMARScale.ino": "ESP32 sketch for the weight/height station: HX711 weight, VL53L0X height, serial command console and ~2 Hz telemetry.",
    "Module3_Scale/firmware/AMARScale/ScaleNet.h": "Wi-Fi transport interface for the station (join Module 1 AP, mirror serial telemetry, accept command lines, stored fallback IP after 15 s without DHCP).",
    "Module3_Scale/firmware/AMARScale/ScaleNet.cpp": "Wi-Fi transport implementation: DHCP associate, static fallback with net-ip/netSetIp, mac=/net= status reporting and command dispatch.",
    "Module3_Scale/firmware/AMARScale/ScaleSensors.h": "Sensor interface and pin/board configuration for HX711 and VL53L0X; AMAR_HX711_INPUT_B selects channel B at gain 32.",
    "Module3_Scale/firmware/AMARScale/ScaleSensors.cpp": "HX711 sampling/tare/calibration and VL53L0X height task implementation with persisted Preferences state.",
    "Module3_Scale/tests/BENCH.md": "Recorded Module 3 bench measurements and conditions.",
    "Module3_Scale/tests/check_station.py": "Bench check for the Module 3 weight/height station as seen through Module 1.",
    # Speech_Test_Phase3
    "Speech_Test_Phase3/README.md": "Offline Hindi/Bengali speech tester guide: setup, model installation, live/input modes, output formats and privacy notes.",
    "Speech_Test_Phase3/VALIDATION.md": "Recorded Speech_Test_Phase3 validation evidence and limits.",
    "Speech_Test_Phase3/AMAR Speech Test.desktop": "Pi desktop launcher for the offline speech tester.",
    "Speech_Test_Phase3/indic_backend.py": "Local AI4Bharat IndicConformer 600M INT8 CTC inference backend (Hindi/Bengali) used by speech_test.py.",
    "Speech_Test_Phase3/indic_model_manifest.json": "Pinned IndicConformer model filenames, sizes and SHA-256 checksums for installation/verification.",
    "Speech_Test_Phase3/install_indic_models.py": "One-time online installer for the pinned, hash-verified IndicConformer model files.",
    "Speech_Test_Phase3/launch_terminal.sh": "Desktop launch wrapper that keeps a failed start visible in a terminal instead of closing.",
    "Speech_Test_Phase3/romanize_text.py": "Offline readable Roman-letter rendering; recognition text stays unchanged.",
    "Speech_Test_Phase3/run.sh": "Launcher that selects the tester Python environment and passes arguments to speech_test.py.",
    "Speech_Test_Phase3/setup.sh": "One-time online environment setup; inference itself downloads nothing.",
    "Speech_Test_Phase3/speech_test.py": "Main streaming offline speech tester CLI: input/live modes, VAD, speaker diarization, transcript and romanized output, _serve worker mode used by Module 1.",
    "Speech_Test_Phase3/test_indic_backend.py": "Model-free tests for CTC time alignment, masks and feature bounds.",
    "Speech_Test_Phase3/test_speech_test.py": "Model-free regression tests for attribution, silence handling and input bounds.",
    "Speech_Test_Phase3/requirements.txt": "Python dependency list for the speech tester environment.",
    "Speech_Test_Phase3/source-sha256.json": "Manifest of the last synchronized deployed speech tester source snapshot.",
    # Preserved Module 1 baseline
    "Module1/project.md": "Preserved original Module 1 baseline release notes and locations (sensor handling, Zigbee send, historical UI).",
    "Module1/UPGRADE_NOTES.md": "Owner-requested version folder, synchronization and radio baud notes for the preserved Module 1 baseline release.",
    "Module1/UI_UPDATE_NOTES.md": "11 November 2026 Module 1 baseline UI update notes (patient header, vitals, environmental cards).",
    "Module1/ZIGBEE_PROTOCOL.md": "Preserved Module 1 baseline Zigbee protocol description.",
    "Module1/main.py": "Preserved live sensor dashboard application for Raspberry Pi 5 (AD8232/ADS1115 ECG, MAX30102, BMP180, DHT22, MLX90614, UI and Zigbee radio).",
    "Module1/pi5_sensor_monitor.py": "Compatibility launcher that starts main.py under the original script name.",
    "Module1/reference/pi5_sensor_monitor.py": "Unchanged original supplied reference copy of the sensor monitor script.",
    "Module1/Start Monitor.desktop": "Desktop launcher for the preserved Module 1 monitor on the Pi.",
    "Module1/sync.py": "Source-only synchronization helper for the preserved Module 1 baseline release.",
    "Module1/source-sha256.json": "Manifest of the deployed preserved Module 1 source snapshot.",
    "Module1/requirements.txt": "Python dependency list for the preserved Module 1 baseline release.",
    "Module1/zigbee_config.json": "Module 1 baseline XBee serial/radio address and timing configuration.",
    "Module1/tests/test_monitor.py": "Deterministic acceptance checks for the Module 1 monitor; never a substitute for finger/hardware testing.",
    "Module1/tests/test_zigbee.py": "Module 1 baseline Zigbee contract and concurrency checks without radio or sensors.",
    "Module1/xbee_project/sender.py": "Preserved original Digi XBee addressed script for the Module 1 baseline.",
    "Module1/xbee_project/sender_broadcast.py": "Preserved original broadcast XBee script.",
    "Module1/xbee_project/requirements.txt": "Python dependency list for the original XBee scripts.",
    # Preserved Module 0 baseline
    "Module0/project.md": "Preserved original Module 0 baseline release notes and deployment locations.",
    "Module0/UPGRADE_NOTES.md": "Version folder, synchronization and baud notes for the preserved Module 0 baseline release.",
    "Module0/ZIGBEE_PROTOCOL.md": "Preserved Module 0 baseline Zigbee protocol description.",
    "Module0/main.py": "Preserved Zigbee gateway and read-only LAN dashboard application.",
    "Module0/receiver.py": "Compatibility launcher for the original receiver.py command.",
    "Module0/dashboard.html": "Read-only LAN dashboard page for the preserved Module 0 baseline.",
    "Module0/reference/receiver.py": "Unchanged original supplied reference copy of the gateway script.",
    "Module0/amar-receiver.service": "Service unit for the preserved Module 0 baseline release.",
    "Module0/sync.py": "Source-only synchronization helper for the preserved Module 0 baseline release.",
    "Module0/source-sha256.json": "Manifest of the deployed preserved Module 0 source snapshot.",
    "Module0/requirements.txt": "Python dependency list for the preserved Module 0 baseline release.",
    "Module0/receiver_config.json": "Preserved Module 0 serial/radio/dashboard configuration.",
    "Module0/tests/test_live.py": "Live gateway stream/restart/expiry regression tests.",
    "Module0/tests/test_receiver.py": "Gateway packet assembly, CRC and payload regression tests.",
    # tools
    "tools/project/README.md": "Workspace tool guide: checker, test runner, wiring PDF/pin-map builders, screenshot capture and repository-map generator.",
    "tools/project/build_repo_map.py": "Generates docs/development/REPOSITORY_MAP.md (and checks it is current) from the tracked file list and the purpose entries in this script.",
    "tools/project/build_pi5_pin_map.py": "Renders the Module 1 component-side GPIO pin card diagram.",
    "tools/project/build_wiring_pdf.py": "Builds the combined bench wiring manual or a standalone module wiring guide PDF from the hardware Markdown sources.",
    "tools/project/capture_module2_screens.py": "Captures every Module 2 kiosk screen in English as a PNG (real panel or 1024x600 virtual X server).",
    "tools/project/render_module0_display_screens.py": "Renders the Module 0 blue OLED status pages, contact sheet and animation preview GIF from the real 1-bit framebuffer with synthetic gateway data.",
    "tools/project/check_workspace.py": "Checks required project paths, component entry points, local documentation links, the repository map, and optionally a dated move manifest by SHA-256.",
    "tools/project/run_checks.ps1": "Runs workspace checks, each component's independent Python test suite, and the website's npm run check with its portable Node runtime.",
    # artifacts
    "artifacts/screenshots/module0/enclosure/04_current_state.png": "Module 0 enclosure CAD view with ports and lid geometry.",
    "artifacts/screenshots/module0/enclosure/render_01_hero_three_quarter.jpg": "Three-quarter hero render of the Module 0 gateway enclosure.",
    "AMAR-Connect/public/google-popup.html": "Temporary same-origin Google login tab for browsers without window.open.",
    "AMAR-Connect/src/lib/vital-signs.ts": "Patient-only measured and calculated results, reference text and visit selection for the dashboard and PDF.",
    "AMAR-Connect/tests/vital-signs.test.ts": "Measurement quality, derived values, visit scope and PDF content tests.",
    "artifacts/README.md": "Evidence index explaining tracked/ignored captures and dated validation folders.",
    "artifacts/validation/BOM_RESEARCH_2026-11-16.md": "Tracked 16 November 2026 BOM research validation summary.",
    "artifacts/validation/PURCHASE_BOM_2026-11-16.md": "Tracked 16 November 2026 purchase-costing validation summary.",
    # archive
    "archive/README.md": "Archive index: superseded documentation, 2025 project report, local snapshots and retired guides with original layout notes.",
    "archive/documentation/2026-12-09/README.md": "Index for the 9 December 2026 archived documentation snapshot.",
    "archive/documentation/2026-12-09/Immortals_Agent_Spec.md": "Archived agent specification from the earlier project naming/documentation.",
    "archive/documentation/2026-12-09/Immortals_Circuit_Build_Guide.pdf": "Archived circuit build guide (earlier module naming).",
    "archive/documentation/2026-12-09/Immortals_Wiring_Guide.md": "Archived combined wiring guide source in Markdown.",
    "archive/documentation/2026-12-09/Immortals_Wiring_Guide.pdf": "Archived combined wiring guide PDF.",
    "archive/documentation/2026-12-09/development/ORGANIZATION_REPORT.md": "9 December 2026 organization report describing moves and preserved material.",
    "archive/documentation/2026-12-09/development/ORGANIZATION_REPORT_2026-11-17.md": "17 November 2026 organization report.",
    "archive/documentation/2026-12-09/hardware/PROTOTYPE_ARCHITECTURE_2026-11-16.md": "Archived 16 November 2026 prototype architecture description.",
    "archive/documentation/2026-12-09/hardware/PROTOTYPE_REVIEW_2026-12-08.md": "Archived 8 December 2026 prototype review.",
    "archive/documentation/2026-12-09/hardware/Raspberry_Pi_5_Sensor_Wiring_Guide.docx": "Archived earlier Pi 5 sensor wiring guide in Word format.",
    "archive/documentation/2026-12-09/hardware/bom/Immortals_Purchase_BOM_by_Module_v2.pdf": "Archived earlier by-module purchasing PDF using superseded station numbers.",
    "archive/documentation/2026-12-09/planning/GOAL_REQUIREMENTS.md": "Archived early goal requirements input.",
    "archive/documentation/2026-12-09/planning/IMMORTALS_PATENT_SEARCH_BRIEF_INDIA_2026-11-19.docx": "Archived earlier 19 November 2026 patent-search brief (editable).",
    "archive/documentation/2026-12-09/planning/IMMORTALS_PATENT_SEARCH_BRIEF_INDIA_2026-11-19.pdf": "Archived earlier 19 November 2026 patent-search brief (PDF).",
    "archive/documentation/2026-12-09/planning/PROJECT_UPGRADE_PLAN.md": "Archived earlier project upgrade plan.",
    "archive/references/legacy-project-report-2025/Healthcare Progress Report 1.pdf": "Original 2025 project report PDF preserved from the legacy project.",
    "archive/references/legacy-project-report-2025/README.md": "Source record for the original 2025 project report.",
    "archive/source-snapshots/module2-esp32-camera/README.md": "Archived Module 2 ESP32-CAM guide preserved unchanged after the Pi Camera Module on CSI superseded it.",
    "archive/source-snapshots/module2-esp32-camera/firmware/AmarCam/AmarCam.ino": "Archived ESP32-CAM firmware preserved unchanged; no longer built, flashed or deployed.",
    # Website root and docs (AMAR-Connect/)
    "AMAR-Connect/.env.example": "Documented example public Firebase web config and server-only staff environment variables; never store real secrets here.",
    "AMAR-Connect/.firebaserc": "Firebase CLI project alias (default immortals-3) and storage deploy target staff-staging.",
    "AMAR-Connect/.gitignore": "Website checkout ignores: node_modules, .next, .tools, .vercel, local .env files, build output and Playwright state.",
    "AMAR-Connect/.node-version": "Pins the website Node.js version (26.13.1).",
    "AMAR-Connect/.nvmrc": "Pins the website Node.js version (26.13.1).",
    "AMAR-Connect/AGENTS.md": "Website agent instructions: Next.js 16 rules, master-plan link, standalone Git/Vercel root rule and mandatory website development log.",
    "AMAR-Connect/README.md": "Website overview: roles, brand-asset regeneration from docs/planning/ui/brand, local run with Node 26, feature and deployment guide links.",
    "AMAR-Connect/eslint.config.mjs": "ESLint flat configuration using Next.js core-web-vitals and TypeScript rules with build-folder ignores.",
    "AMAR-Connect/firebase.json": "Firebase CLI configuration for Firestore/Storage rules and local emulator ports.",
    "AMAR-Connect/firebase.staging.json": "Staging rules targets for the staff-staging Firestore database and Storage bucket.",
    "AMAR-Connect/firestore.rules": "Firestore security rules denying all direct client access; staff requests are authorized server-side.",
    "AMAR-Connect/next.config.ts": "Next.js configuration: disables powered-by header, enables strict mode and sets private/no-store/noindex headers on dashboard, patients and login routes.",
    "AMAR-Connect/package.json": "Website package manifest: Next.js 16 scripts (dev/build/lint/typecheck/test/check) and dependencies.",
    "AMAR-Connect/package-lock.json": "Locked dependency tree for npm ci.",
    "AMAR-Connect/postcss.config.mjs": "PostCSS configuration enabling the Tailwind CSS plugin.",
    "AMAR-Connect/storage.cors.json": "Firebase Storage CORS policy for the production website origin.",
    "AMAR-Connect/storage.rules": "Storage security rules denying direct client access; originals are served through authenticated website routes.",
    "AMAR-Connect/tsconfig.json": "TypeScript compiler configuration for the Next.js app.",
    "AMAR-Connect/vercel.json": "Vercel project configuration: Next.js framework, Node option, install command, staff release guard and build command.",
    "AMAR-Connect/docs/PATIENT_HISTORY.md": "Patient history, transcription, clinical authorization and Firestore data contract for the website.",
    "AMAR-Connect/docs/PROJECT_UPGRADE_PLAN.md": "Dated two-phase website implementation snapshot/upgrade plan; the master AMAR plan still governs the wider project.",
    "AMAR-Connect/docs/STAFF_ACCESS.md": "Staff roles, portal sign-in, Firebase identities, staging/rules cutover and doctor profile setup guide.",
    "AMAR-Connect/docs/development.md": "Mandatory append-only development log for the standalone AMAR-Connect repository.",
    "AMAR-Connect/docs/version-audit.json": "Audited dependency versions and pinned Node runtime download details used by scripts.",
    "AMAR-Connect/scripts/backfill-derived-vitals.mjs": "Idempotent Firestore backfill for derived_vitals on readings and monitoring/latest with dry-run, backup and no patient-data logging.",
    "AMAR-Connect/scripts/bootstrap-staff.ts": "CLI to bootstrap the existing staff admin identity and issue an invite link against the Firebase project.",
    "AMAR-Connect/scripts/check-versions.mjs": "Checks the latest npm versions of core packages and writes the version audit report.",
    "AMAR-Connect/scripts/download-node.mjs": "Downloads and SHA-256-verifies the pinned portable Windows Node runtime into .tools.",
    "AMAR-Connect/scripts/generate-brand-assets.mjs": "Builds the website wordmark, ECG lockup, compact cross icon and social card using the supplied artwork and sharp.",
    "AMAR-Connect/scripts/staff-release.mjs": "Vercel ignore/build guard that holds production deployment until the hosted staff Firebase configuration is ready.",
    "AMAR-Connect/scripts/with-node.ps1": "PowerShell wrapper that runs npm/node with the website's portable Node 26 runtime first on PATH.",
    "AMAR-Connect/public/amar-logo.png": "Generated AMAR name lockup with ECG line used in website navigation and reports.",
    "AMAR-Connect/public/amar-wordmark.png": "Generated full AMAR+ wordmark used on public pages and navigation.",
    "AMAR-Connect/public/app-icon-192.png": "Generated 192 px PWA app icon.",
    "AMAR-Connect/public/app-icon-512.png": "Generated 512 px PWA app icon.",
    "AMAR-Connect/public/favicon.png": "Generated 32 px website favicon.",
    "AMAR-Connect/public/google-g.png": "Google 'G' mark shown on the staff sign-in option.",
    "AMAR-Connect/public/screening-station.png": "Local 1024x600 render of the Module 2 kiosk interface used on the public home page.",
    "AMAR-Connect/public/social-preview.png": "Generated 1200x630 social sharing preview card.",
    "AMAR-Connect/public/report-fonts/noto-sans-LICENSE.txt": "SIL Open Font License for the bundled Noto Sans Latin report font.",
    "AMAR-Connect/public/report-fonts/noto-sans-bengali-LICENSE.txt": "SIL Open Font License for the bundled Noto Sans Bengali report font.",
    "AMAR-Connect/public/report-fonts/noto-sans-bengali-bengali-400-normal.woff": "Noto Sans Bengali 400 webfont used in downloadable patient PDF reports.",
    "AMAR-Connect/public/report-fonts/noto-sans-devanagari-LICENSE.txt": "SIL Open Font License for the bundled Noto Sans Devanagari report font.",
    "AMAR-Connect/public/report-fonts/noto-sans-devanagari-devanagari-400-normal.woff": "Noto Sans Devanagari 400 webfont used in downloadable patient PDF reports.",
    "AMAR-Connect/public/report-fonts/noto-sans-latin-400-normal.woff": "Noto Sans Latin 400 webfont used in downloadable patient PDF reports.",
    "AMAR-Connect/public/report-fonts/noto-sans-latin-700-normal.woff": "Noto Sans Latin 700 webfont used in downloadable patient PDF reports.",
    "AMAR-Connect/src/app/icon.png": "Generated 48 px Next.js route icon (metadata icon).",
    "AMAR-Connect/src/app/apple-icon.png": "Generated 180 px Apple touch icon.",
    "AMAR-Connect/src/app/globals.css": "Global Tailwind/theme CSS for the website.",
    "AMAR-Connect/src/app/layout.tsx": "Root HTML layout, metadata/viewport and shared providers.",
    "AMAR-Connect/src/app/page.tsx": "Public home page introducing offline screening with links to demo, public-health and staff sign-in.",
    "AMAR-Connect/src/app/about/page.tsx": "Public About page describing the AMAR platform.",
    "AMAR-Connect/src/app/contact/page.tsx": "Public Contact page for enquiries.",
    "AMAR-Connect/src/app/how-it-works/page.tsx": "Public How It Works page explaining the screening workflow.",
    "AMAR-Connect/src/app/privacy/page.tsx": "Public Privacy page.",
    "AMAR-Connect/src/app/public-health/page.tsx": "AMAR Public Health page for government departments with contact link to the AMAR GitHub issues.",
    "AMAR-Connect/src/app/error.tsx": "Global error boundary page.",
    "AMAR-Connect/src/app/not-found.tsx": "404 not-found page.",
    "AMAR-Connect/src/app/manifest.ts": "Next.js web app manifest (name, icons, theme).",
    "AMAR-Connect/src/app/robots.ts": "Next.js robots.txt rules (blocks private/dashboard areas).",
    "AMAR-Connect/src/app/login/page.tsx": "Staff sign-in page for invited doctors, administrators and device operators.",
    "AMAR-Connect/src/app/dashboard/layout.tsx": "Authenticated dashboard section layout and metadata.",
    "AMAR-Connect/src/app/dashboard/page.tsx": "Staff dashboard home with the continuous patient directory.",
    "AMAR-Connect/src/app/dashboard/patients/page.tsx": "Clinical patient directory page.",
    "AMAR-Connect/src/app/dashboard/patients/[patientId]/page.tsx": "Server-rendered patient record page (profile, readings, visits, transcription).",
    "AMAR-Connect/src/app/dashboard/profile/page.tsx": "Staff profile page.",
    "AMAR-Connect/src/app/dashboard/admin/page.tsx": "Super-admin overview page for staff, invitations and access grants.",
    "AMAR-Connect/src/app/dashboard/operations/page.tsx": "Device-operator operations workspace page.",
    "AMAR-Connect/src/app/patients/[patientId]/page.tsx": "Legacy patient URL redirecting to the dashboard record (or demo preview).",
    "AMAR-Connect/src/app/patients/new/page.tsx": "Legacy patient registration URL redirecting to the dashboard operations page.",
    "AMAR-Connect/src/app/demo/layout.tsx": "Fictional demo workspace layout/metadata.",
    "AMAR-Connect/src/app/demo/page.tsx": "Fictional public demo directory using static fixtures, never live data.",
    "AMAR-Connect/src/app/demo/patients/[patientId]/page.tsx": "Fictional demo patient record view.",
    "AMAR-Connect/src/app/api/health/route.ts": "Health-check GET endpoint returning site status.",
    "AMAR-Connect/src/app/api/staff/session/route.ts": "Staff session endpoints: current session (GET), sign-in (POST) and sign-out (DELETE).",
    "AMAR-Connect/src/app/api/staff/patients/route.ts": "Authorized patient directory paging endpoint (GET).",
    "AMAR-Connect/src/app/api/staff/patients/[id]/route.ts": "Authorized single-patient endpoints: read record, re-read with POST, edit (PATCH) and delete (DELETE).",
    "AMAR-Connect/src/app/api/staff/media/[id]/[image]/route.ts": "Authorized streaming of a patient image/original through the website session.",
    "AMAR-Connect/src/app/api/staff/operations/route.ts": "Device-operator operations endpoints: queue summary and intake/attachment submission.",
    "AMAR-Connect/src/app/api/staff/admin/route.ts": "Super-admin overview and administrative change endpoints.",
    "AMAR-Connect/src/app/api/staff/profile/route.ts": "Staff profile creation/update endpoint.",
    "AMAR-Connect/src/components/app-shell.tsx": "Authenticated application shell: navigation, role-aware links and page framing.",
    "AMAR-Connect/src/components/patient-admin.tsx": "Patient PDF downloads, demographic editing, portrait upload and deletion confirmation.",
    "AMAR-Connect/src/components/patient-detail.tsx": "Full patient record component: profile, latest readings, visit history, transcription and PDF export.",
    "AMAR-Connect/src/components/patient-directory.tsx": "Continuous searchable patient directory component.",
    "AMAR-Connect/src/components/patient-navigation.tsx": "Patient record section tabs and navigation hook.",
    "AMAR-Connect/src/components/phone-verification.tsx": "Phone-factor verification component used for mobile identity checks.",
    "AMAR-Connect/src/components/public-site.tsx": "Public website chrome and pages (navigation, footer, home sections, GitHub link).",
    "AMAR-Connect/src/components/staff-admin.tsx": "Administrator request decisions, membership, invitations, sites, consent and activity log.",
    "AMAR-Connect/src/components/staff-login.tsx": "Staff sign-in, self-service access requests and profile fields.",
    "AMAR-Connect/src/components/staff-operations.tsx": "Device-operator workspace UI for intake and attached images.",
    "AMAR-Connect/src/components/staff-profile.tsx": "Clinician/staff profile editor UI.",
    "AMAR-Connect/src/components/ui.tsx": "Shared status pills, data messages, loading panels and launch screen primitives.",
    "AMAR-Connect/src/components/workspace-frame.tsx": "Workspace page frame wrapper.",
    "AMAR-Connect/src/components/workspace-provider.tsx": "Workspace React context, capture clock and shared client state.",
    "AMAR-Connect/src/lib/clinical.ts": "Client types for directory rows and clinical record views.",
    "AMAR-Connect/src/lib/firebase.ts": "Browser Firebase client configuration and DataError type.",
    "AMAR-Connect/src/lib/model.ts": "Sensor, patient, reading, waveform, transcript and monitoring-state data model/types.",
    "AMAR-Connect/src/lib/derived-vitals.ts": "Derived screening vitals (BMI, Mosteller BSA, pulse interval, cuff pressure calculations, short-term variability and stress heuristic) and stored derived_vitals normalization.",
    "AMAR-Connect/src/lib/login-errors.ts": "Staff sign-in error classification, popup-to-redirect fallback decision and readable auth messages.",
    "AMAR-Connect/src/lib/popup-opener.ts": "Anchor-click popup opener fallback for browsers and webviews without window.open.",
    "AMAR-Connect/src/lib/patient-history.ts": "Normalization of visits, sessions, care events and profile changes; care labels and derived-vitals re-exports.",
    "AMAR-Connect/src/lib/patient-images.ts": "Patient image kinds and record-image client types.",
    "AMAR-Connect/src/lib/patient-pdf.ts": "A4 vital signs report with a patient header, measured values and calculations for the latest or all visits.",
    "AMAR-Connect/src/lib/patient-profile.ts": "Patient profile input validation, sex values, name/age/sex/operator helpers and the website registrar namespace.",
    "AMAR-Connect/src/lib/preview.ts": "Static fictional demo fixtures that never write to Firebase or present as live readings.",
    "AMAR-Connect/src/lib/site-metadata.ts": "Site URL, project/platform names, theme color, description and page metadata helper.",
    "AMAR-Connect/src/lib/staff-auth.ts": "Firebase Auth client for temporary enrollment, persistent sign-in, explicit sign-out and local emulation.",
    "AMAR-Connect/src/lib/staff-client.ts": "Staff requests, renewable sessions, sign-out, image transfer and user-facing errors.",
    "AMAR-Connect/src/lib/staff.ts": "Staff roles, review roles, portal names, workspace sections and shared authorization helpers.",
    "AMAR-Connect/src/lib/trace.ts": "ECG/optical waveform trace geometry, SVG path and plot helpers.",
    "AMAR-Connect/src/lib/use-debounced-value.ts": "React hook debouncing non-empty search inputs while clearing immediately on reset.",
    "AMAR-Connect/src/lib/use-patients.ts": "React hooks loading the patient directory, record views and demo fixtures.",
    "AMAR-Connect/src/server/firebase.ts": "Server-side Firebase project config, Admin Auth/Firestore/Storage clients and availability check.",
    "AMAR-Connect/src/server/http.ts": "Route helpers: same-origin checks, session resolution, JSON bodies/responses, private cache headers and error handling.",
    "AMAR-Connect/src/server/redis.ts": "Server Redis caching layer (TCP REDIS_URL, Upstash/KV REST or bounded in-memory LRU fallback) with versioned invalidation.",
    "AMAR-Connect/src/server/staff.ts": "Server staff sessions, invitations, bootstrap, audit log and access logging/role checks.",
    "AMAR-Connect/src/server/patients.ts": "Server patient edit and delete operations with audit and validation.",
    "AMAR-Connect/src/server/clinical.ts": "Server directory paging, clinical record assembly and authorized patient image bytes.",
    "AMAR-Connect/src/server/operations.ts": "Server device-operator operations: queue listing, intake save and attachment upload.",
    "AMAR-Connect/src/server/administration.ts": "Server super-admin overview and administrative changes.",
    "AMAR-Connect/src/server/hosted-staff.mjs": "Checks that hosted staff environment identities are configured for the Vercel release guard.",
    "AMAR-Connect/src/server/webp.ts": "Server sharp image detector and automatic WebP encoder/resizer for uploaded and served patient media.",
    "AMAR-Connect/tests/cache-webp.test.ts": "Unit tests for versioned Redis/memory caching and sharp WebP image conversion.",
    "AMAR-Connect/tests/firestore.rules.test.mjs": "Firestore rules emulator tests ensuring direct client access stays denied.",
    "AMAR-Connect/tests/history.test.ts": "Patient history/visit/transcript normalization, derived vitals and freshness/scope tests.",
    "AMAR-Connect/tests/login-errors.test.ts": "Google sign-in redirect fallback and readable auth error message tests.",
    "AMAR-Connect/tests/popup-opener.test.ts": "Anchor-click popup opener fallback unit tests.",
    "AMAR-Connect/tests/model.test.ts": "Data model and rendering helper unit tests (sensor units, temperature Fahrenheit display, captures).",
    "AMAR-Connect/tests/patient-profile.test.ts": "Patient profile validation, mobile digits and device nomenclature tests.",
    "AMAR-Connect/tests/staff.test.ts": "Staff role/sections/permissions tests.",
}


def description(path: str) -> str:
    if path.startswith("Module1/versions/"):
        parts = path.split("/")
        names = {
            "01_sensor_only": "Original sensor-only snapshot",
            "02_latest_zigbee": "Sensor/Zigbee release snapshot",
            "03_next_upgrade": "Upgrade-ready snapshot",
        }
        base = "Module1/" + "/".join(parts[3:])
        return f"{names[parts[2]]} — {EXPLICIT[base]}"
    if path.startswith("Module0/versions/01_live_zigbee/"):
        name = path.split("/", 3)[3]
        if name == "immortals-receiver.service":
            return "Module 0 live-Zigbee release snapshot — systemd unit for the gateway service under its installed name."
        return f"Module 0 live-Zigbee release snapshot — {EXPLICIT['Module0/' + name]}"
    if path in EXPLICIT:
        return EXPLICIT[path]
    if path.startswith("artifacts/screenshots/module2/"):
        return describe_screenshot(path)
    if path.startswith("artifacts/screenshots/module0/"):
        return describe_module0_screenshot(path)
    if path.startswith("Speech_Test_Phase3/validation_indic/"):
        return describe_validation(path)
    if path.startswith(("Module2_Tab/icons/", "Module2_Tab/locales/")):
        return describe_module2(path)
    raise KeyError(path)


AREA_ORDER = [
    ("Module1_v2", "## Module 1 main unit — `Module1_v2/`",
     "Headless Module 1 Pi 5 service (`module1.py`) owns patient sessions, sensor acquisition, tab TLS/Bluetooth links, Module 3 BLE and the Zigbee outbox. The older desktop dashboard (`main.py`) remains for rollback."),
    ("Module0_v2", "## Module 0 gateway — `Module0_v2/`",
     "Gateway Pi 5 receives Zigbee records, stores durable v3 submissions and is the only component with Firebase/Firestore credentials and cloud upload."),
    ("Module2_Tab", "## Module 2 touchscreen tab — `Module2_Tab/`",
     "Pi Zero 2 W GTK kiosk: offline registration, encounter capture, review and delivery to Module 1; bundled fonts, icons, locales and kiosk configuration."),
    ("Module3_Scale", "## Module 3 weight and height station — `Module3_Scale/`",
     "ESP32 firmware for four load cells (HX711) and VL53L0X height with serial/BLE/Wi-Fi telemetry."),
    ("Speech_Test_Phase3", "## Offline speech tester — `Speech_Test_Phase3/`",
     "Standalone Hindi/Bengali IndicConformer + Sherpa-ONNX tester and recorded validation evidence. Module 1 can invoke its `_serve` worker."),
    ("Module1", "## Preserved Module 1 baseline — `Module1/`",
     "Dated baseline/version snapshots kept for rollback; active development belongs in `Module1_v2/`."),
    ("Module0", "## Preserved Module 0 baseline — `Module0/`",
     "Dated baseline/version snapshots kept for rollback; active development belongs in `Module0_v2/`."),
    ("docs", "## Documentation — `docs/`",
     "Governing plan, status, hardware wiring/BOM/CAD, architecture, research, supplied UI/brand references, structure guidance and dated move records."),
    ("tools", "## Workspace tools — `tools/project/`",
     "Repository navigation/checks, wiring PDF/pin-map generation, kiosk screenshot capture and repository-map generation."),
    ("artifacts", "## Captured evidence — `artifacts/`",
     "Tracked evidence summaries, the allowlisted Module 2 kiosk screenshot galleries and the Module 0 blue OLED renderer previews; other captured evidence is local-only."),
    ("archive", "## Historical archive — `archive/`",
     "Superseded guides, original sources and the 2025 project report, preserved with original text and move records."),
]

ROOT_INTRO = (
    "Read `docs/planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md` for requirements and "
    "`AGENTS.md` for working rules before changing code. The repository map below tells "
    "you where every tracked file lives and why it exists."
)


def area_of(path: str) -> str:
    top = path.split("/", 1)[0]
    return top if "/" in path else "root"


def build_markdown() -> str:
    parent_files = tracked(ROOT)
    website_files = tracked(WEBSITE)
    # New files present in the working tree before their own commit is created.
    pending = [
        path for path in (
            "Module1_v2/module1_speech.py",
            "Module1_v2/tests/test_module1_speech.py",
        )
        if path not in parent_files and (ROOT / path).is_file()
    ]
    listed = sorted(parent_files + pending)
    lines: list[str] = []
    lines.append("# AMAR repository map — every tracked file and its purpose")
    lines.append("")
    lines.append(
        "This is the first file for an AI agent or new contributor to read before searching "
        "the workspace. It lists every file tracked by the parent `AMAR` repository and by the "
        "`AMAR-Connect` website submodule, where it lives, and what it is for. It is generated by "
        "`tools/project/build_repo_map.py`; update the purpose entry there and rerun the tool when "
        "files are added, moved or removed. `python -B tools/project/check_workspace.py` fails if a "
        "tracked file is missing from this map."
    )
    lines.append("")
    lines.append("## Read in this order")
    lines.append("")
    lines.append("1. `AGENTS.md` (parent and `AMAR-Connect/AGENTS.md`) — working rules, mandatory development log and validation.")
    lines.append("2. `docs/planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md` — governing requirements and acceptance.")
    lines.append("3. `docs/planning/IMPLEMENTATION_STATUS.md` — what is actually implemented and verified versus planned.")
    lines.append("4. `docs/development/PROJECT_STRUCTURE.md` — component/deployment paths, placement rules and preserved releases.")
    lines.append("5. This map — locate the exact file, then read only that module's README and source.")
    lines.append("6. `docs/development/development.md` (and `AMAR-Connect/docs/development.md`) — dated history of decisions and validation.")
    lines.append("")
    lines.append("## Module and role map")
    lines.append("")
    lines.append("| Role | Code root | Documented deployment / target |")
    lines.append("|---|---|---|")
    lines.append("| Module 1 — Pi 5 main unit | `Module1_v2/` | `/home/pi/Desktop/Immortals_Monitor_v2` (headless `module1.py`; installed service name stays as recorded in the structure guide) |")
    lines.append("| Module 2 — Pi Zero 2 W touchscreen tab | `Module2_Tab/` | `/home/pi/Desktop/AMAR_Tab` |")
    lines.append("| Module 3 — ESP32 weight/height station | `Module3_Scale/` | ESP32 DevKit flash |")
    lines.append("| Module 0 — gateway | `Module0_v2/` | `/home/module0/Desktop/Immortals_Receiver_v2` (`immortals-receiver-v2.service`) |")
    lines.append("| Offline speech tester | `Speech_Test_Phase3/` | `/home/pi/Desktop/Immortals_Speech_Test_Phase3` |")
    lines.append("| Website / cloud dashboard (submodule) | `AMAR-Connect/` | Own Git repository + Vercel project root |")
    lines.append("| Preserved earlier releases | `Module1/`, `Module0/` | Recorded Pi desktop folders; rollback only |")
    lines.append("| Passwords, backups, caches | `.work/` (local only, ignored) | Never committed |")
    lines.append("")
    lines.append(ROOT_INTRO)
    lines.append("")
    lines.append(
        "> [!IMPORTANT]\n"
        "> **Only the gateway (`Module0_v2/`) talks to Firebase.** Module 1 and Module 2 "
        "are offline-first. Preserve patient/session IDs, capture times, nulls, quality labels and "
        "idempotent retries. Do not commit `.work/`, credentials, runtime databases, patient data or "
        "unlisted captures."
    )
    lines.append("")

    by_area: dict[str, list[str]] = {}
    for path in listed:
        by_area.setdefault(area_of(path), []).append(path)

    # Root files first.
    lines.append("## Repository root")
    lines.append("")
    lines.append("| Path | Purpose |")
    lines.append("|---|---|")
    for path in by_area.get("root", []):
        lines.append(f"| `{path}` | {sha_free(description(path))} |")
    lines.append("")

    for key, heading, intro in AREA_ORDER:
        files = by_area.get(key, [])
        lines.append(heading)
        lines.append("")
        lines.append(intro)
        lines.append("")
        lines.append("| Path | Purpose |")
        lines.append("|---|---|")
        for path in files:
            lines.append(f"| `{path}` | {sha_free(description(path))} |")
        lines.append("")

    lines.append("## Website repository — `AMAR-Connect/`")
    lines.append("")
    lines.append(
        "Standalone Git/Vercel checkout registered as submodule `Website`. Next.js 16 app with "
        "public pages, fictional demo, staff workspaces, API routes, Firebase server layer and "
        "Firestore/Storage rules. Its own README, AGENTS.md and development log apply."
    )
    lines.append("")
    lines.append("| Path | Purpose |")
    lines.append("|---|---|")
    for path in website_files:
        lines.append(f"| `AMAR-Connect/{path}` | {sha_free(description('AMAR-Connect/' + path))} |")
    lines.append("")

    lines.append("## Local-only material (ignored, never commit)")
    lines.append("")
    lines.append("| Path | Purpose / handling |")
    lines.append("|---|---|")
    lines.append("| `.work/` | Private laptop notes (`PI_ACCESS.md`), Pi backups and download/test caches. Excluded by `.gitignore`. |")
    lines.append("| `immortals-3-firebase-adminsdk-*.json` (root) | Private Firebase admin service-account key kept on this laptop only; ignored and must never be committed or copied into component sources. |")
    lines.append("| `memory/`, `outputs/`, `.openclaw/`, `.playwright-cli/`, `.ruff_cache/`, `output/`, `logs/` | Local agent/tool state, generated output and captures; ignored. |")
    lines.append("| `AMAR-Connect/.tools/`, `node_modules/`, `.next/`, `.vercel/`, `.env*`, `.deployment-backups/` | Website dependencies, build output, local secrets/backups; ignored by the website repository. |")
    lines.append("| Runtime databases (`*.sqlite3`, `*.db`), `latest_readings.json`, `last_packet.json`, `settings.json`, `logs/`, `results/`, `models/` | Device-local patient data, preferences and model files; ignored and never part of source. |")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if the committed map is stale.")
    args = parser.parse_args()
    try:
        rendered = build_markdown()
    except KeyError as exc:
        print(f"Missing purpose entry for tracked path: {exc.args[0]}", file=sys.stderr)
        return 1
    normalized = rendered.replace("\r\n", "\n")
    if args.check:
        if not OUTPUT.is_file():
            print(f"Missing repository map: {OUTPUT.relative_to(ROOT)}", file=sys.stderr)
            return 1
        current = OUTPUT.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
        if current != normalized:
            print(
                "Repository map is stale. Run: python -B tools/project/build_repo_map.py",
                file=sys.stderr,
            )
            return 1
        print("Repository map is current.")
        return 0
    OUTPUT.write_text(normalized, encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
