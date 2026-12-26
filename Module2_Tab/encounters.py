"""Touchscreen encounter, acquisition, review, and delivery pages."""

from datetime import datetime
import json
import logging
import math
from pathlib import Path
import threading

from widgets import (
    Gdk,
    GdkPixbuf,
    Gtk,
    GLib,
    box,
    bracket_corners,
    clear,
    clock12,
    css_class,
    diagram,
    icon_image,
    label,
    permission_art,
    picture,
)
from instruments import TESTS, GATES, STATION_STATES, Guide, display_unit, measurement_text, unrecorded_reading
from media import (
    camera_permission_result as camera_policy_result,
    camera_permission_state as camera_policy_state,
)

CATEGORIES = [
    "Prescription",
    "Laboratory report",
    "X-ray or scan",
    "Other document",
    "Injury photograph",
]


def decode_image(path=None, raw=None):
    """Decode a preview frame or saved original into its source pixbuf."""
    try:
        if raw is not None:
            loader = GdkPixbuf.PixbufLoader()
            loader.write(raw)
            loader.close()
            return loader.get_pixbuf()
        return GdkPixbuf.Pixbuf.new_from_file(str(path))
    except (GLib.Error, OSError):
        return None


def fit_pixbuf(source, max_w, max_h):
    """Scale a pixbuf into a box while preserving its aspect ratio."""
    if source is None or max_w < 2 or max_h < 2:
        return None
    width, height = source.get_width(), source.get_height()
    if width <= 0 or height <= 0:
        return None
    scale = min(max_w / width, max_h / height)
    target_w = max(1, int(round(width * scale)))
    target_h = max(1, int(round(height * scale)))
    if (target_w, target_h) == (width, height):
        return source
    return source.scale_simple(target_w, target_h, GdkPixbuf.InterpType.BILINEAR)


def local_time(stamp):
    if not stamp:
        return "—"
    value = datetime.fromisoformat(stamp).astimezone()
    return value.strftime("%d %b  ") + clock12(value, seconds=True)


class EncounterScreens:
    def session(self, sid):
        rows = self.store.rows("SELECT * FROM sessions WHERE id=?", (sid,))
        if not rows:
            raise ValueError("Encounter unavailable.")
        return rows[0]

    def measure_states(self, sid):
        events = self.store.events(sid)
        ctx = self.session(sid)
        states = {}
        for key in TESTS:
            recent = next(
                (e for e in reversed(events) if e["data"].get("test") == key), None
            )
            if recent:
                d = recent["data"]
                states[key] = (
                    {"state": "Skipped"}
                    if d.get("skipped")
                    else dict(
                        state="Recorded",
                        value=d.get("value"),
                        unit=TESTS[key][1],
                        source=d.get("source"),
                        quality=d.get("quality"),
                        captured_at=recent["at"],
                        event_id=recent["id"],
                    )
                )
            elif key in GATES and (
                key == "bp" or not self.config.get("approved", {}).get(key)
            ):
                # Weight and height are also gated by the station's own state.
                # Naming that state keeps an uncalibrated platform from looking
                # like a broken link on the checklist.
                reason = GATES[key]
                if key in ("weight", "height"):
                    station = self.worker.live.get("station") or {}
                    if station.get("online"):
                        measure = station.get(key) or {}
                        status = measure.get("device_status") or measure.get("status")
                        reason = STATION_STATES.get(status, reason)
                    elif self.worker.connected:
                        reason = "Weight and height station offline"
                states[key] = dict(state="Unavailable", reason=reason)
            elif key == "temp" and not self.hw.ir:
                states[key] = dict(
                    state="Unavailable", reason="Body-temperature sensor unavailable"
                )
            elif key != "temp" and (
                not self.worker.connected
                or (self.worker.live.get("session") or {}).get("session_id")
                != ctx["id"]
            ):
                states[key] = dict(
                    state="Unavailable",
                    reason="Main unit offline or session awaiting confirmation",
                )
            else:
                states[key] = dict(state="Not started")
        return states

    def page_encounter(self, sid):
        ctx = self.session(sid)
        if ctx["phase"] != "active":
            return self.show("history", sid)
        draft = json.loads(ctx["draft"])
        title = "Local encounter draft" if draft.get("provisional") else "Encounter"
        self.heading(
            "Measurement checklist",
            self.t(title) + "    ·    " + local_time(ctx["started"]),
        )
        states = self.measure_states(sid)
        grid = Gtk.Grid(column_spacing=10, row_spacing=6, column_homogeneous=True)
        self.content.add(grid)
        for index, (key, desc) in enumerate(TESTS.items()):
            s = states[key]
            name = self.t(desc[0]) + "    ·    " + self.t(s["state"])
            if s.get("value") is not None:
                name += "  " + (
                    measurement_text(key, s["value"], s["unit"])
                    if key == "temp"
                    else f"{s['value']:g} {s['unit']}"
                )
            grid.attach(
                self.button(
                    name,
                    lambda k=key: self.go("guide", (sid, k)),
                    icon="activity" if key == "ecg" else key,
                ),
                index % 2,
                index // 2,
                1,
                1,
            )
        tools = box(spacing=6)
        self.content.add(tools)
        for name, screen in (
            ("Notes", "notes"),
            ("Images & Documents", "documents"),
            ("Conversation", "audio"),
            ("AI-Assisted Summary", "ai"),
        ):
            tools.pack_start(
                self.button(name, lambda dest=screen: self.go(dest, sid)), True, True, 0
            )
        self.action("Review encounter", lambda: self.begin_review(sid), True)
        self.delete_action(sid)

    def delete_action(self, sid):
        def confirm():
            self.confirm(
                "Delete encounter?",
                "Delete this visit and its unsent captures? The patient and other visits will stay in Patient Records.",
                [("Cancel", lambda: None), ("Delete encounter", discard)],
            )

        def discard():
            if self.audio.session == sid:
                self.audio.stop()

            def remove():
                self.store.discard(sid)
                self.worker.refresh()
                self.tone("removed")
                self.home()

            def finish():
                if self.audio.session == sid and self.audio.flushing:
                    return True
                self.act(remove)
                return False

            if finish():
                GLib.timeout_add(100, finish)

        css_class(self.action("Delete encounter", confirm), "destructive")

    def begin_review(self, sid):
        if self.audio.state in ("recording", "paused"):
            self.confirm(
                "End Encounter",
                "Stop recording and review this visit?",
                [
                    ("Keep working", lambda: None),
                    ("Review encounter", lambda: self.stop_review(sid)),
                ],
            )
        else:
            self.go("review", sid)

    def stop_review(self, sid):
        self.audio.stop()
        self.go("review", sid)

    def page_guide(self, arg):
        sid, key = arg
        ctx = self.session(sid)
        desc = TESTS[key]
        self.heading(desc[0])
        row = box(spacing=18)
        self.content.add(row)
        row.add(diagram(key))
        detail = box(True, 5)
        row.pack_start(detail, True, True, 0)
        detail.add(label(self.t(desc[3]), "subtitle"))
        detail.add(label(desc[2] + "    ·    " + display_unit(key, desc[1]), "small"))
        state = label("", "muted")
        result = label("—", "value")
        detail.add(state)
        detail.add(result)
        wave = css_class(Gtk.DrawingArea(), "instrument")
        wave.set_size_request(-1, 60)
        self.content.add(wave)
        graph = [None]

        def draw(widget, cr):
            data = graph[0] or {}
            pts = data.get("samples", [])
            if len(pts) < 2:
                return False
            lo, hi = min(v for _, v in pts), max(v for _, v in pts)
            span = max(1, pts[-1][0] - pts[0][0])
            Gdk.cairo_set_source_rgba(cr, widget.get_style_context().get_color(widget.get_state_flags()))
            cr.set_line_width(2)
            previous = None
            for t, v in pts:
                x = (t - pts[0][0]) / span * (widget.get_allocated_width() - 4) + 2
                y = (1 - (v - lo) / max(hi - lo, 0.001)) * (
                    widget.get_allocated_height() - 6
                ) + 3
                if previous is None or t < previous or t - previous > 250:
                    cr.move_to(x, y)
                else:
                    cr.line_to(x, y)
                previous = t
            cr.stroke()
            return False

        wave.connect("draw", draw)
        guide = Guide(key, self.config.get("approved", {}), self.store.now)

        # The IR thermometer reads whatever sits in front of it, so the aiming
        # laser follows this screen. It is released by App.show() on any exit.
        aim = self.hw.aim if key == "temp" else None
        if aim is not None:
            if aim.on():
                detail.add(
                    label(self.t("Aim light on · keep the beam away from eyes"), "small")
                )
            else:
                detail.add(label(self.t("Aim light unavailable"), "small"))

        def save():
            refresh(auto=False)
            if not recorded["done"]:
                if not guide.latest:
                    raise ValueError("Wait for a fresh stable reading.")
                record()
            self.tone("saved")
            self.show("encounter", sid)

        recorded = {"at": None, "done": False, "text": ""}

        def record():
            latest = guide.latest
            if not latest:
                raise ValueError("Wait for a fresh stable reading.")
            if recorded["done"] or not unrecorded_reading(latest, recorded["at"]):
                raise ValueError("This reading is already recorded.")
            d = dict(latest)
            clock_ms = d.pop("clock_ms", None)
            d.update(text=desc[0], record_type="measurement")
            kind = "input"
            if key == "temp":
                kind = "temperature"
                d["object_c"] = d["value"]
            self.store.event(
                sid,
                kind,
                d,
                d["captured_at"],
                tab_clock=key == "temp",
                clock_ms=clock_ms,
            )
            recorded["at"] = latest["captured_at"]
            recorded["done"] = True
            recorded["text"] = measurement_text(key, latest["value"], desc[1])

        def auto_record():
            """Store the first stable reading once and keep the guide open.

            `Guide.latest` changes on every refresh, so a latch records one
            reading per page or retake instead of one per tick. The operator
            can finish with Save Reading or arm another capture with Retake.
            """
            if recorded["done"]:
                return False
            if not unrecorded_reading(guide.latest, recorded["at"]):
                return False
            record()
            self.tone("saved")
            self.notice("Reading recorded automatically · Save Reading to finish")
            return True

        def retake():
            guide.reset()
            recorded["at"], recorded["done"], recorded["text"] = None, False, ""

        def skip():
            self.store.event(
                sid,
                "input",
                dict(
                    test=key,
                    skipped=True,
                    quality="Skipped",
                    record_type="measurement",
                    text=desc[0],
                ),
            )
            self.show("encounter", sid)

        save_button = self.action("Save Reading", save, True, False)
        retake_button = self.action("Retake", retake)
        self.action("Skip measurement", skip)

        def refresh(auto=True):
            status, data = guide.sample(
                ctx,
                self.worker.live,
                self.worker.connected,
                self.hw.ir,
                self.worker.seen,
            )
            if aim is not None and not self.hw.ir:
                aim.off()
            state.set_text(self.t(status))
            if data:
                result.set_text(measurement_text(key, data["value"], desc[1]))
            else:
                result.set_text(recorded["text"] or "—")
            save_button.set_sensitive(bool(guide.latest) or recorded["done"])
            retake_button.set_sensitive(bool(data) or recorded["done"])
            graph[0] = (data or {}).get("waveform")
            wave.set_visible(bool(graph[0]))
            wave.queue_draw()
            if auto:
                auto_record()

        self.page_update = refresh

    def page_notes(self, sid):
        self.heading("Notes")
        draft = json.loads(self.session(sid)["draft"])
        field = self.field(
            "Enter note",
            draft.get("note", ""),
            lambda text: self.store.draft(sid, note=text),
            limit=1200,
        )

        def save():
            value = field.get_text().strip()
            if not value:
                raise ValueError("Enter a note first.")
            self.store.event(sid, "note", dict(text=value, quality="Operator entered"))
            self.store.draft(sid, note="")
            self.tone("saved")
            self.show("encounter", sid)

        self.action("Save note", save, True)
        for event in self.store.events(sid):
            if event["kind"] == "note":
                self.text(
                    local_time(event["at"]) + "   " + event["data"]["text"], "muted"
                )

    def page_documents(self, sid):
        self.heading("Images & Documents")
        draft = json.loads(self.session(sid)["draft"])
        self.select(
            "Category",
            CATEGORIES,
            draft.get("category", CATEGORIES[0]),
            lambda v: self.store.draft(sid, category=v),
        )
        self.field(
            "Optional label",
            draft.get("caption", ""),
            lambda v: self.store.draft(sid, caption=v),
            limit=200,
        )
        images = [e for e in self.store.events(sid) if e["kind"] == "image"]
        if not images:
            self.text("No images yet", "muted")
        for e in images:
            row = box()
            if e["file"]:
                row.add(picture(e["file"], width=100, height=70))
            row.add(
                label(
                    local_time(e["at"])
                    + "   "
                    + self.t(e["data"]["category"])
                    + "   "
                    + e["data"].get("caption", "")
                )
            )
            self.content.add(row)
        self.action("Take Photo", lambda: self.open_camera(sid), True)

    # -- camera permission (platform access, separate from subject consent) ----
    def camera_permission_state(self):
        """Return granted/denied/required from the persisted platform permission.

        This is the app's camera access permission for the device; the
        per-subject permission to photograph is a separate checkbox on the
        camera screen. Reading this state never requests permission.
        """
        return camera_policy_state(
            self.config.get("camera_permission"),
            self.store.get("camera_permission", {}),
        )

    def request_camera_permission(self):
        """Run the platform permission request only after an explicit operator action."""
        status = camera_policy_result(self.config.get("camera_permission"))
        self.store.put("camera_permission", {"status": status})
        return status

    def open_camera(self, owner):
        """Open the camera, or the permission page when access is not yet granted."""
        if self.camera_permission_state() == "granted":
            self.go("camera", owner)
        else:
            self.go("camera-permission", owner)

    def page_camera_permission(self, owner):
        state = self.camera_permission_state()
        if state == "granted":
            def redirect():
                if self.screen == "camera-permission" and self.arg == owner:
                    self.show("camera", owner)
                return False

            GLib.idle_add(redirect)
            return
        self.top_state.set_text(self.t("Camera Permission"))
        page = css_class(box(spacing=26), "permission-page")
        page.set_hexpand(True)
        page.set_vexpand(True)
        page.set_valign(Gtk.Align.FILL)
        self.content.pack_start(page, True, True, 0)

        art_wrap = box(True)
        art_wrap.set_valign(Gtk.Align.CENTER)
        art_wrap.set_size_request(336, -1)
        art_wrap.pack_start(permission_art(), True, True, 0)
        page.pack_start(art_wrap, False, False, 0)

        right = box(True, 12)
        right.set_valign(Gtk.Align.CENTER)
        right.set_hexpand(True)
        page.pack_start(right, True, True, 0)
        right.pack_start(
            label(self.t("Camera Permission"), "permission-title", False),
            False,
            False,
            0,
        )
        teal = "#37c2b5" if getattr(self, "dark", False) else "#08766d"
        actions = box(True, 10)
        actions.set_hexpand(True)

        def recheck():
            status = self.request_camera_permission()
            if status == "granted":
                self.show("camera", owner)
            else:
                self.show("camera-permission", owner)
                self.tone("error")
                self.notice(
                    "Camera access is still turned off. Allow it in device settings first."
                )

        if state == "denied":
            right.pack_start(
                label(
                    self.t("Camera access is turned off for AMAR."),
                    "permission-lead",
                ),
                False,
                False,
                0,
            )
            card = css_class(box(True, 6), "permission-denied-card")
            right.pack_start(card, False, False, 0)
            card.add(
                label(
                    self.t("Camera access is disabled for this device."),
                    "permission-denied-title",
                    False,
                )
            )
            for step in (
                "Open the device settings for AMAR.",
                "Allow camera access for this kiosk.",
                "Return here and tap Try Again.",
            ):
                row = box(spacing=8)
                row.pack_start(
                    label("•", "permission-denied-title", False), False, False, 0
                )
                row.pack_start(label(self.t(step)), True, True, 0)
                card.add(row)
            right.pack_start(
                label(
                    self.t(
                        "Photo consent for the person or document is asked separately on the camera screen."
                    ),
                    "small",
                ),
                False,
                False,
                0,
            )
            primary = self.button("Try Again", recheck, True, icon="sync")
            css_class(primary, "permission-primary")
            primary.set_size_request(-1, 52)
            primary.set_hexpand(True)
            actions.add(primary)
        else:
            right.pack_start(
                label(
                    self.t(
                        "Allow camera access to capture the person’s photo and required documents for registration."
                    ),
                    "permission-lead",
                ),
                False,
                False,
                0,
            )
            card = css_class(box(True, 2), "permission-card")
            right.pack_start(card, False, False, 0)
            for icon, text in (
                ("camera", "Take a clear photo of the person"),
                ("file-text", "Capture supporting documents (if required)"),
                (
                    "shield-check",
                    "Images are linked to this registration and kept secure",
                ),
            ):
                row = css_class(box(spacing=12), "permission-row")
                badge = css_class(box(), "permission-icon-badge")
                badge.set_valign(Gtk.Align.CENTER)
                badge.pack_start(icon_image(icon, 20, teal), True, True, 0)
                row.pack_start(badge, False, False, 0)
                row.pack_start(label(self.t(text)), True, True, 0)
                card.add(row)
            allow = self.button(
                "Allow Camera Access", recheck, True, icon="camera"
            )
            css_class(allow, "permission-primary")
            allow.set_size_request(-1, 52)
            allow.set_hexpand(True)
            actions.add(allow)
        not_now = self.button("Not Now", self.back)
        css_class(not_now, "permission-secondary")
        not_now.set_size_request(-1, 48)
        not_now.set_hexpand(True)
        actions.add(not_now)
        right.pack_start(actions, False, False, 0)

    def page_camera(self, owner):
        if self.camera_permission_state() != "granted":
            def required():
                if self.screen == "camera" and self.arg == owner:
                    self.show("camera-permission", owner)
                return False

            GLib.idle_add(required)
            return

        # A rebuilt camera screen must not inherit a running feed or lamp.
        self.camera.stop()
        if hasattr(self.camera, "lamp_off"):
            self.camera.lamp_off()
        self.camera.preview_error = ""
        self.camera_owner = owner
        portrait_owner = owner == "portrait" or (
            isinstance(owner, str) and owner.startswith("portrait-edit:")
        )
        self.top_state.set_text(
            self.t("Patient photo" if portrait_owner else "Images & Documents")
        )
        document = not portrait_owner

        # Dark full-bleed stage; the preview viewport sits above the control bar.
        stage = box(True, 0)
        css_class(stage, "camera-stage")
        stage.set_hexpand(True)
        stage.set_vexpand(True)
        stage.set_size_request(-1, 400)
        self.content.pack_start(stage, True, True, 0)
        viewport = Gtk.Overlay()
        css_class(viewport, "camera-canvas")
        viewport.set_hexpand(True)
        viewport.set_vexpand(True)
        stage.pack_start(viewport, True, True, 0)

        canvas = css_class(box(), "camera-canvas")
        canvas.set_hexpand(True)
        canvas.set_vexpand(True)
        preview_image = Gtk.Image()
        preview_image.set_halign(Gtk.Align.CENTER)
        preview_image.set_valign(Gtk.Align.CENTER)
        canvas.pack_start(preview_image, True, True, 0)
        viewport.add(canvas)

        def pass_through(widget):
            try:
                viewport.set_overlay_pass_through(widget, True)
            except (AttributeError, TypeError):
                widget.set_can_focus(False)

        state = {"name": "", "rect": None}
        stage_size = [(0, 0)]
        grid_on = [False]

        # Grid overlay: visual only, never alters the captured still.
        def draw_grid(widget, cr):
            if state["name"] != "live" or not grid_on[0]:
                return False
            rect = state.get("rect")
            if not rect:
                return False
            x, y, width, height = rect
            cr.set_source_rgba(1, 1, 1, 0.40)
            cr.set_line_width(1)
            for index in (1, 2):
                gx = x + width * index / 3.0
                cr.move_to(gx, y)
                cr.line_to(gx, y + height)
                gy = y + height * index / 3.0
                cr.move_to(x, gy)
                cr.line_to(x + width, gy)
            cr.stroke()
            return False

        grid_layer = Gtk.DrawingArea()
        grid_layer.set_hexpand(True)
        grid_layer.set_vexpand(True)
        grid_layer.set_halign(Gtk.Align.FILL)
        grid_layer.set_valign(Gtk.Align.FILL)
        grid_layer.connect("draw", draw_grid)
        viewport.add_overlay(grid_layer)
        pass_through(grid_layer)

        # Centred face/document positioning guide.
        def draw_guide(widget, cr):
            if state["name"] != "live":
                return False
            w, h = widget.get_allocated_width(), widget.get_allocated_height()
            if w < 20 or h < 20:
                return False
            top_margin = 58.0
            available = max(100.0, h - top_margin - 14.0)
            cx = w / 2.0
            cy = top_margin + available / 2.0
            half_h = min(150.0, max(80.0, available / 2.0 - 4.0))
            half_w = min(168.0, half_h * 1.12)
            x0, x1 = cx - half_w, cx + half_w
            y0, y1 = cy - half_h, cy + half_h
            cr.set_line_cap(1)
            cr.set_line_width(9)
            cr.set_source_rgba(0, 0, 0, 0.28)
            bracket_corners(cr, x0, y0, x1, y1, 42, 26)
            cr.stroke()
            cr.set_line_width(5)
            cr.set_source_rgba(1, 1, 1, 0.96)
            bracket_corners(cr, x0, y0, x1, y1, 42, 26)
            cr.stroke()
            return False

        guide_layer = Gtk.DrawingArea()
        guide_layer.set_hexpand(True)
        guide_layer.set_vexpand(True)
        guide_layer.set_halign(Gtk.Align.FILL)
        guide_layer.set_valign(Gtk.Align.FILL)
        guide_layer.connect("draw", draw_guide)
        viewport.add_overlay(guide_layer)
        pass_through(guide_layer)

        hint = css_class(box(spacing=8), "camera-hint")
        hint.set_halign(Gtk.Align.CENTER)
        hint.set_valign(Gtk.Align.START)
        hint.set_margin_top(10)
        hint.pack_start(icon_image("camera", 18, "#ffffff"), False, False, 0)
        hint_text = self.t(
            "Position the document inside the frame"
            if document
            else "Position the person's face inside the frame"
        )
        hint.pack_start(label(hint_text, None, False), False, False, 0)
        viewport.add_overlay(hint)
        pass_through(hint)

        # Right-side controls: Grid and Ratio. Flash appears only when a backend has a lamp.
        controls = box(True, 10)
        controls.set_halign(Gtk.Align.END)
        controls.set_valign(Gtk.Align.CENTER)
        controls.set_margin_end(14)
        viewport.add_overlay(controls)

        def make_control(icon, caption, sub=None, toggle=False, badge=None):
            widget = Gtk.ToggleButton() if toggle else Gtk.Button()
            css_class(widget, "camera-control")
            widget.get_accessible().set_name(self.t(caption))
            inner = box(True, 4)
            inner.set_halign(Gtk.Align.CENTER)
            if icon:
                image = icon_image(icon, 25, "#f3f8f7")
                image.set_halign(Gtk.Align.CENTER)
                inner.pack_start(image, False, False, 0)
            if badge:
                badge_label = label(badge, "ratio-badge", False)
                badge_label.set_halign(Gtk.Align.CENTER)
                inner.pack_start(badge_label, False, False, 0)
            title = label(self.t(caption), None, False)
            title.set_halign(Gtk.Align.CENTER)
            inner.pack_start(title, False, False, 0)
            sub_label = None
            if sub is not None:
                sub_label = label(self.t(sub), "camera-control-sub", False)
                sub_label.set_halign(Gtk.Align.CENTER)
                inner.pack_start(sub_label, False, False, 0)
            widget.add(inner)
            return widget, sub_label

        supports_lamp = bool(getattr(self.camera, "supports_lamp", False))
        flash_busy = [False]
        flash_button = None
        flash_sub = None
        toggle_flash = None
        if supports_lamp:
            def toggle_flash():
                if flash_busy[0] or not self.hw.local.get("camera"):
                    return
                want = not bool(getattr(self.camera, "lamp_on", False))
                flash_busy[0] = True
                flash_button.set_sensitive(False)

                def work():
                    failed = False
                    try:
                        self.camera.lamp(want)
                    except OSError:
                        failed = True

                    def done():
                        flash_busy[0] = False
                        if failed:
                            self.tone("error")
                            self.notice(
                                "Flash unavailable. Check the connection and retry."
                            )
                        refresh()
                        return False

                    GLib.idle_add(done)

                threading.Thread(target=work, daemon=True).start()

            flash_button, flash_sub = make_control(
                "zap", "Flash", "Off"
            )
            flash_button.connect(
                "clicked", lambda *_: (self.tone("tap"), self.act(toggle_flash))[1]
            )
            controls.add(flash_button)

        grid_button, grid_sub = make_control(
            "grid", "Grid", "Off", toggle=True
        )
        grid_button.set_tooltip_text(
            self.t("Grid overlay for framing. It is not saved in the photo.")
        )

        def grid_changed(widget):
            grid_on[0] = bool(widget.get_active())
            grid_sub.set_text(self.t("On" if grid_on[0] else "Off"))
            context = widget.get_style_context()
            if grid_on[0]:
                context.add_class("camera-control-on")
            else:
                context.remove_class("camera-control-on")
            grid_layer.queue_draw()

        grid_button.connect("toggled", grid_changed)
        controls.add(grid_button)

        ratios = tuple(getattr(self.camera, "ratios", ("4:3",)) or ("4:3",))
        ratio_button, _ = make_control(
            None, "Ratio", None, badge=ratios[0]
        )
        ratio_button.set_tooltip_text(
            self.t("Capture ratio") + ": " + ratios[0] + " · " + self.t("original kept")
        )

        def ratio_clicked():
            self.notice(
                "This camera captures "
                + ratios[0]
                + ". The original photo is kept uncropped."
            )

        ratio_button.connect(
            "clicked", lambda *_: (self.tone("tap"), self.act(ratio_clicked))[1]
        )
        controls.add(ratio_button)

        # State card: subject consent, loading, unavailable, disconnected, error.
        state_card = css_class(box(True, 10), "camera-state-card")
        state_card.set_halign(Gtk.Align.CENTER)
        state_card.set_valign(Gtk.Align.CENTER)
        state_card.set_size_request(480, -1)
        viewport.add_overlay(state_card)
        spinner_ref = [None]

        review_note = css_class(box(spacing=8), "camera-review-note")
        review_note.set_halign(Gtk.Align.CENTER)
        review_note.set_valign(Gtk.Align.START)
        review_note.set_margin_top(10)
        review_note.pack_start(icon_image("camera", 18, "#f3f8f7"), False, False, 0)
        review_note.pack_start(
            label(self.t("Review photo"), None, False), False, False, 0
        )
        viewport.add_overlay(review_note)
        pass_through(review_note)

        review_message = css_class(box(), "camera-review-message")
        review_message.set_halign(Gtk.Align.CENTER)
        review_message.set_valign(Gtk.Align.START)
        review_message.set_margin_top(58)
        review_message_label = label("", None)
        review_message_label.set_max_width_chars(56)
        review_message_label.set_justify(Gtk.Justification.CENTER)
        review_message.add(review_message_label)
        viewport.add_overlay(review_message)
        pass_through(review_message)

        # Bottom bar: Back + shutter while live; Retake + Use This Photo in review.
        bar = css_class(box(spacing=10), "camera-bar")
        bar.set_hexpand(True)
        stage.pack_end(bar, False, False, 0)

        def bar_button(caption, icon, primary=False, width=124):
            widget = Gtk.Button()
            if primary:
                css_class(widget, "camera-use")
            widget.get_accessible().set_name(self.t(caption))
            widget.set_size_request(width, 52 if primary else 50)
            inner = box(spacing=8)
            inner.set_halign(Gtk.Align.CENTER)
            inner.pack_start(
                icon_image(icon, 20, "#ffffff" if primary else "#f3f8f7"),
                False,
                False,
                0,
            )
            inner.pack_start(label(self.t(caption), None, False), False, False, 0)
            widget.add(inner)
            return widget

        back_btn = bar_button("Back", "back")
        back_btn.connect("clicked", lambda *_: (self.tone("tap"), self.back())[1])
        retake_btn = bar_button("Retake", "sync")
        use_btn = bar_button("Use This Photo", "check", True, width=196)
        shutter = Gtk.Button()
        css_class(shutter, "shutter")
        shutter.get_accessible().set_name(self.t("Take Photo"))
        shutter.set_tooltip_text(self.t("Take Photo"))
        shutter.set_valign(Gtk.Align.CENTER)
        core = css_class(box(), "shutter-core")
        core.set_halign(Gtk.Align.CENTER)
        core.set_valign(Gtk.Align.CENTER)
        shutter.add(core)
        bar.pack_start(back_btn, False, False, 0)
        bar.pack_start(retake_btn, False, False, 0)
        bar.pack_end(use_btn, False, False, 0)
        bar.pack_end(shutter, False, False, 0)

        consent_active = [bool(self.photo)]
        started = [False]
        capturing = [False]
        capture_failed = [False]
        preview_active = [False]
        ever_live = [False]
        last_raw = [None]
        preview_source = [None]
        preview_key = [None]
        review_source = [None]
        review_path = [None]
        review_key = [None]
        save_error = [""]
        view_error = [""]

        def hardware_ready():
            return bool(self.hw.local.get("camera"))

        def clear_preview():
            try:
                preview_image.clear()
            except AttributeError:
                preview_image.set_from_pixbuf(None)
            state["rect"] = None

        def start_preview(force=False):
            if not hardware_ready():
                return False
            if force:
                self.camera.stop()
                self.camera.preview_error = ""
            if preview_active[0] and not force:
                return True
            preview_active[0] = True
            self.camera.preview()
            return True

        def begin_camera():
            if not consent_active[0]:
                return
            started[0] = True
            preview_active[0] = False
            start_preview()
            refresh()

        def snap():
            if (
                capturing[0]
                or not consent_active[0]
                or state_seen[0] != "live"
                or not hardware_ready()
                or not self.camera.frame
            ):
                return
            capturing[0] = True
            preview_active[0] = False
            self.camera.stop()
            generation = self.camera.generation
            capture_owner = owner
            refresh()

            def work():
                result = None
                try:
                    quality = (
                        92 if self.pref.get("quality", "High") == "High" else 80
                    )
                    result = self.camera.still(quality, generation)
                except (OSError, ValueError, TimeoutError):
                    result = None

                def deliver():
                    capturing[0] = False
                    if (
                        self.screen != "camera"
                        or self.arg != capture_owner
                        or self.camera.generation != generation
                        or not consent_active[0]
                    ):
                        if result:
                            Path(result["path"]).unlink(missing_ok=True)
                        return False
                    if result:
                        save_error[0] = ""
                        view_error[0] = ""
                        capture_failed[0] = False
                        self.photo = result
                        review_source[0] = None
                        review_path[0] = None
                        review_key[0] = None
                        self.tone("measure")
                    else:
                        capture_failed[0] = True
                        self.camera.preview_error = (
                            "Camera did not return a photo. Check the connection and retry."
                        )
                        self.tone("error")
                    refresh()
                    return False

                GLib.idle_add(deliver)

            threading.Thread(target=work, daemon=True).start()

        def retake():
            if capturing[0] or not self.photo:
                return
            Path(self.photo["path"]).unlink(missing_ok=True)
            self.photo = None
            save_error[0] = ""
            view_error[0] = ""
            review_source[0] = None
            review_path[0] = None
            review_key[0] = None
            last_raw[0] = None
            preview_source[0] = None
            preview_key[0] = None
            clear_preview()
            self.camera.preview_error = ""
            preview_active[0] = False
            if hardware_ready():
                start_preview()
            refresh()

        retake_btn.connect("clicked", lambda *_: (self.tone("tap"), self.act(retake))[1])

        def use_photo():
            if capturing[0] or not self.photo or not consent_active[0]:
                return
            photo = self.photo
            try:
                if owner == "portrait":
                    form = self.store.get("registration_form", {})
                    if not isinstance(form, dict):
                        form = {}
                    form["portrait"] = photo
                    self.store.put("registration_form", form)
                elif isinstance(owner, str) and owner.startswith("portrait-edit:"):
                    self.discard_edit_portrait()
                    self.edit_portrait = {
                        "key": owner[len("portrait-edit:") :],
                        "portrait": photo,
                    }
                else:
                    draft = json.loads(self.session(owner)["draft"])
                    data = dict(
                        category=draft.get("category", CATEGORIES[0]),
                        caption=draft.get("caption", ""),
                        quality="Original",
                        **self.store.file_meta(photo["path"], "image/jpeg"),
                    )
                    clock_for = getattr(self.camera, "clock_for", None)
                    self.store.event(
                        owner,
                        "image",
                        data,
                        photo["at"],
                        photo["path"],
                        photo["id"],
                        clock_ms=clock_for(photo["id"]) if clock_for else None,
                    )
            except Exception:
                logging.exception("Photo persistence failed")
                save_error[0] = (
                    "Could not save the photo. Check storage and try again."
                )
                self.tone("error")
                self.notice(save_error[0])
                refresh()
                return
            self.photo = None
            save_error[0] = ""
            self.tone("saved")
            self.back()

        use_btn.connect("clicked", lambda *_: (self.tone("tap"), self.act(use_photo))[1])
        shutter.connect("clicked", lambda *_: (self.tone("tap"), self.act(snap))[1])

        def state_now():
            if self.photo:
                return "review"
            if capturing[0]:
                return "capturing"
            if not hardware_ready():
                return "unavailable"
            if not started[0]:
                return "consent"
            if self.camera.preview_error:
                if ever_live[0] and not capture_failed[0]:
                    return "disconnected"
                return "error"
            if not self.camera.frame:
                return "loading"
            return "live"

        state_seen = [None]

        def rebuild_card(current):
            if spinner_ref[0] is not None:
                try:
                    spinner_ref[0].stop()
                except Exception:
                    pass
                spinner_ref[0] = None
            clear(state_card)
            if current == "consent":
                icon = icon_image(
                    "camera", 34, "#37c2b5" if getattr(self, "dark", False) else "#37c2b5"
                )
                icon.set_halign(Gtk.Align.CENTER)
                state_card.pack_start(icon, False, False, 0)
                title = label(
                    self.t("Permission to photograph"), "camera-state-title", False
                )
                title.set_halign(Gtk.Align.CENTER)
                state_card.pack_start(title, False, False, 0)
                text = label(
                    self.t(
                        "The original image stays linked to this patient. Capture is optional."
                    ),
                    "camera-state-text",
                )
                text.set_halign(Gtk.Align.CENTER)
                text.set_justify(Gtk.Justification.CENTER)
                text.set_max_width_chars(48)
                state_card.pack_start(text, False, False, 0)
                consent = Gtk.CheckButton(
                    label=self.t("Permission to photograph this person or document")
                )
                consent.set_active(consent_active[0])
                consent_label = consent.get_child()
                if isinstance(consent_label, Gtk.Label):
                    consent_label.set_line_wrap(True)
                    consent_label.set_max_width_chars(42)
                    consent_label.set_justify(Gtk.Justification.LEFT)
                open_btn = self.button(
                    "Open Camera", begin_camera, True, icon="camera"
                )
                css_class(open_btn, "camera-state-action")
                open_btn.set_halign(Gtk.Align.CENTER)
                open_btn.set_sensitive(consent_active[0])

                def toggled(widget):
                    consent_active[0] = bool(widget.get_active())
                    open_btn.set_sensitive(consent_active[0])

                consent.connect("toggled", toggled)
                state_card.pack_start(consent, False, False, 0)
                state_card.pack_start(open_btn, False, False, 0)
            elif current in ("loading", "capturing"):
                spinner = Gtk.Spinner()
                spinner.set_size_request(34, 34)
                spinner.set_halign(Gtk.Align.CENTER)
                spinner_ref[0] = spinner
                spinner.start()
                state_card.pack_start(spinner, False, False, 0)
                title = label(
                    self.t(
                        "Capturing photo…"
                        if current == "capturing"
                        else "Starting camera…"
                    ),
                    "camera-state-title",
                    False,
                )
                title.set_halign(Gtk.Align.CENTER)
                state_card.pack_start(title, False, False, 0)
                detail = label(
                    self.t(
                        "Hold still until the photo is ready."
                        if current == "capturing"
                        else "Waiting for the first frame."
                    ),
                    "camera-state-text",
                )
                detail.set_halign(Gtk.Align.CENTER)
                state_card.pack_start(detail, False, False, 0)
            elif current in ("unavailable", "disconnected", "error"):
                icon = icon_image("camera", 34, "#aebdbc")
                icon.set_halign(Gtk.Align.CENTER)
                state_card.pack_start(icon, False, False, 0)
                if current == "unavailable":
                    title_text = "Camera not detected"
                    body_text = (
                        "Connect the camera module or check Tab Hardware, then try again."
                    )
                elif current == "disconnected":
                    title_text = "Camera disconnected"
                    body_text = (
                        "The camera stopped responding. Check the connection and retry."
                    )
                elif capture_failed[0]:
                    title_text = "Photo not captured"
                    body_text = self.camera.preview_error or (
                        "Camera unavailable. Check the connection and retry."
                    )
                else:
                    title_text = "Camera unavailable"
                    body_text = self.camera.preview_error or (
                        "Camera unavailable. Check the connection and retry."
                    )
                title = label(self.t(title_text), "camera-state-title", False)
                title.set_halign(Gtk.Align.CENTER)
                state_card.pack_start(title, False, False, 0)
                body = label(self.t(body_text), "camera-state-text")
                body.set_halign(Gtk.Align.CENTER)
                body.set_justify(Gtk.Justification.CENTER)
                body.set_max_width_chars(48)
                state_card.pack_start(body, False, False, 0)
                actions = box(spacing=10)
                actions.set_halign(Gtk.Align.CENTER)

                def retry_action():
                    if current == "unavailable":
                        # Let the poll loop re-run detection; no concurrent probe.
                        self.hw.probe_signal.set()
                        return
                    capture_failed[0] = False
                    self.camera.preview_error = ""
                    preview_active[0] = False
                    start_preview(force=True)
                    refresh()

                retry_btn = self.button(
                    "Retry", retry_action, True, icon="sync"
                )
                css_class(retry_btn, "camera-state-action")
                actions.add(retry_btn)
                hardware_btn = self.button(
                    "Tab Hardware", lambda: self.go("hardware")
                )
                css_class(hardware_btn, "camera-state-secondary")
                actions.add(hardware_btn)
                state_card.pack_start(actions, False, False, 0)
            state_card.show_all()

        def apply_chrome(current):
            hint.set_visible(current == "live")
            controls.set_visible(current == "live")
            grid_layer.set_visible(current == "live")
            guide_layer.set_visible(current == "live")
            state_card.set_visible(
                current
                in ("consent", "loading", "capturing", "unavailable", "disconnected", "error")
            )
            review_note.set_visible(current == "review")
            review_problem = save_error[0] or view_error[0]
            review_message.set_visible(current == "review" and bool(review_problem))
            if review_problem:
                problem_text = self.t(review_problem)
                if review_message_label.get_text() != problem_text:
                    review_message_label.set_text(problem_text)
            back_btn.set_visible(current != "review")
            retake_btn.set_visible(current == "review")
            use_btn.set_visible(current == "review")
            use_btn.set_sensitive(current == "review" and not view_error[0])
            shutter.set_visible(current == "live")
            shutter.set_sensitive(
                current == "live"
                and bool(self.camera.frame)
                and not capturing[0]
            )
            grid_button.set_sensitive(current == "live")
            ratio_button.set_sensitive(current == "live")
            if supports_lamp and flash_button is not None:
                on = bool(getattr(self.camera, "lamp_on", False))
                if flash_sub is not None:
                    flash_text = self.t("On" if on else "Off")
                    if flash_sub.get_text() != flash_text:
                        flash_sub.set_text(flash_text)
                context = flash_button.get_style_context()
                if on:
                    context.add_class("camera-control-on")
                else:
                    context.remove_class("camera-control-on")
                if not flash_busy[0]:
                    flash_button.set_sensitive(current == "live")

        def refresh():
            if self.screen != "camera" or self.arg != owner:
                return
            ready = hardware_ready()
            if (
                started[0]
                and ready
                and not self.photo
                and not capturing[0]
                and not preview_active[0]
                and not self.camera.preview_error
            ):
                start_preview()
            current = state_now()
            if current != state_seen[0]:
                if current in ("unavailable", "disconnected", "error") and preview_active[0]:
                    self.camera.stop()
                    preview_active[0] = False
                    if hasattr(self.camera, "lamp_off"):
                        self.camera.lamp_off()
                state_seen[0] = current
                state["name"] = current
                rebuild_card(current)
                grid_layer.queue_draw()
                guide_layer.queue_draw()
            if current == "live":
                ever_live[0] = True
            apply_chrome(current)

            sw, sh = stage_size[0]
            if sw < 10 or sh < 10:
                sw, sh = 1024, 500
            if current == "live":
                raw = self.camera.frame
                if raw is not None and (
                    raw is not last_raw[0] or preview_key[0] != (sw, sh)
                ):
                    if raw is not last_raw[0]:
                        preview_source[0] = decode_image(raw=raw)
                        last_raw[0] = raw
                    pixbuf = preview_source[0]
                    if pixbuf is not None:
                        fitted = fit_pixbuf(pixbuf, sw, sh)
                        if fitted is not None:
                            preview_image.set_from_pixbuf(fitted)
                            fw, fh = fitted.get_width(), fitted.get_height()
                            state["rect"] = (
                                max(0, (sw - fw) // 2),
                                max(0, (sh - fh) // 2),
                                fw,
                                fh,
                            )
                            preview_key[0] = (sw, sh)
                            grid_layer.queue_draw()
                            guide_layer.queue_draw()
                elif raw is None:
                    last_raw[0] = None
                    preview_source[0] = None
                    preview_key[0] = None
                    clear_preview()
            elif current == "review" and self.photo:
                path = self.photo["path"]
                if review_path[0] != path:
                    review_path[0] = path
                    review_source[0] = decode_image(path=path)
                    review_key[0] = None
                    if review_source[0] is None:
                        clear_preview()
                    view_error[0] = (
                        ""
                        if review_source[0] is not None
                        else "Photo could not be displayed. Retake the photo."
                    )
                if review_source[0] is not None and review_key[0] != (sw, sh):
                    fitted = fit_pixbuf(review_source[0], sw, sh)
                    if fitted is not None:
                        preview_image.set_from_pixbuf(fitted)
                        review_key[0] = (sw, sh)
            else:
                if last_raw[0] is not None or preview_source[0] is not None:
                    last_raw[0] = None
                    preview_source[0] = None
                    preview_key[0] = None
                    clear_preview()

        def stage_allocated(_widget, alloc):
            stage_size[0] = (alloc.width, alloc.height)
            if state["name"] == "live" and preview_source[0] is not None:
                preview_key[0] = None
            if state["name"] == "review":
                review_key[0] = None
            return False

        viewport.connect("size-allocate", stage_allocated)

        def heartbeat():
            if (
                self.screen != "camera"
                or self.arg != owner
                or self.page_update is not refresh
            ):
                return False
            refresh()
            return True

        self.page_update = refresh
        refresh()
        GLib.timeout_add(80, heartbeat)

    def toggle_audio(self):
        if self.audio.state == "recording":
            self.audio.stop(pause=True)
        else:
            ctx = self.store.current()
            if ctx:
                d = json.loads(ctx["draft"])
                self.act(
                    lambda: self.audio.start(
                        ctx,
                        d.get("language", self.pref.get("audio_language", "en")),
                        d.get("consent", False),
                    )
                )

    def remote_events(self, sid):
        return self.store.results(sid)

    def page_audio(self, sid):
        self.heading("Conversation")
        ctx = self.session(sid)
        d = json.loads(ctx["draft"])
        consent = Gtk.CheckButton(label=self.t("Consent to record this conversation"))
        consent.set_active(d.get("consent", False))

        def consent_change(w):
            self.store.draft(sid, consent=w.get_active())
            if not w.get_active():
                self.audio.stop()

        consent.connect("toggled", consent_change)
        self.content.add(consent)
        self.select(
            "Language",
            {"en": "English", "bn": "বাংলা", "hi": "हिन्दी"},
            d.get("language", self.pref.get("audio_language", "en")),
            lambda v: self.store.draft(sid, language=v),
        )

        starting = [False]

        def record():
            if starting[0]:
                return
            current = self.session(sid)
            draft = json.loads(current["draft"])
            starting[0] = True
            self.tone("record_start")

            def begin():
                starting[0] = False
                self.act(
                    lambda: self.audio.start(
                        current,
                        draft.get(
                            "language", self.pref.get("audio_language", "en")
                        ),
                        draft.get("consent"),
                    )
                )
                return False

            GLib.timeout_add(250, begin)

        start = self.action("Start Recording", record, True, False)
        status = self.text("", "muted")
        self.text("Transcript", "subtitle")
        transcripts = [
            e
            for e in self.store.events(sid) + self.remote_events(sid)
            if e["kind"] == "transcript"
        ]
        if not transcripts:
            self.text("No transcript yet", "muted")
        for e in transcripts:
            self.transcript(e, sid)

        def refresh():
            enabled = bool(self.hw.local.get("mic"))
            start.set_sensitive(
                enabled
                and consent.get_active()
                and not self.audio.flushing
                and self.audio.state == "off"
                and not starting[0]
            )
            events = [e for e in self.store.events(sid) if e["kind"] == "audio"]
            status.set_text(
                (self.t("Ready" if enabled else "Microphone unavailable"))
                + (
                    f"   ·   {sum(e['data'].get('duration_s', 0) for e in events):.1f} s   ·   "
                    + self.t("Pending")
                    if events
                    else ""
                )
            )

        self.page_update = refresh

    def transcript(self, e, sid):
        d = e["data"]
        self.text(
            str(d.get("language", "—"))
            + "    "
            + str(d.get("model_version") or d.get("transcription_model") or "")
        )
        for i, seg in enumerate(d.get("segments", [])):
            self.text(
                f"{seg.get('start_ms', 0) / 1000:g}s – {seg.get('end_ms', 0) / 1000:g}s   "
                + str(seg.get("speaker_id") or "Speaker ?")
                + "    "
                + str(seg.get("text", ""))
                + "   "
                + str(seg.get("quality", "")),
                "muted",
            )
        if self.screen == "audio" and d.get("segments"):
            self.content.add(
                self.button("Review transcript", lambda: self.go("correct", (sid, e)))
            )

    def page_correct(self, arg):
        sid, e = arg
        self.heading("Transcript")
        d = e["data"]
        segments = [dict(s) for s in d.get("segments", [])]
        for seg in segments:
            self.field(
                str(seg.get("speaker_id") or "Speaker ?"),
                seg.get("text", ""),
                lambda v, s=seg: s.update(text=v),
                limit=350,
            )

        def save():
            data = {
                k: d[k]
                for k in (
                    "language",
                    "model_version",
                    "transcription_model",
                    "diarization_model",
                )
                if d.get(k)
            }
            data.update(
                segments=segments,
                quality="Operator reviewed",
                revises_event_id=e.get("id") or e.get("submission_id"),
            )
            self.store.event(sid, "transcript", data)
            self.tone("saved")
            self.show("audio", sid)

        self.action("Save note", save, True)

    def page_ai(self, sid):
        self.heading("AI-Assisted Summary")
        self.text(
            "AI-generated information for review only — not a diagnosis or prescription.",
            "subtitle",
        )
        records = self.remote_events(sid) + self.store.events(sid)
        outputs = [
            e
            for e in records
            if e["kind"] == "care"
            and e["data"].get("category")
            in ("ai_summary", "ai_suggestion", "ai_suggestions", "ai_observation")
        ]
        if not outputs:
            self.text("AI summary unavailable", "muted")
            self.text(
                "You can save this encounter. Offline model results appear here when provided by the main unit.",
                "small",
            )
        for e in outputs:
            d = e["data"]
            self.text(d.get("text", ""), "subtitle")
            self.text(
                " · ".join(
                    str(v)
                    for v in (
                        d.get("model"),
                        d.get("model_version"),
                        e.get("captured_at", e.get("at")),
                    )
                    if v
                ),
                "small",
            )
            for ref in d.get("source_refs", []):
                self.text(str(ref), "small")
            ctx = self.store.current()
            if ctx and ctx["id"] == sid and ctx["phase"] == "active":

                def reviewed(item=e):
                    self.store.event(
                        sid,
                        "note",
                        dict(
                            text="AI summary reviewed",
                            quality="Human reviewed",
                            source_ref=item.get("submission_id") or item.get("id"),
                            operator_id=None,
                        ),
                    )
                    self.notice("Review saved on this device.")
                    self.tone("saved")

                self.content.add(self.button("Mark Reviewed", reviewed))
        self.action("Review Sources", lambda: self.go("history", sid))

    def summary(self, sid, historical=False):
        ctx = self.session(sid)
        p = self.store.patient(ctx["patient"])
        self.text(p["name"] + "    ·    " + self.identity(p), "subtitle")
        self.text(local_time(ctx["started"]) + "    ·    " + sid, "small")
        events = self.store.events(sid)
        fixed = next((e for e in events if e["id"] == ctx["fixed"]), None)
        states = fixed["data"]["measurements"] if fixed else self.measure_states(sid)
        for key, state in states.items():
            text = self.t(TESTS[key][0]) + "   ·   " + self.t(state["state"])
            if state.get("value") is not None:
                text += (
                    "    "
                    + measurement_text(key, state["value"], state["unit"])
                    + f"    {state['source']}    {local_time(state['captured_at'])}    {state['quality']}"
                )
            elif state.get("reason"):
                text += "    " + self.t(state["reason"])
            self.text(text, "muted")
        for e in events + self.remote_events(sid):
            d = e["data"]
            kind = e["kind"]
            stamp = local_time(e.get("at") or e["captured_at"])
            if kind == "note":
                self.text(stamp + "   " + d.get("text", ""))
            elif kind == "image":
                if e.get("file"):
                    self.content.add(picture(e["file"], width=120, height=82))
                self.text(
                    stamp
                    + "   "
                    + self.t(d.get("category", "Image"))
                    + "   "
                    + d.get("caption", "")
                )
            elif kind == "audio":
                self.text(
                    stamp
                    + f"   {d.get('duration_s', 0):g} s   "
                    + d.get("language", "")
                    + "   "
                    + d.get("transcription_status", "")
                )
            elif kind == "transcript":
                self.transcript(e, sid)
            elif kind == "care":
                self.text(stamp + "   " + d.get("text", ""))
            elif historical and d.get("test"):
                if d.get("value") is None:
                    shown = self.t("Skipped")
                else:
                    shown = measurement_text(d["test"], d.get("value"), d.get("unit"))
                self.text(
                    stamp
                    + "    "
                    + self.t(TESTS[d["test"]][0])
                    + "    "
                    + shown,
                    "small",
                )
        draft = json.loads(ctx["draft"])
        if draft.get("note", "").strip() and not fixed:
            self.text(self.t("Notes") + "    " + draft["note"])

    def page_review(self, sid):
        self.heading("Review encounter")
        self.summary(sid)
        self.action("AI-Assisted Summary", lambda: self.go("ai", sid))

        def save():
            self.audio.stop()
            if self.audio.flushing:
                self.tone("warning")
                self.notice(
                    "Finishing the audio file. Save again when recording stops."
                )
                return
            draft = json.loads(self.session(sid)["draft"])
            if draft.get("note", "").strip():
                self.store.event(
                    sid,
                    "note",
                    dict(text=draft["note"].strip(), quality="Operator entered"),
                )
                self.store.draft(sid, note="")
            self.store.finalize(sid, self.measure_states(sid))
            self.tone("complete")
            self.stack.clear()
            self.show("saved", sid)

        self.action("Save Encounter", save, True)

    def delivery_label(self, sid):
        stage = self.store.delivery(sid)
        return self.t(
            {
                "uploaded": "Uploaded to cloud",
                "gateway": "Sent to gateway",
                "rejected": "Needs attention",
            }.get(stage, "Saved on device")
        )

    def page_saved(self, sid):
        self.heading("Saved on device")
        self.text("This fixed encounter is stored on this tab.", "muted")
        state = self.text("", "subtitle")
        details = self.text("", "muted")

        def release():
            self.store.release(sid)
            self.worker.refresh()
            self.tone("sent")

        send = self.action("Send to Gateway", release, True)
        self.action("Done", lambda: self.finish(sid))

        def again():
            def reopen():
                self.store.again(sid)
                self.show("encounter", sid)

            self.confirm(
                "Record Again",
                "Reopen this unsent review? Earlier captures stay in the encounter history.",
                [("Cancel", lambda: None), ("Record Again", reopen)],
            )

        again_button = self.action("Record Again", again)

        def refresh():
            stage = self.store.delivery(sid)
            ctx = self.session(sid)
            state.set_text(
                "\n".join(
                    self.t(k) + "    ·    " + self.t(v)
                    for k, v in (
                        ("Saved on device", "Confirmed"),
                        (
                            "Sent to gateway",
                            "Confirmed"
                            if stage in ("gateway", "uploaded")
                            else "Pending",
                        ),
                        (
                            "Uploaded to cloud",
                            "Confirmed" if stage == "uploaded" else "Pending",
                        ),
                    )
                )
            )
            details.set_text(
                self.t(
                    "Saved locally. Waiting for main-unit reconciliation."
                    if json.loads(ctx["draft"]).get("provisional")
                    else (
                        "Released for delivery. Reconnect to sync."
                        if ctx["released"]
                        else "Choose Send to Gateway when ready."
                    )
                )
            )
            send.set_sensitive(not ctx["released"])
            again_button.set_sensitive(not ctx["released"])

        self.page_update = refresh

    def page_history(self, sid):
        self.heading("Encounter history")
        self.summary(sid, True)
        self.text(self.delivery_label(sid), "subtitle")

    def page_queue(self, _):
        self.heading("Saved / Sync")
        rows = self.store.rows(
            "SELECT * FROM sessions WHERE fixed IS NOT NULL AND phase!='deleting' ORDER BY ended DESC"
        )
        if not rows:
            self.text("No encounters yet", "muted")
        for row in rows:
            p = self.store.patient(row["patient"])
            self.content.add(
                self.button(
                    p["name"]
                    + "    ·    "
                    + local_time(row["ended"])
                    + "    ·    "
                    + self.delivery_label(row["id"]),
                    lambda k=row["id"]: self.go("history", k),
                )
            )

        def release_all():
            self.store.release()
            self.worker.refresh()
            self.tone("sent")
            self.notice("Saved records released. Original captures stay on the tab.")

        self.action("Sync All Saved Data", release_all, True, bool(rows))
