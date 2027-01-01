# Local evidence and generated artifacts

This folder groups captured project evidence. This index and the two dated BOM
validation summaries below are tracked so GitHub documentation can cite them.
Other captures remain excluded by the root `.gitignore`. Keep dates, original
capture times, and patient/session provenance when adding new evidence.

- [16 November BOM research validation](validation/BOM_RESEARCH_2026-11-16.md)
- [16 November purchase-costing validation](validation/PURCHASE_BOM_2026-11-16.md)

| Folder | Contents |
|---|---|
| `screenshots/module0/enclosure/` | Module 0 gateway CAD view and three-quarter render, moved here on 1 January 2027 from the workspace root as `04_current_state.png` and `render_01_hero_three_quarter.jpg` with filenames unchanged |
| `screenshots/module2/` | The 10, 11, 12, 15, 16, 17 and 18 December 2026 galleries link to their complete originals in Git revision `d4e9344`. The 26 December gallery remains local. |
| `screenshots/module0/2026-12-30/` | Blue OLED renderer previews (seven pages, contact sheet and animation loop) for the optional Module 0 gateway status display, generated from the real 1-bit framebuffer with synthetic data |
| `screenshots/pi/` | Earlier Module 1 and patient-v2 UI captures; gateway captures in its `playwright/` subfolder |
| `screenshots/diagnostics/` | ECG, radio, UI and speech diagnostic captures from the earlier work directory |
| `screenshots/website/playwright/` | Website desktop/mobile/browser QA captures |
| `browser/root-session/` | Earlier root Playwright YAML and console logs |
| `browser/website-session/` | Earlier website Playwright YAML and console logs |
| `validation/work-sessions/2026-11/` | Original local sensor/radio/patient/speech verification JSON |
| `validation/module3/2026-12-09/photos/` | Owner's original seven JPEGs of the ESP32 weight and height station, load cells, HX711 and temporary platform |
| `validation/speech/fixtures/` | Retained reference WAVs and their metadata |
| `logs/website/` | Captured website/emulator logs |

The current speech tester's `validation_indic/` tree remains in
`Speech_Test_Phase3` with its synchronized component evidence.
New organization/check results are stored under `validation/organization/` and
`logs/organization/`.

Use the [organization report](../archive/documentation/2026-12-09/development/ORGANIZATION_REPORT.md) and
move manifest to locate evidence mentioned by its former `output/` or `.work/`
path. Existing evidence keeps its original content and date.
