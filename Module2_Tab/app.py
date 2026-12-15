#!/usr/bin/env python3
"""AMAR touchscreen shell for the Raspberry Pi Zero 2 W."""

import argparse
from datetime import datetime
import json
import logging
import os
from pathlib import Path
import shutil
import subprocess
import threading
import time

from widgets import (
    ASSETS,
    Gtk,
    Gdk,
    GLib,
    box,
    label,
    single_line,
    clear,
    css_class,
    Keyboard,
    palette,
    picture,
    tile_icon,
    icon_image,
    register_font,
)
from encounters import EncounterScreens
from instruments import Hardware, celsius_to_fahrenheit, measurement_text
from link import MainUnit, Workers
from locale_ui import translate
from languages import LANGUAGES
from media import Audio, make_camera
from store import Store, SEXES, validate_profile
import tones

VERSION = "1.0"
LANGS = {"en": "English", "bn": "বাংলা", "hi": "हिन्दी"}
SCALE_STATES = {
    "ready": "Ready",
    "collecting": "Starting up",
    "no_data": "No sample yet",
    "invalid": "Invalid sample",
    "needs_tare": "Needs tare",
    "needs_calibration": "Needs calibration",
    "needs_mount": "Needs height reference",
    "waiting_for_station": "Station offline",
    "waiting_for_fresh_sample": "Waiting for a fresh sample",
}


def date_text(stamp):
    if not stamp:
        return "—"
    try:
        return (
            datetime.fromisoformat(stamp).astimezone().strftime("%d %b %Y · %H:%M:%S")
        )
    except ValueError:
        return stamp


class App(EncounterScreens):
    def __init__(self, store, workers, hw, config=None, config_dir=None):
        self.store, self.worker, self.hw = store, workers, hw
        self.config = config or {}
        self.config_dir = config_dir
        self.scale_info = None
        self.scale_info_error = False
        self.scale_busy = False
        self.pref = store.get("preferences", {})
        for key, value in tones.defaults().items():
            self.pref.setdefault(key, value)
        if not isinstance(self.pref.get("sound_functions"), dict):
            self.pref["sound_functions"] = dict(tones.FUNCTION_DEFAULTS)
        else:
            for key, value in tones.FUNCTION_DEFAULTS.items():
                self.pref["sound_functions"].setdefault(key, value)
        self.audio = Audio(store, self.config.get("alsa_device", "default"))
        self.camera = make_camera(store, self.config)
        self.audio.recover()
        self.tones = tones.Player(
            hw.buzzer,
            self.pref,
            audio_state=lambda: (self.audio.state, self.audio.flushing),
        )
        self.screen, self.arg, self.stack, self.page_update = "", None, [], None
        self.photo, self.camera_owner = None, None
        self._link_ready, self._link_state = False, None
        self._link_candidate, self._link_sticks = None, 0
        self._station_state, self._station_candidate, self._station_sticks = None, None, 0
        self._audio_was, self._audio_stop_pending = "off", False
        self._storage_checked, self._storage_warned = 0.0, False
        register_font()
        self.set_direction()
        self.window = Gtk.Window(title="AMAR — Automated Medical Assessment & Recording")
        icon_path = ASSETS / "icons" / "amar-icon.png"
        self.window.set_icon_from_file(str(icon_path))
        screen = Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)
        geometry = screen.get_geometry()
        self.window.set_default_size(geometry.width, geometry.height)
        self.window.set_decorated(False)
        self.window.connect("delete-event", lambda *_: True)
        self.root = box(True, 0)
        self.window.add(self.root)
        self.top = css_class(box(spacing=12), "app-header")
        self.root.pack_start(self.top, False, False, 0)
        self.top.pack_start(picture(icon_path, width=38, height=38), False, False, 0)
        self.top.pack_start(label("AMAR", "brand", False), False, False, 0)
        self.top_state = single_line()
        self.top.pack_start(self.top_state, True, True, 0)
        self.clock = label("")
        self.top.pack_start(self.clock, False, False, 0)
        self.status_button = self.button(
            "Device Status",
            lambda: self.go("settings"),
            icon="settings",
            icon_only=True,
        )
        self.top.pack_start(self.status_button, False, False, 0)
        self.strip = single_line("strip")
        self.root.pack_start(self.strip, False, False, 0)
        self.context = css_class(box(), "context")
        self.who = single_line()
        self.context.pack_start(self.who, True, True, 0)
        self.resume_button = self.button("Return to Encounter", self.resume)
        self.context.add(self.resume_button)
        self.root.pack_start(self.context, False, False, 0)
        self.audio_bar = css_class(box(), "context")
        self.audio_status = label("")
        self.audio_bar.pack_start(self.audio_status, True, True, 0)
        self.pause_button = self.button("Pause", self.toggle_audio)
        self.audio_bar.add(self.pause_button)
        self.audio_bar.add(self.button("Stop", lambda: self.audio.stop()))
        self.root.pack_start(self.audio_bar, False, False, 0)
        self.message = css_class(label(""), "alert")
        self.root.pack_start(self.message, False, False, 0)
        self.message_until = 0
        self.scroll = Gtk.ScrolledWindow()
        self.scroll.set_policy(Gtk.PolicyType.EXTERNAL, Gtk.PolicyType.AUTOMATIC)
        self.scroll.set_kinetic_scrolling(True)
        self.scroll.set_overlay_scrolling(True)
        self.root.pack_start(self.scroll, True, True, 0)
        self.content = box(True, 9)
        for side in ("start", "end", "top", "bottom"):
            getattr(self.content, "set_margin_" + side)(
                18 if side in ("start", "end") else 12
            )
        self.scroll.add(self.content)
        self.keys = css_class(box(True, 3), "keyboard")
        self.root.pack_start(self.keys, False, False, 0)
        self.keyboard = Keyboard(self.keys, self.t)
        self.footer = css_class(box(spacing=8), "footer")
        self.root.pack_start(self.footer, False, False, 0)
        self.style = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            self.style,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        self.apply_theme()
        self.window.fullscreen()
        self.window.show_all()
        self.show("startup")
        self._timer = GLib.timeout_add(550, self.tick)
        GLib.timeout_add(1600, self.after_start)

    def t(self, text):
        return translate(self.pref.get("language", "en"), text)

    def set_direction(self):
        lang = self.pref.get("language", "en")
        Gtk.Widget.set_default_direction(
            Gtk.TextDirection.RTL
            if lang in ("ur", "ks", "sd")
            else Gtk.TextDirection.LTR
        )

    def apply_theme(self):
        theme = self.pref.get("theme", "Light")
        dark = (
            theme == "Dark"
            or theme == "System"
            and Gtk.Settings.get_default().get_property(
                "gtk-application-prefer-dark-theme"
            )
        )
        self.style.load_from_data(palette(dark, self.pref.get("size") == "Larger"))

    def tone(self, name, preview=False):
        """Play one named cue. Sound failures never reach the operator."""
        try:
            return self.tones.play(name, preview=preview)
        except Exception:
            logging.exception("Sound feedback failed")
            return False

    def act(self, fn):
        try:
            fn()
        except (ValueError, KeyError) as exc:
            self.tone("error")
            self.notice(str(exc))
        except OSError:
            self.tone("error")
            logging.exception("Local input or storage unavailable")
            self.notice("Device unavailable. Check the connection and try again.")
        except Exception:
            self.tone("error")
            logging.exception("Operator action failed")
            self.notice(
                "Action could not finish. Your saved data is retained. Retry or open Device Status."
            )

    def notice(self, text):
        self.message.set_text(self.t(text))
        self.message_until = time.monotonic() + 8
        self.message.show()

    def button(
        self, text, fn, primary=False, icon=None, icon_only=False, literal=False
    ):
        w = Gtk.Button()
        caption = text if literal else self.t(text)
        w.set_size_request(48, 48)
        if not icon:
            icon = {
                "Back": "back",
                "Saved / Sync": "sync",
                "Take Photo": "camera",
                "Patient photo": "camera",
                "Conversation": "mic",
                "Start Recording": "mic",
                "Notes": "notes",
                "Save patient": "check",
                "Send to Gateway": "chevron",
            }.get(text)
        if icon:
            tint = "#ffffff" if primary else "#00857e"
            image = icon_image(icon, 22, tint)
            w.set_image(image)
            w.set_always_show_image(True)
        if not icon_only:
            w.set_label(caption)
            child = w.get_child()
            if isinstance(child, Gtk.Label):
                child.set_line_wrap(True)
                child.set_max_width_chars(26)
        w.get_accessible().set_name(caption)
        if primary:
            css_class(w, "primary")
        w.connect("clicked", lambda *_: (self.tone("tap"), self.act(fn))[1])
        return w

    def action(self, text, fn, primary=False, enabled=True):
        w = self.button(text, fn, primary)
        w.set_sensitive(enabled)
        self.footer.pack_end(w, False, False, 0)
        return w

    def text(self, value, style=None, parent=None):
        w = label(self.t(value), style)
        (parent or self.content).pack_start(w, False, False, 0)
        return w

    def panel(self):
        w = css_class(box(True, 5), "panel")
        self.content.add(w)
        return w

    def field(self, title, value, changed, numeric=False, limit=1024):
        self.text(title, "small")
        w = Gtk.Entry()
        w.set_max_length(limit)
        w.set_text("" if value is None else str(value))
        w.set_placeholder_text(self.t(title))
        w.connect("changed", lambda e: self.act(lambda: changed(e.get_text())))
        w.connect(
            "focus-in-event",
            lambda e, _: (
                self.keyboard.show(e, numeric, self.pref.get("language", "en")),
                False,
            )[1],
        )
        w.connect(
            "button-press-event",
            lambda e, _: (
                self.keyboard.show(e, numeric, self.pref.get("language", "en")),
                False,
            )[1],
        )
        w.connect("activate", lambda *_: self.keyboard.hide())
        self.content.add(w)
        return w

    def select(self, title, choices, initial, changed):
        line = box()
        line.pack_start(label(self.t(title)), True, True, 0)
        combo = Gtk.ComboBoxText()
        values = list(choices)
        for key in values:
            combo.append(
                key, self.t(choices[key]) if isinstance(choices, dict) else self.t(key)
            )
        combo.set_active_id(initial if initial in values else values[0])
        combo.connect("changed", lambda w: self.act(lambda: changed(w.get_active_id())))
        line.add(combo)
        self.content.add(line)
        return combo

    def confirm(self, title, body, choices):
        self.keyboard.hide()
        dlg = Gtk.Dialog(
            title=self.t(title),
            transient_for=self.window,
            modal=True,
            destroy_with_parent=True,
        )
        dlg.set_default_size(510, -1)
        dlg.set_decorated(False)
        dlg.get_content_area().set_border_width(20)
        dlg.get_content_area().add(label(self.t(title), "subtitle"))
        dlg.get_content_area().add(label(self.t(body)))
        for i, (name, _) in enumerate(choices):
            control = dlg.add_button(self.t(name), i + 1)
            if name == "Delete encounter":
                css_class(control, "destructive")
        dlg.show_all()
        response = dlg.run()
        dlg.destroy()
        if 0 < response <= len(choices):
            self.tone("tap")
            self.act(choices[response - 1][1])

    def go(self, screen, arg=None):
        if (screen, arg) == (self.screen, self.arg):
            return
        self.stack.append((self.screen, self.arg))
        self.show(screen, arg)

    def back(self):
        if self.screen in ("encounter", "saved"):
            self.leave()
        elif self.stack:
            self.show(*self.stack.pop())
        else:
            self.home()

    def show(self, screen, arg=None):
        if self.screen == "camera" and screen != "camera":
            self.camera.stop()
            getattr(self.camera, "lamp_off", lambda: None)()
            if self.photo:
                Path(self.photo["path"]).unlink(missing_ok=True)
                self.photo = None
        if (screen, arg) != (self.screen, self.arg):
            # No page owns the aim light across a screen change; the temperature
            # screens arm it again as they open.
            self.hw.aim.off()
        self.screen, self.arg, self.page_update = screen, arg, None
        self.keyboard.hide()
        clear(self.content)
        clear(self.footer)
        self.message.hide()
        self.message_until = 0
        self.top_state.set_text("")
        if screen not in ("startup", "home", "recover", "saved"):
            self.footer.add(self.button("Back", self.back))
        self.worker.profile_patient = None
        getattr(self, "page_" + screen)(arg)
        self.content.show_all()
        self.footer.show_all()
        self.footer.set_visible(bool(self.footer.get_children()))
        self.window.set_focus(None)
        self.keyboard.hide()
        self.scroll.get_vadjustment().set_value(0)
        self.tick()

    def heading(self, title, sub=None):
        self.top_state.set_text(self.t(title))
        self.text(title, "title")
        if sub:
            self.text(sub, "muted")

    def tick(self):
        self.clock.set_text(datetime.now().strftime("%d %b   %H:%M"))
        link = self.t("Connected" if self.worker.connected else "Offline")
        live = self.worker.live if self.worker.connected else {}
        reading = live.get("reading") or {}
        extras = reading.get("module1", {})
        tabv = self.hw.local.get("battery_v")
        mainv = extras.get("battery", {}).get("values", {}).get("voltage_v")
        scale = reading.get("module3", {}).get("weight", {}).get("status")
        gps = extras.get("gps", {}).get("status") or live.get("device_status", {}).get("gps")
        radio = live.get("radio", {})
        zigbee = (radio.get("status") or "").partition(" — ")[0]
        compact = {
            "waiting_for_station": "Offline", "waiting_for_fresh_sample": "Waiting",
            "no_fix": "No fix", "fix": "Fix", "ready": "Ready",
            "Connecting to gateway": "Connecting", "Gateway unavailable": "Offline",
            "Saved on sender": "Pending", "Syncing all saved records with gateway": "Pending",
        }
        def short(value):
            return self.t(compact.get(value, (value or "—").replace("_", " ")))

        self.strip.set_text(
            "   ·   ".join(
                (
                    "Pi 5  " + link,
                    "BLE  " + short(scale),
                    "Zigbee  " + short(zigbee),
                    self.t("Cloud") + "  " + (self.t("Confirmed") if (radio.get("submission") or {}).get("state") == "uploaded" else "—"),
                    "GPS  " + short(gps),
                    self.t("Tab") + "  " + (f"{tabv:g} V" if tabv else "—"),
                    self.t("Main") + "  " + (f"{mainv:g} V" if mainv else "—"),
                )
            )
        )
        ctx = self.store.current()
        self.context.set_visible(
            bool(ctx) and self.screen not in ("startup", "recover")
        )
        if ctx:
            p = self.store.patient(ctx["patient"])
            self.who.set_text(p["name"] + "   ·   " + self.identity(p))
            self.resume_button.set_visible(
                self.screen
                not in (
                    "encounter",
                    "review",
                    "saved",
                    "guide",
                    "audio",
                    "camera",
                    "documents",
                    "notes",
                    "ai",
                )
            )
        self.audio_bar.set_visible(self.audio.state in ("recording", "paused"))
        if self.audio.state in ("recording", "paused"):
            secs = int(self.audio.elapsed)
            self.audio_status.set_text(
                self.t("Recording" if self.audio.state == "recording" else "Paused")
                + f"   {secs // 60:02}:{secs % 60:02}"
            )
            self.pause_button.set_label(
                self.t("Pause" if self.audio.state == "recording" else "Resume")
            )
        if self.audio.error:
            if self._link_ready:
                self.tone("error")
            self.notice(self.audio.error)
            self.audio.error = ""
        if time.monotonic() > self.message_until:
            self.message.hide()
        if self.page_update:
            try:
                self.page_update()
            except Exception:
                logging.exception("Screen update failed")
                self.page_update = None
                self.notice("Display update unavailable. Reopen this screen to retry.")
        self.feedback_tick()
        return True

    def feedback_tick(self):
        """Edge-triggered cues: recording stop, links and storage."""
        state = self.audio.state
        if self._audio_was in ("recording", "paused") and state == "off":
            self._audio_stop_pending = True
        if self._audio_stop_pending and not self.audio.flushing:
            self._audio_stop_pending = False
            self.tone("record_stop")
        self._audio_was = state

        if self._link_ready:
            link = bool(self.worker.connected)
            if self._link_state is None:
                self._link_state = link
            elif link == self._link_state:
                self._link_candidate, self._link_sticks = None, 0
            else:
                if self._link_candidate == link:
                    self._link_sticks += 1
                else:
                    self._link_candidate, self._link_sticks = link, 1
                if self._link_sticks >= 2:
                    self._link_state = link
                    self._link_candidate, self._link_sticks = None, 0
                    self.tone("link_up" if link else "link_lost")

        if self.screen != "scale" or not self.worker.connected:
            self._station_state, self._station_candidate, self._station_sticks = None, None, 0
        else:
            station = bool((self.worker.live.get("station") or {}).get("online"))
            if self._station_state is None:
                self._station_state = station
            elif station == self._station_state:
                self._station_candidate, self._station_sticks = None, 0
            else:
                if self._station_candidate == station:
                    self._station_sticks += 1
                else:
                    self._station_candidate, self._station_sticks = station, 1
                if self._station_sticks >= 2:
                    self._station_state = station
                    self._station_candidate, self._station_sticks = None, 0
                    self.tone("link_up" if station else "link_lost")

        now = time.monotonic()
        if not self._link_ready or now - self._storage_checked < 30:
            return
        self._storage_checked = now
        try:
            free = shutil.disk_usage(self.store.root).free
        except OSError:
            return
        if free < 128 * 1024 * 1024 and not self._storage_warned:
            self._storage_warned = True
            self.tone("warning")
        elif free >= 160 * 1024 * 1024:
            self._storage_warned = False

    def identity(self, p):
        return (
            (self.t("Registration draft") + " · " + p["patient_id"][-8:])
            if p.get("provisional")
            else p["patient_id"]
        )

    def home(self):
        self.stack.clear()
        self.show("home")

    def resume(self):
        ctx = self.store.current()
        if ctx:
            self.stack.clear()
            self.show("saved" if ctx["phase"] == "saved" else "encounter", ctx["id"])
        else:
            self.home()

    def leave(self):
        ctx = self.store.current()
        if not ctx:
            self.home()
        elif ctx["phase"] == "saved":
            self.finish(ctx["id"])
        else:
            self.confirm(
                "Return to Encounter",
                "Your draft is saved on this tab.",
                [
                    ("Keep working", lambda: None),
                    ("Keep draft & go home", self.suspend),
                    ("Review encounter", lambda: self.begin_review(ctx["id"])),
                ],
            )

    def suspend(self):
        self.audio.stop()
        self.home()

    def page_startup(self, _):
        splash = box(True, 8)
        splash.set_halign(Gtk.Align.CENTER)
        splash.set_valign(Gtk.Align.CENTER)
        self.content.pack_start(splash, True, True, 0)
        logo = css_class(picture(ASSETS / "icons" / "amar-logo.png", width=380, height=159), "splash-logo")
        logo.get_accessible().set_name("AMAR — Automated Medical Assessment & Recording")
        splash.add(logo)
        for text, style in (("Connecting to the main unit…", "muted"), ("Preparing local records", "small")):
            status = label(self.t(text), style)
            status.set_xalign(0.5)
            splash.add(status)

    def after_start(self):
        if self.screen == "startup":
            self.show("recover" if self.store.current() else "home")
        self._link_ready = True
        self._link_state = bool(self.worker.connected)
        if self._link_state:
            self.tone("link_up")
        return False

    def page_recover(self, _):
        ctx = self.store.current()
        self.heading("Recover unfinished session?")
        self.text(
            self.store.patient(ctx["patient"])["name"]
            + "  ·  "
            + date_text(ctx["started"])
        )
        self.action("Resume Encounter", self.resume, True)
        self.action("Keep draft & go home", self.home)
        if not ctx["released"]:
            self.delete_action(ctx["id"])

    def page_home(self, _):
        self.heading("Screening station")
        self.top_state.set_text(self.t("Home"))
        readiness = self.text("", "muted")
        row = box(spacing=12)
        row.set_homogeneous(True)
        self.content.pack_start(row, True, True, 0)
        ctx = self.store.current()
        tiles = [
            (
                "Return to Encounter" if ctx else "Start Screening",
                "Choose or register a patient",
                "list-add-symbolic",
                self.resume if ctx else lambda: self.go("patients", "screen"),
            ),
            (
                "Patient Records",
                "Find a patient and review visits",
                "folder-open-symbolic",
                lambda: self.go("patients", "records"),
            ),
            (
                "Device & Settings",
                "Connections and preferences",
                "preferences-system-symbolic",
                lambda: self.go("settings"),
            ),
        ]
        for idx, (name, caption, icon, fn) in enumerate(tiles):
            tile = css_class(Gtk.Button(), "tile")
            tile.get_accessible().set_name(self.t(name))
            if idx == 0:
                css_class(tile, "primary")
            inner = box(True, 8)
            inner.pack_start(tile_icon(idx, idx == 0), False, False, 0)
            inner.pack_start(box(), True, True, 0)
            inner.add(label(self.t(name), "subtitle"))
            inner.add(label(self.t(caption)))
            tile.add(inner)
            tile.set_size_request(-1, 150)
            tile.connect("clicked", lambda _, call=fn: (self.tone("tap"), self.act(call))[1])
            row.pack_start(tile, True, True, 0)
        bottom = box()
        self.content.add(bottom)
        bottom.add(self.button("Saved / Sync", lambda: self.go("queue")))
        self.home_summary = label("", "muted")
        bottom.pack_start(self.home_summary, True, True, 0)

        def refresh():
            readiness.set_text(
                self.t(
                    "Main unit connected"
                    if self.worker.connected
                    else "Main unit offline. You can register patients and save visits on this tab."
                )
            )
            waiting = self.store.rows(
                "SELECT count(*) AS n FROM sessions WHERE fixed IS NOT NULL AND phase!='deleting' AND id IN (SELECT session FROM events WHERE withdrawn=0 AND stage!='uploaded')"
            )[0]["n"]
            accepted = self.store.rows(
                "SELECT observed FROM receipts WHERE stage IN ('gateway','uploaded') ORDER BY observed DESC LIMIT 1"
            )
            self.home_summary.set_text(
                f"{self.t('Pending')}  {waiting}   ·   "
                + (
                    date_text(accepted[0]["observed"])
                    if accepted
                    else self.t("Local drafts are available")
                )
            )

        self.page_update = refresh

    def page_patients(self, role):
        self.heading(
            "Patient Records" if role == "records" else "Choose Existing Patient"
        )
        if role != "records":
            self.action("Add New Patient", lambda: self.go("register"), True)
        results = box(True, 5)
        page = [0]

        def refresh(*_):
            clear(results)
            rows = self.store.patients(search.get_text(), page[0])
            for p in rows:
                caption = (
                    p["name"]
                    + "    ·    "
                    + self.identity(p)
                    + f"    ·    {p['age']}   "
                    + self.t(p["sex"])
                )
                w = self.button(
                    caption,
                    lambda item=p: self.go(
                        "profile" if role == "records" else "confirm",
                        item["patient_id"],
                    ),
                )
                portrait = self.store.get("portrait:" + p["patient_id"])
                if portrait and Path(portrait["path"]).is_file():
                    w.set_image(picture(portrait["path"], width=42, height=40))
                    w.set_always_show_image(True)
                results.add(w)
            if not rows:
                results.add(label(self.t("No matching patients on this tab"), "muted"))
            nav = box()
            if page[0]:
                nav.add(self.button("Previous", lambda: paginate(-12)))
            if len(rows) == 12:
                nav.add(self.button("Next", lambda: paginate(12)))
            results.add(nav)
            results.show_all()

        def paginate(n):
            page[0] += n
            refresh()

        def search_changed(_):
            page[0] = 0
            refresh()

        search = self.field("Search name or patient ID", "", search_changed, limit=80)
        self.content.add(results)
        refresh()

    def page_register(self, _):
        self.patient_form()

    def page_edit(self, key):
        patient = self.resolved(key)
        if not patient:
            raise ValueError("Select a saved patient.")
        self.patient_form(patient)

    def patient_form(self, patient=None):
        self.heading("Edit patient" if patient else "Add New Patient", self.identity(patient) if patient else None)
        if patient:
            form = dict(patient, mobile=patient.get("mobile_number", ""))
        else:
            form = self.store.get("registration_form", {})

        def set_value(k, v):
            form[k] = v
            if patient is None:
                self.store.put("registration_form", form)

        for title, k, number in (
            ("Full name", "name", False),
            ("Age in years", "age", True),
            ("Phone (optional)", "mobile", True),
        ):
            self.field(
                title,
                form.get(k, ""),
                lambda v, key=k: set_value(key, v),
                number,
                80 if k == "name" else 16,
            )
        self.select(
            "Sex",
            {k: k for k in ("Select", *SEXES)},
            form.get("sex", "Select"),
            lambda v: set_value("sex", v),
        )
        if patient is None:
            if form.get("portrait"):
                self.content.add(picture(form["portrait"]["path"]))
            self.content.add(self.button("Patient photo", lambda: self.go("camera", "portrait")))

        def save():
            if patient:
                self.store.edit_patient(patient["patient_id"], form["name"], form["age"], form["sex"], form["mobile"])
                self.worker.refresh()
                self.tone("saved")
                self.back()
                return
            profile = validate_profile(
                form.get("name", ""),
                form.get("age", ""),
                form.get("sex"),
                form.get("mobile", ""),
            )
            key = self.store.register(profile, form.get("portrait"))
            self.worker.refresh()
            self.tone("saved")
            self.show("confirm", key)

        self.action("Save changes" if patient else "Save patient", save, True)

    def resolved(self, key):
        return self.store.patient(key) or self.store.patient(
            self.store.get("resolved:" + key, "")
        )

    def page_confirm(self, key):
        p = self.resolved(key)
        self.heading("Confirm patient")
        portrait = self.store.get("portrait:" + p["patient_id"])
        if portrait:
            self.content.add(picture(portrait["path"], width=100, height=85))
        self.text(p["name"], "subtitle")
        self.text(self.identity(p) + f"    ·    {p['age']}    ·    " + self.t(p["sex"]))
        if p.get("provisional"):
            self.text("Awaiting main-unit ID", "muted")
        consent = Gtk.CheckButton(label=self.t("Consent to record this conversation"))
        self.content.add(consent)
        self.text(
            "Microphone stays off until Start Recording is pressed. A vitals-only visit needs no audio.",
            "small",
        )

        def start():
            actual = self.resolved(key)["patient_id"]
            sid = self.store.open(actual, consent.get_active())
            self.worker.refresh()
            self.stack.clear()
            self.show("encounter", sid)

        self.action("Start Encounter", start, True)

    def page_profile(self, key):
        p = self.resolved(key)
        self.heading("Patient profile", p["name"] + "  ·  " + self.identity(p))
        self.text(
            f"{p['age']}   ·   "
            + self.t(p["sex"])
            + "   "
            + str(p.get("mobile_number") or "")
        )
        self.text("Latest cloud history", "subtitle")
        latest = self.text("", "muted")
        self.worker.profile_patient = p["patient_id"]
        self.worker.remote_at = 0

        def latest_cloud():
            item = self.store.remote_history(p["patient_id"])
            if item:
                latest.set_text(self.remote_history_line(item))
            elif self.worker.connected:
                latest.set_text("No cloud history for this patient yet.")
            else:
                latest.set_text("Main unit offline - cloud history appears when it reconnects.")

        latest_cloud()
        self.page_update = latest_cloud
        self.text("This device's encounters", "subtitle")
        history = self.store.rows(
            "SELECT * FROM sessions WHERE patient=? AND phase!='deleting' ORDER BY started DESC",
            (p["patient_id"],),
        )
        if not history:
            self.text("No encounters yet", "muted")
        for row in history:
            self.content.add(
                self.button(
                    date_text(row["started"])
                    + "   ·   "
                    + self.delivery_label(row["id"]),
                    lambda s=row: self.go("history", s["id"]),
                )
            )
        if not self.store.current():
            self.action(
                "Start Screening", lambda: self.go("confirm", p["patient_id"]), True
            )
        self.action("Edit patient", lambda: self.go("edit", p["patient_id"]))

    def remote_history_line(self, item):
        """One line for the newest cloud entry; the device never lists a whole history."""
        data = item.get("data") or {}
        detail = str(data.get("text") or data.get("caption") or "").strip()
        if not detail and data.get("object_c") is not None:
            detail = f"{celsius_to_fahrenheit(data['object_c']):.1f} °F"
        if not detail and data.get("test"):
            detail = (
                f"{data['test']}: {data.get('value', '')} {data.get('unit', '')}".strip()
            )
        label = (
            self.t("Body temperature")
            if item["kind"] == "temperature"
            else item["kind"].capitalize()
        )
        line = label + "   ·   " + date_text(item["captured_at"])
        if detail:
            line += "   ·   " + (detail[:110] + "…" if len(detail) > 110 else detail)
        return line

    def page_settings(self, _):
        self.heading("Device & Settings")
        self.action("App Settings", lambda: self.go("preferences"), True)
        self.action("Weight & Height Station", lambda: self.go("scale"))
        self.action("Tab Hardware", lambda: self.go("hardware"))
        self.action("Retry", self.worker.refresh)
        panel = self.panel()
        self.text("Device Status", "subtitle", panel)
        details = self.text("", "muted", panel)

        def refresh():
            seen = self.worker.seen
            hw = self.hw.local
            live = self.worker.live if self.worker.connected else {}
            r = live.get("reading", {})
            m = r.get("module1", {})
            z = live.get("radio", {})
            last = z.get("submission") or {}
            station = live.get("station") or {}
            uv = self.t("Unavailable")
            voltage = lambda v: f"{v:.2f} V" if isinstance(v, (float, int)) else uv
            entries = [
                (
                    "Pi 5",
                    self.t("Connected" if self.worker.connected else "Offline")
                    + "  ·  "
                    + (date_text(seen) if seen else "—"),
                ),
                ("BLE", r.get("module3", {}).get("weight", {}).get("status", uv)),
                (
                    "Weight station",
                    self.t("Connected" if station.get("online") else "Offline")
                    + "  ·  "
                    + str((station.get("weight") or {}).get("status") or uv),
                ),
                ("Zigbee", z.get("status", uv)),
                ("Cloud", last.get("detail", self.t("Unknown"))),
                ("Control-unit battery", voltage(hw.get("battery_v"))),
                (
                    "Main-unit battery",
                    voltage(m.get("battery", {}).get("values", {}).get("voltage_v")),
                ),
                ("Scale battery", uv),
                ("Main-unit temperature", uv),
                ("Tab temperature", str(hw.get("tab_cpu_c", "—")) + " °C"),
                (
                    "GPS",
                    str(
                        m.get("gps", {}).get("status")
                        or live.get("device_status", {}).get("gps")
                        or uv
                    ),
                ),
                (
                    "Storage",
                    f"{hw.get('storage', 0) / 1024**3:.1f} GiB"
                    if hw.get("storage")
                    else uv,
                ),
                (
                    "Camera",
                    self.t(self.camera.preview_error or ("Ready" if self.camera.frame else "Camera detected"))
                    if hw.get("camera")
                    else self.t("Camera unavailable"),
                ),
                (
                    "Audio",
                    self.t("Ready")
                    if hw.get("mic")
                    else self.t("Microphone unavailable"),
                ),
                ("Time", datetime.now().astimezone().strftime("%d %b %Y · %H:%M %Z")),
                ("Software", "AMAR Tab " + VERSION),
            ]
            details.set_text("\n".join(f"{self.t(k)}    {v}" for k, v in entries))

        self.page_update = refresh

    def page_scale(self, _):
        self.heading("Weight & Height Station")
        self.text(
            "Tare the empty platform, then calibrate it with a known weight. "
            "Height is measured directly; set a sensor to platform distance only "
            "when the sensor is mounted above the platform. Readings unlock once "
            "the station reports ready.",
            "muted",
        )
        live_panel = self.panel()
        self.text("Live station", "subtitle", live_panel)
        reading = label("—", "value")
        live_panel.add(reading)
        state = label("", "muted")
        live_panel.add(state)
        facts_panel = self.panel()
        self.text("Saved calibration", "subtitle", facts_panel)
        facts = label("Reading station details…", "muted")
        facts_panel.add(facts)

        weight = self.field(
            "Known weight on the platform (kg)", "", lambda _text: None, numeric=True, limit=6
        )
        mount = self.field(
            "Sensor to platform distance (cm, optional)", "", lambda _text: None, numeric=True, limit=5
        )

        def mark(key):
            approved = self.config.setdefault("approved", {})
            if not approved.get(key):
                approved[key] = True
                self.save_config()
            record = dict(self.store.get("scale_calibration", {}))
            record[key] = datetime.now().astimezone().isoformat()
            if self.scale_info:
                record["station"] = self.scale_info
            self.store.put("scale_calibration", record)

        def clear_approval():
            approved = self.config.setdefault("approved", {})
            changed = False
            for key in ("weight", "height"):
                if approved.get(key):
                    approved[key] = False
                    changed = True
            if changed:
                self.save_config()

        def tare():
            self.scale_command("TARE", "Platform tared.")

        def calibrate():
            try:
                known = float(weight.get_text().strip().replace(",", "."))
            except ValueError:
                raise ValueError("Enter the known weight in kilograms.") from None
            if not 0.2 <= known <= 200:
                raise ValueError("Known weight must be between 0.2 and 200 kg.")
            self.scale_command(f"CAL {known:.3f}", "Platform calibrated.", lambda: mark("weight"))

        def set_height():
            try:
                cm = float(mount.get_text().strip().replace(",", "."))
            except ValueError:
                raise ValueError("Enter the distance in centimetres.") from None
            if not 1 <= cm <= 400:
                raise ValueError("Distance must be between 1 and 400 cm.")
            self.scale_command(
                f"MOUNT {round(cm * 10)}", "Height reference saved.", lambda: mark("height")
            )

        def reset():
            self.confirm(
                "Reset station calibration?",
                "Weight and height stay unavailable until the platform is tared and "
                "calibrated again.",
                [
                    ("Cancel", lambda: None),
                    (
                        "Reset",
                        lambda: self.scale_command(
                            "CLEAR", "Station calibration cleared.", clear_approval
                        ),
                    ),
                ],
            )

        def approve():
            info = self.scale_info or {}
            changed = False
            approved = self.config.setdefault("approved", {})
            if info.get("tare") and info.get("cpk") and not approved.get("weight"):
                approved["weight"] = True
                changed = True
            # Height is ready either from a configured overhead reference or, with
            # no reference, from the measured distance itself (status 6 = ready).
            if (info.get("mount") or info.get("hs") == 6) and not approved.get("height"):
                approved["height"] = True
                changed = True
            if changed:
                self.save_config()
                self.tone("saved")
                self.notice("Existing station calibration approved.")
            else:
                self.tone("warning")
                self.notice("The station has no saved calibration to approve.")
            refresh()

        tare_button = self.action("Tare Platform", tare, True)
        calibrate_button = self.action("Calibrate", calibrate)
        height_button = self.action("Set Height", set_height)
        extra = box(spacing=8)
        self.content.add(extra)
        approve_button = self.button("Approve Saved Calibration", approve)
        extra.add(approve_button)
        extra.add(self.button("Reset Calibration", reset))

        warned = [False]

        def refresh():
            live = self.worker.live if self.worker.connected else {}
            station = live.get("station") or {}
            online = bool(station.get("online"))
            if online:
                warned[0] = False
            elif self.worker.connected and not warned[0]:
                warned[0] = True
                self.tone("warning")
            w = station.get("weight") or {}
            h = station.get("height") or {}
            reading.set_text(
                self.t("Weight")
                + "   "
                + measurement_text("weight", w.get("value"), w.get("unit") or "kg")
                + "\n"
                + self.t("Height")
                + "   "
                + measurement_text("height", h.get("value"), h.get("unit") or "mm")
            )
            state.set_text(
                (self.t("Connected") if online else self.t("Offline"))
                + "  ·  "
                + self.t("Weight")
                + ": "
                + self.t(SCALE_STATES.get(w.get("status"), "Unknown"))
                + "  ·  "
                + self.t("Height")
                + ": "
                + self.t(SCALE_STATES.get(h.get("status"), "Unknown"))
            )
            if self.scale_info is not None:
                facts.set_text(self.scale_facts(self.scale_info))
            elif self.scale_info_error:
                facts.set_text(
                    self.t(
                        "Station details unavailable. Check the station link, then "
                        "reopen this page."
                    )
                )
            for control in (tare_button, calibrate_button, height_button, approve_button):
                control.set_sensitive(online)
            # A reflashed or cleared station must not keep a stale approval.
            approved = self.config.get("approved", {})
            if online:
                revoked = False
                if w.get("status") in ("needs_tare", "needs_calibration") and approved.get(
                    "weight"
                ):
                    approved["weight"] = False
                    revoked = True
                if h.get("status") == "needs_mount" and approved.get("height"):
                    approved["height"] = False
                    revoked = True
                if revoked:
                    self.save_config()

        self.page_update = refresh
        self.scale_info, self.scale_info_error = None, False
        self.scale_fetch_info()
        refresh()

    def scale_facts(self, info):
        tare = self.t("Tared") if info.get("tare") else self.t("Not tared")
        factor = info.get("cpk")
        calibrated = (
            f"{factor:g} " + self.t("counts/kg")
            if isinstance(factor, (int, float)) and factor
            else self.t("Not calibrated")
        )
        mount = info.get("mount")
        reference = f"{mount / 10:g} cm" if mount else self.t("Not set")
        return (
            self.t("Tare") + ":  " + tare + "\n"
            + self.t("Factor") + ":  " + calibrated + "\n"
            + self.t("Height reference") + ":  " + reference
        )

    def scale_fetch_info(self):
        def done(result, error):
            reply = (result or {}).get("scale") or {}
            if not error and reply.get("info") is not None:
                self.scale_info, self.scale_info_error = reply["info"], False
            else:
                self.scale_info, self.scale_info_error = None, True
            if self.page_update:
                self.page_update()

        def work():
            try:
                result = self.worker.client.call({"op": "scale", "command": "INFO"})
            except (OSError, ValueError, KeyError) as exc:
                GLib.idle_add(done, None, exc)
            else:
                GLib.idle_add(done, result, None)

        threading.Thread(target=work, daemon=True).start()

    def scale_command(self, command, success, approve=None):
        def done(result, error):
            if error:
                self.tone("error")
                self.notice(str(error))
                return
            reply = (result or {}).get("scale") or {}
            if reply.get("info") is not None:
                self.scale_info = reply["info"]
            if reply.get("ok"):
                self.notice(success)
                self.tone("saved")
                if approve:
                    approve()
            else:
                self.tone("error")
                self.notice(reply.get("detail") or "The station declined the command.")
            if self.page_update:
                self.page_update()

        def work():
            try:
                result = self.worker.client.call({"op": "scale", "command": command})
            except (OSError, ValueError, KeyError) as exc:
                GLib.idle_add(done, None, exc)
            else:
                GLib.idle_add(done, result, None)

        self.notice("Talking to the weight station…")
        threading.Thread(target=work, daemon=True).start()

    def save_config(self):
        if not self.config_dir:
            return
        path = Path(self.config_dir) / "device.json"
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            staging = path.with_name("device.json.new")
            staging.write_text(json.dumps(self.config, indent=2, sort_keys=True) + "\n")
            os.replace(staging, path)
        except OSError:
            logging.exception("Could not save the device configuration")
            self.tone("error")
            self.notice("Could not save the station approval.")

    def page_hardware(self, _):
        self.heading("Tab Hardware")
        self.text(
            "The tab's camera, stereo microphones, buzzer and aiming light. "
            "Tests run here without touching a patient record.",
            "muted",
        )
        status_panel = self.panel()
        self.text("Tab peripherals", "subtitle", status_panel)
        status = label("Reading hardware state…", "muted")
        status_panel.add(status)
        mic_panel = self.panel()
        self.text("Microphone test", "subtitle", mic_panel)
        mic_result = label("Speak near the tab, then run the test.", "muted")
        mic_panel.add(mic_result)
        temp_panel = self.panel()
        self.text("Body temperature test", "subtitle", temp_panel)
        temp_result = label(
            "The aim light stays on while a temperature is taken.", "muted"
        )
        temp_panel.add(temp_result)
        tone_panel = self.panel()
        self.text("Feedback tones", "subtitle", tone_panel)
        self.text(
            "Each cue has a different rhythm. Saves, completed encounters, "
            "sync actions and errors play at full output; the rest stay minimal. "
            "Volume: " + self.t(self.pref.get("sound_volume", "Normal")) + ".",
            "small",
            tone_panel,
        )
        tone_grid = Gtk.Grid(column_spacing=8, row_spacing=5, column_homogeneous=True)
        tone_panel.add(tone_grid)
        for index, (name, spec) in enumerate(tones.TONES.items()):
            tone_grid.attach(
                self.button(
                    spec.mnemonic,
                    lambda n=name: self.tone(n, preview=True),
                    literal=True,
                ),
                index % 3,
                index // 3,
                1,
                1,
            )
        if not self.hw.buzzer.volume_supported:
            self.text("Volume is fixed on this buzzer output.", "small", tone_panel)

        def beep(times):
            if not self.hw.buzzer.ready:
                self.tone("warning")
                self.notice("Buzzer unavailable. Check GPIO17 and the lgpio package.")
                return
            self.hw.buzzer.beep(times)
            self.notice("Buzzer on." if times == 1 else "Buzzer pattern played.")

        def silence():
            self.hw.buzzer.off()
            self.notice("Buzzer silent.")

        def aim():
            if not self.hw.aim.on():
                self.tone("warning")
                self.notice("Aim light unavailable. Check GPIO23 and the lgpio package.")
                return
            self.notice("Aim light on for 3 seconds.")
            refresh()

            def release():
                self.hw.aim.off()
                refresh()
                return False

            GLib.timeout_add(3000, release)

        def aim_test():
            self.confirm(
                "Switch on the aiming light?",
                "The red dot marks the measured spot. Keep the beam below eye level, "
                "away from the patient's face and any shiny surface. It turns off "
                "after 3 seconds and on every screen change.",
                [("Cancel", lambda: None), ("Turn On", aim)],
            )

        def measure_temp():
            """Take a body temperature with the aim light marking the spot."""
            if not self.hw.ir:
                self.tone("warning")
                self.notice("Body-temperature sensor unavailable. Check the MLX90614 on I2C.")
                return
            lit = self.hw.aim.on()
            self.notice(
                "Aim light on · measuring for 5 seconds."
                if lit
                else "Measuring for 5 seconds (aim light unavailable)."
            )
            temp_result.set_text(self.t("Measuring…"))

            def finish():
                ir = self.hw.ir
                self.hw.aim.off()
                if ir:
                    self.tone("measure")
                    temp_result.set_text(
                        measurement_text("temp", ir["value"], "°C")
                        + "    ·    "
                        + self.t("Aim light switched off after the reading.")
                    )
                else:
                    self.tone("warning")
                    temp_result.set_text(self.t("The sensor returned no reading."))
                return False

            GLib.timeout_add(5000, finish)

        def test_mic():
            mic_result.set_text(self.t("Recording 2 seconds…"))

            def done(result, error):
                if error:
                    self.tone("error")
                    mic_result.set_text(str(error))
                    return
                self.tone("saved")
                left, right = result["levels"][:2]
                mic_result.set_text(
                    self.t("Left")
                    + f"  peak {left['peak']:.2f}  rms {left['rms']:.2f}"
                    + "    ·    "
                    + self.t("Right")
                    + f"  peak {right['peak']:.2f}  rms {right['rms']:.2f}"
                    + "\n"
                    + result["device"]
                )

            def work():
                try:
                    from media import mic_test

                    result = mic_test(self.config.get("alsa_device", "default"), 2)
                except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
                    GLib.idle_add(done, None, exc)
                else:
                    GLib.idle_add(done, result, None)

            threading.Thread(target=work, daemon=True).start()

        def test_camera():
            def done(text, error):
                if error:
                    self.tone("error")
                elif "No camera detected" in str(text):
                    self.tone("warning")
                else:
                    self.tone("saved")
                self.notice(str(error) if error else text)

            def work():
                try:
                    if hasattr(self.camera, "ping"):
                        self.camera.ping()
                        info = self.camera.info()
                        detail = (
                            "Camera answered"
                            + (
                                f" · {info.get('sensor')} · {info.get('resolution')}"
                                if isinstance(info, dict)
                                else ""
                            )
                        )
                    else:
                        detail = (
                            "Camera detected"
                            if self.hw.camera_present()
                            else "No camera detected"
                        )
                except (OSError, ValueError, KeyError) as exc:
                    GLib.idle_add(done, None, exc)
                else:
                    GLib.idle_add(done, detail, None)

            threading.Thread(target=work, daemon=True).start()

        self.action("Test Microphone", test_mic, True)
        self.action("Beep", lambda: beep(1))
        self.action("Beep Twice", lambda: beep(2))
        self.action("Silence Buzzer", silence)
        self.action("Measure Temperature", measure_temp, True)
        extra = box(spacing=8)
        self.content.add(extra)
        extra.add(self.button("Test Camera", test_camera))
        extra.add(self.button("Aim Light 3 Seconds", aim_test))

        def refresh():
            hw = self.hw.local
            mic = self.t("Detected") if hw.get("mic") else self.t("Not detected")
            camera = (
                self.t("Detected") if hw.get("camera") else self.t("Not detected")
            )
            source = self.hw.camera_source
            ir = (self.hw.ir or {}).get("value")
            body = (
                measurement_text("temp", ir, "°C")
                if ir is not None
                else self.t("Unavailable")
            )
            status.set_text(
                self.t("Camera")
                + f":  {camera}  ({source})\n"
                + self.t("Microphone")
                + f":  {mic}\n"
                + self.t("Buzzer")
                + f":  {self.t('Ready' if self.hw.buzzer.ready else 'Unavailable')}\n"
                + self.t("Aim light")
                + f":  {self.t('On' if self.hw.aim.is_on else ('Ready' if self.hw.aim.ready else 'Unavailable'))}\n"
                + self.t("Body temperature")
                + f":  {body}"
            )

        self.page_update = refresh
        refresh()

    def page_preferences(self, _):
        self.heading("App Settings")

        def change(k, v):
            self.pref[k] = v
            self.store.put("preferences", self.pref)
            self.apply_theme()
            if k == "sound_volume":
                self.tone("saved")
            if k == "language":
                self.set_direction()
                self.resume_button.set_label(self.t("Return to Encounter"))
                GLib.idle_add(lambda: (self.show("preferences"), False)[1])

        self.select(
            "Theme",
            ["System", "Light", "Dark"],
            self.pref.get("theme", "Light"),
            lambda v: change("theme", v),
        )
        self.content.add(
            self.button(
                self.t("Interface language")
                + "    ·    "
                + LANGUAGES[self.pref.get("language", "en")][0],
                lambda: self.go("languages"),
                icon="keyboard",
            )
        )
        self.select(
            "Text size",
            ["Standard", "Larger"],
            self.pref.get("size", "Standard"),
            lambda v: change("size", v),
        )
        sound = Gtk.CheckButton(label=self.t("Sound feedback"))
        sound.set_active(bool(self.pref.get("sound", True)))
        self.content.add(sound)
        volume = self.select(
            "Volume",
            list(tones.VOLUMES),
            self.pref.get("sound_volume", "Normal"),
            lambda v: change("sound_volume", v),
        )
        self.text("Saves and errors always use full output.", "small")
        groups = Gtk.Grid(column_spacing=9, row_spacing=4, column_homogeneous=True)
        self.content.add(groups)
        toggles = {}

        def set_function(key, active):
            selected = dict(self.pref.get("sound_functions") or {})
            selected[key] = active
            change("sound_functions", selected)

        for index, (key, text) in enumerate(tones.FUNCTIONS):
            w = Gtk.CheckButton(label=self.t(text))
            w.set_active(
                bool((self.pref.get("sound_functions") or {}).get(key, True))
            )
            w.connect(
                "toggled",
                lambda widget, k=key: self.act(
                    lambda: set_function(k, widget.get_active())
                ),
            )
            groups.attach(w, index % 2, index // 2, 1, 1)
            toggles[key] = w

        def sound_sensitive(*_):
            on = sound.get_active()
            works = bool(self.hw.buzzer.volume_supported)
            volume.set_sensitive(on and works)
            for widget in toggles.values():
                widget.set_sensitive(on)

        def sound_changed(widget):
            change("sound", widget.get_active())
            sound_sensitive()
            if widget.get_active():
                self.tone("saved")

        sound.connect("toggled", sound_changed)
        sound_sensitive()
        if not self.hw.buzzer.volume_supported:
            self.text("This buzzer output has no volume control.", "small")
        self.select(
            "Camera quality",
            ["Standard", "High"],
            self.pref.get("quality", "High"),
            lambda v: change("quality", v),
        )
        self.select(
            "Audio language",
            LANGS,
            self.pref.get("audio_language", "en"),
            lambda v: change("audio_language", v),
        )
        self.text(
            "Each encounter requires its own recording consent. Operator accounts are reserved for a later release.",
            "small",
        )

    def page_languages(self, _):
        self.heading("Interface language")
        grid = Gtk.Grid(column_spacing=9, row_spacing=7, column_homogeneous=True)
        self.content.add(grid)

        def select_language(code):
            self.pref["language"] = code
            self.store.put("preferences", self.pref)
            self.set_direction()
            self.resume_button.set_label(self.t("Return to Encounter"))
            self.back()

        for i, (code, (native, _, _)) in enumerate(LANGUAGES.items()):
            w = self.button(
                native,
                lambda c=code: select_language(c),
                code == self.pref.get("language", "en"),
                literal=True,
            )
            grid.attach(w, i % 3, i // 3, 1, 1)

    def finish(self, sid):
        self.store.close(sid)
        self.worker.refresh()
        self.home()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data", type=Path, default=Path.home() / ".local/share/amar-tab"
    )
    parser.add_argument(
        "--config", type=Path, default=Path.home() / ".config/amar-tab"
    )
    args = parser.parse_args()
    os.umask(0o077)
    store = Store(args.data)
    config_file = args.config / "device.json"
    config = json.loads(config_file.read_text()) if config_file.exists() else {}
    hw = Hardware(
        config.get("camera_source", "csi"),
        config.get("camera_device", "/dev/serial0"),
        str(config.get("buzzer_type", "active")).strip().lower() == "passive",
    )
    workers = Workers(store, MainUnit(args.config))
    app = App(store, workers, hw, config, args.config)
    threading.Thread(target=hw.poll, daemon=True).start()
    workers.start()
    try:
        Gtk.main()
    finally:
        app.camera.stop()
        if hasattr(app.camera, "close"):
            app.camera.close()
        app.audio.stop()
        hw.aim.close()
        hw.buzzer.close()
        hw.stop.set()
        workers.stop.set()


if __name__ == "__main__":
    main()
