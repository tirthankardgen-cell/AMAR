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
    bg, card, ink, muted, line, fill = (
        ("#181c1e", "#252d30", "#f4faf9", "#bfcece", "#49585a", "#334447")
        if dark
        else ("#f4f8f8", "#ffffff", "#1e2225", "#526468", "#d5e1e0", "#e1f5f2")
    )
    return f"""
    * {{font-family:'Manrope','Manrope ExtraLight','Noto Sans','Noto Sans Bengali','Noto Sans Devanagari',Sans; font-size:{19 if large else 16}px;}}
    window, .page {{background:{bg}; color:{ink};}} label {{color:{ink};}}
    .app-header {{background:#1e2225; padding:6px 18px;}} .app-header label {{color:#f4faf9;}}
    .app-header button {{background:#e1f5f2;border-color:#b6e9e4;}}
    .splash-logo {{background:#ffffff;border-radius:12px;padding:8px 16px;margin-bottom:8px;}}
    .brand {{font-family:'Manrope','Manrope ExtraLight',Sans;font-size:19px;font-weight:bold;letter-spacing:1px;}}
    .strip {{background:{fill};padding:3px 18px;font-size:13px;color:{muted};}}
    .status {{font-weight:bold;}}
    .title {{font-family:'Manrope','Manrope ExtraLight','Noto Sans Bengali','Noto Sans Devanagari',Sans;font-size:{35 if large else 31}px;font-weight:bold;}}
    .subtitle {{font-size:19px;font-weight:bold;}} .muted {{color:{muted};}}
    .small {{color:{muted};font-size:14px;}}
    .value {{font-size:34px;font-weight:800;}}
    button, entry, combobox button {{background-image:none;box-shadow:none;text-shadow:none;
      color:{ink};background-color:{card};border:1px solid {line};border-radius:7px;
      min-height:46px;min-width:46px;padding:0px 12px;}}
    button label {{color:{ink};font-weight:600;}} button:active,button:checked {{background:{fill};}}
    button:focus,entry:focus {{border-color:#00857e;box-shadow:inset 0 0 0 2px #00857e;}}
    button:disabled {{background:{fill};color:{muted};}} button:disabled label {{color:{muted};}}
    button.primary {{background:#006d67;border-color:#006d67;}} button.primary label {{color:#ffffff;}}
    button.primary:active {{background:#005650;}}
    button.primary:disabled {{background:{fill};border-color:{line};}}
    button.primary:disabled label {{color:{muted};}}
    button.destructive label {{color:{'#ffafa8' if dark else '#9c3933'};}}
    .icon-badge {{background:#c3efea;border-radius:12px;}} .tile {{padding:20px;border-radius:16px;}} .tile label {{font-weight:normal;}} .tile .subtitle {{font-family:'Manrope','Manrope ExtraLight',Sans;font-size:21px;font-weight:bold;}}
    .instrument {{color:{'#68ddd2' if dark else '#006d67'};}}
    button.primary image {{color:#ffffff;}}
    .panel {{background:{card};border:1px solid {line};border-radius:16px;padding:12px;}}
    .footer {{padding:6px 16px;background:{bg};border-top:1px solid {line};}}
    .alert {{background:#f3efd8;color:#575622;padding:6px 12px;}}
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


def tile_icon(kind, primary=False):
    badge = css_class(box(), "icon-badge")
    badge.set_size_request(60, 60)
    badge.set_halign(Gtk.Align.START)
    badge.pack_start(
        icon_image(("screening", "records", "settings")[kind], 32, "#005650"),
        True,
        True,
        0,
    )
    return badge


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
