# Workspace maintenance tools

Run these from the AMAR project root. Python 3.11+ and the installed
component test dependencies are used. Website checks use its existing Node
26 portable runtime when available. The Module 1 baseline requires Linux/Pi
`fcntl`; the runner explicitly reports it as skipped on Windows.

| Tool | Purpose |
|---|---|
| `check_workspace.py` | Verify component entry points, local documentation links and that every tracked file has a row in the repository map; optionally verify a dated organization manifest by SHA-256 |
| `build_repo_map.py` | Generate `docs/development/REPOSITORY_MAP.md` (every tracked file and purpose); `--check` fails when it is stale |
| `run_checks.ps1` | Run workspace navigation, independent Python test suites and the website's existing lint/type/test/build command |
| `build_pi5_pin_map.py` | Draw the Module 1 physical header, BCM numbers and circuit connections from its pin table |
| `build_wiring_pdf.py` | Regenerate the printable module wiring manual from the three Markdown sources in `docs/hardware/` |
| `render_module0_display_screens.py` | Render the Module 0 gateway blue OLED pages (seven PNGs, contact sheet and animated loop) from the real `gateway_display.py` framebuffer using synthetic data |
| `capture_module2_screens.py` | Capture every Module 2 kiosk screen in English as a PNG on the panel or under a 1024 × 600 virtual X server |

```powershell
python -B tools/project/check_workspace.py
./tools/project/run_checks.ps1
```

When you add, rename or remove files, give each tracked file a purpose in
`tools/project/build_repo_map.py` and regenerate the map:

```powershell
python -B tools/project/build_repo_map.py
python -B tools/project/build_repo_map.py --check
```

`check_workspace.py` reports any tracked parent or website file missing from
`docs/development/REPOSITORY_MAP.md`.

Optional recorded-snapshot validation:

```powershell
python -B tools/project/check_workspace.py --record archive/organization/2026-11-13/manifest.json --report artifacts/validation/organization/2026-11-13/preservation.json
python -B tools/project/check_workspace.py --record docs/development/organization/2026-12-09-moves.json
./tools/project/run_checks.ps1 -ReportPath artifacts/validation/organization/2026-11-13/checks.json
```

The December move record covers 18 published documents and seven local bench
photos. The checker verifies a photo's hash when it is present and reports
local photos absent from a fresh clone separately.

The checked-in wiring PDFs build with `reportlab==4.2.0` and
`markdown-it-py==3.0.0`. From the repository root, run the following in the
documentation Python environment to rebuild the combined manual and the
standalone main-unit and tab guides. All use the maintained Markdown in `docs/hardware/`.

```powershell
python -B tools/project/build_pi5_pin_map.py
python -B tools/project/build_wiring_pdf.py
python -B tools/project/build_wiring_pdf.py --module 1
python -B tools/project/build_wiring_pdf.py --module 2
```

The first command redraws the Pi 5 header PNG from the physical pin table in the Module 1 guide using Pillow and the ReportLab fonts. Run it when the pin assignments change. Review the image and generated pages with their Markdown sources and commit them together.

`capture_module2_screens.py` walks the whole Module 2 workflow with an isolated
temporary database and a fictional patient, then writes one 1024 × 600 PNG per
screen plus a `-scrolled` PNG for every page that continues below the fold. Use
`--capture grim` on the tab's own compositor and `--capture pixbuf` under a
1024 × 600 Xvfb on a Linux host. A render on a host without peripherals shows the
tab's normal offline presentation; it does not verify hardware.

These are local verification tools. Follow the component guides for hardware
operation and source synchronization. Archived deployment/repair helpers retain
their earlier working-directory assumptions. See the
[project structure guide](../../docs/development/PROJECT_STRUCTURE.md) and
[organization report](../../archive/documentation/2026-12-09/development/ORGANIZATION_REPORT.md).

If the pinned romanizer is absent from the selected Python environment, install
it into the private test cache and run the speech checks:

```powershell
python -m pip install --target .work/cache/test-dependencies uroman==1.3.1.1
./tools/project/run_checks.ps1 -Only speech
```

`-Only` accepts the legacy runner labels `workspace`, `sender`, `receiver`,
`patient`, `speech`, and `website`. A report records the checks actually selected, including any explicit
platform skip. The speech cache applies only to its test process; existing Pi
runtime environments and application requirements remain component-local.
