#!/usr/bin/env python3
"""AMAR touchscreen shell for the Raspberry Pi Zero 2 W."""

import argparse
from datetime import datetime
import json
import logging
import math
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
    Pango,
    box,
    label,
    single_line,
    clear,
    css_class,
    Keyboard,
    palette,
    picture,
    patient_avatar,
    icon_image,
    icon_pixels,
    field_unit_art,
    register_font,
    clock12,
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
STARTUP_MIN_SECONDS = 5.0
STATUS_ICON_COLORS = {
    "status-ok": "#46cf8b",
    "status-wait": "#e2b45a",
    "status-off": "#ff6b63",
}
LANGS = {"en": "English", "bn": "বাংলা", "hi": "हिन्दी"}
PREF_CATEGORIES = (
    ("general", "General", "gear"),
    ("alerts", "Notifications & Alerts", "bell"),
    ("media", "Media", "camera"),
    ("data", "Data & Records", "database"),
    ("access", "Users & Access", "users"),
    ("about", "About", "info"),
)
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
        value = datetime.fromisoformat(stamp).astimezone()
        return value.strftime("%d %b %Y · ") + clock12(value, seconds=True)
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
        self.edit_draft, self.edit_portrait = None, None
        self._link_ready, self._link_state = False, None
        self._link_candidate, self._link_sticks = None, 0
        self._startup_began = time.monotonic()
        self._startup_ready = False
        self.startup_started = self._startup_began
        self._station_state, self._station_candidate, self._station_sticks = None, None, 0
        self._audio_was, self._audio_stop_pending = "off", False
        self._storage_checked, self._storage_warned = 0.0, False
        register_font()
        self.set_direction()
        self._kiosk_mode = True
        self.window = Gtk.Window(title="AMAR — Automated Medical Assessment & Recording")
        icon_path = ASSETS / "icons" / "amar-icon.png"
        self.window.set_icon_from_file(str(icon_path))
        # On Wayland (the Pi kiosk) xdg-decoration is negotiated when the surface
        # is created, so keep server decorations enabled from the start. Fullscreen
        # hides them in kiosk mode; unfullscreening then shows the titlebar controls.
        self._wayland = str(
            (Gdk.Display.get_default().get_name() if Gdk.Display.get_default() else "")
            or ""
        ).startswith("wayland")
        screen = Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)
        geometry = screen.get_geometry()
        self.window.set_default_size(geometry.width, geometry.height)
        self.window.set_decorated(self._wayland)
        self.window.connect("delete-event", self.on_delete_event)
        self.window.connect("destroy", self.on_destroy)
        self.root = box(True, 0)
        self.window.add(self.root)
        self.top = css_class(box(spacing=10), "app-header")
        self.top.set_size_request(-1, 66)
        self.root.pack_start(self.top, False, False, 0)
        self.top.pack_start(picture(icon_path, width=38, height=38), False, False, 0)
        self.top.pack_start(label("AMAR", "brand", False), False, False, 0)
        self.top.pack_start(self.header_divider(), False, False, 0)
        self.language_button = self.build_language_button()
        self.top.pack_start(self.language_button, False, False, 0)
        self.top.pack_start(box(), True, True, 0)
        self.main_status = self.status_item("monitor")
        self.gps_status = self.status_item("map-pin")
        self.cloud_status = self.status_item("cloud")
        for index, item in enumerate((self.main_status, self.gps_status, self.cloud_status)):
            if index:
                self.top.pack_start(self.header_divider(), False, False, 0)
            self.top.pack_start(item[0], False, False, 0)
        self.top.pack_start(self.header_divider(), False, False, 0)
        self.status_button = self.button(
            "",
            lambda: self.go("settings"),
            icon="gear",
            icon_only=True,
        )
        css_class(self.status_button, "header-settings")
        self.status_button.get_accessible().set_name(self.t("Settings"))
        self.status_button.set_tooltip_text(self.t("Settings"))
        self.top.pack_start(self.status_button, False, False, 0)
        # Retained for the page heading; the new taskbar has no page title slot.
        self.top_state = single_line()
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
        self.keys = css_class(box(True, 5), "keyboard")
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
        # Map normally first so Wayland/labwc negotiates server-side decorations;
        # then enter fullscreen in the same turn so the kiosk never shows the
        # titlebar at launch. Unfullscreening restores the decorated window.
        self.window.show_all()
        self.window.fullscreen()
        self.show("startup")
        self._timer = GLib.timeout_add(550, self.tick)
        GLib.timeout_add(1600, self.after_start)
        GLib.timeout_add(100, self.startup_gate)

    def t(self, text):
        return translate(self.pref.get("language", "en"), text)

    def set_direction(self):
        lang = self.pref.get("language", "en")
        Gtk.Widget.set_default_direction(
            Gtk.TextDirection.RTL
            if lang in ("ur", "ks", "sd")
            else Gtk.TextDirection.LTR
        )

    def header_divider(self):
        rule = Gtk.Separator(orientation=Gtk.Orientation.VERTICAL)
        rule.set_valign(Gtk.Align.CENTER)
        return css_class(rule, "header-divider")

    def status_item(self, icon):
        """One compact header status: state-coloured outline icon and label."""
        item = box(spacing=8)
        item.set_valign(Gtk.Align.CENTER)
        css_class(item, "status-item")
        image = icon_image(icon, 21, "#f3f8f7")
        image.set_valign(Gtk.Align.CENTER)
        item.pack_start(image, False, False, 0)
        caption = label("", "status-label", False)
        caption.set_valign(Gtk.Align.CENTER)
        caption.set_ellipsize(Pango.EllipsizeMode.END)
        item.pack_start(caption, False, False, 0)
        return item, caption, image

    def build_language_button(self):
        """Quick selector in the taskbar; preferences keep the full picker."""
        button = Gtk.MenuButton()
        css_class(button, "header-language")
        button.set_valign(Gtk.Align.CENTER)
        inner = box(spacing=8)
        inner.pack_start(icon_image("globe", 20, "#f3f8f7"), False, False, 0)
        self.lang_label = label("", "status-label", False)
        self.lang_label.set_valign(Gtk.Align.CENTER)
        inner.pack_start(self.lang_label, False, False, 0)
        inner.pack_start(icon_image("chevron-down", 16, "#f3f8f7"), False, False, 0)
        button.add(inner)
        button.get_accessible().set_name(self.t("Interface language"))
        button.set_tooltip_text(self.t("Interface language"))

        popover = Gtk.Popover.new(button)
        popover.set_border_width(0)
        popover.set_position(Gtk.PositionType.BOTTOM)
        css_class(popover, "language-popover")
        panel = box(True)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_size_request(300, 388)
        self.language_list = Gtk.ListBox()
        self.language_list.set_selection_mode(Gtk.SelectionMode.NONE)
        self.language_list.connect("row-activated", self.language_activated)
        self.language_rows = {}
        for code, (native, _, _) in LANGUAGES.items():
            row = Gtk.ListBoxRow()
            row.set_activatable(True)
            row.add(label(native, None, False))
            self.language_rows[code] = row
            self.language_list.add(row)
        scroll.add(self.language_list)
        panel.add(scroll)
        panel.show_all()
        popover.add(panel)
        button.set_popover(popover)
        self.language_popover = popover
        self.refresh_chrome()
        return button

    def refresh_chrome(self):
        code = self.pref.get("language", "en")
        if hasattr(self, "lang_label"):
            self.lang_label.set_text(LANGUAGES[code][0].split(" · ")[0])
        for lang, row in getattr(self, "language_rows", {}).items():
            context = row.get_style_context()
            if lang == code:
                context.add_class("current")
            else:
                context.remove_class("current")

    def apply_language(self, code):
        if code not in LANGUAGES:
            return
        self.pref["language"] = code
        self.store.put("preferences", self.pref)
        self.set_direction()
        self.resume_button.set_label(self.t("Return to Encounter"))
        self.refresh_chrome()

    def language_activated(self, _list, row):
        code = next(
            (key for key, value in self.language_rows.items() if value is row), None
        )
        if code and code != self.pref.get("language", "en"):
            self.language_popover.popdown()
            self.apply_language(code)
            if self.screen == "startup":
                self.update_startup_status()
            else:
                GLib.idle_add(self.rebuild_current_screen)
        else:
            self.language_popover.popdown()

    def rebuild_current_screen(self):
        if self.screen != "startup":
            self.show(self.screen, self.arg)
        return False

    def refresh_header_status(self):
        """Expose only the three links the operator acts on."""
        if not hasattr(self, "main_status"):
            return
        if self.worker.connected:
            main, state = "Connected", "status-ok"
        elif not self._link_ready:
            main, state = "Connecting", "status-wait"
        else:
            main, state = "Disconnected", "status-off"
        self.set_status(
            self.main_status,
            main,
            self.t("Main unit") + "  ",
            state,
            "monitor-off" if state == "status-off" else "monitor",
        )

        live = self.worker.live if self.worker.connected else {}
        extras = (live.get("reading") or {}).get("module1", {})
        gps = extras.get("gps", {}).get("status") or live.get(
            "device_status", {}
        ).get("gps")
        if gps in ("fix", "ready"):
            gps_state, gps_text = "status-ok", "Available"
        elif gps == "no_fix":
            gps_state, gps_text = "status-wait", "Waiting"
        else:
            gps_state, gps_text = "status-off", "Unavailable"
        self.set_status(
            self.gps_status,
            gps_text,
            self.t("GPS") + "  ",
            gps_state,
            "map-pin",
        )

        radio = live.get("radio") or {}
        radio_status = str(radio.get("status") or "")
        blocked = any(
            word in radio_status.lower()
            for word in ("unavailable", "off", "connecting", "no data")
        )
        online = bool(
            self.worker.connected
            and radio_status
            and not blocked
            and not radio.get("last_error")
        )
        self.set_status(
            self.cloud_status,
            "Online" if online else "Offline",
            self.t("Cloud") + "  ",
            "status-ok" if online else "status-off",
            "cloud",
        )

    def set_status(self, item, value, prefix, state, icon):
        row, caption, image = item
        text = prefix + self.t(value)
        if caption.get_text() != text:
            caption.set_text(text)
        row_context = row.get_style_context()
        for name in ("status-ok", "status-wait", "status-off"):
            row_context.remove_class(name)
        row_context.add_class(state)
        image.set_from_pixbuf(
            icon_pixels(icon, 21, STATUS_ICON_COLORS[state])
        )

    def update_startup_status(self):
        if self.screen != "startup" or not hasattr(self, "splash_main"):
            return
        self.splash_main.set_text(
            self.t("Main unit connected")
            if self.worker.connected
            else self.t("Connecting to the main unit…")
        )
        self.splash_detail.set_text(
            self.t("Local records ready" if self._startup_ready else "Preparing local records")
        )

    def startup_gate(self):
        """Hold the splash until initialization is ready and five seconds passed."""
        if self.screen != "startup":
            return False
        self.update_startup_status()
        if not self._startup_ready:
            return True
        if time.monotonic() - self._startup_began < STARTUP_MIN_SECONDS:
            return True
        self.show("recover" if self.store.current() else "home")
        return False

    def update_home_clock(self):
        if self.screen != "home" or not hasattr(self, "home_greeting"):
            return
        now = datetime.fromisoformat(self.store.now()).astimezone()
        greeting = (
            "Good morning"
            if now.hour < 12
            else "Good afternoon" if now.hour < 17 else "Good evening"
        )
        self.home_greeting.set_text(self.t(greeting))
        self.home_date.set_text(now.strftime("%d %b %Y"))
        self.home_time.set_text(clock12(now))

    def reflow_greeting(self, _widget, allocation):
        vertical = allocation.width < 780
        wanted = Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL
        if self.greeting_row.get_orientation() != wanted:
            self.greeting_row.set_orientation(wanted)
            self.home_clock.set_halign(
                Gtk.Align.START if vertical else Gtk.Align.END
            )

    def reflow_cards(self, _widget, allocation):
        vertical = allocation.width < 760
        wanted = Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL
        if self.card_row.get_orientation() != wanted:
            self.card_row.set_orientation(wanted)

    def reflow_settings_panels(self, _widget, allocation):
        vertical = allocation.width < 760
        wanted = Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL
        if self.settings_panels.get_orientation() != wanted:
            self.settings_panels.set_orientation(wanted)

    def apply_theme(self):
        theme = self.pref.get("theme", "Light")
        dark = (
            theme == "Dark"
            or theme == "System"
            and Gtk.Settings.get_default().get_property(
                "gtk-application-prefer-dark-theme"
            )
        )
        self.dark = bool(dark)
        animations = bool(
            Gtk.Settings.get_default().get_property("gtk-enable-animations")
        )
        self.animations = animations
        self.style.load_from_data(
            palette(
                dark,
                self.pref.get("size") == "Larger",
                animations=animations,
            )
        )
        if hasattr(self, "keyboard"):
            self.keyboard.dark = self.dark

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
            tint = (
                "#ffffff"
                if primary
                else ("#37c2b5" if getattr(self, "dark", False) else "#08766d")
            )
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

    def discard_edit_portrait(self):
        """Drop an unsaved edit portrait and its private camera copy."""
        pending = getattr(self, "edit_portrait", None)
        self.edit_portrait = None
        if not isinstance(pending, dict):
            return
        portrait = pending.get("portrait")
        if not isinstance(portrait, dict):
            return
        key = str(pending.get("key") or "")
        for candidate in (key, self.store.get("resolved:" + key, "")):
            if candidate and self.store.get("portrait:" + candidate) == portrait:
                return
        path = portrait.get("path")
        if path:
            try:
                Path(path).unlink(missing_ok=True)
            except OSError:
                pass

    def show(self, screen, arg=None):
        if self.screen == "edit" and (
            screen not in ("edit", "camera", "camera-permission")
            or (screen == "edit" and arg != self.arg)
        ):
            self.edit_draft = None
            self.discard_edit_portrait()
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
        splash = screen == "startup"
        self.top.set_visible(not splash)
        self.context.set_visible(False)
        self.audio_bar.set_visible(False)
        window_style = self.window.get_style_context()
        if splash:
            window_style.add_class("splash-window")
        else:
            window_style.remove_class("splash-window")
        self.footer.get_style_context().remove_class("home-footer")
        self.footer.get_style_context().remove_class("settings-footer")
        full_bleed = screen in ("camera", "camera-permission")
        side = 0 if full_bleed else (
            26 if screen in ("home", "hardware", "settings", "preferences") else 18
        )
        edge = 0 if full_bleed else (
            14
            if screen == "home"
            else 4
            if screen == "hardware"
            else 8
            if screen in ("settings", "preferences", "register", "edit")
            else 12
        )
        for edge_name in ("start", "end"):
            getattr(self.content, "set_margin_" + edge_name)(side)
        for edge_name in ("top", "bottom"):
            getattr(self.content, "set_margin_" + edge_name)(edge)
        self.content.set_spacing(0 if full_bleed or screen == "preferences" else 9)
        self.content.set_valign(Gtk.Align.FILL if full_bleed else Gtk.Align.FILL)
        self.content.set_vexpand(screen == "preferences")
        self.scroll.set_policy(
            Gtk.PolicyType.EXTERNAL,
            Gtk.PolicyType.NEVER
            if screen == "preferences"
            else Gtk.PolicyType.AUTOMATIC,
        )
        self.scroll.set_overlay_scrolling(screen != "preferences")
        self.keyboard.hide()
        clear(self.content)
        clear(self.footer)
        self.message.hide()
        self.message_until = 0
        self.top_state.set_text("")
        if screen not in (
            "startup",
            "home",
            "recover",
            "saved",
            "camera",
            "camera-permission",
            "preferences",
            "register",
            "edit",
        ):
            back = self.button("Back", self.back)
            css_class(back, "footer-action")
            self.footer.add(back)
        self.worker.profile_patient = None
        getattr(self, "page_" + screen.replace("-", "_"))(arg)
        self.refresh_chrome()
        self.refresh_header_status()
        self.content.show_all()
        self.footer.show_all()
        self.footer.set_visible(bool(self.footer.get_children()))
        self.fit_footer()
        GLib.idle_add(self.fit_window)
        self.window.set_focus(None)
        self.keyboard.hide()
        self.scroll.get_vadjustment().set_value(0)
        self.tick()

    def on_delete_event(self, *_):
        """Block closing in kiosk mode; allow it after a developer exit."""
        return bool(self._kiosk_mode)

    def on_destroy(self, *_):
        if not self._kiosk_mode:
            Gtk.main_quit()
        return False

    def fit_window(self):
        """Return the kiosk window to the display size when the layout allows."""
        if not self._kiosk_mode:
            return False
        screen = Gdk.Screen.get_default()
        if screen:
            size = (screen.get_width(), screen.get_height())
            if (
                self.window.get_size() != size
                and self.root.get_preferred_width()[0] <= size[0]
            ):
                self.window.resize(*size)
        return False

    def fit_footer(self):
        """Keep the action bar on one row: tighten type only when it must."""
        context = self.footer.get_style_context()
        context.remove_class("compact-footer")
        self.footer.set_spacing(8)
        screen = Gdk.Screen.get_default()
        width = screen.get_width() if screen else 1024
        if (
            self.pref.get("size") == "Larger"
            or self.footer.get_preferred_width()[0] > width
        ):
            context.add_class("compact-footer")
            self.footer.set_spacing(4)

    def heading(self, title, sub=None):
        self.top_state.set_text(self.t(title))
        self.text(title, "title")
        if sub:
            self.text(sub, "muted")

    def tick(self):
        self.refresh_header_status()
        self.update_startup_status()
        self.update_home_clock()
        ctx = self.store.current()
        context_visible = bool(ctx) and self.screen not in ("startup", "recover")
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
                    "camera-permission",
                    "documents",
                    "notes",
                    "ai",
                )
            )
        elif self.screen in ("camera", "camera-permission") and self.arg == "portrait":
            form = self.store.get("registration_form", {})
            name = str(form.get("name", "")).strip() if isinstance(form, dict) else ""
            if name:
                context_visible = True
                self.who.set_text(name + "   ·   " + self.t("Registration draft"))
                self.resume_button.set_visible(False)
        elif (
            self.screen in ("camera", "camera-permission")
            and isinstance(self.arg, str)
            and self.arg.startswith("portrait-edit:")
        ):
            p = self.resolved(self.arg[len("portrait-edit:") :])
            if p:
                context_visible = True
                self.who.set_text(p["name"] + "   ·   " + self.identity(p))
                self.resume_button.set_visible(False)
        self.context.set_visible(context_visible)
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
        splash = box(True, 0)
        splash.set_halign(Gtk.Align.CENTER)
        splash.set_valign(Gtk.Align.CENTER)
        self.content.pack_start(splash, True, True, 0)
        logo = picture(
            ASSETS / "icons" / "amar-logo.png", width=520, height=217
        )
        logo.set_halign(Gtk.Align.CENTER)
        logo.get_accessible().set_name(
            "AMAR — Automated Medical Assessment & Recording"
        )
        splash.pack_start(logo, False, False, 0)
        gap = box()
        gap.set_size_request(-1, 36)
        splash.pack_start(gap, False, False, 0)
        self.splash_main = label(
            self.t("Connecting to the main unit…"), "splash-status", False
        )
        self.splash_main.set_xalign(0.5)
        splash.pack_start(self.splash_main, False, False, 0)
        self.splash_detail = label(
            self.t("Preparing local records"), "splash-detail", False
        )
        self.splash_detail.set_xalign(0.5)
        splash.pack_start(self.splash_detail, False, False, 0)
        self.update_startup_status()

    def after_start(self):
        """Initialization grace has elapsed; the gate decides when to leave."""
        self._link_ready = True
        self._link_state = bool(self.worker.connected)
        if self._link_state:
            self.tone("link_up")
        self._startup_ready = True
        self.update_startup_status()
        self.startup_gate()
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
        self.top_state.set_text(self.t("Home"))
        page = css_class(box(True, 0), "home-page")
        self.content.add(page)

        # Greeting and live local clock.
        greeting = box(spacing=18)
        self.greeting_row = greeting
        page.add(greeting)
        left = box(True, 2)
        left.add(label(self.t("AMAR · SCREENING KIOSK"), "eyebrow", False))
        self.home_greeting = label("", "greeting", False)
        left.add(self.home_greeting)
        left.add(
            label(self.t("Ready to begin a patient screening."), "greeting-sub")
        )
        greeting.pack_start(left, True, True, 0)

        self.home_clock = box(spacing=10)
        self.home_clock.set_valign(Gtk.Align.CENTER)
        tint = "#9fb4b2" if getattr(self, "dark", False) else "#687078"
        self.home_clock.add(self.home_divider())
        date_group = box(spacing=8)
        date_group.pack_start(icon_image("calendar", 20, tint), False, False, 0)
        self.home_date = label("", "clock-text", False)
        date_group.pack_start(self.home_date, False, False, 0)
        self.home_clock.pack_start(date_group, False, False, 0)
        self.home_clock.add(self.home_divider())
        time_group = box(spacing=8)
        time_group.pack_start(icon_image("clock", 20, tint), False, False, 0)
        self.home_time = label("", "clock-text", False)
        time_group.pack_start(self.home_time, False, False, 0)
        self.home_clock.pack_start(time_group, False, False, 0)
        greeting.pack_end(self.home_clock, False, False, 0)
        greeting.connect("size-allocate", self.reflow_greeting)

        gap = box()
        gap.set_size_request(-1, 22)
        page.add(gap)

        # Exactly two primary actions: screening and the patient directory.
        row = box(spacing=22)
        row.set_homogeneous(True)
        row.set_valign(Gtk.Align.START)
        self.card_row = row
        page.add(row)
        ctx = self.store.current()
        row.pack_start(
            self.home_action_card(
                "Start Screening",
                "Register a patient or continue a visit",
                "screening",
                self.resume if ctx else lambda: self.go("patients", "screen"),
                primary=True,
            ),
            True,
            True,
            0,
        )
        row.pack_start(
            self.home_action_card(
                "Patient Records",
                "Find patients, view and manage records",
                "folder-user",
                lambda: self.go("patients", "records"),
            ),
            True,
            True,
            0,
        )
        row.connect("size-allocate", self.reflow_cards)
        self.update_home_clock()

        # Local persistence and queued synchronization only.
        self.footer.get_style_context().add_class("home-footer")
        sync = Gtk.Button()
        sync.set_size_request(48, 48)
        css_class(sync, "sync-status")
        sync.get_accessible().set_name(self.t("Saved / Sync"))
        inner = box(spacing=10)
        inner.pack_start(
            icon_image("sync", 22, "#37c2b5" if getattr(self, "dark", False) else "#08766d"),
            False,
            False,
            0,
        )
        inner.pack_start(label(self.t("Saved locally"), "sync-title", False), False, False, 0)
        inner.add(self.footer_divider())
        self.home_pending = label("", "sync-detail", False)
        inner.pack_start(self.home_pending, True, True, 0)
        sync.add(inner)
        sync.connect(
            "clicked", lambda *_: (self.tone("tap"), self.act(lambda: self.go("queue")))[1]
        )
        self.footer.pack_start(sync, False, False, 0)

        def refresh():
            waiting = self.store.rows(
                "SELECT count(*) AS n FROM sessions WHERE fixed IS NOT NULL AND phase!='deleting' AND id IN (SELECT session FROM events WHERE withdrawn=0 AND stage!='uploaded')"
            )[0]["n"]
            if waiting:
                noun = self.t("item pending sync" if waiting == 1 else "items pending sync")
                self.home_pending.set_text(f"{waiting}  {noun}")
            else:
                self.home_pending.set_text(self.t("Nothing pending sync"))

        self.page_update = refresh

    def home_divider(self):
        rule = Gtk.Separator(orientation=Gtk.Orientation.VERTICAL)
        rule.set_valign(Gtk.Align.CENTER)
        return css_class(rule, "home-divider")

    def footer_divider(self):
        rule = Gtk.Separator(orientation=Gtk.Orientation.VERTICAL)
        rule.set_valign(Gtk.Align.CENTER)
        return css_class(rule, "footer-divider")

    def home_action_card(self, title, caption, icon, fn, primary=False):
        card = Gtk.Button()
        card.get_accessible().set_name(self.t(title))
        css_class(card, "action-card")
        if primary:
            css_class(card, "primary-action")
        card.set_size_request(-1, 248)
        inner = box(True, 0)
        inner.set_border_width(26)
        card.add(inner)
        colour = "#ffffff" if primary else ("#37c2b5" if getattr(self, "dark", False) else "#08766d")
        large_icon = icon_image(icon, 62, colour)
        large_icon.set_halign(Gtk.Align.START)
        inner.pack_start(large_icon, False, False, 0)
        inner.pack_start(box(), True, True, 0)
        bottom = box(spacing=14)
        inner.add(bottom)
        words = box(True, 4)
        words.pack_start(label(self.t(title), "action-card-title", False), False, False, 0)
        sub = label(self.t(caption), "action-card-sub")
        words.add(sub)
        bottom.pack_start(words, True, True, 0)
        arrow = box()
        css_class(arrow, "action-card-arrow")
        arrow.set_size_request(46, 46)
        arrow.set_halign(Gtk.Align.END)
        arrow.set_valign(Gtk.Align.CENTER)
        arrow.pack_start(icon_image("chevron", 24, colour), True, True, 0)
        bottom.pack_end(arrow, False, False, 0)
        card.connect("clicked", lambda *_: (self.tone("tap"), self.act(fn))[1])
        return card

    def page_patients(self, role):
        title = "Patient Records" if role == "records" else "Choose Existing Patient"
        self.top_state.set_text(self.t(title))
        if role != "records":
            self.action("Add New Patient", lambda: self.go("register"), True)
        dark = getattr(self, "dark", False)
        tint = "#aebdbc" if dark else "#46525c"
        arrow_tint = "#aebdbc" if dark else "#687078"
        view = ["list"]
        page_no = [0]

        page = css_class(box(True, 10), "directory-page")
        page.set_hexpand(True)
        self.content.add(page)

        heading = css_class(box(spacing=12), "directory-heading")
        heading.set_valign(Gtk.Align.CENTER)
        words = box(True, 2)
        words.set_hexpand(True)
        words.pack_start(
            label(self.t(title), "directory-title", False), False, False, 0
        )
        words.pack_start(
            label(
                self.t(
                    "Find a patient and review visits"
                    if role == "records"
                    else "Choose or register a patient"
                ),
                "directory-sub",
            ),
            False,
            False,
            0,
        )
        heading.pack_start(words, True, True, 0)
        count_pill = css_class(box(), "directory-count-pill")
        count_pill.set_valign(Gtk.Align.CENTER)
        count_label = label("", None, False)
        count_label.set_valign(Gtk.Align.CENTER)
        count_pill.pack_start(count_label, False, False, 0)
        heading.pack_start(count_pill, False, False, 0)
        page.pack_start(heading, False, False, 0)

        surface = css_class(box(True, 8), "directory-surface")
        page.pack_start(surface, False, False, 0)

        toolbar = css_class(box(spacing=10), "directory-toolbar")
        surface.pack_start(toolbar, False, False, 0)

        search = Gtk.Entry()
        search.set_max_length(80)
        search.set_placeholder_text(self.t("Search name or patient ID"))
        search.set_hexpand(True)
        css_class(search, "directory-search")
        search.set_icon_from_pixbuf(
            Gtk.EntryIconPosition.PRIMARY, icon_pixels("search", 18, arrow_tint)
        )
        search.set_icon_activatable(Gtk.EntryIconPosition.PRIMARY, False)
        search.get_accessible().set_name(self.t("Search name or patient ID"))
        search.set_tooltip_text(self.t("Search name or patient ID"))

        def search_focus(_entry, _event):
            self.keyboard.show(search, False, self.pref.get("language", "en"))
            GLib.timeout_add(50, self.reveal_widget, search)
            return False

        def search_press(_entry, _event):
            self.keyboard.show(search, False, self.pref.get("language", "en"))
            return False

        search.connect("focus-in-event", search_focus)
        search.connect("button-press-event", search_press)
        search.connect("activate", lambda *_: self.keyboard.hide())
        search.connect(
            "changed", lambda e: self.act(lambda: search_changed(e.get_text()))
        )
        toolbar.pack_start(search, True, True, 0)

        view_switch = css_class(box(spacing=0), "view-switch")
        view_switch.set_valign(Gtk.Align.CENTER)
        toolbar.pack_start(view_switch, False, False, 0)

        switch_buttons = {}
        for mode, caption, icon_name in (
            ("list", "List view", "list"),
            ("grid", "Grid view", "grid"),
        ):
            switch = Gtk.Button()
            switch.set_focus_on_click(False)
            switch.set_size_request(48, 48)
            switch.set_valign(Gtk.Align.CENTER)
            switch.get_accessible().set_name(self.t(caption))
            switch.set_tooltip_text(self.t(caption))
            switch.connect(
                "clicked",
                lambda *_args, target=mode: (
                    self.tone("tap"),
                    self.act(lambda: choose_view(target)),
                )[1],
            )
            view_switch.pack_start(switch, False, False, 0)
            switch_buttons[mode] = (switch, icon_name)

        refresh_btn = Gtk.Button()
        css_class(refresh_btn, "directory-refresh")
        refresh_btn.set_focus_on_click(False)
        refresh_btn.set_size_request(48, 48)
        refresh_btn.set_valign(Gtk.Align.CENTER)
        refresh_btn.set_image(icon_image("sync", 20, tint))
        refresh_btn.set_always_show_image(True)
        refresh_btn.get_accessible().set_name(self.t("Refresh patient records"))
        refresh_btn.set_tooltip_text(self.t("Refresh patient records"))
        refresh_btn.connect(
            "clicked", lambda *_: (self.tone("tap"), self.act(reload_directory))[1]
        )
        toolbar.pack_start(refresh_btn, False, False, 0)

        results = box(True, 6)
        surface.pack_start(results, False, False, 0)

        def paint_views():
            for mode, (switch, icon_name) in switch_buttons.items():
                active = view[0] == mode
                context = switch.get_style_context()
                context.remove_class("view-active")
                if active:
                    context.add_class("view-active")
                switch.set_image(
                    icon_image(icon_name, 20, "#ffffff" if active else tint)
                )
                switch.set_always_show_image(True)

        def portrait_path(p):
            for candidate in (
                p["patient_id"],
                self.store.get("resolved:" + p["patient_id"], ""),
            ):
                if not candidate:
                    continue
                portrait = self.store.get("portrait:" + candidate)
                if portrait and Path(str(portrait.get("path", ""))).is_file():
                    return portrait["path"]
            return None

        def open_patient(p):
            self.go(
                "profile" if role == "records" else "confirm", p["patient_id"]
            )

        def entry_clicked(item):
            self.tone("tap")
            self.act(lambda: open_patient(item))

        def row_button(p, index):
            w = Gtk.Button()
            css_class(w, "directory-row")
            w.set_focus_on_click(False)
            w.set_hexpand(True)
            w.set_halign(Gtk.Align.FILL)
            w.get_accessible().set_name(
                self.t("Open patient record")
                + " "
                + p["name"]
                + ", "
                + self.identity(p)
            )
            w.set_tooltip_text(p["name"] + "   ·   " + self.identity(p))
            inner = box(spacing=12)
            inner.pack_start(
                patient_avatar(p["name"], portrait_path(p), 48, index % 3),
                False,
                False,
                0,
            )
            words = box(True, 0)
            words.set_hexpand(True)
            words.set_valign(Gtk.Align.CENTER)
            name = single_line("directory-name")
            name.set_text(p["name"])
            name.set_hexpand(True)
            ident = single_line("directory-id")
            ident.set_text(self.identity(p))
            ident.set_hexpand(True)
            words.pack_start(name, False, False, 0)
            words.pack_start(ident, False, False, 0)
            inner.pack_start(words, True, True, 0)
            meta = label(
                f"{p['age']}   ·   {self.t(p['sex'])}", "directory-meta", False
            )
            meta.set_valign(Gtk.Align.CENTER)
            meta.set_size_request(156, -1)
            meta.set_ellipsize(Pango.EllipsizeMode.END)
            inner.pack_start(meta, False, False, 0)
            inner.pack_start(
                icon_image("chevron-right", 20, arrow_tint), False, False, 0
            )
            w.add(inner)
            w.connect("clicked", lambda *_args, item=p: entry_clicked(item))
            return w

        def card_button(p, index):
            w = Gtk.Button()
            css_class(w, "directory-card")
            w.set_focus_on_click(False)
            w.set_hexpand(True)
            w.set_halign(Gtk.Align.FILL)
            w.set_valign(Gtk.Align.FILL)
            w.get_accessible().set_name(
                self.t("Open patient record")
                + " "
                + p["name"]
                + ", "
                + self.identity(p)
            )
            w.set_tooltip_text(p["name"] + "   ·   " + self.identity(p))
            inner = box(True, 8)
            top = box(spacing=12)
            top.pack_start(
                patient_avatar(p["name"], portrait_path(p), 48, index % 3),
                False,
                False,
                0,
            )
            words = box(True, 0)
            words.set_hexpand(True)
            words.set_valign(Gtk.Align.CENTER)
            name = single_line("directory-name")
            name.set_text(p["name"])
            name.set_hexpand(True)
            ident = single_line("directory-id")
            ident.set_text(self.identity(p))
            ident.set_hexpand(True)
            words.pack_start(name, False, False, 0)
            words.pack_start(ident, False, False, 0)
            top.pack_start(words, True, True, 0)
            inner.pack_start(top, False, False, 0)
            bottom = box(spacing=8)
            meta = label(
                f"{p['age']}   ·   {self.t(p['sex'])}", "directory-meta", False
            )
            meta.set_hexpand(True)
            meta.set_ellipsize(Pango.EllipsizeMode.END)
            bottom.pack_start(meta, True, True, 0)
            bottom.pack_start(
                icon_image("chevron-right", 18, arrow_tint), False, False, 0
            )
            inner.pack_start(bottom, False, False, 0)
            w.add(inner)
            w.connect("clicked", lambda *_args, item=p: entry_clicked(item))
            return w

        def refresh_results(*_):
            clear(results)
            term = search.get_text()
            rows = self.store.patients(term, page_no[0])
            total = self.store.count_patients(term)
            count_label.set_text(
                f"{total} " + self.t("patient" if total == 1 else "patients")
            )
            if not rows:
                empty = css_class(box(True, 8), "directory-empty")
                empty.set_halign(Gtk.Align.CENTER)
                mark = icon_image("users", 32, arrow_tint)
                mark.set_halign(Gtk.Align.CENTER)
                empty.pack_start(mark, False, False, 0)
                note = label(
                    self.t("No matching patients on this tab"),
                    "directory-empty-title",
                    False,
                )
                note.set_halign(Gtk.Align.CENTER)
                note.set_xalign(0.5)
                empty.pack_start(note, False, False, 0)
                results.pack_start(empty, True, True, 0)
            elif view[0] == "list":
                head = css_class(box(spacing=12), "directory-list-head")
                head.set_valign(Gtk.Align.CENTER)
                lead = box()
                lead.set_size_request(48, 1)
                head.pack_start(lead, False, False, 0)
                head.pack_start(
                    label(self.t("Patient & ID"), None, False), True, True, 0
                )
                age_head = label(self.t("Age & sex"), None, False)
                age_head.set_size_request(156, -1)
                head.pack_start(age_head, False, False, 0)
                tail = box()
                tail.set_size_request(20, 1)
                head.pack_start(tail, False, False, 0)
                results.pack_start(head, False, False, 0)
                for index, p in enumerate(rows):
                    results.pack_start(
                        row_button(p, page_no[0] + index), False, False, 0
                    )
            else:
                screen = Gdk.Screen.get_default()
                width = screen.get_width() if screen else 1024
                columns = max(
                    1, min(4, (width - 66 + 10) // 235)
                )  # AMAR Connect auto-fit minimum 225 px cards.
                grid = Gtk.Grid()
                grid.set_column_homogeneous(True)
                grid.set_column_spacing(10)
                grid.set_row_spacing(10)
                grid.set_hexpand(True)
                grid.set_halign(Gtk.Align.FILL)
                for index, p in enumerate(rows):
                    grid.attach(
                        card_button(p, page_no[0] + index),
                        index % columns,
                        index // columns,
                        1,
                        1,
                    )
                results.pack_start(grid, False, False, 0)
            nav = box(spacing=10)
            css_class(nav, "directory-nav")
            if page_no[0]:
                nav.pack_start(
                    self.button("Previous", lambda: paginate(-12)),
                    False,
                    False,
                    0,
                )
            if len(rows) == 12:
                nav.pack_start(
                    self.button("Next", lambda: paginate(12)), False, False, 0
                )
            if nav.get_children():
                results.pack_start(nav, False, False, 0)
            results.show_all()

        def paginate(step):
            page_no[0] = max(0, page_no[0] + step)
            refresh_results()

        def search_changed(_text):
            page_no[0] = 0
            refresh_results()

        def choose_view(mode):
            if view[0] == mode:
                return
            view[0] = mode
            paint_views()
            refresh_results()

        def reload_directory():
            self.worker.refresh()
            refresh_results()

        paint_views()
        refresh_results()

    def page_register(self, _):
        self.patient_form()

    def page_edit(self, key):
        patient = self.resolved(key)
        if not patient:
            raise ValueError("Select a saved patient.")
        self.patient_form(patient)

    def reveal_widget(self, widget):
        if widget is None or not widget.get_parent():
            return False
        adj = self.scroll.get_vadjustment()
        if adj is None:
            return False
        result = widget.translate_coordinates(self.scroll, 0, 0)
        if not result:
            return False
        y = result[1]
        height = widget.get_allocated_height()
        page = adj.get_page_size()
        top_pad, bottom_pad = 4, 8
        if y < top_pad:
            adj.set_value(max(adj.get_lower(), adj.get_value() + y - top_pad))
        elif y + height > page - bottom_pad:
            target = adj.get_value() + y + height - page + bottom_pad
            adj.set_value(
                min(adj.get_upper() - page, max(adj.get_lower(), target))
            )
        return False

    def patient_field(
        self,
        title,
        value,
        changed,
        icon_name,
        numeric=False,
        limit=1024,
        placeholder="",
    ):
        wrapper = box(True, 3)
        wrapper.set_hexpand(True)
        caption = label(self.t(title), "patient-label", False)
        wrapper.pack_start(caption, False, False, 0)
        entry = Gtk.Entry()
        entry.set_max_length(limit)
        entry.set_text("" if value is None else str(value))
        entry.set_placeholder_text(self.t(placeholder or title))
        entry.set_hexpand(True)
        css_class(entry, "patient-entry")
        tint = "#aebdbc" if getattr(self, "dark", False) else "#5e6b77"
        entry.set_icon_from_pixbuf(
            Gtk.EntryIconPosition.PRIMARY, icon_pixels(icon_name, 20, tint)
        )
        entry.set_icon_activatable(Gtk.EntryIconPosition.PRIMARY, False)
        entry.get_accessible().set_name(self.t(title))
        entry.set_tooltip_text(self.t(title))
        entry.connect("changed", lambda e: self.act(lambda: changed(e.get_text())))

        def focus_in(e, _event):
            self.keyboard.show(e, numeric, self.pref.get("language", "en"))
            GLib.timeout_add(50, self.reveal_widget, wrapper)
            return False

        def press(e, _event):
            self.keyboard.show(e, numeric, self.pref.get("language", "en"))
            GLib.timeout_add(50, self.reveal_widget, wrapper)
            return False

        entry.connect("focus-in-event", focus_in)
        entry.connect("button-press-event", press)
        entry.connect("activate", lambda *_: self.keyboard.hide())
        wrapper.pack_start(entry, False, False, 0)
        return wrapper, entry

    def sex_selector(self, form, set_value, initial):
        wrapper = box(True, 3)
        wrapper.set_hexpand(True)
        wrapper.pack_start(
            label(self.t("Sex"), "patient-label", False), False, False, 0
        )
        row = box(spacing=14)
        row.set_hexpand(True)
        row.set_homogeneous(True)
        wrapper.pack_start(row, False, False, 0)
        teal = "#37c2b5" if getattr(self, "dark", False) else "#08766d"
        muted = "#aebdbc" if getattr(self, "dark", False) else "#5e6b77"
        buttons = {}

        def paint(value):
            for key, (button, holder, image, icon_name) in buttons.items():
                active = key == value
                context = button.get_style_context()
                context.remove_class("sex-active")
                if active:
                    context.add_class("sex-active")
                holder_context = holder.get_style_context()
                holder_context.remove_class("sex-icon-active")
                badge = active and key == "Male"
                if badge:
                    holder_context.add_class("sex-icon-active")
                tint = "#ffffff" if badge else (teal if active else muted)
                image.set_from_pixbuf(icon_pixels(icon_name, 20, tint))

        def select(value):
            self.keyboard.hide()
            self.tone("tap")
            self.act(lambda: set_value("sex", value))
            paint(value)

        for key, icon_name in (
            ("Male", "user"),
            ("Female", "female"),
            ("Other", "circle"),
        ):
            button = Gtk.Button()
            css_class(button, "sex-option")
            button.set_hexpand(True)
            button.set_focus_on_click(False)
            button.get_accessible().set_name(self.t(key))
            button.set_tooltip_text(self.t(key))
            inner = box(spacing=8)
            inner.set_halign(Gtk.Align.CENTER)
            inner.set_valign(Gtk.Align.CENTER)
            holder = box()
            css_class(holder, "sex-icon")
            holder.set_size_request(28, 28)
            holder.set_valign(Gtk.Align.CENTER)
            image = icon_image(icon_name, 20, muted)
            image.set_halign(Gtk.Align.CENTER)
            image.set_valign(Gtk.Align.CENTER)
            holder.pack_start(image, True, True, 0)
            inner.pack_start(holder, False, False, 0)
            caption = label(self.t(key), None, False)
            caption.set_valign(Gtk.Align.CENTER)
            inner.pack_start(caption, False, False, 0)
            button.add(inner)
            button.connect("clicked", lambda *_, v=key: select(v))
            row.pack_start(button, True, True, 0)
            buttons[key] = (button, holder, image, icon_name)
        paint(initial if initial in buttons else None)
        return wrapper

    def patient_form(self, patient=None):
        title = "Edit patient" if patient else "Add New Patient"
        self.top_state.set_text(self.t(title))
        if patient:
            pkey = patient["patient_id"]
            draft = getattr(self, "edit_draft", None)
            same_draft = bool(
                draft
                and (
                    draft.get("key") == pkey
                    or self.store.get(
                        "resolved:" + str(draft.get("key", "")), ""
                    )
                    == pkey
                )
            )
            if same_draft:
                form = draft["form"]
            else:
                form = dict(patient, mobile=patient.get("mobile_number", ""))
                self.edit_draft = {"key": pkey, "form": form}
        else:
            form = self.store.get("registration_form", {})

        def set_value(k, v):
            form[k] = v
            if patient is None:
                self.store.put("registration_form", form)

        dark = getattr(self, "dark", False)
        page = css_class(box(True, 7), "patient-page")
        page.set_hexpand(True)
        self.content.add(page)

        heading = box(spacing=6)
        css_class(heading, "patient-heading")
        heading.set_valign(Gtk.Align.CENTER)
        back = Gtk.Button()
        css_class(back, "patient-back")
        back.set_focus_on_click(False)
        back.set_size_request(48, 48)
        back.set_image(icon_image("back", 26, "#f2f8f7" if dark else "#202428"))
        back.set_always_show_image(True)
        back.get_accessible().set_name(self.t("Back"))
        back.set_tooltip_text(self.t("Back"))
        back.connect("clicked", lambda *_: (self.tone("tap"), self.act(self.back))[1])
        heading.pack_start(back, False, False, 0)
        if patient:
            words = box(True, 0)
            words.set_valign(Gtk.Align.CENTER)
            words.pack_start(label(self.t(title), "patient-title", False), False, False, 0)
            words.pack_start(label(self.identity(patient), "small"), False, False, 0)
            heading.pack_start(words, False, False, 0)
        else:
            title_label = label(self.t(title), "patient-title", False)
            title_label.set_valign(Gtk.Align.CENTER)
            heading.pack_start(title_label, False, False, 0)
        page.pack_start(heading, False, False, 0)

        name_box, _name_entry = self.patient_field(
            "Full name",
            form.get("name", ""),
            lambda v: set_value("name", v),
            "user",
            False,
            80,
            "Enter patient name",
        )
        page.pack_start(name_box, False, False, 0)

        row = box(spacing=18)
        row.set_hexpand(True)
        row.set_homogeneous(True)
        age_box, _age_entry = self.patient_field(
            "Age in years",
            form.get("age", ""),
            lambda v: set_value("age", v),
            "calendar",
            True,
            16,
            "Enter age",
        )
        phone_box, _phone_entry = self.patient_field(
            "Phone (optional)",
            form.get("mobile", ""),
            lambda v: set_value("mobile", v),
            "phone",
            True,
            16,
            "Enter phone number",
        )
        row.pack_start(age_box, True, True, 0)
        row.pack_start(phone_box, True, True, 0)
        page.pack_start(row, False, False, 0)

        page.pack_start(
            self.sex_selector(form, set_value, form.get("sex")),
            False,
            False,
            0,
        )

        portrait = None
        if patient:
            existing = self.store.get("portrait:" + patient["patient_id"])
            if not existing:
                resolved_key = self.store.get("resolved:" + patient["patient_id"])
                if resolved_key:
                    existing = self.store.get("portrait:" + resolved_key)
            pending = getattr(self, "edit_portrait", None)
            if pending and (
                pending.get("key") == patient["patient_id"]
                or self.store.get(
                    "resolved:" + str(pending.get("key", "")), ""
                )
                == patient["patient_id"]
            ):
                portrait = pending.get("portrait")
            elif existing:
                portrait = existing
        else:
            portrait = form.get("portrait")

        photo_row = box(spacing=12)
        photo_row.set_valign(Gtk.Align.CENTER)
        photo_name = (patient["name"] if patient else form.get("name", "")) or ""
        if portrait or str(photo_name).strip():
            photo_row.pack_start(
                patient_avatar(
                    photo_name,
                    (portrait or {}).get("path"),
                    48,
                    0,
                ),
                False,
                False,
                0,
            )
        photo = self.button(
            "Patient photo",
            lambda: self.open_camera(
                ("portrait-edit:" + str(patient["patient_id"]))
                if patient
                else "portrait"
            ),
        )
        css_class(photo, "outline-action")
        photo.set_valign(Gtk.Align.CENTER)
        photo_row.pack_start(photo, False, False, 0)
        page.pack_start(photo_row, False, False, 0)

        def pending_portrait():
            pending = getattr(self, "edit_portrait", None)
            if pending and (
                pending.get("key") == patient["patient_id"]
                or self.store.get(
                    "resolved:" + str(pending.get("key", "")), ""
                )
                == patient["patient_id"]
            ):
                return pending.get("portrait")
            return None

        def save():
            if patient:
                chosen = pending_portrait()
                self.store.edit_patient(
                    patient["patient_id"],
                    form["name"],
                    form["age"],
                    form["sex"],
                    form["mobile"],
                    portrait=chosen,
                )
                self.edit_draft, self.edit_portrait = None, None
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
        self.top_state.set_text(self.t("Patient profile"))
        portrait = self.store.get("portrait:" + p["patient_id"])
        head = box(spacing=14)
        head.set_valign(Gtk.Align.CENTER)
        head.pack_start(
            patient_avatar(
                p["name"],
                portrait.get("path") if isinstance(portrait, dict) else None,
                64,
                0,
            ),
            False,
            False,
            0,
        )
        words = box(True, 2)
        words.set_hexpand(True)
        words.set_valign(Gtk.Align.CENTER)
        words.pack_start(
            label(self.t("Patient profile"), "title", False), False, False, 0
        )
        words.pack_start(
            label(p["name"] + "  ·  " + self.identity(p), "subtitle"),
            False,
            False,
            0,
        )
        head.pack_start(words, True, True, 0)
        self.content.add(head)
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
        self.top_state.set_text(self.t("Device & System Settings"))
        teal = "#37c2b5" if getattr(self, "dark", False) else "#08766d"
        off_tint = "#aebdbc" if getattr(self, "dark", False) else "#687078"

        page = box(True, 10)
        self.content.add(page)

        head = box(True, 1)
        page.add(head)
        head.add(label(self.t("AMAR FIELD UNIT"), "settings-eyebrow", False))
        head.add(
            label(
                self.t("Device & System Settings"),
                "settings-title",
                False,
            )
        )
        head.add(
            label(
                self.t("Manage the field unit devices and application preferences."),
                "settings-sub",
            )
        )

        panels = box(spacing=20)
        panels.set_homogeneous(True)
        panels.set_valign(Gtk.Align.START)
        self.settings_panels = panels
        panels.connect("size-allocate", self.reflow_settings_panels)
        page.add(panels)

        # Panel A: the complete integrated AMAR Field Unit.
        field_panel = css_class(box(spacing=6), "field-unit-panel")
        field_panel.set_hexpand(True)
        field_panel.set_valign(Gtk.Align.FILL)
        illustration = field_unit_art()
        illustration.set_size_request(204, 204)
        illustration.set_valign(Gtk.Align.CENTER)
        field_panel.pack_start(illustration, False, False, 0)
        field_words = box(True, 2)
        field_words.set_hexpand(True)
        field_words.set_valign(Gtk.Align.CENTER)
        field_panel.pack_start(field_words, True, True, 0)
        field_words.add(label(self.t("AMAR Field Unit"), "field-unit-title", False))
        field_words.add(
            label(self.t("Integrated screening system"), "field-unit-sub")
        )
        modules_box = box(True, 6)
        modules_box.set_margin_top(8)
        field_words.add(modules_box)

        self.module_status = {}

        def module_row(key, title_text, detail_text):
            row = box(spacing=8)
            row.set_valign(Gtk.Align.START)
            badge = css_class(box(), "module-badge")
            css_class(badge, "module-badge-off")
            badge.set_size_request(26, 26)
            badge.set_valign(Gtk.Align.START)
            badge.set_halign(Gtk.Align.START)
            image = icon_image("minus", 14, off_tint)
            image.set_halign(Gtk.Align.CENTER)
            image.set_valign(Gtk.Align.CENTER)
            badge.pack_start(image, True, True, 0)
            row.pack_start(badge, False, False, 0)
            words = box(True, 0)
            words.set_hexpand(True)
            words.add(label(self.t(title_text), "module-title", False))
            words.add(label(self.t(detail_text), "module-desc"))
            status = label(self.t("Unavailable"), "module-status", False)
            status.set_ellipsize(Pango.EllipsizeMode.END)
            words.add(status)
            row.pack_start(words, True, True, 0)
            modules_box.add(row)
            self.module_status[key] = (badge, image, status)

        module_row("control", "Main Control (Tab)", "Module 2 — Operator Display")
        module_row("core", "Core Unit", "Module 1 — Data & Peripherals")
        module_row(
            "station", "Weight & Height Station", "Module 3 — Measurements"
        )
        panels.pack_start(field_panel, True, True, 0)

        # Panel B: system information drawn from live application state.
        info_panel = css_class(box(True, 0), "system-info-panel")
        info_panel.set_hexpand(True)
        info_panel.set_valign(Gtk.Align.FILL)
        info_head = box(spacing=10)
        info_head.set_margin_bottom(10)
        info_head.pack_start(icon_image("layers", 28, teal), False, False, 0)
        info_head.pack_start(
            label(self.t("System Information"), "system-panel-title", False),
            False,
            False,
            0,
        )
        info_panel.add(info_head)
        first_divider = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        css_class(first_divider, "system-divider")
        info_panel.add(first_divider)

        self.system_values = {}
        for index, (key, title_text, icon, initial) in enumerate(
            (
                ("display", "Display Unit (Tab)", "monitor", "AMAR Tab v" + VERSION),
                ("storage", "Local Storage", "database", None),
                ("time", "System Date & Time", "clock", None),
                ("version", "Application Version", "layers", "AMAR Tab " + VERSION),
            )
        ):
            if index:
                divider = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
                css_class(divider, "system-divider")
                info_panel.add(divider)
            row = css_class(box(spacing=12), "system-row")
            row.set_valign(Gtk.Align.CENTER)
            icon_widget = icon_image(icon, 24, teal)
            icon_widget.set_valign(Gtk.Align.CENTER)
            row.pack_start(icon_widget, False, False, 0)
            title = label(self.t(title_text), "system-label", False)
            title.set_valign(Gtk.Align.CENTER)
            row.pack_start(title, True, True, 0)
            value = label(initial or "", "system-value", False)
            value.set_xalign(1.0)
            value.set_halign(Gtk.Align.END)
            value.set_valign(Gtk.Align.CENTER)
            value.set_ellipsize(Pango.EllipsizeMode.END)
            row.pack_end(value, False, False, 0)
            info_panel.add(row)
            self.system_values[key] = value
        panels.pack_start(info_panel, True, True, 0)

        def set_module(key, ok, state):
            badge, image, status = self.module_status[key]
            context = badge.get_style_context()
            context.remove_class("module-badge-ok")
            context.remove_class("module-badge-off")
            context.add_class("module-badge-ok" if ok else "module-badge-off")
            image.set_from_pixbuf(
                icon_pixels(
                    "check" if ok else "minus",
                    14,
                    "#ffffff" if ok else off_tint,
                )
            )
            status_context = status.get_style_context()
            status_context.remove_class("module-status-ok")
            status_context.remove_class("module-status-off")
            status_context.add_class(
                "module-status-ok" if ok else "module-status-off"
            )
            wording = self.t(state)
            if status.get_text() != wording:
                status.set_text(wording)

        def refresh():
            connected = bool(self.worker.connected)
            live = self.worker.live if connected else {}
            station = live.get("station") or {}
            station_online = bool(connected and station.get("online"))

            set_module("control", True, "Active")
            set_module("core", connected, "Connected" if connected else "Offline")
            if not connected:
                set_module("station", False, "Unavailable")
            elif station_online:
                set_module("station", True, "Connected")
            else:
                set_module("station", False, "Offline")

            storage = self.hw.local.get("storage")
            if isinstance(storage, (int, float)):
                storage_text = (
                    f"{storage / 1_000_000_000:.1f} GB " + self.t("available")
                )
            else:
                storage_text = self.t("Unavailable")
            value = self.system_values["storage"]
            if value.get_text() != storage_text:
                value.set_text(storage_text)

            now = datetime.fromisoformat(self.store.now()).astimezone()
            clock_text = now.strftime("%d %b %Y, ") + clock12(now, seconds=True)
            value = self.system_values["time"]
            if value.get_text() != clock_text:
                value.set_text(clock_text)

        def refresh_status():
            self.worker.refresh()
            self.hw.probe_signal.set()
            self.notice("Refreshing status…")
            refresh()

        self.footer.get_style_context().add_class("settings-footer")
        controls = box(spacing=10)
        controls.set_valign(Gtk.Align.CENTER)
        for caption, icon, handler, primary in (
            ("Refresh Status", "sync", refresh_status, False),
            ("Run Diagnostics", "activity", lambda: self.go("hardware"), False),
            ("System Settings", "settings", lambda: self.go("preferences"), True),
        ):
            control = self.button(caption, handler, primary=primary, icon=icon)
            css_class(control, "footer-action")
            controls.pack_start(control, False, False, 0)
        self.footer.pack_end(controls, False, False, 0)

        self.page_update = refresh
        refresh()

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
            record[key] = datetime.fromisoformat(self.store.now()).astimezone().isoformat()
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
        self.top_state.set_text(self.t("Tab Hardware"))
        teal = "#37c2b5" if getattr(self, "dark", False) else "#08766d"

        # Page title with the two existing standalone diagnostics kept available.
        page_head = box(spacing=14)
        page_head.set_valign(Gtk.Align.START)
        titles = box(True, 2)
        titles.add(label(self.t("Tab Hardware"), "page-title", False))
        titles.add(
            label(
                self.t(
                    "Camera, microphones, buzzer, aiming light and body temperature."
                ),
                "page-sub",
            )
        )
        page_head.pack_start(titles, True, True, 0)
        utilities = box(spacing=8)
        utilities.set_valign(Gtk.Align.CENTER)
        for caption, icon, action in (
            ("Test Camera", "camera", lambda: test_camera()),
            ("Aim Light 3 Seconds", "target", lambda: aim_test()),
        ):
            control = self.button(caption, action, icon=icon)
            css_class(control, "outline-action")
            utilities.add(control)
        page_head.pack_end(utilities, False, False, 0)
        self.content.add(page_head)

        # Peripheral overview.
        peripheral_panel = css_class(box(True, 8), "section-card")
        self.content.add(peripheral_panel)
        peripheral_head = box(spacing=10)
        peripheral_panel.add(peripheral_head)
        peripheral_head.pack_start(
            icon_image("layers", 24, teal), False, False, 0
        )
        peripheral_head.pack_start(
            label(self.t("Tab Peripherals"), "section-heading", False),
            False,
            False,
            0,
        )
        peripheral_head.pack_start(box(), True, True, 0)
        check_chip = css_class(box(), "check-chip")
        check_chip.set_valign(Gtk.Align.CENTER)
        self.checked_label = label(self.t("Not checked yet"), "check-chip", False)
        check_chip.add(self.checked_label)
        peripheral_head.pack_start(check_chip, False, False, 0)
        check_button = self.button("Check Again", lambda: check_again(), icon="sync")
        css_class(check_button, "outline-action")
        peripheral_head.pack_start(check_button, False, False, 0)

        cards = Gtk.Grid(column_spacing=10, row_spacing=10, column_homogeneous=True)
        peripheral_panel.add(cards)
        self.peripheral = {}

        def peripheral(key, name, icon):
            card = css_class(box(True, 2), "peripheral-card")
            card.set_hexpand(True)
            card.set_valign(Gtk.Align.FILL)
            image = icon_image(icon, 30, teal)
            image.set_halign(Gtk.Align.CENTER)
            card.pack_start(image, False, False, 0)
            title = label(self.t(name), "peripheral-name", False)
            title.set_xalign(0.5)
            card.add(title)
            pill = box(spacing=5)
            pill.set_halign(Gtk.Align.CENTER)
            pill.set_valign(Gtk.Align.END)
            css_class(pill, "peripheral-pill")
            dot = label("●", "peripheral-dot", False)
            pill.add(dot)
            value = label("", "peripheral-value", False)
            pill.add(value)
            card.pack_end(pill, False, False, 0)
            self.peripheral[key] = (card, pill, value)
            return card

        for column, (key, name, icon) in enumerate(
            (
                ("camera", "Camera", "camera"),
                ("microphone", "Microphone", "mic"),
                ("buzzer", "Buzzer", "volume-2"),
                ("aim", "Aiming Light", "target"),
                ("temperature", "Body Temperature", "temp"),
            )
        ):
            cards.attach(peripheral(key, name, icon), column, 0, 1, 1)

        # Quick tests.
        quick_panel = css_class(box(True, 6), "section-card")
        self.content.add(quick_panel)
        quick_head = box(spacing=10)
        quick_panel.add(quick_head)
        quick_head.pack_start(icon_image("flask", 24, teal), False, False, 0)
        quick_head.pack_start(
            label(self.t("Quick Tests"), "section-heading", False), False, False, 0
        )
        panels = box(spacing=10)
        panels.set_homogeneous(True)
        quick_panel.add(panels)

        def quick_test(icon, name, description, result_text, action_text, handler):
            panel = css_class(box(True, 3), "quick-panel")
            line = box(spacing=12)
            badge = css_class(box(), "quick-icon-badge")
            badge.set_valign(Gtk.Align.CENTER)
            badge.pack_start(icon_image(icon, 24, teal), True, True, 0)
            line.pack_start(badge, False, False, 0)
            words = box(True, 2)
            words.pack_start(label(self.t(name), "quick-title", False), False, False, 0)
            words.add(label(self.t(description), "quick-sub"))
            line.pack_start(words, True, True, 0)
            control = self.button(action_text, handler, icon="play")
            css_class(control, "test-action")
            control.set_valign(Gtk.Align.CENTER)
            line.pack_end(control, False, False, 0)
            panel.add(line)
            result = label(self.t(result_text), "quick-result")
            panel.add(result)
            return panel, control, result

        mic_panel, mic_button, mic_result = quick_test(
            "mic",
            "Microphone Test",
            "Speak near the tab, then run the test.",
            "Test not run.",
            "Run Test",
            lambda: test_mic(),
        )
        temp_panel, temp_button, temp_result = quick_test(
            "temp",
            "Body Temperature Test",
            "The aim light stays on while a temperature is taken.",
            "No reading yet.",
            "Measure",
            lambda: measure_temp(),
        )
        panels.add(mic_panel)
        panels.add(temp_panel)

        # The full cue audition list stays available, collapsed to protect the layout.
        tone_body = box(True, 4)
        tone_body.add(
            label(
                self.t(
                    "Each cue has a different rhythm. Saves, completed encounters, "
                    "sync actions and errors play at full output; the rest stay minimal."
                )
                + "  "
                + self.t("Volume")
                + ": "
                + self.t(self.pref.get("sound_volume", "Normal"))
                + ".",
                "small",
            )
        )
        tone_grid = Gtk.Grid(column_spacing=8, row_spacing=5, column_homogeneous=True)
        tone_body.add(tone_grid)
        for index, (name, spec) in enumerate(tones.TONES.items()):
            tone_grid.attach(
                self.button(
                    spec.mnemonic,
                    lambda n=name: self.tone(n, preview=True),
                    literal=True,
                ),
                index % 6,
                index // 6,
                1,
                1,
            )
        if not self.hw.buzzer.volume_supported:
            tone_body.add(label(self.t("Volume is fixed on this buzzer output."), "small"))
        quick_panel.add(
            self.disclosure(
                "Feedback tones",
                tone_body,
                style="tone-expander",
                arrow_color="#aebdbc" if getattr(self, "dark", False) else "#687078",
            )
        )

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
                temp_result.set_text(self.t("Unavailable. Check the sensor connection."))
                return
            lit = self.hw.aim.on()
            self.notice(
                "Aim light on · measuring for 5 seconds."
                if lit
                else "Measuring for 5 seconds (aim light unavailable)."
            )
            temp_result.set_text(self.t("Measuring…"))
            temp_button.set_sensitive(False)

            def finish():
                ir = self.hw.ir
                self.hw.aim.off()
                temp_button.set_sensitive(True)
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
                refresh()
                return False

            GLib.timeout_add(5000, finish)

        def test_mic():
            mic_result.set_text(self.t("Recording 2 seconds…"))
            mic_button.set_sensitive(False)

            def done(result, error):
                mic_button.set_sensitive(True)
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
                self.hw.probe_signal.set()

            def work():
                try:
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

        check_pending = [None]
        last_probe = [getattr(self.hw, "probed_at", None)]

        def check_again():
            check_pending[0] = time.monotonic()
            self.checked_label.set_text(self.t("Checking…"))
            self.hw.probe_signal.set()

        def set_peripheral(key, state, text):
            card, pill, value = self.peripheral[key]
            for target in (card, pill):
                context = target.get_style_context()
                for name in ("status-good", "status-bad", "status-warn"):
                    context.remove_class(name)
                context.add_class("status-" + state)
            value.set_text(self.t(text))

        def refresh():
            local = self.hw.local
            camera = local.get("camera")
            if camera is True:
                set_peripheral("camera", "good", "Detected")
            elif camera is False:
                set_peripheral("camera", "bad", "Not detected")
            else:
                set_peripheral("camera", "warn", "Checking…")
            microphone = local.get("mic")
            if microphone is True:
                set_peripheral("microphone", "good", "Detected")
            elif microphone is False:
                set_peripheral("microphone", "bad", "Not detected")
            else:
                set_peripheral("microphone", "warn", "Checking…")
            set_peripheral(
                "buzzer",
                "good" if self.hw.buzzer.ready else "warn",
                "Ready" if self.hw.buzzer.ready else "Unavailable",
            )
            if self.hw.aim.is_on:
                set_peripheral("aim", "good", "On")
            else:
                set_peripheral(
                    "aim",
                    "good" if self.hw.aim.ready else "warn",
                    "Ready" if self.hw.aim.ready else "Unavailable",
                )
            available = "value" in (self.hw.ir or {})
            set_peripheral(
                "temperature",
                "good" if available else "warn",
                "Available" if available else "Unavailable",
            )

            if self.hw.probed_at != last_probe[0]:
                last_probe[0] = self.hw.probed_at
                check_pending[0] = None
            if check_pending[0] and time.monotonic() - check_pending[0] < 4:
                self.checked_label.set_text(self.t("Checking…"))
            elif last_probe[0]:
                try:
                    stamp = datetime.fromisoformat(last_probe[0]).astimezone()
                    self.checked_label.set_text(
                        self.t("Last checked") + ": " + clock12(stamp)
                    )
                except ValueError:
                    self.checked_label.set_text(self.t("Last checked"))
            else:
                self.checked_label.set_text(self.t("Not checked yet"))

        # Existing bottom controls, grouped to the right of Back.
        controls = box(spacing=10)
        controls.set_valign(Gtk.Align.CENTER)
        for caption, icon, handler in (
            ("Silence Buzzer", "volume-x", silence),
            ("Beep Once", "volume-2", lambda: beep(1)),
            ("Beep Twice", "volume-2", lambda: beep(2)),
        ):
            control = self.button(caption, handler, icon=icon)
            css_class(control, "footer-action")
            controls.add(control)
        self.footer.pack_end(controls, False, False, 0)

        self.page_update = refresh
        refresh()

    def page_preferences(self, _):
        self.top_state.set_text(self.t("Settings"))
        teal = "#37c2b5" if getattr(self, "dark", False) else "#08766d"
        layout = getattr(self, "pref_category", "general")
        if layout not in [key for key, _, _ in PREF_CATEGORIES]:
            layout = "general"

        page = css_class(box(True, 0), "prefs-page")
        page.set_hexpand(True)
        page.set_vexpand(True)
        self.content.add(page)

        heading = box(True, 1)
        heading.set_margin_bottom(6)
        heading.add(label(self.t("Settings"), "prefs-title", False))
        heading.add(
            label(
                self.t(
                    "Configure the AMAR Field Unit, display and application preferences."
                ),
                "prefs-sub",
            )
        )
        page.add(heading)

        body = box(spacing=14)
        body.set_hexpand(True)
        body.set_vexpand(True)
        page.add(body)

        sidebar = css_class(box(True, 2), "prefs-sidebar")
        sidebar.set_size_request(228, -1)
        sidebar.set_valign(Gtk.Align.FILL)
        body.pack_start(sidebar, False, False, 0)

        def change(key, value):
            self.pref[key] = value
            self.store.put("preferences", self.pref)
            self.apply_theme()
            if key == "sound_volume":
                self.tone("saved")
            if key == "language":
                self.set_direction()
                self.resume_button.set_label(self.t("Return to Encounter"))
                GLib.idle_add(lambda: (self.show("preferences"), False)[1])
            if key == "theme":
                GLib.idle_add(lambda: (self.show("preferences"), False)[1])

        card = Gtk.ScrolledWindow()
        css_class(card, "prefs-card")
        card.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        card.set_overlay_scrolling(False)
        card.set_kinetic_scrolling(True)
        card.set_hexpand(True)
        card.set_vexpand(True)
        self.prefs_card = card
        body.pack_start(card, True, True, 0)

        stack = Gtk.Stack()
        stack.set_transition_type(
            Gtk.StackTransitionType.CROSSFADE
            if getattr(self, "animations", True)
            else Gtk.StackTransitionType.NONE
        )
        stack.set_transition_duration(200)
        stack.set_vhomogeneous(False)
        stack.set_hhomogeneous(True)
        stack.set_hexpand(True)
        stack.set_vexpand(True)
        self.prefs_stack = stack
        card.add(stack)

        def page_content():
            content = css_class(box(True, 0), "prefs-card-content")
            content.set_hexpand(True)
            return content

        def divider():
            rule = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
            return css_class(rule, "prefs-divider")

        def section_head(icon_name, title, subtitle):
            head = box(spacing=12)
            image = icon_image(icon_name, 30, teal)
            image.set_valign(Gtk.Align.START)
            head.pack_start(image, False, False, 0)
            words = box(True, 1)
            words.set_hexpand(True)
            words.add(label(self.t(title), "prefs-section-title", False))
            words.add(label(self.t(subtitle), "prefs-section-sub"))
            head.pack_start(words, True, True, 0)
            return head

        def row(icon_name, title, subtitle, control=None, trailing=None):
            outer = box(True, 0)
            line = css_class(box(spacing=12), "prefs-row")
            line.set_valign(Gtk.Align.CENTER)
            if icon_name == "Aa":
                icon = label("Aa", "prefs-row-aa", False)
            else:
                icon = icon_image(icon_name, 26, teal)
            icon.set_valign(Gtk.Align.CENTER)
            icon.set_size_request(30, -1)
            line.pack_start(icon, False, False, 0)
            words = box(True, 1)
            words.set_hexpand(True)
            words.set_valign(Gtk.Align.CENTER)
            words.add(label(self.t(title), "prefs-row-title"))
            if subtitle:
                words.add(label(self.t(subtitle), "prefs-row-sub"))
            line.pack_start(words, True, True, 0)
            if control is not None:
                control.set_valign(Gtk.Align.CENTER)
                line.pack_end(control, False, False, 0)
            if trailing is not None:
                trailing.set_valign(Gtk.Align.CENTER)
                line.pack_end(trailing, False, False, 0)
            outer.add(line)
            return outer

        def banner_head(icon_name, title, subtitle):
            banner = Gtk.Overlay()
            inner = css_class(box(spacing=14), "prefs-banner")
            css_class(inner, "prefs-banner-content")
            inner.set_valign(Gtk.Align.CENTER)
            holder = css_class(box(), "prefs-banner-icon")
            holder.set_size_request(48, 48)
            holder.set_valign(Gtk.Align.CENTER)
            holder.set_halign(Gtk.Align.CENTER)
            icon = icon_image(icon_name, 26, "#08766d")
            icon.set_halign(Gtk.Align.CENTER)
            icon.set_valign(Gtk.Align.CENTER)
            holder.pack_start(icon, True, True, 0)
            inner.pack_start(holder, False, False, 0)
            words = box(True, 1)
            words.set_hexpand(True)
            words.set_valign(Gtk.Align.CENTER)
            words.add(label(self.t(title), "prefs-banner-title", False))
            words.add(label(self.t(subtitle), "prefs-banner-sub"))
            inner.pack_start(words, True, True, 0)
            banner.add(inner)

            waves = Gtk.DrawingArea()
            waves.set_halign(Gtk.Align.FILL)
            waves.set_valign(Gtk.Align.FILL)
            waves.set_hexpand(True)
            waves.set_vexpand(True)

            def draw_waves(widget, cr):
                w = widget.get_allocated_width()
                h = widget.get_allocated_height()
                if w < 4 or h < 4:
                    return False
                radius = 16
                cr.new_sub_path()
                cr.arc(w - radius, radius, radius, -math.pi / 2, 0)
                cr.arc(w - radius, h - radius, radius, 0, math.pi / 2)
                cr.arc(radius, h - radius, radius, math.pi / 2, math.pi)
                cr.arc(radius, radius, radius, math.pi, math.pi * 1.5)
                cr.close_path()
                cr.clip()
                cr.move_to(w * 0.58, h)
                cr.curve_to(w * 0.70, h * 0.52, w * 0.86, h * 0.88, w, h * 0.45)
                cr.line_to(w, h)
                cr.close_path()
                cr.set_source_rgba(0.0, 0.17, 0.15, 0.14)
                cr.fill()
                cr.move_to(w * 0.72, 0)
                cr.curve_to(w * 0.77, h * 0.34, w * 0.90, h * 0.22, w, h * 0.48)
                cr.line_to(w, 0)
                cr.close_path()
                cr.set_source_rgba(1, 1, 1, 0.07)
                cr.fill()
                cr.set_line_width(1.2)
                cr.move_to(w * 0.63, h * 0.86)
                cr.curve_to(w * 0.77, h * 0.58, w * 0.89, h * 0.72, w * 1.01, h * 0.20)
                cr.set_source_rgba(1, 1, 1, 0.14)
                cr.stroke()
                return False

            waves.connect("draw", draw_waves)
            banner.add_overlay(waves)
            return banner

        def setting_card(icon_name, title, subtitle, control):
            card = css_class(box(spacing=12), "prefs-setting-card")
            card.set_hexpand(True)
            holder = css_class(box(), "prefs-setting-icon")
            holder.set_size_request(48, 48)
            holder.set_valign(Gtk.Align.CENTER)
            if icon_name == "Aa":
                glyph = label("Aa", "prefs-setting-aa", False)
                glyph.set_halign(Gtk.Align.CENTER)
                glyph.set_valign(Gtk.Align.CENTER)
                holder.pack_start(glyph, True, True, 0)
            else:
                image = icon_image(icon_name, 24, teal)
                image.set_halign(Gtk.Align.CENTER)
                image.set_valign(Gtk.Align.CENTER)
                holder.pack_start(image, True, True, 0)
            card.pack_start(holder, False, False, 0)
            words = box(True, 0)
            words.set_hexpand(True)
            words.set_valign(Gtk.Align.CENTER)
            words.add(label(self.t(title), "prefs-setting-title", False))
            words.add(label(self.t(subtitle), "prefs-setting-sub"))
            card.pack_start(words, True, True, 0)
            if control is not None:
                control.set_valign(Gtk.Align.CENTER)
                card.pack_end(control, False, False, 0)
            return card

        def dropdown(choices, initial, changed, width=152):
            combo = Gtk.ComboBoxText()
            css_class(combo, "prefs-combo")
            values = list(choices)
            for key in values:
                combo.append(
                    key,
                    self.t(choices[key])
                    if isinstance(choices, dict)
                    else self.t(key),
                )
            combo.set_active_id(initial if initial in values else values[0])
            combo.set_size_request(width, 48)
            combo.connect(
                "changed", lambda widget: self.act(lambda: changed(widget.get_active_id()))
            )
            return combo

        # --- General -----------------------------------------------------
        general = css_class(page_content(), "prefs-general")
        general.add(
            banner_head(
                "gear",
                "General Settings",
                "Basic application and display preferences.",
            )
        )
        general_cards = box(True, 6)
        general_cards.set_margin_top(6)
        general.add(general_cards)

        station = Gtk.Button()
        station.set_size_request(-1, 48)
        station.set_valign(Gtk.Align.CENTER)
        css_class(station, "prefs-control")
        css_class(station, "prefs-outline")
        css_class(station, "prefs-configure")
        station_inner = box(spacing=8)
        station_inner.set_valign(Gtk.Align.CENTER)
        station_inner.pack_start(icon_image("gear", 18, teal), False, False, 0)
        station_inner.pack_start(
            label(self.t("Configure"), "prefs-configure-text", False),
            False,
            False,
            0,
        )
        station_inner.pack_start(
            icon_image("chevron-right", 16, teal), False, False, 0
        )
        station.add(station_inner)
        station.get_accessible().set_name(self.t("Weight & Height Station"))
        station.set_tooltip_text(self.t("Weight & Height Station"))
        station.connect(
            "clicked",
            lambda *_: (self.tone("tap"), self.act(lambda: self.go("scale")))[1],
        )
        general_cards.add(
            setting_card(
                "weight",
                "Weight & Height Station",
                "Connect and configure the measurement station",
                station,
            )
        )

        theme_box = css_class(box(spacing=0), "prefs-segment")
        self.theme_buttons = {}
        theme_buttons = self.theme_buttons
        for key, icon_name in (
            ("System", "monitor"),
            ("Light", "sun"),
            ("Dark", "moon"),
        ):
            segment = Gtk.Button()
            css_class(segment, "prefs-seg")
            segment.set_size_request(-1, 48)
            inner = box(spacing=6)
            inner.set_valign(Gtk.Align.CENTER)
            segment_icon = icon_image(icon_name, 16, teal)
            segment_icon.set_valign(Gtk.Align.CENTER)
            inner.pack_start(segment_icon, False, False, 0)
            inner.pack_start(label(self.t(key), None, False), False, False, 0)
            segment.add(inner)
            caption = self.t(key)
            segment.get_accessible().set_name(caption)
            segment.set_tooltip_text(caption)
            segment.connect(
                "clicked", lambda *_, value=key: change("theme", value)
            )
            theme_box.pack_start(segment, True, True, 0)
            theme_buttons[key] = (segment, segment_icon, icon_name)
        current_theme = self.pref.get("theme", "Light")
        for key, (segment, segment_icon, icon_name) in theme_buttons.items():
            active = key == current_theme
            if active:
                css_class(segment, "prefs-seg-active")
            segment_icon.set_from_pixbuf(
                icon_pixels(
                    icon_name, 16, "#ffffff" if active else teal
                )
            )
        general_cards.add(
            setting_card(
                "sun",
                "Display Theme",
                "Choose system or light/dark appearance",
                theme_box,
            )
        )

        language_code = self.pref.get("language", "en")
        language_name = LANGUAGES[language_code][0].split(" · ")[0]
        language = self.button(
            language_name,
            lambda: self.go("languages"),
            icon="chevron-down",
            literal=True,
        )
        language.set_image_position(Gtk.PositionType.RIGHT)
        css_class(language, "prefs-control")
        css_class(language, "prefs-dropdown")
        language.set_size_request(148, 48)
        child = language.get_child()
        if isinstance(child, Gtk.Label):
            child.set_line_wrap(False)
            child.set_ellipsize(Pango.EllipsizeMode.END)
            child.set_max_width_chars(16)
        language.get_accessible().set_name(self.t("Interface language"))
        language.set_tooltip_text(self.t("Interface language"))
        general_cards.add(
            setting_card(
                "keyboard",
                "Interface Language",
                "Language for the application interface",
                language,
            )
        )

        text_size = dropdown(
            ["Standard", "Larger"],
            self.pref.get("size", "Standard"),
            lambda value: change("size", value),
            width=140,
        )
        general_cards.add(
            setting_card(
                "Aa",
                "Text Size",
                "Adjust the size of text across the application",
                text_size,
            )
        )

        sound_switch = Gtk.Switch()
        sound_switch.set_valign(Gtk.Align.CENTER)
        sound_switch.set_halign(Gtk.Align.CENTER)
        sound_switch.set_active(bool(self.pref.get("sound", True)))
        sound_switch.get_accessible().set_name(self.t("Sound Feedback"))
        sound_switch.set_tooltip_text(self.t("Sound Feedback"))
        self.sound_switch = sound_switch
        general_cards.add(
            setting_card(
                "volume-2",
                "Sound Feedback",
                "Play sounds for taps, actions and notifications",
                sound_switch,
            )
        )
        stack.add_named(general, "general")

        # --- Notifications & Alerts --------------------------------------
        alerts = page_content()
        alerts.add(
            section_head(
                "bell",
                "Notifications & Alerts",
                "Sound cues, volume and alert preferences.",
            )
        )
        alerts.add(divider())
        volume = dropdown(
            list(tones.VOLUMES),
            self.pref.get("sound_volume", "Normal"),
            lambda value: change("sound_volume", value),
            width=140,
        )
        alerts.add(
            row(
                "volume-2",
                "Volume",
                "Saves and errors always use full output.",
                volume,
            )
        )
        alerts.add(divider())
        function_switches = []

        def set_function(key, active):
            selected = dict(self.pref.get("sound_functions") or {})
            selected[key] = active
            change("sound_functions", selected)

        functions = Gtk.Grid(
            column_spacing=16, row_spacing=2, column_homogeneous=True
        )
        functions.set_margin_top(4)
        for index, (key, text) in enumerate(tones.FUNCTIONS):
            item = css_class(box(spacing=8), "prefs-toggle-item")
            item.set_hexpand(True)
            caption = self.t(text)
            item.pack_start(label(caption, None, False), True, True, 0)
            toggle = Gtk.Switch()
            toggle.set_valign(Gtk.Align.CENTER)
            toggle.set_halign(Gtk.Align.CENTER)
            toggle.set_active(
                bool((self.pref.get("sound_functions") or {}).get(key, True))
            )
            toggle.get_accessible().set_name(caption)
            toggle.connect(
                "notify::active",
                lambda widget, _spec, k=key: self.act(
                    lambda: set_function(k, widget.get_active())
                ),
            )
            item.pack_end(toggle, False, False, 0)
            functions.attach(item, index % 2, index // 2, 1, 1)
            function_switches.append(toggle)
        alerts.add(functions)
        if not self.hw.buzzer.volume_supported:
            note = box(True, 0)
            note.set_margin_top(4)
            note.add(
                label(
                    self.t("This buzzer output has no volume control."),
                    "prefs-footnote",
                )
            )
            alerts.add(note)
        stack.add_named(alerts, "alerts")

        # --- Media -------------------------------------------------------
        media = page_content()
        media.add(
            section_head(
                "camera",
                "Media",
                "Camera and spoken-language preferences.",
            )
        )
        media.add(divider())
        quality = dropdown(
            ["Standard", "High"],
            self.pref.get("quality", "High"),
            lambda value: change("quality", value),
            width=140,
        )
        media.add(
            row(
                "camera",
                "Camera quality",
                "Resolution and compression for captured photos.",
                quality,
            )
        )
        media.add(divider())
        audio_language = dropdown(
            LANGS,
            self.pref.get("audio_language", "en"),
            lambda value: change("audio_language", value),
            width=148,
        )
        media.add(
            row(
                "mic",
                "Audio language",
                "Spoken language processed for encounter audio.",
                audio_language,
            )
        )
        stack.add_named(media, "media")

        # --- Data & Records ----------------------------------------------
        data = page_content()
        data.add(
            section_head(
                "database",
                "Data & Records",
                "Saved patients and local encounter records on this tab.",
            )
        )
        data.add(divider())
        records = self.button(
            "Open Patient Records",
            lambda: self.go("patients", "records"),
            icon="folder-user",
        )
        css_class(records, "prefs-control")
        css_class(records, "prefs-outline")
        data.add(
            row(
                "database",
                "Patient Records",
                "Search saved patients and review their visits on this tab.",
                records,
            )
        )
        data.add(divider())
        info = css_class(box(True, 2), "prefs-info-card")
        info.set_margin_top(8)
        info.add(label(self.t("Local records"), "prefs-info-title"))
        info.add(
            label(
                self.t(
                    "Encounter data and original media remain on this tab until they are released to the gateway."
                ),
                "prefs-info-text",
            )
        )
        data.add(info)
        stack.add_named(data, "data")

        # --- Users & Access ----------------------------------------------
        access = page_content()
        access.add(
            section_head(
                "users",
                "Users & Access",
                "Consent and operator access on the AMAR Field Unit.",
            )
        )
        access.add(divider())
        consent = css_class(box(True, 2), "prefs-info-card")
        consent.set_margin_top(8)
        consent.add(label(self.t("Consent and accounts"), "prefs-info-title"))
        consent.add(
            label(
                self.t(
                    "Each encounter requires its own recording consent. Operator accounts are reserved for a later release."
                ),
                "prefs-info-text",
            )
        )
        access.add(consent)
        stack.add_named(access, "access")

        # --- About -------------------------------------------------------
        about = page_content()
        about.add(
            section_head(
                "info",
                "About",
                "Application information and maintenance options.",
            )
        )
        about.add(divider())

        def version_value():
            value = label("AMAR Tab " + VERSION, "prefs-row-sub", False)
            value.set_valign(Gtk.Align.CENTER)
            return value

        about.add(
            row(
                "layers",
                "Application Version",
                "Module 2 — Operator Display",
                version_value(),
            )
        )
        about.add(divider())

        developer_body = box(True, 6)
        css_class(developer_body, "developer-body")
        developer_body.add(
            label(
                self.t(
                    "Leave full-screen kiosk mode for development. The tab returns to kiosk mode on next launch."
                ),
                "small",
            )
        )
        self.kiosk_toggle = self.button(
            "Exit kiosk mode" if self._kiosk_mode else "Return to kiosk mode",
            self.toggle_kiosk_mode,
            icon="monitor-off" if self._kiosk_mode else "monitor",
        )
        css_class(self.kiosk_toggle, "outline-action")
        developer_body.add(self.kiosk_toggle)
        self.developer_body = developer_body
        disclosure = self.disclosure(
            "Developer options", developer_body, style="developer-options"
        )
        disclosure.set_margin_top(6)
        about.add(disclosure)
        stack.add_named(about, "about")

        # --- Sidebar navigation ------------------------------------------
        self.pref_nav = {}
        nav_box = box(True, 1)
        sidebar.pack_start(nav_box, False, True, 0)
        for index, (key, title, icon_name) in enumerate(PREF_CATEGORIES):
            if index:
                rule = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
                css_class(rule, "prefs-nav-sep")
                nav_box.pack_start(rule, False, True, 0)
            nav = Gtk.Button()
            css_class(nav, "prefs-nav")
            nav.set_size_request(-1, 48)
            nav_row = box(spacing=12)
            nav_row.set_valign(Gtk.Align.CENTER)
            nav_icon = icon_image(icon_name, 22, teal)
            nav_icon.set_valign(Gtk.Align.CENTER)
            nav_label = label(self.t(title), None, False)
            nav_label.set_valign(Gtk.Align.CENTER)
            nav_row.pack_start(nav_icon, False, False, 0)
            nav_row.pack_start(nav_label, False, False, 0)
            nav.add(nav_row)
            caption = self.t(title)
            nav.get_accessible().set_name(caption)
            nav.set_tooltip_text(caption)
            nav.connect("clicked", lambda *_, k=key: select_category(k))
            nav_box.pack_start(nav, False, True, 0)
            self.pref_nav[key] = (nav, nav_icon, nav_label, icon_name)

        back = self.button("Back", self.back, icon="back")
        css_class(back, "prefs-back")
        back.set_size_request(136, 48)
        back.set_halign(Gtk.Align.START)
        back.set_margin_top(6)
        sidebar.pack_end(back, False, False, 0)

        def select_category(key):
            self.pref_category = key
            stack.set_visible_child_name(key)
            for name, (nav, nav_icon, nav_label, icon_name) in self.pref_nav.items():
                context = nav.get_style_context()
                active = name == key
                context.remove_class("prefs-nav-active")
                if active:
                    context.add_class("prefs-nav-active")
                nav_icon.set_from_pixbuf(
                    icon_pixels(icon_name, 22, "#ffffff" if active else teal)
                )
            card.get_vadjustment().set_value(0)

        def sync_sound():
            on = sound_switch.get_active()
            works = bool(self.hw.buzzer.volume_supported)
            volume.set_sensitive(on and works)
            for widget in function_switches:
                widget.set_sensitive(on)

        def sound_changed(*_):
            change("sound", sound_switch.get_active())
            sync_sound()
            if sound_switch.get_active():
                self.tone("saved")

        sound_switch.connect("notify::active", sound_changed)
        sync_sound()
        # Gtk.Stack ignores set_visible_child_name() until its pages are shown;
        # show the stack pages first so the preserved category is restored.
        stack.show_all()
        select_category(layout)

    def disclosure(self, title, body, style=None, arrow_color=None):
        """Touch-friendly disclosure: the whole header row toggles its body."""
        outer = box(True, 0)
        if style:
            css_class(outer, style)
        header = Gtk.ToggleButton()
        css_class(header, "disclosure-toggle")
        header.set_size_request(-1, 48)
        caption = self.t(title)
        header.get_accessible().set_name(caption)
        header.set_tooltip_text(caption)
        row = box(spacing=8)
        row.set_valign(Gtk.Align.CENTER)
        color = arrow_color or (
            "#f2f8f7" if getattr(self, "dark", False) else "#202428"
        )
        arrow = icon_image("chevron", 18, color)
        row.pack_start(arrow, False, False, 0)
        row.pack_start(label(caption, None, False), True, True, 0)
        header.add(row)
        body.show_all()
        body.hide()
        body.set_no_show_all(True)

        def toggle(widget):
            opened = widget.get_active()
            body.set_visible(opened)
            arrow.set_from_pixbuf(
                icon_pixels("chevron-down" if opened else "chevron", 18, color)
            )
            if opened:
                GLib.idle_add(self.reveal_disclosure, body)

        header.connect("toggled", toggle)
        outer.pack_start(header, False, True, 0)
        outer.pack_start(body, False, True, 0)
        return outer

    def reveal_disclosure(self, body):
        """Scroll just enough to bring an opened disclosure body into view."""
        if not body.get_visible():
            return False
        if self.screen == "preferences":
            target = self.prefs_card
            _, y = body.translate_coordinates(target, 0, 0)
        else:
            target = self.scroll
            _, y = body.translate_coordinates(self.content, 0, 0)
        adj = target.get_vadjustment()
        height = body.get_allocated_height() or body.get_preferred_height()[0]
        needed = y + height + 12 - adj.get_page_size()
        if needed > adj.get_value():
            adj.set_value(min(needed, adj.get_upper() - adj.get_page_size()))
        return False

    def toggle_kiosk_mode(self):
        if self._kiosk_mode:
            self.confirm(
                "Exit kiosk mode?",
                "Leave full-screen kiosk mode for development? Window controls are enabled until the tab restarts.",
                [("Cancel", lambda: None), ("Exit kiosk mode", self.exit_kiosk_mode)],
            )
        else:
            self.enter_kiosk_mode()

    def refresh_kiosk_toggle(self):
        button = getattr(self, "kiosk_toggle", None)
        if button is None:
            return
        caption = self.t(
            "Exit kiosk mode" if self._kiosk_mode else "Return to kiosk mode"
        )
        if button.get_label() != caption:
            button.set_label(caption)
            button.set_image(
                icon_image(
                    "monitor-off" if self._kiosk_mode else "monitor",
                    22,
                    "#37c2b5" if getattr(self, "dark", False) else "#08766d",
                )
            )
            button.get_accessible().set_name(caption)

    def exit_kiosk_mode(self):
        self._kiosk_mode = False
        self.window.unfullscreen()
        self.window.set_decorated(True)
        self.window.set_keep_above(False)
        if not getattr(self, "_wayland", False):
            screen = Gdk.Screen.get_default()
            if screen:
                width = max(640, min(960, screen.get_width() - 80))
                height = max(480, min(560, screen.get_height() - 80))
                self.window.resize(width, height)
                self.window.move(40, 40)
        self.refresh_kiosk_toggle()
        self.notice("Kiosk mode exited. Window controls are enabled.")

    def enter_kiosk_mode(self):
        self._kiosk_mode = True
        if not getattr(self, "_wayland", False):
            self.window.set_decorated(False)
        screen = Gdk.Screen.get_default()
        if screen:
            self.window.resize(screen.get_width(), screen.get_height())
        self.window.fullscreen()
        self.refresh_kiosk_toggle()
        self.notice("Kiosk mode restored.")

    def page_languages(self, _):
        self.heading("Interface language")
        grid = Gtk.Grid(column_spacing=9, row_spacing=7, column_homogeneous=True)
        self.content.add(grid)

        def select_language(code):
            self.apply_language(code)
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
        str(config.get("buzzer_type", "active")).strip().lower() == "passive",
        clock=store.now,
        clock_ms=store.clock_ms,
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
