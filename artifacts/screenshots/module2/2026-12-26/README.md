# Module 2 Patient Records directory and edit-patient portrait - 26 December 2026

Eleven offscreen 1024 x 600 captures of the redesigned **Patient Records** /
**Choose Existing Patient** directory and the **Edit patient** portrait flow
(`Module2_Tab/app.py::page_patients`, `Module2_Tab/app.py::patient_form`,
`Module2_Tab/encounters.py`), driven by `tools/project/capture_module2_screens.py`.

## Patient directory

The page keeps the shared taskbar and footer. A **Patient Records** heading and
subtitle sit beside a count pill (`4 patients`). Below, one white rounded
surface holds a search entry with a search icon, a segmented **List view** /
**Grid view** switch with 48 px touch buttons and a teal active segment, and a
**Refresh patient records** button. The list header labels **Patient & ID** and
**Age & sex**. Every row or card shows a 48 px circular avatar - the stored
portrait clipped by a circular alpha mask when a photo exists, otherwise the
patient's initials on one of three pale tones - followed by the patient name,
stable ID or draft identity, `age · sex` and a chevron. Each entry is a single
touch target with an accessible name such as
`Open patient record Asha Example, IMM-20261226-00002`. Grid view auto-fits up
to four columns at 1024 px (the AMAR Connect minimum 225 px card width), and
**Previous** / **Next** pagination appears when more than one 12-row page
exists. The empty state centers a users icon above
**No matching patients on this tab**. **Choose Existing Patient** uses the same
layout and keeps its **Add New Patient** footer action.

- `choose-patient.png` - **Choose Existing Patient** with no cached patients:
  count pill `0 patients`, centered empty state, **Add New Patient** action.
- `patient-records.png` - **Patient Records** in List view. Fictional cached
  profiles **Asha Example** (with a fixture portrait), **Ravi Example** and
  **Meera Example** were seeded into the temporary tab database around the
  driver's own registration draft **Example Visitor** (initials `EV`); the
  count pill reads `4 patients`.
- `patient-records-scrolled.png` - List view after a wheel scroll: the slim
  scrollbar appears and the footer **Back** stays anchored.
- `patient-records-grid.png` - Grid view: the four entries auto-fit into four
  cards on one row, each keeping the circular avatar, name, ID, `age · sex`
  and chevron.
- `patient-records-search.png` - searching `Example Visitor` filters to the
  single draft row with `EV` initials and count pill `1 patient`.
- `patient-records-photo.png` - after editing and saving, searching
  `Example Visitor Updated` shows the newly captured portrait in the 48 px
  circular row avatar, the updated name and `35 · Male`, with `1 patient`.

## Edit patient portrait and profile

- `edit-patient.png` - **Edit patient** before capture: the existing redesigned
  form, a 48 px circular initials preview (`EV`) beside the **Patient photo**
  action, and the footer **Save changes**.
- `edit-patient-photo-review.png` - reviewing a capture started from **Edit
  patient**: the app camera-access permission and subject consent were already
  satisfied, the context banner identifies the edit subject
  (`Example Visitor · Registration draft · cb3bac8c`), and **Retake** /
  **Use This Photo** are offered.
- `edit-patient-photo.png` - back on **Edit patient** after **Use This Photo**:
  the preview shows the captured circular portrait beside **Patient photo**,
  the edited name and age fields are intact, and the portrait is held pending
  until **Save changes**.
- `patient-profile.png` - the redesigned **Patient profile** header with a
  64 px circular initials avatar, the name and identity subtitle, `34 · Male`,
  **Latest cloud history**, **This device's encounters** and the footer actions.
- `patient-profile-photo.png` - the same profile after **Save changes**: the
  64 px circular portrait and the updated name and age `35 · Male` are shown,
  and the local edit is queued for the gateway.

## How these were captured

Offscreen render of the current source under WSL2 Ubuntu 26.04, GTK 3.24.52,
PyGObject 3.56.2, Python 3.14.4 and Noto fonts, using
`Xvfb :99 -screen 0 1024x600x24` with `GDK_BACKEND=x11` and no window manager.
The capture driver (`--capture pixbuf`) asserted 1024 x 600 before every save;
the full run produced 64 PNGs in a temporary directory and this focused gallery
keeps these eleven. The driver parks the pointer away from the surface before
each capture so hover states are not shown. Defaults were Light theme, Standard
text and English. All patients are fictional: the three seeded directory
entries and fixture JPEG portrait exist only in the temporary SQLite database,
and **Example Visitor** comes from the driver's own fixture registration. The
taskbar shows the Xvfb host's real offline state. No Pi 5, gateway, cloud
service or site database was used.

## Limits

This is an offscreen render, not a physical panel capture. Touch glass, Pi 5
synchronization, camera hardware, audio and full field acceptance remain
unverified for this revision; no Pi deployment was attempted. The new
directory and edit-portrait English strings have no hand-authored translations
in the other 22 locale catalogs yet and fall back to English.
