"""Drive the real GTK client on the kiosk compositor with an isolated temporary database."""

import argparse
import base64
from contextlib import contextmanager
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import App, STATUS_ICON_COLORS
from instruments import Hardware
from link import Workers, MainUnit
from store import Store, now, uid
from widgets import Gtk, GLib, icon_pixels
from languages import LANGUAGES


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


# A tiny 4:3 JPEG used only by the test fixture below; the shipped app has no
# fake feed. It lets the GTK flow exercise consent, live preview, capture,
# review, retake, persistence and camera release without a physical sensor.
FIXTURE_JPEG = base64.b64decode(
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDABIMDRANCxIQDhAUExIVGywdGxgYGzYnKSAsQDlEQz85Pj1HUGZXR0thTT0+WXlaYWltcnNyRVV9hnxvhWZwcm7/2wBDARMUFBsXGzQdHTRuST5Jbm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm5ubm7/wAARCAAwAEADASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwCrRRVzR4I7nU4YZl3RtuyMkfwk9q1PLSu7FOitD7Zp3/QL/wDJhqPtmnf9Av8A8mGpFcq7/n/kZ9FaH2zTv+gX/wCTDUfbNO/6Bf8A5MNQHKu/5/5GfRV7V4YYpLdreLyklgWQruLYJz3NUaZLVnYK0PD/APyGbf8A4F/6Caz60PD/APyGbf8A4F/6CaT2Kh8SK+n2v229jt9+zfn5sZxgE/0rZ/4RX/p8/wDIX/16zvD/APyGbf8A4F/6Ca7KlJtG9GnGUbtHPf8ACK/9Pn/kL/69ZWq6f/ZtysPmeZuQNnbjuR6+1dtXLeKv+QlH/wBcR/M0k3cdanGMbpFbWf8Alx/69I/61n1oaz/y4/8AXpH/AFrPqkc8/iCr2hyJFq0DyOqIN2WY4A+U1Ropkxdnc049MeJw8epWSOOjLPgj9Km8i8/6Ddv/AOBbVjUUrFKSXQ2fIvP+g3b/APgW1RS6dLOwabVLORgMZe4JOPyrLoosHOn0NDWinmWqJLHL5duiM0bZGRms+iimTJ3dz//Z"
)


class FixtureCamera:
    """Deterministic test backend implementing the app camera interface."""

    supports_lamp = False
    ratios = ("4:3",)

    def __init__(self, store):
        self.store = store
        self.image = FIXTURE_JPEG
        self.frame = None
        self.preview_error = ""
        self.generation = 0
        self.active = False
        self.lock = threading.Lock()
        self.preview_calls = 0
        self.still_calls = 0
        self.stopped_on_exit = False

    def stop(self):
        with self.lock:
            self.generation += 1
            self.frame = None
            self.active = False

    def preview(self):
        self.stop()
        with self.lock:
            self.active = True
            generation = self.generation
        self.preview_calls += 1

        def produce():
            time.sleep(0.04)
            with self.lock:
                if self.active and self.generation == generation:
                    self.frame = self.image

        threading.Thread(target=produce, daemon=True).start()

    def still(self, quality, generation=None):
        if generation is None:
            self.stop()
            generation = self.generation
        with self.lock:
            if self.generation != generation:
                raise OSError("Camera capture canceled")
        self.store.space(4 * 1024 * 1024)
        key = uid()
        path = self.store.media / (key + ".jpg")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(self.image)
        with self.lock:
            if self.generation != generation:
                path.unlink(missing_ok=True)
                raise OSError("Camera capture canceled")
        self.still_calls += 1
        return dict(id=key, path=str(path), at=now())


@contextmanager
def fixture_camera(app, hw, store):
    """Install the deterministic test camera and restore the host state."""
    real_camera = app.camera
    fake = FixtureCamera(store)
    previous_camera = hw.local.get("camera")
    app.camera = fake
    hw.camera_present = lambda: True
    hw.local["camera"] = True
    try:
        yield fake
    finally:
        app.camera = real_camera
        del hw.camera_present
        if previous_camera is None:
            hw.local.pop("camera", None)
        else:
            hw.local["camera"] = previous_camera


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=Path)
    parser.add_argument("--output", default="HDMI-A-1")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        store = Store(directory)
        hw = Hardware()
        threading.Thread(target=hw.poll, daemon=True).start()
        worker = Workers(store, MainUnit(Path(directory) / "unpaired"))
        app = App(store, worker, hw)

        def viewport():
            assert app.window.get_size() == (1024, 600), (app.screen, app.window.get_size())
            for w in app.footer.get_children():
                x, y = w.translate_coordinates(app.window, 0, 0)
                width, height = w.get_allocated_width(), w.get_allocated_height()
                assert x >= 0 and y >= 0 and x + width <= 1024 and y + height <= 600, (
                    app.screen, w.get_accessible().get_name(), (x, y, width, height)
                )

        def snap(name):
            settle(0.25)
            viewport()
            if args.captures:
                args.captures.mkdir(mode=0o700, exist_ok=True, parents=True)
                subprocess.run(
                    ["grim", "-o", args.output, str(args.captures / (name + ".png"))],
                    check=True,
                    timeout=8,
                )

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
            assert w.get_allocated_height() >= 48, "Small button: " + name
            w.clicked()
            settle()

        def snapshot_dialog(name, open_dialog, response=1):
            captured = []

            def capture():
                dialog = next(
                    w
                    for w in Gtk.Window.list_toplevels()
                    if isinstance(w, Gtk.Dialog) and w.get_visible()
                )
                try:
                    snap(name)
                    captured.append(True)
                finally:
                    dialog.response(response)
                return False

            GLib.timeout_add(350, capture)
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

        snap("startup")
        # The splash is held for at least five seconds even when startup is quick.
        settle(1.9)
        assert app.screen == "startup", app.screen
        assert not app.top.get_visible() and not app.footer.get_visible()
        # A timer expiry alone must not leave the splash while initialization is incomplete.
        app._startup_ready = False
        settle(3.6)
        assert app.screen == "startup", "Splash left before initialization completed"
        app._startup_ready = True
        settle(0.5)
        assert app.screen == "home" and app.window.get_size() == (1024, 600), (
            app.window.get_size()
        )
        assert app.top.get_visible() and app.footer.get_visible()
        assert re.search(r"\d{1,2}:\d{2} (AM|PM)$", app.home_time.get_text()), app.home_time.get_text()
        # Header status: no dot; coloured PC/GPS/Cloud icons show real link state.
        assert not any(
            isinstance(w, Gtk.Label) and w.get_text() == "●"
            for w in children(app.main_status[0])
        )
        assert app.main_status[1].get_text().endswith(app.t("Disconnected"))
        assert app.main_status[2].get_pixbuf().get_pixels() == icon_pixels(
            "monitor-off", 21, STATUS_ICON_COLORS["status-off"]
        ).get_pixels()
        assert app.gps_status[1].get_text().endswith(app.t("Unavailable"))
        assert app.gps_status[2].get_pixbuf().get_pixels() == icon_pixels(
            "map-pin", 21, STATUS_ICON_COLORS["status-off"]
        ).get_pixels()
        assert app.cloud_status[1].get_text().endswith(app.t("Offline"))
        assert app.cloud_status[2].get_pixbuf().get_pixels() == icon_pixels(
            "cloud", 21, STATUS_ICON_COLORS["status-off"]
        ).get_pixels()
        worker.live = dict(
            reading=dict(module1=dict(gps=dict(status="fix"))),
            radio=dict(status="online"),
        )
        worker.observed = time.monotonic()
        app.tick()
        settle()
        assert app.main_status[1].get_text().endswith(app.t("Connected"))
        assert app.main_status[2].get_pixbuf().get_pixels() == icon_pixels(
            "monitor", 21, STATUS_ICON_COLORS["status-ok"]
        ).get_pixels()
        assert app.gps_status[1].get_text().endswith(app.t("Available"))
        assert app.gps_status[2].get_pixbuf().get_pixels() == icon_pixels(
            "map-pin", 21, STATUS_ICON_COLORS["status-ok"]
        ).get_pixels()
        assert app.cloud_status[1].get_text().endswith(app.t("Online"))
        assert app.cloud_status[2].get_pixbuf().get_pixels() == icon_pixels(
            "cloud", 21, STATUS_ICON_COLORS["status-ok"]
        ).get_pixels()
        worker.live, worker.observed = {}, 0
        app.tick()
        settle()
        assert app.main_status[2].get_pixbuf().get_pixels() == icon_pixels(
            "monitor-off", 21, STATUS_ICON_COLORS["status-off"]
        ).get_pixels()
        # Header language dropdown shows all languages and applies a selection.
        app.language_button.clicked()
        settle()
        assert app.language_popover.get_visible()
        assert len(app.language_rows) == len(LANGUAGES) == 23
        for code, row in app.language_rows.items():
            assert row.get_visible(), code
            assert row.get_mapped(), code
        app.language_list.emit("row-activated", app.language_rows["hi"])
        settle()
        assert app.pref["language"] == "hi"
        assert app.lang_label.get_text().startswith("हिन्दी")
        assert app.screen == "home"
        app.language_button.clicked()
        settle()
        assert app.language_popover.get_visible()
        app.language_list.emit("row-activated", app.language_rows["en"])
        settle()
        assert app.pref["language"] == "en"
        assert app.lang_label.get_text() == "English"
        snap("home")
        click("Start Screening")
        snap("choose-patient")
        click("Add New Patient")
        snap("registration")
        entries = [w for w in children(app.content) if isinstance(w, Gtk.Entry)]
        assert [w.get_accessible().get_name() for w in entries[:3]] == [
            "Full name",
            "Age in years",
            "Phone (optional)",
        ], [w.get_accessible().get_name() for w in entries]
        assert [w.get_placeholder_text() for w in entries[:3]] == [
            "Enter patient name",
            "Enter age",
            "Enter phone number",
        ], [w.get_placeholder_text() for w in entries]
        age_pos = entries[1].translate_coordinates(app.window, 0, 0)
        phone_pos = entries[2].translate_coordinates(app.window, 0, 0)
        assert abs(age_pos[1] - phone_pos[1]) <= 1, (age_pos, phone_pos)
        assert age_pos[0] + entries[1].get_allocated_width() < phone_pos[0]
        for option in ("Male", "Female", "Other"):
            assert button(option).get_allocated_height() >= 48, option
        back = button("Back")
        bx, by = back.translate_coordinates(app.window, 0, 0)
        assert bx < 120 and by < 150, (bx, by)
        field("Age in years").set_text("34")
        # Permission states: denial instructions, explicit retry, then Not Now.
        app.config["camera_permission"] = "denied"
        click("Patient photo")
        assert app.screen == "camera-permission", app.screen
        snap("camera-permission-denied")
        assert any(
            isinstance(w, Gtk.Label)
            and "Camera access is turned off for AMAR." in w.get_text()
            for w in children(app.content)
        ), "Denied permission instructions missing"
        click("Try Again")
        assert app.screen == "camera-permission", app.screen
        assert "still turned off" in app.message.get_text(), app.message.get_text()
        app.config.pop("camera_permission")
        click("Try Again")
        settle(0.3)
        assert app.screen == "camera", app.screen
        click("Back")
        assert app.screen == "register", app.screen
        assert field("Age in years").get_text() == "34", "Draft lost after camera"
        store.put("camera_permission", {})
        click("Patient photo")
        assert app.screen == "camera-permission", app.screen
        snap("camera-permission")
        assert button("Allow Camera Access").get_allocated_height() >= 48
        click("Not Now")
        assert app.screen == "register", app.screen
        assert field("Age in years").get_text() == "34", "Draft lost after Not Now"
        # A portrait uses the same camera flow and stays attached to the draft.
        with fixture_camera(app, hw, store) as fake:
            click("Patient photo")
            assert app.screen == "camera-permission", app.screen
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
            assert fake.preview_calls >= 1 and fake.frame is not None
            click("Take Photo")
            settle(0.4)
            assert app.photo and app.screen == "camera"
            snap("patient-photo-review")
            click("Use This Photo")
            settle(0.3)
            assert app.screen == "register", app.screen
            form = store.get("registration_form", {})
            portrait = form.get("portrait")
            assert portrait and Path(portrait["path"]).is_file()
            assert field("Age in years").get_text() == "34"
        # Keep the registration layout compact for the keyboard visibility check.
        Path(portrait["path"]).unlink(missing_ok=True)
        form.pop("portrait", None)
        store.put("registration_form", form)
        store.put("camera_permission", {})
        app.show("register")
        settle()
        full = field("Full name")
        app.keyboard.show(full, False, "en")
        settle()
        click("q", app.keys)
        assert full.get_text() == "q"
        click("Shift", app.keys)
        click("Q", app.keys)
        assert full.get_text() == "qQ"
        click("Shift", app.keys)
        click("Space", app.keys)
        assert full.get_text() == "qQ "
        click("Backspace", app.keys)
        assert full.get_text() == "qQ"
        click("?123", app.keys)
        click("!", app.keys)
        assert full.get_text() == "qQ!"
        click("ABC", app.keys)
        click("Backspace", app.keys)
        assert full.get_text() == "qQ"
        click("Enter", app.keys)
        settle()
        assert app.window.get_focus() is field("Age in years"), "Enter must advance"
        assert app.keyboard.numeric, "Age field should open numeric keyboard"
        full.set_text("Example Visitor")
        app.keyboard.show(full, False, "en")
        settle()
        snap("letter-keyboard")
        field("Age in years").set_text("34")
        click("Male")
        assert store.get("registration_form", {}).get("sex") == "Male"
        assert button("Male").get_style_context().has_class("sex-active")
        app.keyboard.show(field("Phone (optional)"), True, "en")
        settle()
        assert app.keyboard.numeric
        click("+", app.keys)
        click("1", app.keys)
        assert field("Phone (optional)").get_text() == "+1"
        click("Backspace", app.keys)
        assert field("Phone (optional)").get_text() == "+"
        field("Phone (optional)").set_text("")
        # Both the focused input and submit action must be inside the display with the keyboard open.
        focused = field("Phone (optional)")
        pos = focused.translate_coordinates(app.window, 0, 0)
        top = app.scroll.translate_coordinates(app.window, 0, 0)[1]
        assert top <= pos[1] and pos[1] + focused.get_allocated_height() <= top + app.scroll.get_allocated_height(), (pos, top)
        assert (
            button("Save patient").translate_coordinates(app.window, 0, 0)[1] < 552 + 1
        )
        snap("keyboard")
        click("Done", app.keys)
        assert not app.keyboard.root.get_visible()
        click("Save patient")
        assert app.screen == "confirm"
        snap("identity-and-consent")
        click("Start Encounter")
        sid = store.current()["id"]
        assert (
            app.screen == "encounter"
            and json.loads(store.current()["draft"])["provisional"]
        )
        snap("checklist")
        snapshot_dialog("delete-encounter", lambda: button("Delete encounter").clicked())
        assert store.current()["id"] == sid
        snapshot_dialog("leave-encounter", app.leave)
        app.go("guide", (sid, "ecg"))
        settle()
        assert not button("Save Reading").get_sensitive()
        snap("ecg-gate")
        click("Skip measurement")
        app.go("guide", (sid, "hr"))
        settle()
        assert not button("Save Reading").get_sensitive()
        snap("guide")
        for key in ("spo2", "temp", "bp", "weight", "height"):
            app.show("guide", (sid, key))
            snap("guide-" + key)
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
        # Synthetic test backend: exercises the real UI flow without hardware.
        with fixture_camera(app, hw, store) as fake:
            click("Allow Camera Access")
            settle(0.3)
            assert app.screen == "camera", app.screen
            # Subject consent is separate and required before preview starts.
            consent = next(
                w
                for w in children(app.content)
                if isinstance(w, Gtk.CheckButton)
                and w.get_label() == "Permission to photograph this person or document"
            )
            assert not button("Open Camera").get_sensitive()
            snap("camera-consent")
            consent.set_active(True)
            settle()
            click("Open Camera")
            settle(0.45)
            assert fake.preview_calls >= 1 and fake.frame is not None
            snap("camera-live")
            # Right-side controls only: Grid, Ratio; the Pi camera has no lamp.
            for name in ("Grid", "Ratio"):
                w = button(name)
                x, _y = w.translate_coordinates(app.window, 0, 0)
                assert x > 780, (name, x)
            assert not any(
                isinstance(w, Gtk.Button)
                and w.get_accessible().get_name() == "Flash"
                for w in children(app.window)
            ), "Pi camera flow should not show a Flash control"
            shutter = button("Take Photo")
            sx, sy = shutter.translate_coordinates(app.window, 0, 0)
            bx, by = button("Back").translate_coordinates(app.window, 0, 0)
            assert sy > 450 and sx > 780, (sx, sy)
            assert bx < 120 and by > 450, (bx, by)
            assert any(
                isinstance(w, Gtk.Label) and w.get_text() == "4:3"
                for w in children(app.content)
            ), "Ratio badge missing"
            grid = button("Grid")
            grid.clicked()
            settle()
            assert grid.get_active()
            # Capture, review, retake: the rejected file must be gone.
            click("Take Photo")
            settle(0.4)
            assert app.photo and Path(app.photo["path"]).is_file()
            rejected = Path(app.photo["path"])
            assert app.screen == "camera"
            snap("camera-review")
            for hidden in ("Grid", "Ratio", "Take Photo", "Back"):
                assert not any(
                    isinstance(w, Gtk.Button)
                    and w.get_mapped()
                    and (
                        w.get_label() == hidden
                        or w.get_accessible().get_name() == hidden
                    )
                    for w in children(app.window)
                ), "Review still shows " + hidden
            click("Retake")
            settle(0.45)
            assert app.photo is None and not rejected.exists()
            assert fake.preview_calls >= 2 and fake.frame is not None
            assert app.screen == "camera"
            assert button("Back").get_mapped()
            # Capture again, accept, and confirm persistence + release.
            click("Take Photo")
            settle(0.4)
            assert app.photo and Path(app.photo["path"]).is_file()
            accepted = Path(app.photo["path"])
            click("Use This Photo")
            settle(0.3)
            assert app.screen == "documents", app.screen
            assert app.photo is None
            images = [e for e in store.events(sid) if e["kind"] == "image"]
            assert len(images) == 1 and images[0]["file"] == str(accepted)
            assert images[0]["data"]["category"] == "Prescription"
            assert images[0]["data"]["quality"] == "Original"
            assert not fake.active and fake.frame is None, "Camera stayed running"
            snap("documents-with-photo")
        app.show("audio", sid)
        settle()
        snap("conversation")
        # A fictional source exercises the transcript editor without recording speech.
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
        app.show("audio", sid)
        assert (
            not button("Start Recording").get_sensitive() and app.audio.state == "off"
        )
        app.show("ai", sid)
        settle()
        snap("ai-review")
        assert any(
            isinstance(w, Gtk.Label) and w.get_text() == "AI summary unavailable"
            for w in children(app.content)
        )
        app.show("recover")
        settle()
        snap("recovery")
        click("Resume Encounter")
        assert app.arg == sid
        click("Review encounter")
        snap("review")
        click("Save Encounter")
        assert app.screen == "saved" and store.delivery(sid) == "local"
        snap("saved")
        snapshot_dialog("record-again", lambda: button("Record Again").clicked())
        click("Send to Gateway")
        assert store.current()["released"] == 1
        click("Done")
        assert app.screen == "home" and not store.current()
        click("Saved / Sync")
        snap("queue")
        app.home()
        click("Patient Records")
        assert button("List view").get_style_context().has_class("view-active")
        entry = field("Search name or patient ID")
        entry.set_text("Example Visitor")
        settle()
        app.keyboard.hide()
        snap("patient-records")
        result = next(
            w
            for w in children(app.content)
            if isinstance(w, Gtk.Button)
            and "Example Visitor" in (w.get_accessible().get_name() or "")
        )
        assert result.get_allocated_height() >= 48
        assert any(
            isinstance(w, Gtk.Label) and w.get_text() == "EV"
            for w in children(result)
        ), "Initials avatar missing"
        click("Grid view")
        assert button("Grid view").get_style_context().has_class("view-active")
        assert not button("List view").get_style_context().has_class("view-active")
        grid_card = next(
            w
            for w in children(app.content)
            if isinstance(w, Gtk.Button)
            and w.get_style_context().has_class("directory-card")
        )
        assert grid_card.get_allocated_height() >= 48
        assert any(
            isinstance(w, Gtk.Label) and w.get_text() == "Example Visitor"
            for w in children(grid_card)
        )
        snap("patient-records-grid")
        click("List view")
        assert button("List view").get_style_context().has_class("view-active")
        result = next(
            w
            for w in children(app.content)
            if isinstance(w, Gtk.Button)
            and "Example Visitor" in (w.get_accessible().get_name() or "")
        )
        result.clicked()
        settle()
        assert app.screen == "profile"
        patient_id = app.resolved(app.arg)["patient_id"]
        snap("patient-profile")
        click("Edit patient")
        assert field("Age in years").get_text() == "34"
        snap("edit-patient")
        field("Full name").set_text("Example Visitor Updated")
        field("Age in years").set_text("35")
        assert store.get("portrait:" + patient_id) is None
        with fixture_camera(app, hw, store) as fake:
            click("Patient photo")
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
        snap("edit-patient-photo")
        click("Save changes")
        assert app.screen == "profile"
        saved = store.get("portrait:" + patient_id)
        assert saved and Path(saved["path"]).is_file()
        assert store.patient(patient_id)["age"] == 35
        snap("patient-profile-photo")
        app.go("patients", "records")
        settle()
        entry = field("Search name or patient ID")
        entry.set_text("Example Visitor Updated")
        settle()
        app.keyboard.hide()
        row = next(
            w
            for w in children(app.content)
            if isinstance(w, Gtk.Button)
            and w.get_style_context().has_class("directory-row")
        )
        assert any(
            isinstance(w, Gtk.Image)
            and w.get_pixbuf() is not None
            and w.get_pixbuf().get_width() == 48
            and w.get_pixbuf().get_height() == 48
            for w in children(row)
        ), "Directory portrait missing"
        assert store.events(sid)[0]["session"] == sid
        app.show("history", sid)
        settle()
        snap("encounter-history")
        app.home()
        click("Settings")
        assert app.screen == "settings", app.screen
        snap("device-settings")
        labels = [
            w.get_text()
            for w in children(app.content)
            if isinstance(w, Gtk.Label)
        ]
        for text in (
            "AMAR FIELD UNIT",
            "Device & System Settings",
            "Manage the field unit devices and application preferences.",
            "AMAR Field Unit",
            "Integrated screening system",
            "Main Control (Tab)",
            "Module 2 — Operator Display",
            "Core Unit",
            "Module 1 — Data & Peripherals",
            "Weight & Height Station",
            "Module 3 — Measurements",
            "System Information",
            "Display Unit (Tab)",
            "Local Storage",
            "System Date & Time",
            "Application Version",
        ):
            assert text in labels, text
        assert "AMAR Tab v1.0" in labels and "AMAR Tab 1.0" in labels
        assert not any("GPS" in text or "Cloud" in text for text in labels), labels
        # Only real module availability is shown.
        assert app.module_status["control"][2].get_text() == "Active"
        assert app.module_status["core"][2].get_text() == "Offline"
        assert app.module_status["station"][2].get_text() == "Unavailable"
        worker.live = dict(station=dict(online=True))
        worker.observed = time.monotonic()
        app.tick()
        settle()
        assert app.module_status["core"][2].get_text() == "Connected"
        assert app.module_status["station"][2].get_text() == "Connected"
        worker.live, worker.observed = {}, 0
        app.tick()
        settle()
        assert app.module_status["station"][2].get_text() == "Unavailable"
        # Storage and clock come from live device state and refresh on tick.
        saved_storage = app.hw.local.get("storage")
        app.hw.local["storage"] = 12_345_678_901
        app.tick()
        settle()
        assert app.system_values["storage"].get_text() == "12.3 GB available"
        app.hw.local["storage"] = None
        app.tick()
        settle()
        assert app.system_values["storage"].get_text() == "Unavailable"
        if saved_storage is None:
            app.hw.local.pop("storage", None)
        else:
            app.hw.local["storage"] = saved_storage
        app.tick()
        app.system_values["time"].set_text("stale")
        settle(0.9)
        clock_text = app.system_values["time"].get_text()
        assert clock_text != "stale"
        assert re.search(
            r"\d{2} [A-Z][a-z]{2} \d{4}, \d{1,2}:\d{2}:\d{2} (AM|PM)$",
            clock_text,
        ), clock_text
        settle(1.4)
        assert app.system_values["time"].get_text() != clock_text, "Clock did not tick automatically"
        # Footer: Back left; the three real actions on the right.
        assert button("Back").translate_coordinates(app.window, 0, 0)[0] < 120
        for name in ("Refresh Status", "Run Diagnostics", "System Settings"):
            control = button(name)
            assert control.translate_coordinates(app.window, 0, 0)[0] > 400, name
            assert control.get_style_context().has_class("footer-action")
        assert button("System Settings").get_style_context().has_class("primary")
        click("Refresh Status")
        assert "Refreshing status" in app.message.get_text(), app.message.get_text()
        click("System Settings")
        assert app.screen == "preferences", app.screen
        click("Weight & Height Station")
        snap("weight-station-offline")
        assert not button("Tare Platform").get_sensitive()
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
        assert any(
            isinstance(w, Gtk.Label)
            and "170.5 cm" in w.get_text()
            and "67.1 in" in w.get_text()
            and "5 ft 7.1 in" in w.get_text()
            for w in children(app.content)
        ), "Height not shown in cm, inches and feet"
        assert any(
            isinstance(w, Gtk.Label) and "72.4 kg" in w.get_text()
            for w in children(app.content)
        ), "Weight not shown in kilograms"
        assert button("Tare Platform").get_sensitive()
        click("Calibrate")
        assert app.message.get_text() == "Enter the known weight in kilograms."
        worker.live, worker.observed = {}, 0
        app.tick()
        app.go("settings")
        settle()
        click("Run Diagnostics")
        snap("tab-hardware")
        click("Run Test")
        click("Measure")
        click("Check Again")
        click("Beep Once")
        click("Beep Twice")
        click("Silence Buzzer")
        snapshot_dialog(
            "aim-light-confirm",
            lambda: button("Aim Light 3 Seconds").clicked(),
            response=0,
        )
        click("Back")
        assert app.screen == "settings", app.screen
        click("System Settings")
        assert app.screen == "preferences", app.screen
        snap("settings")
        # The kiosk sidebar carries Back at its bottom and the right card owns
        # the only scrollbar; the shared footer stays hidden on this screen.
        assert not app.footer.get_visible(), "App Settings should not show the shared footer"
        back_button = button("Back")
        assert back_button.translate_coordinates(app.window, 0, 0)[0] < 280
        assert app.scroll.get_vadjustment().get_upper() <= (
            app.scroll.get_vadjustment().get_page_size() + 1
        ), "Outer page must not scroll on App Settings"
        for category in (
            "General",
            "Notifications & Alerts",
            "Media",
            "Data & Records",
            "Users & Access",
            "About",
        ):
            assert button(category).get_allocated_height() >= 48, category
        assert app.prefs_stack.get_visible_child_name() == "general"
        assert app.prefs_card.get_vadjustment().get_upper() >= (
            app.prefs_card.get_vadjustment().get_page_size()
        )
        assert app.sound_switch.get_mapped() and (
            app.sound_switch.get_accessible().get_name() == "Sound Feedback"
        ), "Sound Feedback setting missing"
        # Every existing control remains wired through the preference store.
        app.sound_switch.set_active(False)
        settle()
        assert store.get("preferences")["sound"] is False
        app.sound_switch.set_active(True)
        settle()
        assert store.get("preferences")["sound"] is True
        click("Notifications & Alerts")
        assert app.prefs_stack.get_visible_child_name() == "alerts"
        assert app.prefs_card.get_vadjustment().get_value() == 0
        click("General")
        assert app.prefs_stack.get_visible_child_name() == "general"
        # Developer option: tap the whole header, confirm, exit kiosk mode, then return.
        click("About")
        assert app.prefs_stack.get_visible_child_name() == "about"
        assert not app.developer_body.get_visible()
        click("Developer options", app.content)
        assert app.developer_body.get_visible()
        adj = app.prefs_card.get_vadjustment()
        _, body_y = app.developer_body.translate_coordinates(app.prefs_card, 0, 0)
        assert adj.get_value() + adj.get_page_size() >= (
            body_y + app.developer_body.get_allocated_height() - 2
        ), "Developer options body not revealed after opening"
        snapshot_dialog(
            "exit-kiosk-confirm",
            lambda: button("Exit kiosk mode").clicked(),
            response=2,
        )
        assert not app._kiosk_mode
        assert app.window.get_decorated()
        assert app.on_delete_event() is False
        click("Return to kiosk mode")
        assert app._kiosk_mode and app.on_delete_event() is True
        if not app._wayland:
            assert not app.window.get_decorated()
        click("General")
        assert app.prefs_stack.get_visible_child_name() == "general"
        settle(0.4)
        viewport()
        app.go("languages")
        settle()
        snap("language-picker")
        adj = app.scroll.get_vadjustment()
        assert app.scroll.get_overlay_scrolling() and adj.get_upper() > adj.get_page_size()
        adj.set_value(adj.get_page_size()/2)
        snap("language-list-scrolled")
        assert adj.get_value() > 0
        adj.set_value(0)
        click(LANGUAGES["bn"][0])
        app.theme_buttons["Dark"][0].clicked()
        settle()
        assert store.get("preferences")["theme"] == "Dark"
        combo("Larger")
        assert store.get("preferences")["size"] == "Larger"
        app.home()
        settle()
        snap("bengali-dark")
        assert store.get("preferences")["language"] == "bn"
        assert button(app.t("Start Screening")).get_allocated_height() >= 48
        app.show("preferences")
        app.go("languages")
        click(LANGUAGES["hi"][0])
        app.home()
        settle()
        assert app.t("Start Screening") == "जाँच शुरू करें"
        second = store.open(patient_id, False)
        for code, (native, script, _) in LANGUAGES.items():
            app.go("preferences")
            app.go("languages")
            click(native)
            app.home()
            settle()
            assert app.pref["language"] == code and button(app.t("Return to Encounter"))
            for w in children(app.content):
                if isinstance(w, Gtk.Label):
                    assert w.get_layout().get_unknown_glyphs_count() == 0, (
                        code,
                        w.get_text(),
                    )
            app.go("register")
            entry = next(w for w in children(app.content) if isinstance(w, Gtk.Entry))
            app.keyboard.show(entry, False, code)
            settle()
            viewport()
            key = app.keyboard.root.get_children()[0].get_children()[0]
            key.clicked()
            settle()
            assert entry.get_text().endswith(key.get_label()), (code, entry.get_text())
            if code in ("ta", "ur"):
                snap("keyboard-" + code)
            app.keyboard.hide()
            app.show("camera", second)
            worker.observed = time.monotonic()
            app.tick()
            settle()
            viewport()
            assert app.main_status[1].get_text().endswith(app.t("Connected"))
            worker.observed = 0
            app.home()
        app.pref["language"] = "en"
        app.set_direction()
        app.show("recover")
        snapshot_dialog("delete-recovered-encounter", lambda: button("Delete encounter").clicked(), response=2)
        assert app.screen == "home" and store.current() is None
        assert not store.rows("SELECT id FROM sessions WHERE id=?", (second,))
        assert store.patient(patient_id)["name"] == "Example Visitor Updated" and store.events(sid)
        hw.stop.set()
        app.window.destroy()
        store.db.close()
        reopened = Store(directory)
        assert reopened.get("preferences")["theme"] == "Dark"
        assert (
            len(reopened.events(sid)) == 4
            and reopened.events(sid)[0]["data"]["skipped"]
        )
        reopened.db.close()
    print(
        "PASS: 1024x600 fullscreen, primary touch targets, keyboard/input visibility, offline registration, gated measurements, consent, notes, review, queue, history, recovery, 23 interface languages, native keyboards, glyphs and persistent theme."
    )


if __name__ == "__main__":
    main()
