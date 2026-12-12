# Module 2 AMAR synchronization check — 12 December 2026

One PNG captured from the Zero 2 W panel after the AMAR release replaced the
earlier Module 2 source on 12 December 2026. The 1024 × 600 capture ran through
`grim` on the live labwc session, so it records the actual compositor output
rather than a desktop preview.

- [Home screen after synchronization](amar-tab-home.png)

The header shows the AMAR icon and "AMAR Home", the AMAR palette and the three
home actions. The status strip reports the Pi 5 link as connected. The pending
local draft in the footer is existing tab data and was not created for this
check. No patient identity is visible in this capture.

Capture command, run on `module2.local` as `pi`:

```sh
XDG_RUNTIME_DIR=/run/user/1000 WAYLAND_DISPLAY=wayland-0 grim /tmp/amar-tab-home.png
```

The synchronized release is `b97f0c439746e7b31032`. The previous release
`5de2fb488697d069cb07` remains under `~/.local/share/immortals-tab-releases/`
for rollback. Physical touch, camera and sensor acceptance are unchanged by
this check and still follow the Module 2 register.
