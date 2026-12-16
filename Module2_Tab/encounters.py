"""Touchscreen encounter, acquisition, review, and delivery pages."""

from datetime import datetime
import json
from pathlib import Path
import threading

from widgets import (
    Gdk,
    Gtk,
    GLib,
    box,
    clear,
    css_class,
    label,
    picture,
    diagram,
)
from instruments import TESTS, GATES, STATION_STATES, Guide, display_unit, measurement_text, unrecorded_reading

CATEGORIES = [
    "Prescription",
    "Laboratory report",
    "X-ray or scan",
    "Other document",
    "Injury photograph",
]


def local_time(stamp):
    return (
        datetime.fromisoformat(stamp).astimezone().strftime("%d %b  %H:%M:%S")
        if stamp
        else "—"
    )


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
                name += f"  {s['value']:g} {s['unit']}"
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
        guide = Guide(key, self.config.get("approved", {}))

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
            d.update(text=desc[0], record_type="measurement")
            kind = "input"
            if key == "temp":
                kind = "temperature"
                d["object_c"] = d["value"]
            self.store.event(sid, kind, d, d["captured_at"])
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
        self.action("Take Photo", lambda: self.go("camera", sid), True)

    def page_camera(self, owner):
        self.camera_owner = owner
        self.heading("Patient photo" if owner == "portrait" else "Images & Documents")
        consent = Gtk.CheckButton(
            label=self.t("Permission to photograph this person or document")
        )
        consent_label = consent.get_child()
        if isinstance(consent_label, Gtk.Label):
            consent_label.set_line_wrap(True)
            consent_label.set_max_width_chars(46)
        self.content.add(consent)
        self.text(
            "The original image stays linked to this patient. Capture is optional.",
            "small",
        )
        image_box = box()
        self.content.add(image_box)
        info = self.text("No permission yet", "muted")
        taking = [False]

        def preview():
            if not consent.get_active():
                raise ValueError("Confirm permission before opening the camera.")
            if self.photo:
                Path(self.photo["path"]).unlink(missing_ok=True)
                self.photo = None
            self.camera.preview()

        def snap():
            if taking[0] or not consent.get_active() or not self.hw.local.get("camera") or not self.camera.frame:
                return
            taking[0] = True
            capture.set_sensitive(False)
            preview_b.set_sensitive(False)
            self.camera.stop()
            generation = self.camera.generation

            def save():
                result = None
                try:
                    result = self.camera.still(
                        92 if self.pref.get("quality", "High") == "High" else 80, generation
                    )
                except (OSError, ValueError, TimeoutError):
                    pass

                def deliver():
                    taking[0] = False
                    if (
                        self.screen != "camera"
                        or self.arg != owner
                        or self.camera.generation != generation
                        or not consent.get_active()
                    ):
                        if result:
                            Path(result["path"]).unlink(missing_ok=True)
                    elif result:
                        self.photo = result
                        self.tone("measure")
                        clear(image_box)
                        image_box.add(picture(result["path"], width=350, height=180))
                        image_box.show_all()
                    else:
                        self.camera.preview_error = "Camera unavailable. Check the connection and retry."
                        self.tone("error")
                        self.notice(
                            "Camera unavailable. Check the connection and retry."
                        )
                    return False

                GLib.idle_add(deliver)

            threading.Thread(target=save, daemon=True).start()

        def toggle_flash():
            if not consent.get_active() or not self.hw.local.get("camera"):
                return
            want = not self.camera.lamp_on
            flash.set_sensitive(False)

            def work():
                try:
                    self.camera.lamp(want)
                except OSError:
                    GLib.idle_add(failed)
                    return
                GLib.idle_add(done)

            def done():
                flash.set_label(self.t("Flash on" if want else "Flash off"))
                flash.set_sensitive(consent.get_active())
                return False

            def failed():
                self.tone("error")
                self.notice("Flash unavailable. Check the connection and retry.")
                flash.set_sensitive(True)
                return False

            threading.Thread(target=work, daemon=True).start()

        def use():
            if not self.photo or not consent.get_active():
                return
            photo = self.photo
            if owner == "portrait":
                form = self.store.get("registration_form", {})
                form["portrait"] = photo
                self.store.put("registration_form", form)
            else:
                draft = json.loads(self.session(owner)["draft"])
                data = dict(
                    category=draft.get("category", CATEGORIES[0]),
                    caption=draft.get("caption", ""),
                    quality="Original",
                    **self.store.file_meta(photo["path"], "image/jpeg"),
                )
                self.store.event(
                    owner, "image", data, photo["at"], photo["path"], photo["id"]
                )
            self.photo = None
            self.tone("saved")
            self.back()

        self.action("Skip Photo" if owner == "portrait" else "Cancel", self.back)
        use_b = self.action("Use Photo", use, True, False)
        capture = self.action("Take Photo", snap, False, False)
        preview_b = self.action("Preview", preview, False, False)
        flash = None
        if getattr(self.camera, "supports_lamp", False):
            flash = self.button("Flash off", toggle_flash)
            flash.set_sensitive(False)
            self.footer.pack_end(flash, False, False, 0)

        def changed(w):
            if not w.get_active():
                self.camera.stop()
                if self.photo:
                    Path(self.photo["path"]).unlink(missing_ok=True)
                    self.photo = None
                clear(image_box)
                if getattr(self.camera, "lamp_on", False):
                    self.camera.lamp_off()
                if flash is not None:
                    flash.set_label(self.t("Flash off"))
                    flash.set_sensitive(False)

        consent.connect("toggled", changed)
        last = [None]

        def refresh():
            ready = bool(self.hw.local.get("camera"))
            allowed = ready and consent.get_active()
            preview_b.set_sensitive(allowed and not taking[0])
            preview_b.set_label(self.t("Retake" if self.photo else "Preview"))
            capture.set_sensitive(
                bool(allowed and self.camera.frame and not self.photo and not taking[0])
            )
            use_b.set_sensitive(bool(self.photo and consent.get_active()))
            if flash is not None:
                flash.set_sensitive(bool(allowed and not taking[0]))
                flash.set_label(
                    self.t(
                        "Flash on" if getattr(self.camera, "lamp_on", False)
                        else "Flash off"
                    )
                )
            info.set_text(
                self.t(
                    "Camera unavailable"
                    if not ready
                    else (
                        "No permission yet"
                        if not consent.get_active()
                        else self.camera.preview_error or ("Ready" if self.camera.frame or self.photo else "Camera detected")
                    )
                )
            )
            raw = self.camera.frame
            if raw and raw is not last[0] and not self.photo:
                last[0] = raw
                clear(image_box)
                image_box.add(picture(raw=raw, width=350, height=180))
                image_box.show_all()
            elif last[0] and self.camera.preview_error and not self.photo:
                last[0] = None
                clear(image_box)

        self.page_update = refresh

    def toggle_audio(self):
        if self.audio.state == "recording":
            self.audio.stop(pause=True)
        else:
            ctx = self.store.current()
            if ctx:
                d = json.loads(ctx["draft"])
                self.audio.start(
                    ctx,
                    d.get("language", self.pref.get("audio_language", "en")),
                    d.get("consent", False),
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
