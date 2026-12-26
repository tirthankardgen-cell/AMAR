#!/usr/bin/env python3
"""Capture every Module 2 kiosk screen in English as a PNG.

The script drives the real GTK client with an isolated temporary database and a
fictional patient, then saves one PNG per screen. It is the English-only
companion to ``Module2_Tab/tests/kiosk_flow.py``: that test walks the workflow
and checks it, this tool only records the screens for documentation.

Run it where GTK 3 and PyGObject are installed.

On the Module 2 panel (real compositor output through ``grim``)::

    cd ~/Desktop/AMAR_Tab
    XDG_RUNTIME_DIR=/run/user/1000 WAYLAND_DISPLAY=wayland-0 GDK_BACKEND=wayland \
        python3 -B tools/project/capture_module2_screens.py --out /tmp/amar-screens

On a Linux laptop with a virtual X server (offscreen render, no panel)::

    Xvfb :99 -screen 0 1024x600x24 &
    DISPLAY=:99 python3 -B tools/project/capture_module2_screens.py \
        --out artifacts/screenshots/module2/YYYY-MM-DD --capture pixbuf

``--capture grim`` needs a Wayland compositor, ``--capture import`` shells out to
ImageMagick, and ``--capture pixbuf`` (the default) reads the X11 root window
directly. The camera permission, consent, live preview, review and saved-photo
screens use the deterministic test camera fixture from
``Module2_Tab/tests/kiosk_flow.py``; the shipped app has no fake feed. Pass
``--camera-dialog-seconds`` to shorten or extend the wait before capturing
modal dialogs. Nothing here touches site data, the Pi 5 or the cloud: the
database is a temporary directory with a fictional patient.
"""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Module2_Tab"))
sys.path.insert(0, str(ROOT / "Module2_Tab" / "tests"))

from app import App  # noqa: E402
from instruments import Hardware  # noqa: E402
from link import MainUnit, Workers  # noqa: E402
from kiosk_flow import FIXTURE_JPEG, fixture_camera  # noqa: E402
from store import Store, now, uid  # noqa: E402
from widgets import GLib, Gdk, Gtk  # noqa: E402


def settle(delay=0.16):
    end = time.monotonic() + delay
    while time.monotonic() < end:
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        time.sleep(0.012)


def children(widget):
    yield widget
    if isinstance(widget, Gtk.Container):
        for child in widget.get_children():
            yield from children(child)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="PNG directory")
    parser.add_argument("--capture", choices=("pixbuf", "import", "grim"), default="pixbuf")
    parser.add_argument("--output", default="HDMI-A-1", help="grim output name")
    parser.add_argument(
        "--camera-dialog-seconds",
        type=float,
        default=350,
        help="milliseconds to wait before capturing modal dialogs",
    )
    args = parser.parse_args()
    out = args.out if args.out.is_absolute() else ROOT / args.out

    def capture_png(path):
        if args.capture == "grim":
            subprocess.run(["grim", "-o", args.output, str(path)], check=True, timeout=8)
            return
        if args.capture == "import":
            subprocess.run(
                ["import", "-window", "root", str(path)], check=True, timeout=8
            )
            return
        root = Gdk.get_default_root_window()
        width, height = root.get_width(), root.get_height()
        pixbuf = Gdk.pixbuf_get_from_window(root, 0, 0, width, height)
        if pixbuf is None:
            raise RuntimeError("Unable to read the root window; try --capture import")
        path.parent.mkdir(mode=0o755, exist_ok=True, parents=True)
        pixbuf.savev(str(path), "png", [], [])

    with tempfile.TemporaryDirectory() as directory:
        store = Store(directory)
        hw = Hardware()
        threading.Thread(target=hw.poll, daemon=True).start()
        worker = Workers(store, MainUnit(Path(directory) / "unpaired"))
        app = App(store, worker, hw)

        def snap(name, scroll=True):
            settle(0.3)
            size = app.window.get_size()
            if size != (1024, 600):
                raise AssertionError(f"{name}: window is {size}, expected 1024x600")
            capture_png(out / (name + ".png"))
            print("captured", name, flush=True)
            # Long pages continue below the fold; record the bottom as well.
            adj = (
                app.prefs_card.get_vadjustment()
                if app.screen == "preferences"
                else app.scroll.get_vadjustment()
            )
            if scroll and adj.get_upper() > adj.get_page_size() + 1:
                adj.set_value(adj.get_upper() - adj.get_page_size())
                settle(0.25)
                capture_png(out / (name + "-scrolled.png"))
                print("captured", name + "-scrolled", flush=True)
                adj.set_value(0)

        def button(name, container=None):
            found = [
                w
                for w in children(container or app.window)
                if isinstance(w, Gtk.Button)
                and w.get_mapped()
                and (w.get_label() == name or w.get_accessible().get_name() == name)
            ]
            assert found, "Missing button: " + name + " on " + app.screen
            return found[0]

        def click(name, container=None):
            settle()
            w = button(name, container)
            assert w.get_sensitive(), "Disabled: " + name
            w.clicked()
            settle()

        def snapshot_dialog(name, open_dialog, response=1, delay=None):
            captured = []

            def capture():
                dialog = next(
                    w
                    for w in Gtk.Window.list_toplevels()
                    if isinstance(w, Gtk.Dialog) and w.get_visible()
                )
                try:
                    snap(name, scroll=False)
                    captured.append(True)
                finally:
                    dialog.response(response)
                return False

            GLib.timeout_add(delay or args.camera_dialog_seconds, capture)
            open_dialog()
            assert captured, name

        def field(name):
            for w in children(app.content):
                if isinstance(w, Gtk.Entry) and (
                    w.get_accessible().get_name() == name
                    or w.get_placeholder_text() == name
                ):
                    return w
            raise AssertionError("Missing field: " + name)

        def combo(value):
            for w in children(app.content):
                if isinstance(w, Gtk.ComboBoxText) and w.set_active_id(value):
                    settle()
                    return
            raise AssertionError("Missing option " + value)

        # Startup splash, then the home screen.
        snap("startup")
        settle(5.6)
        assert app.screen == "home", app.screen
        snap("home")

        # Screening: local directory, registration, consent.
        click("Start Screening")
        snap("choose-patient")
        click("Add New Patient")
        snap("registration")
        click("Patient photo")
        assert app.screen == "camera-permission", app.screen
        snap("camera-permission")
        click("Not Now")
        assert app.screen == "register", app.screen
        full = field("Full name")
        app.keyboard.show(full, False, "en")
        settle()
        click("q", app.keys)
        full.set_text("Example Visitor")
        snap("letter-keyboard")
        field("Age in years").set_text("34")
        click("Male")
        app.keyboard.show(field("Phone (optional)"), True, "en")
        settle()
        click("+", app.keys)
        click("1", app.keys)
        field("Phone (optional)").set_text("")
        snap("keyboard")
        click("Done", app.keys)
        click("Save patient")
        snap("identity-and-consent")

        # Encounter checklist, dialogs and measurement guides.
        click("Start Encounter")
        sid = store.current()["id"]
        assert app.screen == "encounter", app.screen
        snap("checklist")
        snapshot_dialog(
            "delete-encounter", lambda: button("Delete encounter").clicked(), delay=350
        )
        snapshot_dialog("leave-encounter", app.leave, delay=350)
        app.go("guide", (sid, "ecg"))
        settle()
        snap("ecg-gate")
        click("Skip measurement")
        app.go("guide", (sid, "hr"))
        settle()
        snap("guide")
        for key in ("spo2", "temp", "bp", "weight", "height"):
            app.show("guide", (sid, key))
            snap("guide-" + key)

        # Encounter extras: notes, media, conversation, transcript, AI review.
        app.show("encounter", sid)
        click("Notes")
        field("Enter note").set_text("Fictional note for the touchscreen check.")
        app.keyboard.hide()
        snap("notes")
        click("Save note")
        click("Images & Documents")
        snap("documents")
        click("Take Photo")
        assert app.screen == "camera-permission", app.screen
        with fixture_camera(app, hw, store) as fake:
            click("Allow Camera Access")
            settle(0.3)
            assert app.screen == "camera", app.screen
            snap("camera-consent")
            consent = next(
                w
                for w in children(app.content)
                if isinstance(w, Gtk.CheckButton)
                and w.get_label()
                == "Permission to photograph this person or document"
            )
            consent.set_active(True)
            settle()
            click("Open Camera")
            settle(0.45)
            assert fake.frame is not None
            snap("camera-live")
            click("Take Photo")
            settle(0.4)
            snap("camera-review")
            click("Use This Photo")
            settle(0.3)
            snap("documents-with-photo")
        app.show("audio", sid)
        settle()
        snap("conversation")
        sample = {
            "kind": "transcript",
            "submission_id": uid(),
            "captured_at": now(),
            "data": {
                "language": "en",
                "quality": "Example only",
                "segments": [
                    {
                        "start_ms": 0,
                        "end_ms": 1200,
                        "speaker_id": "Speaker 1",
                        "text": "Example transcript for interface review.",
                    }
                ],
            },
        }
        app.show("correct", (sid, sample))
        snap("transcript-correction")
        app.show("ai", sid)
        settle()
        snap("ai-review")

        # Recovery, review, save and release.
        app.show("recover")
        settle()
        snap("recovery")
        click("Resume Encounter")
        click("Review encounter")
        snap("review")
        click("Save Encounter")
        assert app.screen == "saved", app.screen
        snap("saved")
        snapshot_dialog("record-again", lambda: button("Record Again").clicked(), delay=350)
        click("Send to Gateway")
        click("Done")
        click("Saved / Sync")
        snap("queue")
        app.home()

        # Patient records, profile, edit with portrait and encounter history.
        # Extra fictional cached entries exercise the photo and initials avatars.
        directory_photo = Path(directory) / "originals" / "example-directory-portrait.jpg"
        directory_photo.parent.mkdir(parents=True, exist_ok=True)
        directory_photo.write_bytes(FIXTURE_JPEG)
        store.put(
            "portrait:IMM-20261226-00002",
            dict(id="example-directory-portrait", path=str(directory_photo), at=now()),
        )
        store.cache(
            [
                dict(
                    patient_id="IMM-20261226-00002",
                    name="Asha Example",
                    age=42,
                    sex="Female",
                    patient_code="",
                    profile_revision=1,
                ),
                dict(
                    patient_id="IMM-20261226-00003",
                    name="Ravi Example",
                    age=29,
                    sex="Male",
                    patient_code="",
                    profile_revision=1,
                ),
                dict(
                    patient_id="IMM-20261226-00004",
                    name="Meera Example",
                    age=36,
                    sex="Female",
                    patient_code="",
                    profile_revision=1,
                ),
            ]
        )
        def park_pointer():
            pointer = Gdk.Display.get_default().get_default_seat().get_pointer()
            pointer.warp(Gdk.Screen.get_default(), 1, 1)
            settle(0.08)

        click("Patient Records")
        park_pointer()
        snap("patient-records")
        click("Grid view")
        park_pointer()
        snap("patient-records-grid")
        click("List view")
        entry = field("Search name or patient ID")
        entry.set_text("Example Visitor")
        settle()
        app.keyboard.hide()
        park_pointer()
        snap("patient-records-search")
        result = next(
            w
            for w in children(app.content)
            if isinstance(w, Gtk.Button)
            and w.get_style_context().has_class("directory-row")
            and "Example Visitor" in (w.get_accessible().get_name() or "")
        )
        result.clicked()
        settle()
        assert app.screen == "profile", app.screen
        patient_id = app.resolved(app.arg)["patient_id"]
        park_pointer()
        snap("patient-profile")
        click("Edit patient")
        park_pointer()
        snap("edit-patient")
        field("Full name").set_text("Example Visitor Updated")
        field("Age in years").set_text("35")
        with fixture_camera(app, hw, store) as fake:
            click("Patient photo")
            if app.screen == "camera-permission":
                click("Allow Camera Access")
                settle(0.3)
            assert app.screen == "camera", app.screen
            consent = next(
                w
                for w in children(app.content)
                if isinstance(w, Gtk.CheckButton)
                and w.get_label()
                == "Permission to photograph this person or document"
            )
            consent.set_active(True)
            settle()
            click("Open Camera")
            settle(0.45)
            assert fake.frame is not None
            click("Take Photo")
            settle(0.4)
            snap("edit-patient-photo-review")
            click("Use This Photo")
            settle(0.3)
        assert app.screen == "edit", app.screen
        assert store.get("portrait:" + patient_id) is None, "Portrait saved before Save changes"
        assert field("Full name").get_text() == "Example Visitor Updated"
        assert field("Age in years").get_text() == "35"
        park_pointer()
        snap("edit-patient-photo")
        click("Save changes")
        assert app.screen == "profile", app.screen
        saved = store.get("portrait:" + patient_id)
        assert saved and Path(saved["path"]).is_file()
        park_pointer()
        snap("patient-profile-photo")
        app.go("patients", "records")
        settle()
        entry = field("Search name or patient ID")
        entry.set_text("Example Visitor Updated")
        settle()
        app.keyboard.hide()
        park_pointer()
        snap("patient-records-photo")
        app.show("history", sid)
        settle()
        snap("encounter-history")
        app.home()

        # Device & System Settings, weight station, diagnostics and preferences.
        click("Settings")
        assert app.screen == "settings", app.screen
        snap("device-settings")
        click("System Settings")
        assert app.screen == "preferences", app.screen
        snap("settings")
        for category, stem in (
            ("Notifications & Alerts", "settings-alerts"),
            ("Media", "settings-media"),
            ("Data & Records", "settings-data"),
            ("Users & Access", "settings-access"),
            ("About", "settings-about"),
        ):
            click(category)
            snap(stem)
        click("Developer options", app.content)
        pointer = Gdk.Display.get_default().get_default_seat().get_pointer()
        pointer.warp(Gdk.Screen.get_default(), 1, 1)
        for popup in Gtk.Window.list_toplevels():
            if popup is not app.window and popup.get_visible():
                popup.hide()
        snap("settings-about-expanded")
        click("General")
        click("Weight & Height Station")
        snap("weight-station-offline")
        worker.live = dict(
            session={"session_id": sid},
            station=dict(
                online=True,
                weight=dict(value=72.4, unit="kg", status="ready", observed_at=now()),
                height=dict(value=1705, unit="mm", status="ready", observed_at=now()),
            ),
        )
        worker.observed = time.monotonic()
        app.tick()
        settle()
        snap("weight-station-live")
        worker.live, worker.observed = {}, 0
        app.tick()
        app.go("settings")
        settle()
        click("Run Diagnostics")
        assert app.screen == "hardware", app.screen
        snap("tab-hardware")
        snapshot_dialog(
            "aim-light-confirm",
            lambda: button("Aim Light 3 Seconds").clicked(),
            response=0,
            delay=350,
        )
        click("Back")
        assert app.screen == "settings", app.screen
        click("System Settings")
        assert app.screen == "preferences", app.screen
        app.go("languages")
        settle()
        snap("language-picker")
        app.home()
        settle()
        snap("home-after-visit")

        hw.stop.set()
        app.window.destroy()
        store.db.close()
    print("DONE:", out)


if __name__ == "__main__":
    main()
