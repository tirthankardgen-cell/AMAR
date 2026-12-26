# AMAR — Device App UI/UX and Workflow Specification

**Document type:** Product and implementation specification\
**Version:** 1.0\
**Prepared:** 10 December 2026\
**Status:** Proposed UI/UX baseline for implementation and review\
**Target interface:** Detachable touchscreen control unit running a full-screen AMAR application

**Owner update, 10 December 2026.** Build and deploy the Module 2 UI on the available Zero 2 W. The display and separate USB touch lead will be connected later. Use the AMAR web dashboard theme, minimal screen layouts and professional line icons. Support English and all 22 Eighth Schedule languages in the operator interface. Save each screen as an independent full-size PNG in the project for review. These choices supersede the original olive theme and three-language interface baseline below. [Implemented app](../../Module2_Tab/README.md) · [Screen gallery](../../artifacts/screenshots/module2/2026-12-10/README.md)

---

## 1. Purpose

This document defines the user experience and screen workflow for the AMAR portable health-screening device. It is intended to be handed to the development/design agent as the primary UI implementation brief.

The app should feel like a small, purpose-built tablet operating system rather than a conventional desktop Linux application. The operator should see only the AMAR interface after boot—not the Linux desktop, terminal, taskbar, or system windows. All primary interaction is touch-first and includes an on-screen keyboard.

The interface must be usable by a health-camp worker who may not have advanced medical or technical knowledge. Each measurement should explain what to connect, where to place it, what a good signal looks like, when the reading is ready, and what to do next.

The app is a data-collection and decision-support interface. It must not claim to diagnose a disease, certify that a person is healthy, prescribe treatment, or replace a qualified clinician.

## 2. Architecture the UI must respect

The screen is part of a multi-device system. Do not implement the touchscreen as if it owns every sensor, model, database, or network connection.

| Component | UI/application responsibility |
|---|---|
| **Detachable control unit — Raspberry Pi Zero 2 W** | Runs the touchscreen app; handles touch input, virtual keyboard, camera capture, microphone capture, operator interaction, local draft recovery, and presentation of status/results. |
| **Module 1 main unit — Raspberry Pi 5** | Authoritative owner of patient IDs and monitoring sessions; aggregates sensor data; performs main local processing and offline AI inference; persists patient-linked records and the Module 1 outbox; manages Zigbee forwarding. |
| **Detachable scale/height station — ESP32** | Measures weight and height and sends readings, timestamps, and quality/status information to the Pi 5 over Bluetooth/BLE. |
| **Module 0 gateway — Raspberry Pi** | Receives Module 1 records over Zigbee, durably stores them, and uploads to Firebase when internet is available. |
| **Firebase and website** | Cloud storage and remote patient dashboard. The control unit and Module 1 must not contain Firebase service-account credentials or upload directly to Firebase. |

### 2.1 Local links and connectivity states

Show the links as separate statuses. Never combine them into one vague “Internet” icon.

1. **Control unit ↔ Pi 5:** local Wi-Fi connection used for images, audio, larger responses, and app/device communication. Bluetooth may carry lightweight control/status data where configured.
2. **Scale ↔ Pi 5:** Bluetooth/BLE connection to the ESP32 measurement station.
3. **Module 1 ↔ gateway:** Zigbee connection. This indicates whether records can be forwarded to Module 0, not whether the internet is available.
4. **Gateway ↔ cloud:** internet/Firebase upload status. Module 1 may be offline and still successfully deliver to a gateway that later uploads.

The app must continue to support patient selection from the local cache, local capture, local saving, and queued records when internet or gateway connectivity is unavailable. If the control unit loses its local connection to the Pi 5, show a clear disconnected state and preserve any in-progress capture as a recoverable draft. Do not silently assign it to a different patient after reconnection.

### 2.2 Kiosk application behavior

- Launch the AMAR app automatically when the control unit starts.
- Open in full-screen/kiosk mode and hide the normal Linux desktop.
- Keep a protected maintenance/exit route for authorized technical staff; do not expose a normal desktop-exit button to operators.
- Prevent accidental app closure during patient recording.
- Recover the last safe screen or an explicit “Recover unfinished session?” prompt after an unexpected restart.
- Use the actual touchscreen dimensions and verify the layout on the deployed display. The current project target includes a 7-inch, 1024 × 600 touchscreen; confirm the exact display model and resolution during integration.

**Superseding update, 17 December 2026:** the developer exit route is a collapsed **Developer options** section in **App Settings** with a confirmation-gated **Exit kiosk mode** action. The disclosure uses a full-width touch button, not a pointer-centric GTK expander, and scrolls the opened body into view. It unfullscreens the app with the window title-bar controls until **Return to kiosk mode** is chosen and always returns to kiosk mode on the next launch, leaving the operator taskbar free of a desktop-exit button. The taskbar status icons use green for connected/available/online, amber for connecting/waiting and red for disconnected/unavailable, with a diagonal strike on the main-unit monitor when disconnected; the main-unit status dot is removed. Visible timestamps use 12-hour AM/PM time, and the taskbar language selector opens the full 23-language list and applies the chosen language immediately.

## 3. Product and interaction principles

1. **One obvious next step:** every screen has one visually dominant primary action.
2. **Touch-first:** large controls, generous spacing, no hover-only actions, and no tiny desktop-style menus.
3. **Plain language:** use “Place finger on the sensor” rather than unexplained technical terminology.
4. **Progressive disclosure:** show essential information first; place advanced details and diagnostics behind expandable sections.
5. **Patient context always visible:** during an active encounter, show the patient's name and ID persistently.
6. **Capture is explicit:** the operator can see whether a sensor, camera, microphone, or document workflow is active.
7. **No fabricated values:** unavailable, disconnected, invalid, poor-quality, and stale readings must remain visibly distinct from valid measurements.
8. **Offline-first:** local save must not depend on a gateway or internet connection.
9. **Separate capture from synchronization:** saving a patient record, gateway acceptance, and cloud upload are different events and must be labelled separately.
10. **Safe AI presentation:** AI output is informational, source-linked, visibly uncertain where appropriate, and subject to human review.

## 4. Navigation model and app shell

### 4.1 Main navigation

Keep the home screen simple. It should have two large primary tiles:

- **Start Screening** — choose an existing patient or add a new patient, then start an encounter.
- **Patient Records** — search and open locally available patient records and previous encounters.

**Superseding update, 16 December 2026:** the operator approved a two-tile home in place of the earlier three-tile version. **Device & Settings** moved to the taskbar gear, and no separate screening-history tile was added. The taskbar also carries the language selector and main-unit, GPS and cloud state.

A small **Saved / Sync** indicator should remain visible on the home screen and open the pending-record queue. It may be a compact status card rather than a fourth large home tile.

When an encounter is active, provide a persistent, clearly visible **Return to Encounter** action instead of allowing a new encounter to replace the current one.

### 4.2 Persistent top status bar

Use a compact top bar that can appear on the home screen, patient screens, and encounter screens. It should show:

- AMAR logo/name and current app state.
- Current time and date (device-local time, with capture timestamps stored in a consistent machine-readable format).
- Control-unit battery and main suitcase battery, shown separately when each is measurable.
- Pi 5 connection state.
- Scale/BLE state when relevant.
- Zigbee-to-gateway state.
- Gateway/cloud upload state where known.
- GPS fix state, with a tap/expand action for location details.
- A settings or quick-status icon.

Use short labels and distinct symbols. Do not show a green “connected” state just because one of several network links works.

**Superseding update, 16 December 2026:** the kiosk taskbar keeps the AMAR identity, the language selector, an icon-and-label **Main unit**, **GPS** and **Cloud** summary, and the settings gear. Main-unit, scale, Zigbee, battery and gateway detail moved into **Device & Settings → Device Status** so the taskbar stays readable at 1024 × 600; the date and time now sit on the home screen instead of the taskbar.

### 4.3 Navigation safeguards

- A Back action returns to the previous logical screen without discarding entered data.
- Leaving an active encounter prompts the operator to keep it open, save a draft, or end it. Never silently discard patient data.
- Changing patient must end or explicitly suspend the previous encounter and create a new session context. All queued readings retain the patient/session IDs stamped when captured.
- A timeout/auto-lock may be configured later, but it must not interrupt an active measurement or audio capture without warning.

## 5. End-to-end workflow overview

```mermaid
flowchart TD
    A[Device powers on] --> B[AMAR kiosk app opens]
    B --> C[Home screen]
    C --> D[Start Screening]
    D --> E{Patient exists?}
    E -->|Yes| F[Search and select patient]
    E -->|No| G[Add patient details]
    G --> H[Optional patient photo]
    H --> I[Save patient and assign stable ID]
    F --> J[Confirm patient identity]
    I --> J
    J --> K[Create monitoring session]
    K --> L[Consent and encounter setup]
    L --> M[Measurement checklist]
    M --> N[Select a measurement]
    N --> O[Guided measurement instructions]
    O --> P[Acquire signal / receive measurement]
    P --> Q{Reading valid and stable?}
    Q -->|No| O
    Q -->|Yes| R[Review and save this measurement]
    R --> M
    M --> S[Capture documents / images / notes]
    S --> T[Stop and finalize audio capture]
    T --> U[Review encounter]
    U --> V[Optional offline AI summary and suggestions]
    V --> W[Operator reviews and confirms]
    W --> X[Save fixed patient-linked record locally]
    X --> Y[Saved successfully / sync status]
    Y --> Z[Send to gateway or keep pending]
    Z --> AA[Return to Home]
```

The operator can skip measurements that are not required or not available. The app must show the skipped/unavailable state in the final review rather than treating it as a measured zero.

## 6. Screen-by-screen specification

## 6.1 Screen 0 — Startup and device readiness

**Purpose:** Show that the device is starting and identify any blocking problems before the operator begins.

Show:
- AMAR logo and short startup message.
- “Connecting to main unit…” with a progress/state indicator.
- Control-unit battery and main-unit connection state when available.
- A concise warning if a required service is unavailable.

Do not hold the operator indefinitely on a spinner. After a bounded connection attempt, offer a clear state such as **Main unit unavailable — retry** and explain which functions cannot be used. The app must not pretend that sensor acquisition is working when the Pi 5 is disconnected.

## 6.2 Screen 1 — Home / AMAR OS

**Visual direction:** polished tablet home screen, not a desktop dashboard. Keep the interface calm, uncluttered, and premium.

Suggested layout:

- Top: AMAR identity, date/time, connection summary, battery indicators.
- Main area: two large tiles — **Start Screening**, **Patient Records**.
- Lower strip: pending records count, last successful gateway acceptance, and a **Sync Saved Data** action when pending records exist.
- If an encounter is unfinished: show a prominent **Resume Encounter** card with patient name/ID and last activity time.

**Superseding update, 16 December 2026:** the implemented home shows the device-local date and time beside a time-of-day greeting, keeps exactly two primary cards, and uses a footer with **Saved locally** and the live pending-sync count. **Device & Settings** moved to the taskbar gear. The same update added a five-second minimum startup splash that leaves only after initialization finishes, and a redesigned **Tab Hardware** diagnostic page with five peripheral status cards, two quick-test panels and a grouped action bar.

The home screen should not show a large wall of live medical data. Its job is to help the operator begin the correct task quickly.

## 6.3 Screen 2 — Choose or add a patient

After **Start Screening**, present two clear options or tabs:

- **Choose Existing Patient**
- **Add New Patient**

### Existing patient

- Search by patient name or exact patient ID.
- Use the virtual keyboard when the search field receives focus.
- Show patient name, stable ID, age, sex, and optional photo thumbnail in each result.
- Duplicate names must be distinguishable by patient ID and any other available profile detail.
- Require the operator to select the exact record; do not start a session directly from a search result.
- Display a patient confirmation screen before beginning the encounter.

### New patient

Required profile fields from the current project data contract:

- Full name.
- Age.
- Sex (use the approved project choices, including “Other” and “Prefer not to say”).

Optional fields, subject to the project's privacy policy:

- Patient photograph.
- Phone/contact number.
- Short profile note or other approved demographic detail.

Keep the initial form short. Do not add unnecessary sensitive questions to the registration screen.

**Superseding update, 18 December 2026:** the implemented **Add New Patient** screen follows `docs/planning/ui/module2-tab/AMAR Add New Patient Keyboard Screen.png`. The content panel has a left-chevron **Back** beside the **Add New Patient** title, then **Full name** (`Enter patient name`), side-by-side **Age in years** (`Enter age`) and **Phone (optional)** (`Enter phone number`) with leading user, calendar and phone outline icons, and **Sex** as three equal rounded touch cards: **Male** (selected pale teal with a teal user badge), **Female** (Venus outline) and **Other** (circle outline). The existing optional **Patient photo** flow stays below the sex row, and **Edit patient** reuses the same form with a top **Back** and **Save changes**. The data layer still accepts the approved project sex choices including `Prefer not to say` for stored records, even though the compact registration screen presents the three reference cards. Validation, draft persistence, camera return and Save routing are unchanged. Field labels remain the accessible names while the visible placeholders use the supplied hint copy.

**Superseding update, 26 December 2026:** **Choose Existing Patient** and **Patient Records** now share the AMAR Connect patient-directory layout. A heading and subtitle sit beside a live count pill (`N patient(s)`), followed by a white rounded surface containing a search entry with a search icon, a 48 px **List view** / **Grid view** switch with a teal active segment, a **Refresh patient records** button and the results. List view adds **Patient & ID** and **Age & sex** headings; Grid view auto-fits up to four cards across at 1024 px. Each row or card shows a 48 px circular stored portrait (alpha-masked) or initials on one of three pale tones, patient name, stable ID or draft identity, age, sex and a chevron, with an accessible name such as `Open patient record <name>, <identity>`. Remaining results page with **Previous** / **Next** twelve at a time, and unmatched searches show a centered users icon and **No matching patients on this tab**. **Edit patient** now offers the same optional **Patient photo** action as **Add New Patient** below the sex row, with a 48 px circular preview; captured portraits are saved only with **Save changes** and leaving without saving discards the pending private copy.

### Virtual keyboard implementation

**Superseding update, 18 December 2026:** the touch keyboard matches the supplied Add New Patient reference with separated rounded near-white keys and differentiated functional keys. The English layout has `q w e r t y u i o p` + **Backspace**, indented `a s d f g h j k l` + teal **Enter**, **Shift** + `z x c v b n m` + `.` + **Hide keyboard**, and `?123`, comma, a wide **Space** key labelled with the active language, a punctuation/symbols key and teal **Done**; there is no suggestion bar or predictive chips. **Shift** toggles letter case, `?123` and its **ABC** return switch symbols/punctuation, **Backspace** deletes, **Space** inserts a space, **Enter** advances to the next focusable entry or hides the keyboard, and **Done** / **Hide keyboard** dismiss it. Age and phone fields open a numeric layout with digits, `+`, **Backspace**, **Enter** and **Done**. The other bundled scripts use their `languages.py` native rows with the same functional keys. Keys do not take focus on click, focus changes redraw the keyboard, and focusing a field scrolls it clear of the keyboard while the footer Save action stays reachable. Motion remains limited to the app's short reduced-motion-aware CSS transitions and the `gtk-enable-animations=false` opt-out.

### Patient photo capture

**Superseding update, 17 December 2026:** the implemented camera flow starts with an app camera-access permission step that is separate from the per-subject/per-document consent. **Not Now** or **Back** returns to the registration draft without discarding it, and the photo stays optional without a **Skip Photo** button on the camera page. The camera page asks for explicit permission to photograph before enabling **Open Camera**; preview starts only after consent. It shows honest states for unavailable hardware, disconnected camera, denied access and capture errors with an explicit retry path. Live preview uses the single rear camera with no source-flip, document-scan or gallery placeholders; supported controls (**Grid** and the real **Ratio** set; the Pi Camera Module has no lamp, so no **Flash** control appears) sit on the right, the shutter is bottom-right and **Back** is bottom-left. Review offers only **Retake** and **Use This Photo**. Retake deletes the rejected file and reopens preview; accepting persists the original JPEG against the patient or encounter and releases the camera when leaving the screen. Since 26 December 2026, captures started from **Edit patient** use a separate `portrait-edit:<patient_id>` owner, show the edit subject (`name · identity`) in the context banner, and render the request as a document-free patient photo; **Use This Photo** replaces the pending preview on the edit form and writes `portrait:<patient_id>` only when **Save changes** is tapped. A still-draft patient's override is also carried on `portrait_job:<register_job>` so registration completion keeps the newer portrait. The existing optional photo remains skippable from **Edit patient** without changing the stored portrait.

- Provide **Take Photo** and **Retake** actions.
- Show a camera preview with a visible capture button.
- Allow **Skip Photo**; the photo must not be mandatory for registration.
- Show the captured image and ask the operator to confirm it before saving.
- Keep patient portrait capture separate from medical-report/document capture.
- Obtain the appropriate patient notice/permission before taking or storing an identifiable photograph.
- Do not implement face recognition or use the photo as an identity-verification mechanism.

### Patient ID and save behavior

- Generate and persist the stable patient ID according to the current AMAR ID contract: `IMM-YYYYMMDD-DEVICE8-COUNTER`.
- The Pi 5 is the authority for patient/session records in the updated detachable-control-unit architecture. The Pi Zero must request/receive the ID from the Pi 5 rather than independently inventing a conflicting final ID.
- If the Pi 5 is temporarily unavailable, save an explicitly marked local registration draft with a temporary internal draft identity and reconcile it before creating the final patient record. Do not present a temporary ID as a confirmed permanent patient ID.
- Show a success confirmation with patient name and ID.

## 6.4 Screen 3 — Patient confirmation and encounter setup

Show a clear identity summary:

- Patient photo or initials.
- Patient name.
- Patient ID.
- Age and sex.

Primary action: **Start Encounter**.

Secondary action: **Back / Change Patient**.

On confirmation:
- Create a new, unique monitoring session ID.
- Record the start time and device ID.
- Bind all subsequent measurements, images, notes, transcripts, and AI outputs to this patient and session.
- Keep the patient/session context immutable for each capture event, even if processing or synchronization happens later.

### Recording notice and consent setup

Before microphone or camera capture, show a concise notice explaining what will be captured and why. Provide separate controls for:

- **Conversation recording and transcription** — optional; off unless the operator explicitly enables it and the required notice/consent has been handled.
- **Patient photo / document capture** — performed only when the operator takes the relevant image.

The operator can run a vitals-only encounter with microphone recording disabled.

When conversation recording is enabled, the microphone begins only after the operator presses **Start Encounter / Start Recording**. Show a persistent recording indicator, an elapsed timer, and a visible **Pause/Stop Recording** control. Never record in the background before the active patient session or continue recording after the session ends.

## 6.5 Screen 4 — Encounter workspace / measurement checklist

This is the main working screen during a patient visit.

### Header

- Patient name and stable ID.
- Encounter start time / elapsed time.
- Recording indicator if audio capture is active.
- Pi 5 connection state.
- **End Encounter** action (with confirmation).

### Measurement checklist

Show each supported measurement as a large card with:

- Measurement name.
- Small illustration/icon.
- State: **Not started**, **Ready**, **Measuring**, **Recorded**, **Needs attention**, **Skipped**, or **Unavailable**.
- Latest valid reading and unit, if captured.
- **Measure** or **Review** action.

The initial logical measurement list should support these modules, but only enable a module when its hardware interface and validation state are configured:

| Measurement card | Expected content and presentation |
|---|---|
| **Heart Rate** | Optical heart rate from MAX30102, in bpm, with signal-quality state. |
| **SpO₂** | Estimated oxygen saturation from MAX30102, in %, clearly labelled as an estimate and accompanied by signal-quality state. |
| **ECG** | Live waveform and any derived rate in a separately labelled field. Enable patient-connected capture only after the full ECG power/signal isolation arrangement is verified and approved. |
| **Temperature** | Clearly label the current sensor result as **infrared surface temperature** unless the final sensor, geometry, calibration, and clinical validation support a different claim. |
| **Blood Pressure** | Systolic/diastolic values and units from the selected, integrated BP method. Do not infer BP from the BMP180 or a raw pressure sensor without the full validated measurement method. |
| **Weight** | Value and unit received from the Bluetooth scale station; include connection and stability/quality state. |
| **Height** | Value and unit from the configured ToF/LiDAR height arrangement; include geometry/quality validity. |
| **Additional / future tests** | Expandable area for approved future measurements. Hide modules that are not installed or not supported in the current build. |

The operator can select only the tests needed for the patient. Provide **Select All Available** only as a convenience, not as a requirement.

**Dated owner decision (15 December 2026):** the temperature card and guided screen are labelled **Body temperature** and the value is shown in Fahrenheit (stored captures keep Celsius in `object_c`). The MLX90614 sensor name and the infrared surface-measurement qualifier stay in the field detail, and the warning against presenting it as a validated core body temperature still applies.

### Checklist behavior

- A successfully saved measurement gets a visible check mark and timestamp.
- A reading needing attention must not receive a success check mark.
- A skipped measurement remains labelled **Skipped** and may request a reason (optional/configurable).
- An unavailable sensor must say why where known (for example, “Scale not connected”).
- The app must preserve old measurements as historical records; a new capture must not silently overwrite a prior capture.
- The operator can reopen a card to inspect details or retake it before finalizing the encounter.

## 6.6 Screen 5 — Guided measurement flow

Every measurement uses a consistent step-by-step screen pattern. Replace the illustration and instructions for each sensor, but keep the interaction structure familiar.

### Standard screen structure

1. **What to do:** one short instruction in plain language.
2. **Illustration:** clear diagram or short animation showing the sensor and correct placement.
3. **Connect / position:** show whether the hardware is detected where that status is available.
4. **Live acquisition:** show a signal indicator, live value when meaningful, and a quality label.
5. **Ready state:** show a clear “Reading stable” or “Ready to save” state only after the configured quality/stability checks pass.
6. **Save / Retake:** operator confirms the reading, or retries it.
7. Return automatically to the encounter checklist after a successful save.

Do not use color alone to communicate success or errors. Pair color with text and an icon.

### Example: Heart Rate and SpO₂

**Instruction screen:**
- “Connect the finger sensor.”
- Diagram showing the correct finger placement and orientation.
- “Keep the finger still. Do not press or move the sensor.”

**Acquisition screen:**
- Show sensor detected / waiting for finger / signal acquiring / poor signal / stable.
- Show optical waveform or pulse indicator when available.
- Display heart rate (bpm) and estimated SpO₂ (%) only when the signal-quality algorithm supports them.
- A stable result should remain stable for the configured interval (the current patient-recording specification uses a three-second stability period).

**Save screen:**
- Show the value, unit, capture time, and quality label.
- Primary action: **Save Reading**.
- Secondary action: **Retake**.

### Example: ECG

- Show a diagram of the electrode placements and the cable labels.
- Show lead connection/lead-off status where wired.
- Display the real filtered waveform; do not draw a decorative or simulated waveform as if it were a real reading.
- Keep ECG-derived rate separate from optical heart rate.
- Mark tentative/unreliable calculations as such. If no usable waveform/peaks exist, show unavailable rather than a made-up number.
- **Safety gate:** the app must keep human-connected ECG capture disabled until the complete patient-isolation arrangement is verified. A separate supply alone is not sufficient if signal, ADC, USB, ground, charging, or another connection bypasses the isolation barrier.

### Example: Infrared temperature

- Explain where to aim the sensor and the required distance/orientation from the selected body surface.
- Show sensor-ready state and measurement stability.
- Label the result **Infrared surface temperature** unless a clinically validated configuration permits a stronger label.
- Show unit (°C), timestamp, and quality/status.

### Example: Blood pressure

- Show how to wrap and position the cuff, including arm positioning.
- Show pump/cuff progress if available and explain when the patient should remain still.
- Display systolic and diastolic values only when the integrated BP method reports a complete valid result.
- Do not expose a raw pressure sensor value as a blood-pressure reading.
- If BP integration is not complete, show **Not available in this build** rather than a non-functional measurement button.

### Example: Weight and height

- Show a diagram for standing position and the required scale/height-station setup.
- Confirm the ESP32 station is connected before starting.
- Show platform stability and height-sensor validity.
- Display units clearly (kg and cm, or the configured units).
- Reject unstable, out-of-range, or invalid sensor returns; do not calculate a plausible height from an invalid distance.

## 6.7 Screen 6 — Conversation recording and transcript

Conversation capture is an optional part of an encounter, not a hidden always-on feature.

When enabled:
- Show a visible **Recording** indicator and elapsed time on every encounter screen.
- Provide **Pause**, **Resume**, and **Stop** controls.
- On stop, show transcription status: **Queued**, **Transcribing offline**, **Ready for review**, **Needs attention**, or **Failed**.
- Support the project's target languages: Bengali, Hindi, and English. Show the detected/selected language where available; allow correction when detection is wrong.
- Use session-scoped speaker labels such as **Speaker 1** and **Speaker 2** unless a real identity has been verified or manually confirmed.
- Let the operator review and correct obvious transcription errors before finalization where feasible.
- Mark unclear, overlapping, or low-confidence speech as uncertain. Never invent words or claim a speaker is the patient/doctor without evidence.
- Audio processing and transcription must not freeze sensor acquisition, the UI, or Zigbee transmission.

If offline processing is still running when the operator finalizes the vital record, preserve the pending transcript job and attach its patient/session identity. Do not hold vital-record saving hostage to slow speech inference.

## 6.8 Screen 7 — Medical documents, injury images, and attachments

Provide a distinct **Images & Documents** section in the encounter checklist.

Allowed capture categories may include:
- Existing prescription.
- Laboratory report.
- X-ray or scan image.
- Other medical document.
- Photograph of an injury/body area, when appropriate and permitted.

Interaction:
1. Choose the category.
2. Show the camera preview.
3. Capture the image.
4. Offer **Retake**, **Use Photo**, and **Cancel**.
5. Ask for a short optional label/note.
6. Save the original image and link it to the active patient and encounter.
7. Show a thumbnail and capture timestamp in the encounter.

**Superseding update, 17 December 2026:** **Images & Documents** uses the same permission, subject/document consent, live-preview and review component as patient photo capture. **Use This Photo** saves the original JPEG as an encounter image and returns to the documents screen; **Retake** deletes the rejected capture; all hidden or rejected captures are removed and the camera is released on leaving the screen. Category and optional note selection remain on the documents screen. Hardware absence and camera errors stay explicit and are never replaced with a simulated feed.

Requirements:
- Preserve the original image. Do not silently replace it with an enhanced or AI-processed copy.
- If cropping, rotation, or enhancement is offered, preserve the original and save the edited version separately.
- Show blur/glare/cropping warnings where image quality analysis is available.
- Obtain appropriate permission before photographing a patient, body part, or personal medical document.
- Large image transfer must not block vital-sign delivery. Queue images and use the separately designed local Wi-Fi/gateway transfer path; do not assume Zigbee is suitable for full-resolution photos.

## 6.9 Screen 8 — Encounter review

Before final submission, show one organized review screen.

Sections:

1. **Patient and encounter:** name, patient ID, session ID (advanced details may be collapsed), start/end time, and operator identity if enabled.
2. **Measurements:** every selected test with value, unit, source, capture time, and quality/status.
3. **Not recorded:** skipped, unavailable, disconnected, poor-quality, or pending measurements.
4. **Conversation:** recording duration, transcript status, language, and transcript preview if ready.
5. **Images and documents:** thumbnails, category, notes, and capture time.
6. **Notes:** operator-entered notes.
7. **AI assistance:** summary status and a link to review it, if generated.

Provide:
- **Edit / Retake** to return to a specific section.
- **Save Encounter** as the primary action.
- A clear warning if there are unresolved capture errors or unfinished processing, without preventing saving of valid collected data.

Do not mark a skipped or unavailable measurement as complete. All values must preserve source, unit, capture time, and quality/status.

## 6.10 Screen 9 — AI summary and suggestions

The AI feature should be a clearly separate, optional review screen named **AI-Assisted Summary** or **AI Suggestions**.

The Pi 5 runs the selected offline models. The Pi Zero displays the progress and result; it should not be expected to run the main VLM/LLM models.

### Inputs

- Saved measurements and their quality/status metadata.
- Patient/session context that is relevant and permitted.
- Transcript text and speaker/time metadata, if available.
- Visible text/description extracted from patient-provided documents and images, if available.

### Output structure

- **Reported concerns:** a concise summary of what was said, linked to transcript segments where possible.
- **Measurements captured:** values with units, timestamps, and signal-quality caveats.
- **Documents reviewed:** what the image visibly appears to contain; distinguish extracted text from interpretation.
- **Missing or uncertain information:** unclear speech, unreadable report values, unavailable measurements, contradictory inputs, or low-confidence results.
- **General suggestions for review:** cautious informational next steps for a qualified health professional/operator to consider.
- **Urgent attention flag:** only according to a clinically reviewed escalation policy; must not be an unvalidated autonomous triage decision.

### Safety and interaction

- Always show: **“AI-generated information for review only — not a diagnosis or prescription.”**
- Label AI output with model/version and generation time in the stored record.
- Link summary statements to the source reading, transcript segment, or document reference where possible.
- Provide **Regenerate**, **Review Sources**, and **Mark Reviewed** actions where supported.
- The operator must be able to save the encounter without waiting for AI generation.
- If the model is unavailable, show **AI summary unavailable** and continue normally.
- Never make an AI statement appear to be a measured sensor result or a clinician's decision.

## 6.11 Screen 10 — Save confirmation and synchronization

After **Save Encounter**, persist a fixed patient-linked record locally before attempting transmission.

Show a confirmation panel with three distinct progress rows:

1. **Saved on device** — local durable save succeeded.
2. **Sent to gateway** — the gateway has received, validated, and durably stored the complete record.
3. **Uploaded to cloud** — the gateway has successfully uploaded the record to Firebase.

These are separate acknowledgements. A radio packet reaching the gateway is not the same as gateway acceptance; gateway acceptance is not the same as Firebase upload completion.

Actions:
- **Send to Gateway** — release this saved record for Zigbee forwarding.
- **Record Again** — discard the unsent draft only after explicit confirmation and restart measurement for the same patient/session as appropriate.
- **Sync All Saved Data** — release older pending records for transfer.
- **Done / Return Home** — return to home while leaving pending records safely queued.

When no gateway is available, say clearly:

> **Saved on this device. The gateway is unavailable, so this record is queued and will sync when the connection returns.**

Do not show “Uploaded” until the gateway/cloud acknowledgement confirms it. Do not block the next patient workflow while background retries run.

## 6.12 Screen 11 — Patient records and encounter history

The Patient Records area should include:
- Search by patient name or ID.
- Patient list with name, ID, optional photo, and last encounter date.
- Patient profile view.
- Encounter history ordered by original capture time.
- Each encounter's measurement summary and sync state.
- Transcript, document, and AI-summary sections when those features are implemented.

A delayed upload must not change the original measurement/capture time or cause an old reading to appear current.

Deletion, export, and editing of sensitive patient data must follow an explicitly approved access and retention policy. Do not add unrestricted delete or export controls for operators by default.

**Superseding update, 26 December 2026:** the implemented **Patient Records** page uses the AMAR Connect directory design described under Screen 2: heading and subtitle with count pill, search with icon, **List view** / **Grid view** switch, refresh button, circular 48 px portrait/initials avatars, name, ID or draft identity, age and sex, **Previous** / **Next** pagination and a centered empty state. The **Patient profile** header likewise uses a 64 px circular avatar. The historical last-encounter-date column is still not shown in the directory rows; encounter dates remain on each patient's profile under **This device's encounters** and **Latest cloud history**.

## 6.13 Screen 12 — Device status and settings

**Superseding update, 17 December 2026:** the implemented page is **Device & System Settings**, aligned to `docs/planning/ui/module2-tab/AMAR Field Unit System Settings.png`. The shared taskbar keeps the AMAR identity, language selector, real **Main unit**, **GPS** and **Cloud** state and the settings gear; the page body does not repeat GPS or cloud state and does not show internal BLE/Zigbee details, battery readings, thermal temperature, camera/microphone duplicates or placeholder metrics.

The page shows the **AMAR FIELD UNIT** eyebrow, **Device & System Settings** heading and **Manage the field unit devices and application preferences.** subtitle, followed by two balanced panels that stack when the window is narrower:

- **AMAR Field Unit** (pale-teal panel): a bundled vector product illustration beside the heading **AMAR Field Unit**, **Integrated screening system** and three integrated modules in one product — **Main Control (Tab)** / `Module 2 — Operator Display`, **Core Unit** / `Module 1 — Data & Peripherals`, and **Weight & Height Station** / `Module 3 — Measurements`. Each row reflects real availability only: Module 2 is **Active** while this app runs; Module 1 is **Connected** or **Offline** from the main-unit link; Module 3 is **Connected**, **Offline** or **Unavailable** from the live station state. Connected/active rows use a teal check badge; unavailable or offline rows use a neutral minus badge instead of decorative green. No capability that cannot be determined is invented.
- **System Information** (white card): four icon rows with dividers — **Display Unit (Tab)** = `AMAR Tab v1.0`, **Local Storage** = free space from the existing storage monitor formatted in decimal GB as `NNN.N GB available` (or **Unavailable** when unreadable), **System Date & Time** = the device-local clock refreshed while the page is open, and **Application Version** = `AMAR Tab 1.0` from `app.VERSION = "1.0"`.

The bottom action bar has **Back** on the left and, on the right, **Refresh Status** (signals the existing worker refresh and hardware probe), **Run Diagnostics** (opens the existing Tab Hardware page) and the prominent teal **System Settings** (opens the existing App Settings page, which now includes the **Weight & Height Station** button). The earlier battery, temperature, environmental and stale-telemetry dashboard text below is retained as historical design intent; those unsupported readings are not present on the implemented page.

The Device & Settings area should have two sections: **Device Status** and **App Settings**.

### Device Status dashboard

Show the status of the control unit, main suitcase, scale station, and gateway separately.

| Status card | Required presentation |
|---|---|
| Control-unit battery | Percentage when supported; charging/discharging state; low-battery warning. |
| Main suitcase battery | Separate percentage/estimated state when supported; do not combine with tablet battery. If only voltage is available, label it as an estimate or show voltage rather than inventing a percentage. |
| Scale-station battery | Battery level when reported by the ESP32; show disconnected/stale state if the station is offline. |
| Main-unit temperature | Pi 5 CPU/board temperature, clearly labelled as a device temperature. Add battery temperature only if a real sensor exists. |
| Environment | Ambient temperature and relative humidity only when the corresponding sensor is installed and retained in the approved final hardware set. Label as environmental data, not a patient vital. |
| GPS | Fix/no-fix state, last fix time, and accuracy/quality where available. Show that indoor GPS may be unavailable. Avoid exposing exact location on the home screen by default. |
| Control unit ↔ Pi 5 | Local Wi-Fi/control connection state and last successful communication. |
| Scale ↔ Pi 5 | Bluetooth/BLE paired/connected/disconnected state. |
| Module 1 ↔ gateway | Zigbee link state and last gateway acknowledgement. |
| Gateway ↔ cloud | Online/offline/unknown and last successful cloud upload, when reported by the gateway. |
| Storage | Available local storage, pending record count, pending image/audio count, and any queue-limit warning. |

**Important telemetry rules:**
- A value must come from a real hardware/software source.
- When a sensor is not installed, show **Not installed** or omit that card according to the approved configuration.
- When a value is stale, show its age/time and a stale label.
- DHT22 and BMP180 are prototype environmental sensors and are candidates for removal in the current master plan. Do not make them mandatory dependencies for this UI. Keep ambient temperature/humidity cards configurable and only show them if those sensors remain in the approved hardware build.
- Battery percentage requires a suitable measurement/calibration method. Do not derive a confident percentage from an uncalibrated voltage reading.
- GPS no-fix is a valid state; do not display a fake or old fix as current.

### App Settings

**Superseding update, 18 December 2026:** the implemented page uses the supplied
`docs/planning/ui/module2-tab/Modern AMAR General Settings Interface.png`
reference: a fixed six-category sidebar (**General**, **Notifications & Alerts**,
**Media**, **Data & Records**, **Users & Access**, **About**) with **Back** at the
bottom, and a white rounded right card that is the only scrolling area. There is
no **1 of 3** / **Next** pagination and no duplicate header. The shared taskbar
stays unchanged. **General** uses a compact full-width teal **General Settings**
banner carrying a pale-teal icon container, white title and description and a
subtle tonal wave accent, followed by five individually separated white cards
with pale-teal icon containers, teal outline icons and right-aligned controls for
**Weight & Height Station** / **Configure**, **Display Theme** (System / Light /
Dark), **Interface Language**, **Text Size** and **Sound Feedback**. The existing
Theme (System / Light / Dark), interface language, text size, Weight & Height
Station link, sound volume and ten function switches, camera quality, audio
language, local patient-records link, consent note and **Developer options**
disclosure are preserved under the new categories; no mockup-only setting is
invented. The banner cards fit 1024 x 600 without right-card scrolling and the
right card owns its scrollbar at smaller heights.

Include:
- Theme: **System / Light / Dark** (at minimum, explicit Light and Dark modes).
- Interface language: English, Bengali, Hindi; more languages can be added later.
- Text size: standard / larger.
- Sound and haptic feedback preferences where supported.
- Audio capture default preference (must not bypass encounter-level consent/notice).
- Camera preview and image-quality settings.
- Date/time and time-zone display.
- Device diagnostics and app version.
- Operator/account section (reserved for the operator-authentication stage).

## 7. Operator accounts and audit trail — reserved, but design for it now

Operator login is a planned later feature. Do not make it a hard dependency for the first UI prototype unless the owner explicitly moves it into the active release. However, the data model and screen navigation must be ready for it.

### Future operator workflow

1. First-run **Create Operator Account** or administrator-assisted setup.
2. Operator enters account details and creates a device unlock PIN/password.
3. At startup or after lock, show **Operator Unlock**.
4. Operator enters PIN/password.
5. The app opens the AMAR home screen and records the authenticated operator identity for new encounters.
6. An administrator can manage operator accounts and access where that capability is implemented.

### Operator record/audit requirements

Reserve fields such as:
- `operator_id`
- `operator_name`
- `operator_role` (if roles are introduced)
- `operator_auth_method`
- `operator_login_at`
- `operator_session_id`

Every encounter should be able to store the operator identity that created or finalized it. Also record the operator who edits or confirms an AI summary where supported.

Security requirements for the future login stage:
- Never store PINs/passwords in plaintext.
- Use a secure password/PIN hash and an approved local account recovery process.
- Support offline authentication using a securely cached local operator record, with an explicit policy for revoked/disabled accounts when the device reconnects.
- Lock the UI after the configured inactivity period, but warn before locking during active capture.
- Do not let one operator's session silently continue under another operator's identity.

For the first release, the operator fields may be nullable or populated with an explicitly configured **Local Demo Operator**. Never invent a person's identity.

## 8. Visual design system

### 8.1 Brand direction

The 11 December 2026 identity uses the supplied AMAR artwork across the kiosk and AMAR Connect. Use the compact medical icon in the device header and the ECG logo with the full name on startup. Keep warnings, errors and waveform quality distinct in both themes.

| Color | Value | Use |
|---|---|---|
| Charcoal | `#1E2225` | Header and light-theme text |
| Logo teal | `#05B4A9` | Accent on charcoal |
| Deep teal | `#006D67` | Primary controls with white labels, links and diagrams on light surfaces |
| Pale teal | `#E1F5F2` | Selected surfaces and status strips |
| White | `#FFFFFF` | Light cards and dialogs |
| Muted charcoal | `#526468` | Supporting text on light surfaces |

### 8.2 Light and dark themes

- **Light theme:** cool off-white canvas, white cards, deep teal primary controls and charcoal text.
- **Dark theme:** charcoal canvas (`#181C1E`), raised surfaces (`#252D30`), pale text and brighter teal diagram strokes.
- Keep status semantics and component hierarchy consistent across both themes.
- Persist the user's selected theme across restarts.
- Check all text, icons, disabled states, charts, and warning labels for contrast in both themes.

### 8.3 Components and touch behavior

- Rounded cards and dialogs; avoid excessive pill shapes on every element.
- Primary action button should be visually dominant and placed consistently.
- Provide a minimum touch target of approximately 48 × 48 logical pixels; use larger targets for the main home tiles and critical actions.
- Maintain generous spacing between destructive and non-destructive actions.
- Use clear typography with strong headings and readable body text at arm's length.
- Use progress steps for multi-stage workflows.
- Use simple illustrations/diagrams for sensor placement. Avoid decorative imagery that looks like a measured signal.
- Use subtle transitions only; no animation should delay interaction or distract during a measurement.
- Provide visible focus/pressed/disabled/loading states.

### 8.4 Virtual keyboard

- Show the on-screen keyboard whenever a text input receives focus if a physical keyboard is not present.
- Support letters, numbers, punctuation, backspace, space, shift/caps, and Done/Hide.
- Use numeric keypad layouts for age, PIN, and numeric fields.
- Ensure the keyboard does not cover the active field or the Save/Continue button.
- Support English and the configured Bengali/Hindi input method when available; a basic language-aware text entry route should be planned even if the initial POC ships with English input.

**Superseding update, 18 December 2026:** the implemented keyboard follows
`docs/planning/ui/module2-tab/AMAR Add New Patient Keyboard Screen.png`: three
letter rows with separated rounded near-white keys, teal Enter and Done keys,
differentiated functional keys, a wide Space key labelled with the active
language, no suggestion bar or predictive chips, a numeric layout for Age and
Phone, and native-script rows for the other 22 languages. Shift, `?123` / `ABC`,
punctuation, Backspace, Space, Enter, Done and Hide keyboard work on the active
entry, and focusing a field scrolls it clear of the keyboard while keeping the
footer Save action visible. Details are in section 6.3 above.

## 9. Data, persistence, and event identity

The UI must operate against structured data rather than storing only formatted strings or screenshots.

Every encounter and capture event should preserve, where applicable:

- `patient_id`
- `monitoring_session_id`
- `device_id`
- `operator_id` (nullable until operator authentication is implemented)
- stable event/submission ID
- capture start/end timestamp
- sensor/source identity
- value and unit
- quality/status and unavailable reason
- stale/fresh information
- local save state
- gateway acceptance state
- cloud upload state

### Suggested logical records

| Record | Purpose |
|---|---|
| Patient profile | Stable patient ID, name, age, sex, optional photo reference, and approved optional profile fields. |
| Monitoring session | Patient/session association, device, operator, start/end times, and encounter state. |
| Measurement capture | One or more sensor values, source, units, timestamps, waveform references, and quality/status. |
| Transcript | Language, timestamped text segments, session-scoped speaker IDs, model/version, and uncertainty markers. |
| Document/image | Original image reference, category, capture time, note, legibility state, and any separate extracted text. |
| AI summary | Summary, suggestions, source references, model/version, generation time, uncertainty flags, and review state. |
| Device telemetry | Battery, temperature, humidity if installed, GPS fix, connectivity, storage, and timestamps. |
| Sync event | Local save, queued, sent, gateway accepted, cloud uploaded, failed, retry count, and last error. |

Keep original capture time, gateway receipt time, and cloud upload time as separate fields. Retries must use stable IDs and must not duplicate records. A late upload must not overwrite newer “latest” readings or make old data look live.

## 10. Error, warning, and empty states

Create consistent state components for:

- Sensor not connected.
- Sensor connected but no patient contact/sample.
- Signal quality poor.
- Reading unstable.
- Reading invalid/out of configured range.
- Measurement skipped.
- Measurement not installed in this device build.
- Control unit disconnected from Pi 5.
- Scale BLE disconnected.
- Zigbee gateway unavailable.
- Gateway online but cloud upload unavailable.
- GPS searching/no fix/stale fix.
- Camera unavailable or image too blurry.
- Microphone unavailable or recording stopped.
- Transcription pending/failed.
- AI model busy/unavailable/failed.
- Local storage low or queue limit reached.
- Battery low or device temperature high.

Every error should state what happened, whether the patient's data is safe, and the next action. Avoid raw Linux stack traces or technical logs in the operator-facing interface. Keep detailed diagnostics in a protected technical screen/log.

## 11. Privacy, safety, and clinical wording

- Obtain appropriate notice/consent before recording conversation or capturing patient-identifiable images/documents.
- Show a clear active microphone indicator and a stop control.
- Capture audio only within the active patient session; finalize or mark unfinished audio when the session ends.
- Preserve the patient/session association even if offline inference finishes later.
- Restrict access to locally stored patient data and credentials; define retention and deletion behavior before real-patient deployment.
- Apply the same access policy to patient profiles, images, transcripts, and AI summaries.
- Do not expose exact GPS location unnecessarily. Define when location is captured and shown, and obtain any required notice/permission.
- Do not display BP from ambient-pressure sensors. Do not label infrared surface temperature as validated core body temperature.
- Treat MAX30102 SpO₂ as an estimate and preserve signal-quality information.
- Do not enable human-connected ECG capture until the complete isolation design is verified.
- Keep AI suggestions as informational decision support, never diagnosis or prescription. Clinical escalation wording must be reviewed by a qualified clinical adviser before field use.

## 12. Recommended implementation stages

Build the app in coherent stages so a usable patient workflow exists before every optional hardware/model feature is ready.

### Stage 1 — App shell and patient workflow

- Kiosk launch and home screen.
- Light/dark themes and AMAR charcoal and teal visual system.
- Touch navigation and virtual keyboard.
- Add/select patient, optional patient photo, patient confirmation.
- Monitoring-session creation and persistent patient context.
- Device connection/status strip.

### Stage 2 — Measurement checklist and guided capture

- Configurable test cards.
- Individual sensor instruction/acquisition/save screens.
- Heart rate/SpO₂ and supported temperature capture.
- ECG UI behind the verified safety gate.
- BP, weight, and height cards enabled only after each integration is actually available and validated.
- Encounter review and local fixed-record save.

### Stage 3 — Offline media and speech workflow

- Patient/session-linked microphone capture with consent and controls.
- Transcript status/review for Bengali, Hindi, and English.
- Camera capture for reports, prescriptions, X-rays, and other approved attachments.
- Preserve originals and queue large files separately from Zigbee vitals traffic.

### Stage 4 — AI summary and suggestions

- Pi 5 offline VLM/LLM processing.
- Source-linked summary and uncertainty presentation.
- Human review and record persistence.
- AI failure must not prevent encounter saving or synchronization.

### Stage 5 — Operator account and audit workflow

- Create operator account and unlock PIN/password.
- Operator lock screen and offline cached authentication.
- Operator identity attached to encounter/audit records.
- Admin/operator roles only if approved and implemented.

### Stage 6 — Hardening and field acceptance

- Actual touchscreen usability and touch-target testing.
- Power cycle and interrupted-session recovery.
- Sensor disconnect and poor-signal testing.
- No-internet, no-gateway, and reconnect testing.
- Local queue capacity, duplicate prevention, and stale-data behavior.
- Privacy/consent, access control, and real-world operator usability review.

## 13. Acceptance checklist for the UI implementation

### App shell and navigation

- [ ] Device boots directly into the AMAR full-screen app.
- [ ] Linux desktop and terminal are not exposed during normal use.
- [ ] Home screen has the three primary actions and a visible saved/sync status.
- [ ] Active encounter can be resumed after navigating away or restarting.
- [ ] Back/navigation actions do not silently discard entered or captured data.
- [ ] Light and dark themes both work and persist after restart.

### Patient and session handling

- [ ] Existing patients can be searched by name or stable ID.
- [ ] Duplicate names are distinguishable by patient ID.
- [ ] New patient form validates name, age, and sex.
- [ ] Patient photo is optional and can be retaken or skipped.
- [ ] Stable patient ID is issued by the Pi 5 authority and persists across restart.
- [ ] Every encounter gets a distinct monitoring session ID.
- [ ] Changing patient never reassigns old queued measurements, media, or transcripts.

### Measurement workflow

- [ ] Each enabled measurement has an illustrated instruction screen.
- [ ] Operator can select only the tests required for the encounter.
- [ ] Sensor detected, acquiring, quality, stable, save, and retake states are clear.
- [ ] Valid values include units, source, capture timestamp, and quality/status.
- [ ] Invalid, poor, missing, disconnected, skipped, and unavailable readings are not represented as valid measurements.
- [ ] Heart rate and estimated SpO₂ are separate labelled values.
- [ ] ECG waveform and ECG-derived rate are separate from optical heart rate; patient capture stays safety-gated.
- [ ] BP is only shown when the integrated BP method provides a valid result.
- [ ] Weight and height show connection and measurement-quality states.

### Audio, images, and AI

- [ ] Microphone never starts before the operator's explicit action and required notice/consent.
- [ ] Recording status and stop controls remain visible while recording.
- [ ] Transcripts retain language, time, session, conservative speaker labels, and uncertainty markers.
- [ ] Camera images are explicitly captured and associated with the active patient/session.
- [ ] Original images are retained separately from any edited/AI-processed version.
- [ ] AI summary is clearly labelled as informational and not a diagnosis/prescription.
- [ ] AI output can be reviewed against source measurements, transcripts, and images.
- [ ] AI processing failure does not block local encounter save.

### Device status and synchronization

- [ ] Control-unit and main-unit battery states are separate.
- [ ] Device temperature, environment temperature/humidity, GPS, BLE, Wi-Fi, Zigbee, and cloud states show only real available data.
- [ ] Stale, unavailable, not-installed, and no-fix states are explicit.
- [ ] Local save, gateway acceptance, and cloud upload are distinct states.
- [ ] Gateway or internet failure does not prevent local saving or the next encounter.
- [ ] Pending records retry safely and do not create duplicate history.
- [ ] Large images/audio do not block vital-sign transport.

### Operator account readiness

- [ ] Operator identity fields exist in the record contract.
- [ ] Initial UI works without making the future login feature a blocker.
- [ ] Future PIN/password unlock can be enabled without redesigning the navigation.
- [ ] No plaintext PIN/password is stored.

## 14. Instructions to the implementation/design agent

1. Read the current AMAR master project document and implementation-status index before changing code. This UI specification supplements them; it does not replace the Module 1/gateway architecture or existing release boundaries.
2. Inspect the actual current app, screen size, input hardware, and running Pi services before choosing the UI framework or replacing an existing implementation.
3. Build the app as a kiosk-style client for the detachable control unit. Keep main sensor acquisition, patient/session authority, persistent Module 1 records, Zigbee, and offline AI responsibilities on the Pi 5 as defined by the current architecture.
4. Use clear service/API boundaries between the Pi Zero UI and Pi 5. Define reconnect behavior, request IDs, patient/session binding, and acknowledgements. Do not rely on an unverified network connection remaining available.
5. Do not invent hardware availability. Drive the visible test list and device-status cards from a capability/configuration registry that reflects the actual integrated build.
6. Keep unimplemented hardware/model features visible only as disabled or “Not available in this build” entries when that helps communicate the roadmap. Do not make non-functional buttons appear active.
7. Keep patient data, audio, images, transcripts, and AI summaries linked to immutable patient/session/event IDs from capture time.
8. Never put Firebase credentials or direct cloud-write logic in the control unit or Module 1. The Module 0 gateway remains the cloud upload component.
9. Use reusable components for status chips, measurement cards, instruction screens, save dialogs, and error/empty states.
10. Test on the real touchscreen, not only in a desktop browser or emulator. Verify touch targets, virtual keyboard overlap, fullscreen behavior, contrast, and recovery after power loss.
11. Preserve existing working Module 1/gateway code and create versioned backups before integration. Do not overwrite the known-good data path to achieve a UI redesign.
12. Record which acceptance items are **Done and verified**, **Implemented but not fully verified**, **In progress**, or **Not started / planned**. Do not report a feature as complete merely because its screen has been designed.

## 15. Project references and alignment notes

This specification is aligned with the current AMAR project documentation and the owner's UI description:

- `AMAR_MASTER_PROJECT_DOCUMENT_v2.md` — primary system plan, updated physical architecture, patient/session workflow, Module 1/gateway path, measurement constraints, speech/document/AI pipeline, and safety/privacy requirements.
- `IMPLEMENTATION_STATUS.md` — current workstream implementation status and outstanding validation.
- `PROTOTYPE_ARCHITECTURE_2026-11-16.md` — detachable control unit, Pi 5 main processor, ESP32 scale/height station, and local Wi-Fi/Bluetooth responsibilities.
- `Raspberry_Pi_5_Sensor_Wiring_Guide.docx` — documented prototype wiring; not a declaration that all listed sensors are final or medically validated.
- `Inventory.md` — recorded hardware ownership and recent purchases; some exact module variants and interfaces remain to be confirmed.

### Alignment decisions made in this UI specification

- The user's requested “tablet OS” home screen is implemented as a kiosk-style AMAR shell with three main actions.
- The patient photo is optional and distinct from report/injury image attachments.
- The microphone is optional, starts only after an explicit operator action and required notice/consent, and has a persistent recording indicator.
- Each measurement is a guided module; a final encounter review creates the fixed patient-linked record.
- Battery, temperature, humidity, GPS, Wi-Fi, Bluetooth, Zigbee, and cloud indicators are shown only when backed by actual telemetry. Control-unit, main-unit, and scale battery states are separate.
- DHT22/BMP180 environmental information is configurable because the master plan marks these as removal candidates. Environmental measurements must not crowd out patient vitals or be presented as patient vitals.
- Operator login is reserved for a later stage, but operator identity fields and audit linkage are included in the data design now.
- AI suggestions are optional, offline, source-linked, and reviewed by a human. They do not diagnose or prescribe.

---

**End of specification.**
