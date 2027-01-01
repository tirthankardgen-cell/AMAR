# Implementation status against the master plan

**Updated 30 December 2026.** Main plan
[AMAR — Automated Medical Assessment & Recording](AMAR_MASTER_PROJECT_DOCUMENT_v2.md),
dated 12 November 2026. **Delivery target:** December 2026, as specified there.

This index maps the master to the software releases and dated bench results.
The module entries below identify the hardware used for each check and the
acceptance work still open. Repository checks are recorded in the
[development log](../development/development.md).

**Zigbee XBee to Pi 5 GPIO UART connection plan — 1 January 2027 — Documentation index only.** The [Zigbee to Pi 5 connection plan](../hardware/ZIGBEE_PI5_CONNECTION_PLAN.md) collects the shared Module 1/Module 0 XBee PRO S2B pin map, XBee 3.3 V power and common-ground rules, Pi 5 UART overlays and device nodes, relocated Module 1 sensor/pump pins, reserved disabled A7670C LTE pins and safety guardrails in one agent-facing entry point. Implementation status is unchanged from the 29 December 2026 entry below: local code/configuration and documentation only; no physical GPIO-UART circuit is built and no Pi, radio or GSM/LTE hardware validation has been performed.

**Module 0 gateway OLED status display and touch/button page control — 30 December 2026 — Implemented locally, not Pi-verified; Not started / planned (hardware purchase and physical build).** The Module 0 gateway now has an optional (`display.enabled: false` by default) 0.96-inch blue 128 x 64 SSD1306 I2C OLED status worker in `Module0_v2/gateway_display.py`, integrated into `main.py` on an independent daemon thread alongside radio, storage, cloud upload and the LAN dashboard. Seven calm, icon-led pages (HOME, GATEWAY, ZIGBEE, CLOUD, DATA, DEVICE, SYSTEM) each show one hero status plus two key tiles so they stay uncrowded: HOME shows the current local date, 12-hour time with AM/PM, LIVE radio state, cloud ONLINE, Zigbee LISTEN and Ethernet link speed plus two single-colour data-flow streams (solid incoming comets with trailing dots moving left, hollow outgoing rings moving right); GATEWAY shows radio/live state and distinct device/patient counts; ZIGBEE shows messages/lost and frames/invalid; CLOUD shows Firebase status/last upload and pending/uploaded; DATA shows patient count and directory/sync counts; DEVICE shows only the gateway's own vitals (board temperature, CPU, RAM and network rate) sampled from Linux thermal/procfs/sysfs; SYSTEM shows hostname/LAN/API/uptime. No patient names, patient details or patient sensor vitals are shown on any page. Page changes play a smooth eased horizontal slide with a sliding page indicator, and active states add subtle icon/activity motion at about 11 frames/s; HOME data flow animates continuously without new snapshots. The SSD1306 driver sends only changed columns between transitions and identical frames are skipped. `display.animation` can disable motion. A TTP223 touch sensor or momentary push button on GPIO17 (physical pin 11) cycles pages forward; an optional second input on GPIO27 steps back; software debounce is 50 ms. OLED pins are VCC 3.3 V (pin 1), GND (pin 6/9/14/20), SDA GPIO2 (pin 3), SCL GPIO3 (pin 5); input GPIOs exclude GPIO0/1, GPIO2/3 and GPIO14/15. Missing `smbus2`, `lgpio`, OLED, GPIO or Linux stats files log a warning or fall back to `--` and retries (about 10 s on init, 2 s on worker error) without stopping the gateway. `Module0_v2/requirements.txt` adds `smbus2==0.4.2`; `lgpio` comes from Raspberry Pi OS `python3-lgpio`. The [Module 0 gateway wiring guide](../hardware/MODULE0_GATEWAY_WIRING.md) documents wiring, I2C/GPIO setup and bench checks, and rendered [blue OLED previews](../../artifacts/screenshots/module0/2026-12-30/README.md) (seven pages, contact sheet and animated loop GIF) are generated from the real framebuffer code with synthetic data (not a hardware photograph). Local Module 0 tests pass (65 tests); no 0.96-inch blue OLED, TTP223 or panel push button is recorded in stock, no circuit is fitted, and Pi I2C/GPIO/display/touch bench validation remains **Not started / planned**.

**GPIO UART Zigbee and reserved LTE pins — 29 December 2026 — Implemented but not fully verified (local code/config and tests); Not started / planned (physical circuits and GSM/LTE hardware).** Both Module 1 and Module 0 Zigbee XBee PRO S2B radios now use Raspberry Pi 5 3.3 V GPIO UARTs instead of USB/CP2102 carriers: Module 1 on UART4 GPIO12/13 (`/dev/ttyAMA4`), Module 0 on UART0 GPIO14/15 (`/dev/ttyAMA0`; not `/dev/serial0`, which is the Pi 5 debug UART). Module 1 sensor/actuator pins were relocated to free UART2/UART4: DHT22 DATA to GPIO25, HX710B OUT to GPIO27 (SCK GPIO6), pump driver to GPIO18. UART2 (`/dev/ttyAMA2`, GPIO4/5) and GPIO23/20/21/19 are reserved, unconnected, for a future SIMCom A7670C 4G LTE modem in the disabled `gsm` section of `Module1_v2/module1_config.json`; the LTE/direct-IP paths remain disabled. The [Module 0 gateway wiring guide](../hardware/MODULE0_GATEWAY_WIRING.md) and updated [Module 1 wiring guide](../hardware/MODULE1_MAIN_WIRING.md) document the pin maps, UART overlays, XBee power/level caveats and LTE board caveats (bare A7670C UART is 1.8 V; breakout supply/logic levels and dedicated ~2 A transmit supply must be verified before wiring). Local WSL tests pass; no physical Module 0/Module 1 circuit is built, no Pi/UART/radio bench test or GSM/LTE hardware/network test has been performed, and PDE manifests still describe the prior Pi deployment snapshot. Physical build and Pi validation remain **Not started / planned**.

**Dual-connectivity target architecture and prototype device ID — 29 December 2026 — Implemented but not fully verified (local software); Not started / planned (GSM/LTE hardware and network).** The owner adopted the [Dual-Connectivity Implementation Plan](AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md) as the target Module 1 ↔ Module 0 architecture. Zigbee is the enabled primary transport today; the direct GSM/LTE-over-WireGuard fallback is implemented behind a disabled configuration flag because the modem is not available yet, with Module 0 remaining the only Firebase gateway and no application relay. Locally, Module 1 now has `Module1_v2/transport.py` (`ZigbeeTransport`, disabled-by-default `DirectIpTransport`, and a `TransportManager` with priority ordering, failure cooldown, automatic fallback and alternate-transport retry after unacknowledged attempts while preserving `request_id`), persists the field-unit `device_id` once in SQLite `sync_state` (`AMAR-M1-PROTO-001` in `zigbee_config.json`) and propagates it through events, patients, readings, headless captures and Firestore patient/latest/session/reading documents, with legacy records defaulting to the radio `sender_id`. Module 0 adds the disabled-by-default authenticated `gateway_api.py` (`GET /api/gateway/v1/health`, `POST /api/gateway/v1/message`) that runs requests through the same `validate_event` → `PatientGateway.accept` durable store/idempotency/cloud path and returns responses synchronously while leaving the Zigbee response queue unchanged. WSL Ubuntu local tests with synthetic data passed: Module 1 85 tests (3 platform skips), Module 0 27 tests including duplicate `request_id` idempotency, auth/allowlist rejection, and device-ID persistence. No Pi sync, WireGuard tunnel, modem/SIM/power bench, public reachability test, cloud change or field acceptance was performed; direct IP remains disabled in both component config files. GSM/LTE hardware and networking phases remain **Not started / planned**.

**AMAR Connect pilot, 25 December 2026 — Implemented but not fully verified.** The pilot now takes verified staff requests for administrator approval, keeps sessions across browser restarts, uses a streamlined minimalist `/login` screen with two-step SMS MFA temporarily disabled (`STAFF_PHONE_MFA_ENABLED = false` and Firebase `multiFactorConfig` set to `DISABLED` while preserving `phone-verification.tsx` and enrolled phone numbers for a future update), supports portrait editing, per-visit transcripts and clinical PDF exports, renders patient portraits across the **Patient directory**, **Recent measurements** and **Intake & devices** patient list with lazy-loaded WebP image conversion, debounced search inputs, non-flickering multi-page background directory refresh and versioned Redis caching (with bounded in-memory LRU fallback), grants active administrators full access across full-history PDF report downloads, portrait/image uploads and the `Intake & devices` workspace across all sites, and permits active doctors, clinical experts and assigned centre users (plus `/demo` visitors on fictional fixtures) to download PDF reports directly for their authorized patient views without requiring a separate export grant while preserving section/visit narrowing, grant revocation, site scoping and `staff_audit` release logging. The [staff guide](../../AMAR-Connect/docs/STAFF_ACCESS.md) describes the simplified route and the production controls still due. Local checks covered the optimized web build, unit tests, Firebase Auth/Firestore/Storage emulator tests, responsive Chrome layouts, sign-out across tabs and synthetic reports. The earlier hosted checks below describe the prior release. Live staff acceptance, production onboarding controls and a physical microphone-to-report test remain open. The website can display only the transcript text the gateway supplies.

**Gateway on Module 0 — 15 December 2026, implemented and verified on the devices.**
The
Zigbee/Firebase gateway now runs on the Module 0 Raspberry Pi 5 (`module0.local`,
user `module0`, `immortals-receiver-v2.service`), with 12 directory profiles and a
verified source push. Over the shared radio, a patient created on the gateway
appeared on Module 1, a gateway correction replaced the Module 1 directory copy
while the registration envelope stayed unchanged, and a gateway deletion removed the
patient on Module 1 and stayed applied after a restart. Two staff corrections that an
earlier cursor regression had missed were re-delivered and now show on Module 1. With
the service-account file installed, a probe registration reached Firestore, a
Firestore staff edit reached the gateway and Module 1, and deleting the document in
Firestore removed the patient from both; a gateway deletion removed its Firestore
document. Module 1 keeps one latest cloud history entry per patient on request. On 15 December a live probe registration sent to Module 1 reached the gateway at `dir_seq` 25 and Firestore (12 documents including the probe), and the Module 1 directory reached the tab; those runs verify the Module 1 → gateway and Module 1 → tab legs only. The
patient-original SFTP
link is provisioned on Module 0 and a 20 kB upload plus fetch matched by SHA-256.
No camera original has been produced, so the camera-to-cloud image chain
remains a field check. Records: [gateway validation](../../Module0_v2/VALIDATION.md)
and [Module 1 validation](../../Module1_v2/VALIDATION.md).
On 17 December 2026 the current Module 0 and Module 1 sources were pushed and
restarted, the gateway reconnected to Firebase (`directory_seq` 26, 12 patients,
one tombstone, zero unsaved records) after the laptop hotspot forwarding was
restored, and Module 1 synchronized its directory to cursor 26. Module 2 switched
to release `5d9f03575b36acb08a76`, rendered the redesigned 1024 x 600 Tab Hardware
screen with the Body Temperature label, and its clock was set to current time.
The tab opened an encounter and camera preview, then lost its Wi-Fi link and
needs a power-cycle, so the encounter Fahrenheit display, stable-reading
auto-record, deletion sweep and a new post-deployment cloud round trip remain
unverified on the physical tab.
On 17 December 2026 local regression fixes covered the gateway and Module 1:
Firestore upload checks now compare only `patient_uuid` so staff profile edits
do not reject later submissions; the gateway cloud worker runs scheduled cloud
sync even while uploads are pending; Module 1 times out half-open weight-station
TCP clients and its automatic recorder survives unexpected exceptions; and the
AP supervisor kills a stuck helper at shutdown. Local Module 0 and Module 1 tests
pass. Later on 17 December 2026 the fixes were pushed to Module 0 (14 source
files matched) and Module 1 (25 source files matched), the installed legacy-path
AP helper was patched with the shutdown fix, and both services plus the AP
supervisor were restarted. Module 1 logged the weight station joining over Wi-Fi
and showed its TCP link established; the gateway service was active with
`/api/readings` reporting `Connected to Firebase` and `directory_seq` 26. The
current ESP32 firmware was compiled and flashed to `COM7`; hardware/field
acceptance remains open.

**AMAR identity — Implemented but not fully verified.** The project is AMAR — Automated Medical Assessment & Recording. AMAR Connect and the Module 2 GTK source use the supplied logo, favicon and palette. Local checks cover the website, offline kiosk assets and light/dark layouts at 1024 × 600. On 12 December 2026 the AMAR source was synchronized to both available Pis: Module 1 restarted on the rebranded service, and Module 2 switched to release `b97f0c439746e7b31032` and rendered the AMAR home screen on the physical 1024 × 600 panel with the Pi 5 link connected. The latest touch and sensor acceptance remains the 11 December bench run. AMAR Public Health currently provides a department enquiry entry. Its authenticated reporting workspace is planned. [Website portal names](AMAR_WEBSITE_ARCHITECTURE.md#amar-connect-portals)

**Public web origin, 12 December 2026 — Done and verified.** The production home links all four portals. The home and Public Health pages publish canonical and social URLs on the new host. Firebase Authentication authorizes the host, and a signed-out Chrome session followed AMAR Clinical's Google sign-in to Google Accounts. The production Storage bucket returned the new origin on GET and PUT preflights. [AMAR Connect](https://amar-connect.vercel.app/) · [Hosting settings](../../AMAR-Connect/docs/STAFF_ACCESS.md#hosted-pilot-and-cutover) · [Verification record](../development/development.md)

## Workstreams

| Master workstream | Current implementation / evidence | Status against full master acceptance | Remaining work |
|---|---|---|---|
| Stage A: reliable sensor monitor | [Module 1 v2](../../Module1_v2/README.md), [preserved sensor/Zigbee baseline](../../Module1/project.md), [Module 1 validation](../../Module1_v2/VALIDATION.md) | Implemented but not fully verified | Complete real sensor/signal acceptance, safe ECG verification, retained sensor inventory, touchscreen/startup and sustained operation |
| Stage B: patient workflow and local recordings | [Module 2 kiosk](../../Module2_Tab/README.md), [Module 1 v2](../../Module1_v2/README.md), [patient contract tests](../../Module1_v2/tests/test_patient_flow.py), [patient wire protocol](../../Module1_v2/ZIGBEE_PROTOCOL.md) | Implemented but not fully verified | Complete field acceptance for patient choice/registration, stable recording, immutable context, outages, queue limits, restart and operator usability |
| Stage C: gateway, radio and cloud | [Gateway v2](../../Module0_v2/README.md), [gateway sync tests](../../Module0_v2/tests/test_gateway_sync.py), [gateway validation](../../Module0_v2/VALIDATION.md) | Implemented but not fully verified | Complete combined radio/internet/power-loss and restart checks, acknowledgement semantics, patient isolation, two-way directory/history/image synchronization with cloud-profile corrections and tombstoned deletions, durable recovery and measured latency |
| Stage C: dual-connectivity target (Zigbee primary, GSM/LTE direct IP deferred) | [Dual-connectivity plan](AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md), [Module 1 transport manager](../../Module1_v2/transport.py), [Module 0 direct-IP gateway API](../../Module0_v2/gateway_api.py), [Module 1 tests](../../Module1_v2/tests/test_dual_connectivity.py), [Module 0 tests](../../Module0_v2/tests/test_gateway_api.py) | Implemented but not fully verified (local software); Not started / planned (GSM/LTE hardware and network) | Enable later after Module 0 public reachability/WireGuard, modem/SIM/power bench, Pi source sync and field failover/duplicate-free acceptance; keep `direct_ip`/`gateway_api` disabled until then |
| Stage C: website and patient views | [Website](https://github.com/tirthankardgen-cell/AMAR-Connect/blob/main/README.md), the [patient views, PDF and Firestore contract](../../AMAR-Connect/docs/PATIENT_HISTORY.md), and its tests | Implemented but not fully verified | Verify physical operator/GPS capture and Module 0 original-image transfer in the field. The dashboard supports profile correction, operator attribution and Storage images. Integrated model generation and field acceptance remain open. Staff access commissioning is tracked below |
| Stage C: website landing page and staff access | [Website release and access architecture, 11 December](AMAR_WEBSITE_ARCHITECTURE.md) | Implemented but not fully verified | The public home and private dashboard are deployed. The existing Blaze project hosts isolated staging. Hosted checks exercised MFA, administration, doctor approval, operator intake and correction, per-patient grants, private images, full-history PDF and revocation. Production rules are active and all 11 existing records were retained. The designated admin account has an enrolled phone. Real staff verification, patient authorization, physical gateway commissioning and field acceptance are open. [Staff runbook](../../AMAR-Connect/docs/STAFF_ACCESS.md) |
| Stage D: physical product integration | [Module wiring and bench status](../hardware/README.md), master Sections 4 and 15. Module 3 produced raw bridge and LiDAR readings on USB. BLE reconnect and a USB speech microphone have separate bench evidence. | In progress | Finish the four-cell mount, calibrate weight and height, and verify battery and dock operation. Tab integration, BP, GPS/camera, ECG electrical isolation and enclosure ingress testing remain open. |
| Stage E: standalone speech testing | [Speech tester](../../Speech_Test_Phase3/README.md), [Pi validation report](../../Speech_Test_Phase3/VALIDATION.md) | Implemented but not fully verified | Real live speakers, overlap/noise, sustained sensor/radio/thermal checks and English coverage required by the full plan |
| Stage E: patient-linked speech synchronization | Module 1 session-bound text captures, durable v3 delivery, gateway projection to Firestore, speaker-labelled website/PDF and emulator replay checks. Local Module 1 source now queues microphone audio for the existing Speech_Test_Phase3 worker, validates speaker-labelled transcript batches and links derived draft events to their source audio ([Module 1 speech tests](../../Module1_v2/tests/test_module1_speech.py), [Module 1 guide](../../Module1_v2/MODULE1.md#offline-speech-processing--16-december-2026)) | Implemented but not fully verified | Module 1 speech source is deployed (17 December) and the service reports speech enabled; exercise real Hindi/Bengali inference from physical tab microphone audio through `send`/`sync` to the gateway and Firestore, and confirm worker/model loading and latency/thermal/field quality. English and other master-target languages are not implemented; current local tests use a model-free fake worker |
| Stage F: documents, offline VLM and Qwen summaries | Master Section 14 and the dashboard report contract | In progress | Browser image storage and presentation are implemented. Commission the physical camera/SFTP/gateway image path. Offline VLM/LLM generation, model benchmarks and clinical review acceptance remain open |
| Field release acceptance | Master Sections 13 and 14.7 | Implemented but not fully verified | Full offline camp simulation and the combined hardware/software/data/field checks across the agreed scope |

## Owner-approved scope additions — 20 November 2026

These rows update planning scope, not live implementation/deployment acceptance.
See master Sections 7.5, 14.8 and 16 and the
[new patent-search brief](../research/patents/IMMORTALS_PATENT_SEARCH_BRIEF_INDIA_2026-11-20.docx).

| Workstream | Status | Acceptance / next decision |
|---|---|---|
| Consented patient/doctor access | Implemented but not fully verified | The 11 December staff release implements and audits doctor grants with consent or authority references, expiry and revocation. Approve real scopes and historical site mappings before clinical review. Patient self-service, organizational retention and recovery policy remain open. Offline device capture works independently of a staff login. |
| Nationwide multilingual application and transcription | In progress | The deployed tab loads 23 offline UI catalogs and native-script keyboards. Clinical terminology needs native-speaker review. Hindi/Bengali speech testing has separate standalone evidence. Integrated transcription and regional accent coverage still need per-language benchmarks. |
| Optional thermal respiratory-rate sensing, current product | Not started / planned | Research a thermistor/temperature sensor near nose/mouth; compare breathing cycles and invalid states with an appropriate reference. Include only if feasibility/validation succeed; no belt commitment or mandatory December gate |
| Blood glucose, B Immortals 2.0 only | Not started / planned | Next-product device/method/interface and reference validation; excluded from current product and 15 December prototype |
| Original-project disclosure/filing history | Not started / planned | Public disclosure and earlier filings unknown; obtain dated records before legal conclusions |

Historical inventory is an identification lead, not current stock or battery
verification. Train operators before dispatch under existing field acceptance;
training is not a patent novelty feature. No code, Pi, cloud, clinical or field
acceptance is established by this document adoption.

## Decisions and implementation differences

- **Module 1 — Raspberry Pi 5 main unit.** On 10 December the Pi was switched
  to the [headless Module 1 application](../../Module1_v2/MODULE1.md). Its software is
  **Implemented but not fully verified**. The Pi-hosted Wi-Fi and Bluetooth
  listeners, authenticated local status and concurrent development SSH were
  checked. Synthetic captures exercised the v3 gateway contract, recovery
  and media integrity. The old desktop Module 1 application is disabled. The headless
  Module 1 service reads isolated Nano ECG over UART and reserves ADS1115 A0 for battery
  telemetry. The single INA219 current monitor is allocated to the main pack as
  of 12 December 2026; Module 1 does not read 0x40 yet. Original media above
  4 KiB uses a queued SFTP path; gateway
  key enrollment and live transfer are open. The new three-module wiring is
  **In progress** at design review and **Not started / planned** for the
  recorded integrated bench acceptance. See the
  [main-unit wiring guide](../hardware/MODULE1_MAIN_WIRING.md)
  for the ECG cutover and four battery-fed branches. On 10 December the owner
  confirmed the Pi wall adapter is test equipment and both dock pairs are in stock.
  Battery-only Pi/XBee operation under load and a durable gateway acknowledgement
  on that power path remain open.

- **Module 2 — Raspberry Pi Zero 2 W touchscreen tab.** The [native kiosk](../../Module2_Tab/README.md) is
  **Implemented but not fully verified**. On 11 December 2026 the Zero booted into the
  1024 × 600 kiosk, completed the offline patient workflow and accepted taps and
  scrolling from a virtual USB touchscreen. The app switched among English and
  all 22 scheduled Indian languages. The [37 individual screen captures](../../artifacts/screenshots/module2/2026-12-10/README.md)
  use a fictional profile. Later on 11 December the mounted 1024 × 600 panel and
  three physical touch targets passed at 180°. The Zero joined the Pi 5's own
  access point and made authenticated requests. Isolated two-Pi tests exercised
  patient/session binding, retries and original-media readback. The [updated screen gallery](../../artifacts/screenshots/module2/2026-12-11/README.md)
  includes patient editing and encounter deletion. The powered camera returned
  silicon ID 0x5647. The Pi 5 also detected an OV5647 on each CAM/DISP port
  after separate boots. Both Pis received zero frames in 320 × 240 stream
  and still tests. Direct raw capture of the sensor's internal color bars
  also returned zero bytes on both Pi 5 ports with the same ribbon.
  Camera capture, native-speaker review, clinical sensors, audio, battery and dock acceptance remain open.
  Because that CSI socket was assumed damaged, an ESP32-CAM had served the
  tab's camera over the header UART (GPIO14/15). On 17 December 2026 a newly
  connected OV5647 Pi Camera Module was detected on the CSI port after a reboot,
  and produced a 1600 × 1200 JPEG still and 480 × 320 MJPEG preview frames. The
  ESP32-CAM backend, configuration keys and UART boot settings were retired; its
  firmware and guide are preserved in the
  [archive](../../archive/source-snapshots/module2-esp32-camera/README.md).
  Both preview and still capture use `--rotation 180` to match the physically
  inverted camera mounting. The camera-only build was synchronized to the tab
  and restarted. The physical touchscreen capture flow is ready for owner
  testing; true finger-on-glass capture verification remains to be recorded.
  The tab also drives a red aiming laser from GPIO23 while the body-temperature
  test is open, through an NPN low-side switch with a
  90-second safety release; the circuit is specified but not built, and the
  behaviour is not verified on the Zero.
  [Aiming circuit](../hardware/MODULE2_TAB_WIRING.md#aiming-laser--gpio23-with-an-npn-low-side-switch)
  Audible feedback is **Implemented but not fully verified** in the laptop
  source since 15 December 2026: named buzzer cues for taps, saves, completed
  encounters, errors, warnings, links, measurements, recording and sync;
  per-function switches and volume in App Settings; and a recording guard that
  silences routine cues while the microphones are open. The cue engine has
  local tests only; the one-beep GPIO17 check passed on the tab on 15 December,
  but the fitted buzzer type, PWM volume, acoustic distinctness and microphone
  bleed have not been checked.
  [Sound feedback plan](../planning/MODULE2_TAB_AUDIBLE_FEEDBACK_PLAN.md)
  On 16 December 2026 the tab source gained a redesigned home screen (two primary
  actions, taskbar language selector and Main unit/GPS/Cloud state, local greeting
  and clock, local-save footer), a five-second minimum startup splash that waits
  for initialization, and a redesigned Tab Hardware page (five peripheral status
  cards, two quick-test panels, a grouped action bar). An offscreen 1024 × 600
  render and the full `kiosk_flow` run cover them; the mounted panel, the physical
  buzzer, camera and MLX90614 have not been re-checked against this build.
  On 17 December 2026 the laptop source gained the redesigned camera flow
  (separate app camera-access permission and per-subject/document consent,
  honest hardware/permission/error states, live framing controls, original-photo
  review with Retake / Use This Photo, and camera release on exit) and the
  redesigned **Device & System Settings** page (integrated AMAR Field Unit panel
  with real module availability, System Information with live free storage,
  device clock and version, and Back / Refresh Status / Run Diagnostics /
  System Settings actions). Module 2 syntax checks and the 88 non-GTK unit tests
  pass. The full GTK `kiosk_flow` run (1024 × 600 fullscreen, touch targets,
  camera permission/consent/review, settings, 23 languages and glyph coverage)
  passed on 17 December 2026 under WSL2 Ubuntu 26.04 with Xvfb 1024 × 600 and
  GTK 3.24.52/PyGObject 3.56.2, and the [52 offscreen screen captures](../../artifacts/screenshots/module2/2026-12-17/README.md)
  were rendered from the same source. The camera screens use the test-only
  `FixtureCamera`, no physical camera, MLX90614 or other peripheral hardware was
  available on the render host, and nothing was synchronized to the tab. These
  screens remain **Implemented but not fully verified** until physical checks
  run on the tab.
  Later on 17 December 2026 the taskbar removed the main-unit status dot and
  switched the main-unit, GPS and cloud icons to green/amber/red state colours,
  with a struck-through red monitor when the main unit is disconnected; the
  header language selector was fixed to map and show all 23 language rows in its
  popover; visible timestamps moved to 12-hour AM/PM format and System Date & Time
  now ticks automatically; and App Settings gained a confirmation-gated
  **Developer options → Exit kiosk mode** control with **Return to kiosk mode**.
  The WSL2 GTK `kiosk_flow` run, Module 2 unit tests and offscreen renders cover
  these changes. Later on 17 December the source was synchronized to the tab
  through Module 1 at `10.73.1.25` (98 source files verified; release
  `60ad4532625a276b32b4`, with the intermediate release
  `e8ca815d31c65c792697` superseded after normalizing AM/PM to uppercase), the
  kiosk restarted from the new release, and a physical tab screenshot at
  1024 × 600 showed the green/red header status icons and the 12-hour `3:08 PM`
  clock while preserving local SQLite data and configuration. Physical touch,
  language-popover tap, kiosk-exit and camera/sensor verification remain open.
  Later on 17 December the **Developer options** and **Feedback tones**
  disclosures were rebuilt as full-width touch toggle headers (replacing the
  pointer-only `Gtk.Expander`) that scroll their opened body into view, and on
  Wayland the window now maps normally before entering fullscreen so server-side
  decorations and title-bar controls return after exiting kiosk mode. Release
  `3b5b6eb0e5177e32b093` was synchronized through Module 1 (98 source files
  verified) and restarted on the tab. Injected touch events on the physical tab
  confirmed that tapping anywhere on **Developer options** expands and collapses
  it, **Exit kiosk mode** shows its confirmation and leaves a decorated window,
  **Return to kiosk mode** restores fullscreen, and **Feedback tones** opens and
  scrolls into view. Camera/sensor checks and true finger-on-glass tests remain
  open. On 18 December 2026 the laptop source gained the redesigned **App
  Settings** page matching
  `docs/planning/ui/module2-tab/Modern AMAR General Settings Interface.png`: a
  fixed six-category sidebar (**General**, **Notifications & Alerts**, **Media**,
  **Data & Records**, **Users & Access**, **About**) with **Back** anchored at its
  bottom, a fixed shared taskbar, and a right content card that owns the only
  vertical scrollbar. Existing settings, handlers, persistence, localization and
  the **Developer options** disclosure were preserved; no pagination or **Next**
  control exists. CSS transitions and the category cross-fade respect
  `gtk-enable-animations=false`. Module 2 syntax checks, the 87 unit tests, the
  full WSL2 GTK `kiosk_flow` run and the 58-image offscreen 1024 x 600 capture
  driver passed; a 1024 x 560 probe confirmed the right card scrolls while the
  outer page does not. The General category was then refined to a compact teal
  **General Settings** banner with a tonal wave accent and five individually
  separated white preference cards matching the supplied card reference, with
  the content fitting without a right-card scrollbar at 1024 x 600. The **Add
  New Patient** and **Edit patient** forms were also redesigned on 18 December
  to match `docs/planning/ui/module2-tab/AMAR Add New Patient Keyboard Screen.png`:
  a top-left **Back** beside the heading, **Full name** with user icon, side-by-side
  **Age in years** (calendar icon) and **Phone (optional)** (phone icon), **Sex**
  as three equal rounded **Male** / **Female** / **Other** option cards with a
  pale-teal selected state, and the existing optional **Patient photo** flow below.
  The on-screen keyboard was rebuilt with Gboard-style letter rows, Backspace,
  teal Enter and Done, Shift, `?123` / `ABC`, punctuation, a wide Space labelled
  with the active language, a Hide keyboard key, numeric layouts for Age/Phone and
  native-script rows for the other 22 languages; focusing a field scrolls it into
  view while the footer Save stays accessible. Field labels, placeholders,
  accessible names, draft persistence, validation, camera return and Save/Back
  routing were preserved. The [18 December gallery](../../artifacts/screenshots/module2/2026-12-18/README.md)
  records seven light-theme App Settings category captures plus Add New Patient,
  letter-keyboard, numeric-keyboard and Edit patient captures. A WSL dark/Larger
  probe rendered the patient form, numeric keyboard and General settings without
  clipping. Later on 18 December 2026 the tab received release
  `712f00bc8656c55593a2` (110 source files, SHA-256 verified) through Module 1's
  jump path (`192.168.137.88` -> `10.73.1.25:22`), the `/home/pi/Desktop/AMAR_Tab`
  symlink switched from `207c45cd19cbb6b6dedf`, and the kiosk `app.py` restarted
  as pid 1937 while `lightdm` stayed active. Physical-tab 1024 x 600 `grim`
  captures showed the new **General Settings** banner and five cards and the new
  **Add New Patient** form and keyboard; virtual touch injection opened **Device
  & System Settings**, **App Settings** and **Add New Patient**. These screens
  remain **Implemented but not fully verified** on the physical tab: true
  finger-on-glass touch, camera, audio, buzzer and full field acceptance stay
  open. Body
  temperature, automatic capture, directory pruning and the 15 December tab
  release are **Implemented but not fully verified**. The tab, the Module 0
  dashboard and AMAR Connect display the MLX90614 reading as **Body temperature**
  in Fahrenheit while `object_c` stays in Celsius on the wire, in SQLite and in
  Firestore. Each guided measurement now records the first stable reading
  automatically and keeps the guide open; **Save Reading** finishes the
  measurement, **Retake** re-arms capture, and one latch prevents a duplicate.
  After a complete page pass over Module 1's directory, the tab prunes cached
  patients that Module 1 no longer lists, keeping drafts and patients still
  referenced by a session. The tab was switched to release
  `16722a4bd4ff6f8aea21` through Module 1 (76 files, `sha256sum -c` clean) and
  rendered the AMAR UI at 1024 × 600 with the Pi 5 link connected; a root-owned
  release directory that blocked the first cut-over was corrected to `pi:pi`.
  Module 1's access point now disables radio power save, holds associated
  clients for an hour of inactivity and reserves `10.73.1.25` for the tab, after
  the tab repeatedly dropped and rebooted during the cut-over. Local tab and
  AMAR Connect tests pass. The release already carries the label, Fahrenheit
  conversion and pruning; automatic capture was added afterwards. No device
  screenshot or bench run confirms the Fahrenheit screen or the pruning, the
  automatic capture is not on the tab, the website and the Module 0 dashboard
  are not redeployed, and no clinical validation supports a core-temperature
  claim.
  On 17 December 2026 local fixes also made the encounter checklist show body
  temperature in Fahrenheit, made Resume wait for a flushing audio chunk,
  required two matching complete directory sweeps before pruning cached
  patients, and removed the obsolete tab I²C `0x40` battery probe (that address
  belongs to the Module 1 pack monitor). Module 2 unit tests pass locally. Later
  on 17 December 2026 the deployed Module 2 links were verified through Module 1
  against 98 source files at release `60ad4532625a276b32b4`, which includes
  these fixes; physical display, touch, audio and cloud checks remain unverified.
  On 12 December the AMAR release was synchronized to the tab and the
  physical AMAR home screen rendered with the Pi 5 link connected at
  1024 × 600; the [12 December capture](../../artifacts/screenshots/module2/2026-12-12/README.md)
  records it.
  The stock-based circuit assigns one
  TP4056 and one MBR4045PT to the tab. It needs one additional 1S booster.
  The single INA219 is now allocated to the Module 1 pack, so the tab has no
  battery monitor. Verify its actual screen/processor load and the regulator
  ratings.
  On 18 December 2026 local source added automatic clock alignment: Module 1
  `live` returns its UTC time, the tab measures the offset from the `live`
  round trip, uses aligned timestamps for new captures, and shifts unaccepted
  local sessions, events, pending capture requests and the active audio chunk
  when the offset changes, requeueing captures that now fall inside the session.
  Module 2 unit tests pass locally; real tab-to-Module 1 automatic correction
  and the speech flow after a skewed boot remain to be verified after a source
  deployment. Earlier manual clock correction restored live Bengali
  transcription on the tab, but the local safeguard changes are not yet
  synchronized to either Pi.
  On 26 December 2026 the laptop source extended the tab locally, with no Pi
  source synchronization or deployment. **Patient Records** and **Choose
  Existing Patient** were redesigned toward the AMAR Connect patient directory:
  a heading with count pill, search entry with icon, 48 px **List view** /
  **Grid view** switch, **Refresh patient records** button, list column
  headings, touch-friendly rows and auto-fit grid cards (up to four columns at
  1024 x 600), and a centered empty state. Each entry draws a circular 48 px
  portrait masked with pure GdkPixbuf alpha compositing or initials on one of
  three pale tones, with name, stable ID or draft identity, age, sex and
  chevron; the patient profile header uses the same avatar at 64 px. Rows keep
  their existing accessible-name lookup and 12-per-page pagination. **Edit
  patient** now provides the **Patient photo** action with the existing
  permission, consent, preview and review flow under a separate
  `portrait-edit:<patient_id>` owner; the edit subject appears in the camera
  context banner, the pending portrait is stored only on **Save changes**
  (`portrait:<patient_id>`, plus `portrait_job:<register_job>` for still-draft
  keys), saving other fields keeps the existing portrait, and leaving the form
  discards the pending private copy. The Module 1 `edit_patient` request payload
  is unchanged and `Store.count_patients()` supplies the count pill. New English
  directory strings were added to `locales/en.json`; the other 22 catalogs fall
  back to English for these strings. Validation: `py_compile`, 101 WSL2 unit
  tests (including portrait payload/persistence, draft registration transfer
  and count checks), the full WSL2 GTK `kiosk_flow` run covering List/Grid and
  the edit-patient photo capture, and a 64-image offscreen 1024 x 600 capture
  run passed. The [26 December gallery](../../artifacts/screenshots/module2/2026-12-26/README.md)
  retains eleven captures. These changes remain **Implemented but not fully
  verified** on the physical tab; Pi sync, physical touch and camera hardware
  checks were not performed.
  [Tab wiring](../hardware/MODULE2_TAB_WIRING.md)

- **Module 3 — ESP32 weight and height station.** Firmware is **Implemented
  but not fully verified**. On 9 December the laptop received 36 consecutive
  LiDAR readings (77–83 mm) over USB and received both BLE characteristics
  across two connections. Channel A clipped. With the four cells on B/32,
  the ESP32 passed flash verification, returned counts and saved an empty
  tare. The 193 g response was inconsistent. Weight calibration is paused
  until the mount is ready. Height calibration, charge-and-run through the
  two-pin dock, eight-hour runtime and Pi integration remain open.
  On 17 December 2026 the firmware source was changed to refresh the DHCP
  fallback grace period from the last connected loop so a disconnect after a
  long session gets a fresh lease attempt. It was compiled with the cached
  Arduino CLI 1.6.0 (`esp32:esp32:esp32:PartitionScheme=huge_app`,
  `-DAMAR_HX711_INPUT_B=1`), flashed to `COM7` with verified hash, and booted
  with `HX711 input=B gain=32`; live telemetry streamed and Module 1 logged the
  station joining over Wi-Fi with its TCP link established. Weight and height
  calibration, dock runtime and hardware acceptance remain open.
  [Wiring](../hardware/MODULE3_SCALE_WIRING.md) and [bench results](../../Module3_Scale/tests/BENCH.md)

- **Two-way module synchronization, 15 December 2026.** Patient directories,
  clinical history and image originals are now synchronized in both directions
  between the Module 1 Pi 5 unit and the Module 0 gateway. Status:
  **Implemented but not fully verified** — the directory create/edit/delete round
  trip and the SFTP original link were exercised on the two Pis over the shared
  radio; cloud upload, cloud corrections and cloud deletion detection are still
  untested on the device, and no camera original exists yet.

  - Directory merges by `updated_at` plus `profile_revision`. A strictly newer
    copy wins, identical copies are a no-op, and equal revisions with different
    details are reported as a conflict where the gateway keeps its copy. Each
    module stores the conflict count and sync counts.
  - Module 1 pushes registrations and corrections as `patient_push` (up to eight
    per message) and receives a per-patient `patient_push_ack`. Submissions keep
    the immutable registration envelope, so an earlier capture never changes when
    a profile is corrected later.
  - Directory pulls use a durable cursor (`patient_list_request.since`); the
    legacy `offset` request is still answered for an older Module 1.
  - The gateway creates missing cloud patient documents once and never overwrites
    cloud `name`/`age`/`sex`. Staff `profile_edits` are applied to the gateway cache
    with a higher local revision and reach Module 1 on the next pull.
  - Clinical history (transcript/care/note/input) is pulled into Module 1's
    `m1_history` without `original_base64` and served by the new `history_remote`
    op. Module 1 keeps only the newest cloud entry per patient; Module 2 caches
    that single entry and shows it as **Latest cloud history** on the patient
    profile. The tab-side display awaits its next device session.
  - Image originals move over the shared gateway SFTP inbox both ways. Module 1
    fetches cloud/staff originals from a media manifest, verifies size and SHA-256,
    and deduplicates by name.

  Remaining work: device-side corrections are not yet surfaced to the website as
  staff-visible corrections (the cloud keeps registration fields and
  `profile_edits` for audit); Module 2 media presentation; the latest-cloud-history
  display needs its device session; and all Pi,
  radio, SFTP, Firebase and field acceptance.

- **15 December prototype milestone, owner clarification on 16 November 2026:**
  demonstrate working hardware and software on green double-sided prototyping
  board, with a rough/cardboard case mock-up if useful. Fabricated enclosure and
  field-ready product are later work. Prefer inexpensive common modules sourced
  through Chandni Market/Robu and separate harder-to-source purchases. Automatic
  BP transfer is required: build with a suitable pressure module, or inspect and
  integrate a consumer BP machine as a fallback. Both routes need implementation
  evidence; internal wires are not assumed to provide a supported Pi interface.
  See master Section 3.5. The combined offline demonstration remains open.
  The owner requests a costing for the principal and retains sold-out camera
  choices for Chandni Market/Robu comparison. The 16 November
  [purchase-only costing](../hardware/bom/history/Immortals_Purchase_Only_BOM_Dec15_2026-11-16.xlsx)
  contains 35 priced component/alternative rows, both camera choices and two BP
  routes, with one of each counted in the selected total. Default cost is
  INR 10,593.50 including listed GST and provisional main-power parts, excluding
  shipping and unspecified integration parts. Local costing validation is
  **Done and verified**, 16 November, with
  [evidence](../../artifacts/validation/PURCHASE_BOM_2026-11-16.md).

- **Speech languages and model:** Bengali, Hindi and English remain initial integrated targets. The 20 November roadmap also covers a multilingual app and staged Indian/local-language/dialect/accent expansion (master Section 14.8).
  Its expanded sections require model selection by actual Pi benchmarks. The
  standalone tester currently uses IndicConformer INT8 and Sherpa-ONNX for Hindi
  and Bengali, with native/Roman display. On 16 December 2026 Module 1 source
  gained a persistent offline speech queue that invokes that tester as an
  isolated `_serve` worker and saves conservative, session-linked transcript
  events with draft/release semantics; its status is **Implemented but not
  fully verified** because only model-free laptop tests have run, real Pi/tab
  inference and end-to-end delivery are unverified, and English remains
  unsupported. It is local testing/implementation
  evidence, not an integrated multilingual patient release. Whisper references remain dated
  candidates/earlier plans; the organization keeps the installed tester intact.
- **Sensor retention:** the master prioritizes patient measurements and marks
  DHT22/BMP180 as removal candidates. The current code retains those prototype
  groups. Final inventory, physical removal, schema compatibility and regression
  testing remain an implementation work item. MLX90614 retention is provisional.
- **Peripheral choices:** weight, height geometry, BP device, GPS/camera,
  power/isolation and enclosure decisions remain in master Section 15. The local
  speech reports identify a tested external USB microphone.
- **Superseding physical design, 16 November 2026:** the owner specifies a
  suitcase with inside-lid solar, a detachable Pi Zero 2 W touchscreen/camera/
  two-INMP441/IR-temperature/laser control unit, and one detachable ESP32
  Bluetooth scale with four load cells and a telescopic LiDAR height stand.
  Pi 5 remains in the suitcase for main inference, GPS, Zigbee and other retained
  wired sensors. Scale battery target is eight hours and two magnetic pogo-pin
  sets are requested. See [master Section 3.4](AMAR_MASTER_PROJECT_DOCUMENT_v2.md)
  and [dated hardware notes](../../archive/documentation/2026-12-09/hardware/PROTOTYPE_ARCHITECTURE_2026-11-16.md).
  The owned Pi 5, Zigbee module, solar panel, main battery and Waveshare 7-inch
  touchscreen are excluded from new purchase totals. Reuse the display in the
  detachable control unit and add one green double-sided prototyping board.
  Main battery label is pending. Generalized 3S/4S BMS/charger choices and
  1500/5000/5200 mAh examples are owner-authorized provisional planning.
  Provisional [Excel BOM](../hardware/bom/history/Immortals_Prototype_BOM_2026-11-16.xlsx)
  research and local workbook validation are **Done and verified** on 16 November,
  with [recorded evidence](../../artifacts/validation/BOM_RESEARCH_2026-11-16.md).
  At the 16 November review, mechanical design was **In progress** and integrated
  hardware testing was **Not started / planned**. The module entries above
  record the December bench results.
- **Data and connectivity:** patient IDs use `IMM-YYYYMMDD-DEVICE8-COUNTER`;
  sessions and submissions use separate identities. Gateway acceptance follows
  durable storage and is separate from cloud completion. The gateway owns
  Firebase credentials and upload operations. Module 1 persists a fixed
  `device_id` (`AMAR-M1-PROTO-001` for the prototype) separately from the radio
  `sender_id` and carries it through events, patients, readings and Firestore.
- **Dual-connectivity target, 29 December 2026:** the owner adopted the
  [Dual-Connectivity Implementation Plan](AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md)
  as the target architecture, with Zigbee primary today and the GSM/LTE direct-IP
  fallback disabled until hardware and network provisioning. Module 1 selects
  from configured transports automatically and preserves event identity across
  retries; Module 0 keeps one validation/store/dedup/cloud path for every
  transport. See the dated status entry and workstream row above for local
  verification and open steps.
- **Access:** temporary public website behavior is recorded in the master and
  component notes. The organization adds no access-policy change; follow the
  master's release review and current owner instructions for later work.

## Keeping this index current

Use the master's four status categories and attach dated evidence before moving
an item to **Done and verified**. Distinguish model-free local tests, reference
audio benchmarks, actual Pi checks, cloud checks, and full field acceptance.
Update this index when implementation changes; keep the master as the main plan
and retain dated historical documents and original validation evidence.

## Document organization update — 17 November 2026

BOM source files are consolidated in the [BOM index](../hardware/bom/README.md). The
16 November amounts and local validation above describe the preserved historical
workbooks. The later editable workbook and automatic-inflation print checklist
have different scopes/totals and are separately identified there. Organization
does not establish new procurement, hardware or Pi acceptance.
