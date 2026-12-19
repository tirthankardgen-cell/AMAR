# Supplied UI and brand references

The owner supplied these visual references for the AMAR interface and branding.
They are kept unmodified, grouped by the module they guide, so future UI work
does not need to search other folders or repositories.

## Module 2 tab — `module2-tab/`

| File | Original supplied name | Purpose |
|---|---|---|
| `module2-tab/kiosk-dashboard.png` | `AMAR Screening Kiosk Dashboard.png` | Home-screen layout reference for the Module 2 touchscreen kiosk (taskbar, greeting card, Start Screening and Patient Records actions). |
| `module2-tab/loading-screen.png` | `AMAR⁺ Medical Loading Screen.png` | Startup splash reference for the Module 2 kiosk (AMAR logo and tagline while the tab initializes). |
| `module2-tab/hardware-diagnostics.png` | `Tab Hardware Diagnostics Dashboard.png` | Tab Hardware diagnostics page reference for connected peripherals and bench checks. |
| `module2-tab/camera-permission.png` | `AMAR Camera Permission Screen.png` | Camera permission/consent screen reference for the Module 2 kiosk. |
| `module2-tab/registration-camera-interface.png` | `AMAR Registration Camera Interface.png` | Patient registration camera interface reference for the Module 2 kiosk. |
| `module2-tab/AMAR Field Unit System Settings.png` | `AMAR Field Unit System Settings.png` | Device & System Settings layout reference for the Module 2 kiosk (one integrated AMAR Field Unit panel, System Information card and four-action bottom bar). |
| `module2-tab/Modern AMAR General Settings Interface.png` | `Modern AMAR General Settings Interface.png` | App Settings layout reference for the Module 2 kiosk (fixed six-category sidebar, compact teal General Settings banner and five preference cards with station, display theme, interface language, text size and sound feedback controls). |
| `module2-tab/AMAR Add New Patient Keyboard Screen.png` | `AMAR Add New Patient Keyboard Screen.png` | Add New Patient form and on-screen keyboard reference for the Module 2 kiosk (Full name, side-by-side Age and Phone fields, Sex option cards, Patient photo and Gboard-style keyboard rows). |

Implementation and design notes: [UI workflow specification](../AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md),
[Module 2 tab guide](../../../Module2_Tab/README.md) and
[tab hardware planning notes](../AMAR_MASTER_PROJECT_DOCUMENT_v2.md).

## Brand artwork — `brand/`

These three PNGs are the source artwork from which AMAR Connect generates its
web and app icons with `AMAR-Connect/scripts/generate-brand-assets.mjs`. Keep
their bytes unchanged when regenerating assets, and do not confuse these source
files with the derived `public/` images in the website checkout.

| File | Original supplied name | Purpose |
|---|---|---|
| `brand/amar-wordmark.png` | `AMAR+ Medical Technology Logo.png` | Full AMAR+ Medical Technology wordmark with the cross; source for `public/amar-wordmark.png` and the root README logo. |
| `brand/amar-lockup-ecg.png` | `AMAR Medical Logo with ECG Accent.png` | AMAR name lockup with ECG accent line; source for `public/amar-logo.png` and the social preview card. |
| `brand/amar-app-icon.png` | `amar-favicon.png` | Square AMAR cross app icon; source for the favicon, Next.js app icons and PWA icons. |

Other module components do not yet have supplied renders here. Future UI
references belong in the matching `docs/planning/ui/<module>/` folder, for
example `module1-main-unit/` or `module3-scale/`, following the module names in
[the structure guide](../../development/PROJECT_STRUCTURE.md).
