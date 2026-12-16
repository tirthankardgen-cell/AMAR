"""GTK 3 kiosk components, touch keyboard and placement diagrams."""

import ctypes
from functools import lru_cache
import math
from pathlib import Path
import os
from languages import LANGUAGES, KEYS, MARKS
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk as Gdk
from gi.repository import GdkPixbuf, GLib, Gtk, Pango


def css_class(widget, name):
    widget.get_style_context().add_class(name)
    return widget


def box(vertical=False, spacing=8):
    return Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL
        if vertical
        else Gtk.Orientation.HORIZONTAL,
        spacing=spacing,
    )


def label(text, style=None, wrap=True):
    w = Gtk.Label(label=str(text), xalign=0)
    w.set_line_wrap(wrap)
    w.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
    if style:
        css_class(w, style)
    return w


def single_line(style=None):
    w = label("", style, False)
    w.set_single_line_mode(True)
    w.set_ellipsize(Pango.EllipsizeMode.END)
    w.set_width_chars(1)
    return w


def clear(container):
    for child in container.get_children():
        child.destroy()


def palette(dark, large):
    bg, card, ink, muted, line, fill, soft, teal, teal_dark, header, header_line = (
        (
            "#161b1d",
            "#20282b",
            "#f2f8f7",
            "#aebdbc",
            "#39484a",
            "#2b3a3d",
            "#233033",
            "#37c2b5",
            "#0f8f84",
            "#151b1e",
            "#3b474b",
        )
        if dark
        else (
            "#f4f7f7",
            "#ffffff",
            "#202428",
            "#687078",
            "#dbe4e3",
            "#e8f4f2",
            "#eef5f4",
            "#08766d",
            "#05635b",
            "#202629",
            "#3c464a",
        )
    )
    return f"""
    * {{font-family:'Manrope','Manrope ExtraLight','Noto Sans','Noto Sans Bengali','Noto Sans Devanagari',Sans; font-size:{19 if large else 16}px;}}
    window, .page {{background:{bg}; color:{ink};}} label {{color:{ink};}}
    .app-header {{background:{header}; padding:0 14px; min-height:66px;}}
    .app-header label {{color:#f3f8f7;}}
    .app-header button {{background:transparent;border-color:{header_line};color:#f3f8f7;box-shadow:none;}}
    .brand {{font-family:'Manrope','Manrope ExtraLight',Sans;font-size:1.25em;font-weight:bold;letter-spacing:2px;color:#f3f8f7;}}
    .header-divider {{background:{header_line};min-width:1px;min-height:24px;margin:0 2px;}}
    .header-language {{background:transparent;border:1px solid {header_line};border-radius:10px;
      min-height:42px;padding:0 12px;}}
    .header-language:hover,.header-language:active,button.header-language:active {{background:#2b3337;}}
    .header-language label {{font-size:0.96em;font-weight:600;color:#f3f8f7;}}
    .status-item {{padding:0 2px;}}
    .status-label {{font-size:0.94em;font-weight:600;color:#f3f8f7;}}
    .status-dot {{font-size:0.82em;}}
    .status-ok {{color:#46cf8b;}} .status-wait {{color:#e2b45a;}} .status-off {{color:#8b979c;}}
    .header-settings {{background:transparent;border:1px solid {header_line};border-radius:10px;
      min-width:46px;min-height:44px;padding:0;}}
    .header-settings:hover,.header-settings:active {{background:#2b3337;}}
    popover {{background-color:{card};border:1px solid {line};border-radius:12px;padding:6px;}}
    popover scrolledwindow, popover viewport, popover list {{background:transparent;}}
    popover row {{min-height:44px;border-radius:8px;padding:0 12px;}}
    popover row:hover {{background-color:{fill};}}
    popover row.current {{background-color:{fill};}}
    popover row.current label {{color:{teal};font-weight:700;}}
    .splash-window,.splash-window scrolledwindow,.splash-window viewport {{background:#ffffff;}}
    .splash-window label {{color:#202428;}}
    .splash-status {{font-size:1.5em;font-weight:700;color:#202428;}}
    .splash-detail {{font-size:1.15em;color:#687078;}}
    .status {{font-weight:bold;}}
    .title {{font-family:'Manrope','Manrope ExtraLight','Noto Sans Bengali','Noto Sans Devanagari',Sans;font-size:{35 if large else 31}px;font-weight:bold;}}
    .subtitle {{font-size:19px;font-weight:bold;}} .muted {{color:{muted};}}
    .small {{color:{muted};font-size:14px;}}
    .value {{font-size:34px;font-weight:800;}}
    .eyebrow {{font-size:0.8em;font-weight:700;letter-spacing:0.16em;color:{muted};}}
    .greeting {{font-size:2.55em;font-weight:800;color:{ink};}}
    .greeting-sub {{font-size:1.22em;color:{muted};}}
    .home-page {{padding-top:6px;}}
    .home-clock {{padding:2px 2px 2px 8px;}}
    .clock-text {{font-size:1.02em;font-weight:600;color:{ink};}}
    .home-divider {{background:{line};min-width:1px;min-height:22px;margin:0 2px;}}
    .action-card {{background:{card};border:1px solid {line};border-radius:16px;padding:0;
      min-height:248px;}}
    .action-card:hover {{background:{soft};border-color:{line};}}
    .action-card:active {{background:{fill};}}
    .action-card label {{color:{ink};font-weight:normal;}}
    .action-card-title {{font-size:2em;font-weight:800;}}
    .action-card-sub {{font-size:1.08em;color:{muted};}}
    .primary-action {{background:{teal};border-color:{teal};}}
    .primary-action:hover,.primary-action:active {{background:{teal_dark};border-color:{teal_dark};}}
    .primary-action label {{color:#ffffff;}}
    .primary-action .action-card-sub {{color:#d8efec;}}
    .action-card-arrow {{background:{fill};border-radius:24px;}}
    .primary-action .action-card-arrow {{background:rgba(255,255,255,0.16);}}
    .home-footer {{padding:2px 16px 8px 16px;background:{bg};border-top:0;}}
    .sync-status {{background:transparent;border:1px solid transparent;padding:0 10px;min-height:48px;}}
    .sync-status:hover,.sync-status:active {{background:{fill};}}
    .sync-status label {{font-size:0.96em;font-weight:700;color:{ink};}}
    .sync-status .sync-detail {{font-weight:400;color:{muted};}}
    .footer-divider {{background:{line};min-width:1px;min-height:20px;}}
    .page-title {{font-size:2em;font-weight:800;color:{ink};}}
    .page-sub {{font-size:1.04em;color:{muted};}}
    .section-card {{background:{card};border:1px solid {line};border-radius:14px;padding:9px;}}
    .section-heading {{font-size:1.28em;font-weight:800;color:{ink};}}
    .check-chip {{background:{fill};border-radius:10px;padding:0 12px;min-height:38px;}}
    .check-chip label {{font-size:0.9em;color:{muted};font-weight:600;}}
    .outline-action {{background:{card};border:1px solid {teal};border-radius:10px;min-height:40px;}}
    .outline-action label {{color:{teal};font-weight:700;}}
    .outline-action:hover,.outline-action:active {{background:{fill};}}
    .peripheral-card {{border:1px solid {line};border-radius:12px;padding:10px;}}
    .peripheral-card.status-good {{background:{card};border-color:{line};}}
    .peripheral-card.status-bad {{background:{'#3a2525' if dark else '#fcf0f0'};border-color:{'#5a3535' if dark else '#efd6d6'};}}
    .peripheral-card.status-warn {{background:{'#3a3320' if dark else '#fcf6e7'};border-color:{'#5d5030' if dark else '#efe2c5'};}}
    .peripheral-name {{font-size:1em;font-weight:700;color:{ink};}}
    .peripheral-pill {{border-radius:11px;padding:0 10px;min-height:26px;}}
    .peripheral-pill.status-good {{background:{fill};}}
    .peripheral-pill.status-bad {{background:{'#4a2b2b' if dark else '#f6dcdc'};}}
    .peripheral-pill.status-warn {{background:{'#4a3f24' if dark else '#f7e9c9'};}}
    .peripheral-pill label {{font-size:0.86em;font-weight:700;}}
    .peripheral-pill.status-good label {{color:{teal};}}
    .peripheral-pill.status-bad label {{color:{'#ffb4b4' if dark else '#942f2f'};}}
    .peripheral-pill.status-warn label {{color:{'#f0c97a' if dark else '#7a5714'};}}
    .peripheral-dot {{font-size:0.72em;}}
    .peripheral-pill.status-good .peripheral-dot {{color:{teal};}}
    .peripheral-pill.status-bad .peripheral-dot {{color:{'#ff8d8d' if dark else '#c04545'};}}
    .peripheral-pill.status-warn .peripheral-dot {{color:{'#e6b45a' if dark else '#b57c16'};}}
    .quick-panel {{background:{soft};border:1px solid {line};border-radius:12px;padding:8px;}}
    .quick-icon-badge {{background:{fill};border-radius:10px;min-width:38px;min-height:38px;}}
    .quick-title {{font-size:1.08em;font-weight:800;color:{ink};}}
    .quick-sub {{font-size:0.94em;color:{muted};}}
    .quick-result {{font-size:0.88em;color:{muted};}}
    .test-action {{background:{teal};border-color:{teal};min-height:42px;border-radius:9px;}}
    .test-action label {{color:#ffffff;font-weight:700;}}
    .test-action:active {{background:{teal_dark};}}
    .footer-action {{min-height:46px;border-radius:9px;}}
    .tone-expander {{color:{muted};padding:0;min-height:0;}}
    .tone-expander label {{font-size:0.9em;color:{muted};font-weight:600;}}
    button, entry, combobox button {{background-image:none;box-shadow:none;text-shadow:none;
      color:{ink};background-color:{card};border:1px solid {line};border-radius:7px;
      min-height:46px;min-width:46px;padding:0px 12px;}}
    button label {{color:{ink};font-weight:600;}} button:active,button:checked {{background:{fill};}}
    button:focus,entry:focus {{border-color:{teal};box-shadow:inset 0 0 0 2px {teal};}}
    button:disabled {{background:{fill};color:{muted};}} button:disabled label {{color:{muted};}}
    button.primary {{background:{teal};border-color:{teal};}} button.primary label {{color:#ffffff;}}
    button.primary:active {{background:{teal_dark};}}
    button.primary:disabled {{background:{fill};border-color:{line};}}
    button.primary:disabled label {{color:{muted};}}
    button.destructive label {{color:{'#ffafa8' if dark else '#9c3933'};}}
    .icon-badge {{background:{fill};border-radius:12px;}} .tile {{padding:20px;border-radius:16px;}} .tile label {{font-weight:normal;}} .tile .subtitle {{font-family:'Manrope','Manrope ExtraLight',Sans;font-size:21px;font-weight:bold;}}
    .instrument {{color:{teal};}}
    button.primary image {{color:#ffffff;}}
    .panel {{background:{card};border:1px solid {line};border-radius:16px;padding:12px;}}
    .footer {{padding:6px 8px;background:{bg};border-top:1px solid {line};}}
    .footer button {{padding:0px 8px;}}
    .compact-footer button {{padding:0px 6px;}}
    .compact-footer button label {{font-size:{17 if large else 15}px;}}
    .alert {{background:{'#3b3520' if dark else '#f3efd8'};color:{'#f0dfa0' if dark else '#575622'};padding:6px 12px;}}
    .context {{background:{fill};padding:4px 16px;}} .context label {{font-weight:bold;}}
    .keyboard {{background:{fill};padding:3px 8px;}} .keyboard button {{min-width:38px;padding:0 4px;}}
    checkbutton {{min-height:48px;}} check {{min-height:24px;min-width:24px;}}
    dialog .dialog-action-area button {{min-height:48px;}}
    scrollbar, scrollbar trough {{background:transparent;border:0;box-shadow:none;}}
    scrollbar {{-GtkScrollbar-has-backward-stepper:false;-GtkScrollbar-has-forward-stepper:false;
      -GtkScrollbar-has-secondary-backward-stepper:false;-GtkScrollbar-has-secondary-forward-stepper:false;}}
    scrollbar button {{min-height:0;min-width:0;padding:0;margin:0;border:0;background:transparent;}}
    scrollbar.vertical, scrollbar.vertical trough {{min-width:0;padding:0;margin:0;}}
    scrolledwindow undershoot, scrolledwindow overshoot {{background:none;}}
    scrollbar.vertical slider {{min-width:4px;min-height:32px;margin:2px 3px;
      border:0;border-radius:8px;box-shadow:none;background:{'#819c9c' if dark else '#809393'};}}
    scrollbar.vertical:hover slider, scrollbar.vertical.dragging slider {{
      min-width:6px;margin:2px;background:{'#b3cdca' if dark else '#526d6d'};}}
    """.encode()


class Keyboard:
    def __init__(self, root, tr):
        self.root, self.tr, self.entry = root, tr, None
        self.shift, self.symbols, self.lang, self.numeric = False, False, "en", False

    def hide(self):
        self.root.hide()
        self.entry = None

    def show(self, entry, numeric, language):
        if self.entry is entry and self.root.get_visible():
            return
        self.entry, self.numeric, self.lang = entry, numeric, language
        self.symbols, self.shift = False, False
        self.preferred = language
        self.draw()
        GLib.idle_add(
            lambda: (entry.grab_focus(), False)[1] if entry.get_parent() else False
        )

    def draw(self):
        clear(self.root)
        if self.numeric:
            rows = ["1234567890+"]
        elif self.symbols:
            rows = ["1234567890", ".,?!@#%+-/()", "'\"_:;=&"]
        elif self.shift and LANGUAGES[self.lang][1] in MARKS:
            rows = MARKS[LANGUAGES[self.lang][1]]
        else:
            rows = KEYS[LANGUAGES[self.lang][1]]

        def key(row, caption, call, expand=True):
            w = Gtk.Button(label=caption)
            if caption in ("⇧", "⌫"):
                w.set_label("")
                w.set_image(
                    icon_image("shift" if caption == "⇧" else "delete", 20)
                )
                w.set_always_show_image(True)
                w.get_accessible().set_name(caption)
            w.set_focus_on_click(False)
            w.connect("clicked", lambda *_: call())
            row.pack_start(w, expand, expand, 0)

        for letters in rows:
            row = box(spacing=3)
            self.root.add(row)
            for c in letters:
                char = c.upper() if self.shift and self.lang == "en" else c
                key(row, char, lambda v=char: self.insert(v))
        controls = box(spacing=4)
        self.root.add(controls)
        if not self.numeric:

            def toggle(attr):
                setattr(self, attr, not getattr(self, attr))
                self.draw()

            key(controls, "⇧", lambda: toggle("shift"))
            key(controls, "123 / ?!", lambda: toggle("symbols"))

            def switch():
                self.lang = (
                    "en"
                    if self.lang != "en"
                    else (self.preferred if self.preferred != "en" else "hi")
                )
                self.shift = self.symbols = False
                self.draw()

            key(controls, LANGUAGES[self.lang][0].split(" · ")[0], switch)
            key(controls, self.tr("Space"), lambda: self.insert(" "))
        key(controls, "⌫", lambda: self.insert(None))
        key(controls, self.tr("Done"), self.hide)
        self.root.show_all()

    def insert(self, char):
        entry = self.entry
        if entry is None:
            return
        selection = entry.get_selection_bounds()
        pos = entry.get_position()
        if selection:
            start, end = selection
            entry.delete_text(start, end)
            pos = start
        elif char is None and pos > 0:
            entry.delete_text(pos - 1, pos)
            pos -= 1
        if char is not None:
            pos = entry.insert_text(char, pos)
        entry.set_position(pos)


def picture(path=None, raw=None, width=200, height=135):
    try:
        if raw:
            loader = GdkPixbuf.PixbufLoader()
            loader.set_size(width, height)
            loader.write(raw)
            loader.close()
            pix = loader.get_pixbuf()
        else:
            pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(
                str(path), width, height, True
            )
        return Gtk.Image.new_from_pixbuf(pix)
    except GLib.Error:
        return label("Image unavailable", "small")


ASSETS = Path(__file__).resolve().parent


def register_font():
    # Register the dashboard's bundled typeface in this process only.
    fontconfig = ctypes.CDLL("libfontconfig.so.1")
    fontconfig.FcConfigAppFontAddFile.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    for file in sorted((ASSETS / "fonts").glob("*.ttf")):
        if not fontconfig.FcConfigAppFontAddFile(None, os.fsencode(file)):
            raise RuntimeError("Unable to load bundled dashboard font")


@lru_cache(maxsize=90)
def icon_pixels(name, size, color):
    svg = (
        (ASSETS / "icons" / (name + ".svg"))
        .read_text(encoding="utf8")
        .replace("currentColor", color)
    )
    loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
    loader.set_size(size, size)
    loader.write(svg.encode())
    loader.close()
    return loader.get_pixbuf()


def icon_image(name, size=22, color="#00857e"):
    return Gtk.Image.new_from_pixbuf(icon_pixels(name, size, color))


def diagram(key):
    area = css_class(Gtk.DrawingArea(), "instrument")
    area.set_size_request(190, 115)

    def draw(widget, cr):
        w, h = widget.get_allocated_width(), widget.get_allocated_height()
        scale = min(w / 200, h / 120)
        cr.translate((w - 200 * scale) / 2, (h - 120 * scale) / 2)
        cr.scale(scale, scale)
        Gdk.cairo_set_source_rgba(cr, widget.get_style_context().get_color(widget.get_state_flags()))
        cr.set_line_width(3)

        def line(*points):
            cr.move_to(*points[0])
            for xy in points[1:]:
                cr.line_to(*xy)
            cr.stroke()

        def rect(x, y, w, h):
            cr.rectangle(x, y, w, h)
            cr.stroke()

        def oval(x, y, r):
            cr.arc(x, y, r, 0, math.tau)
            cr.stroke()

        if key in ("hr", "spo2"):
            rect(34, 78, 125, 20)
            cr.move_to(18, 57)
            cr.curve_to(45, 47, 52, 56, 67, 55)
            cr.line_to(137, 55)
            cr.curve_to(159, 56, 158, 73, 139, 75)
            cr.line_to(66, 75)
            cr.stroke()
            line((116, 30), (116, 50))
            line((111, 43), (116, 50), (121, 43))
        elif key in ("weight", "height"):
            oval(98, 23, 9)
            line((98, 33), (98, 64), (85, 90))
            line((98, 64), (111, 90))
            line((83, 57), (98, 41), (112, 57))
            rect(54, 94, 91, 9)
            if key == "height":
                line((53, 94), (53, 10), (104, 10))
        elif key == "bp":
            line((18, 67), (58, 57), (111, 60), (152, 51), (177, 52))
            line((18, 90), (74, 85), (116, 78), (160, 66))
            rect(50, 48, 39, 43)
            line((67, 94), (77, 106), (112, 108))
        elif key == "ecg":
            oval(98, 17, 10)
            line((60, 85), (67, 41), (86, 31), (109, 31), (131, 41), (138, 85))
            for x, y, name in ((75, 45, "RA"), (120, 45, "LA"), (81, 82, "RL")):
                oval(x, y, 4)
                cr.move_to(x + 7, y + 5)
                cr.show_text(name)
        else:
            line((20, 66), (117, 62), (161, 51), (184, 54))
            line((20, 84), (125, 82), (179, 64))
            rect(80, 14, 36, 22)
            line((98, 38), (98, 55))
            line((91, 49), (98, 56), (104, 49))
        return False

    area.connect("draw", draw)
    return area
