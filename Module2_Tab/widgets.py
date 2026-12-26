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


def clock12(value, seconds=False):
    """Format a local datetime as 12-hour time with AM/PM."""
    return value.strftime("%I:%M:%S %p" if seconds else "%I:%M %p").lstrip("0").upper()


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


def palette(dark, large, animations=True):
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
    motion = (
        """
    button, combobox button, switch, switch slider, entry {
      transition-property: background-color, border-color, color, box-shadow;
      transition-duration: 160ms;
      transition-timing-function: ease-out;
    }
    .prefs-nav, .prefs-seg, .prefs-control, .prefs-setting-card {
      transition-property: background-color, border-color, color, box-shadow;
      transition-duration: 180ms;
      transition-timing-function: ease-out;
    }
    .prefs-sidebar, .prefs-card, .settings-card {
      transition-property: background-color, border-color;
      transition-duration: 240ms;
      transition-timing-function: ease-out;
    }
    """
        if animations
        else ""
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
    .header-language:hover,.header-language:active,.header-language:checked,button.header-language:active,button.header-language:checked {{background:#2b3337;}}
    .header-language label {{font-size:0.96em;font-weight:600;color:#f3f8f7;}}
    .status-item {{padding:0 2px;}}
    .status-label {{font-size:0.94em;font-weight:600;color:#f3f8f7;}}
    .status-ok {{color:#46cf8b;}} .status-wait {{color:#e2b45a;}} .status-off {{color:#ff6b63;}}
    .header-settings {{background:transparent;border:1px solid {header_line};border-radius:10px;
      min-width:46px;min-height:44px;padding:0;}}
    .header-settings:hover,.header-settings:active {{background:#2b3337;}}
    popover {{background-color:{card};border:1px solid {line};border-radius:12px;padding:6px;}}
    popover scrolledwindow, popover viewport, popover list {{background:transparent;}}
    popover row {{min-height:44px;border-radius:8px;padding:0 12px;}}
    popover row:hover {{background-color:{fill};}}
    popover row.current {{background-color:{fill};}}
    .language-popover label {{color:{ink};font-weight:600;}}
    .language-popover row.current label {{color:{teal};font-weight:700;}}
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
    .developer-options {{border:1px solid {line};border-radius:12px;padding:0;background:{card};}}
    .developer-options label {{color:{ink};}}
    .developer-body {{padding:0 12px 10px 12px;}}
    button.disclosure-toggle {{background:transparent;border:0;border-radius:12px;min-height:48px;padding:0 12px;}}
    button.disclosure-toggle:hover,button.disclosure-toggle:active,button.disclosure-toggle:checked {{background:{fill};}}
    button.disclosure-toggle label {{color:{ink};font-weight:700;}}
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
    .field-unit-panel {{background:{'#1b2d2c' if dark else '#e2f1ee'};border:1px solid {'#2f4a47' if dark else '#cfe5e1'};border-radius:16px;padding:14px;}}
    .field-unit-title {{font-size:{1.5 if large else 1.42}em;font-weight:800;color:{ink};}}
    .field-unit-sub {{font-size:{0.98 if large else 0.94}em;color:{muted};}}
    .module-title {{font-size:{1.02 if large else 0.98}em;font-weight:800;color:{ink};}}
    .module-desc {{font-size:{0.86 if large else 0.82}em;color:{muted};}}
    .module-status {{font-size:{0.8 if large else 0.76}em;font-weight:600;}}
    .module-status-ok {{color:{teal};}}
    .module-status-off {{color:{muted};}}
    .module-badge {{border-radius:14px;min-width:26px;min-height:26px;}}
    .module-badge-ok {{background:{teal};}}
    .module-badge-off {{background:{fill};border:1px solid {line};}}
    .settings-eyebrow {{font-size:0.82em;font-weight:700;letter-spacing:0.14em;color:{muted};}}
    .settings-title {{font-size:{37 if large else 33}px;font-weight:800;color:{ink};}}
    .settings-sub {{font-size:{1.08 if large else 1.04}em;color:{muted};}}
    .system-info-panel {{background:{card};border:1px solid {line};border-radius:16px;padding:{14 if large else 16}px {18 if large else 20}px;}}
    .system-panel-title {{font-size:{1.46 if large else 1.38}em;font-weight:800;color:{ink};}}
    .system-row {{min-height:{58 if large else 52}px;}}
    .system-label {{font-size:{1.02 if large else 0.98}em;font-weight:700;color:{ink};}}
    .system-value {{font-size:{1.02 if large else 0.98}em;color:{muted};font-weight:500;}}
    .system-divider {{background:{line};min-height:1px;}}
    .panel {{background:{card};border:1px solid {line};border-radius:16px;padding:12px;}}
    .footer {{padding:6px 8px;background:{bg};border-top:1px solid {line};}}
    .footer button {{padding:0px 8px;}}
    .compact-footer button {{padding:0px 6px;}}
    .compact-footer button label {{font-size:{17 if large else 15}px;}}
    .footer.settings-footer {{padding:10px 26px;background:{bg};border-top:1px solid {line};}}
    .footer.settings-footer button {{border-radius:10px;min-height:48px;padding:0 14px;}}
    .footer.settings-footer button.primary {{background:{teal};border-color:{teal};}}
    .footer.settings-footer button.primary:hover,.footer.settings-footer button.primary:active {{background:{teal_dark};border-color:{teal_dark};}}
    .footer.settings-footer button.primary label {{color:#ffffff;}}
    .footer.settings-footer.compact-footer button {{padding:0 6px;}}
    .alert {{background:{'#3b3520' if dark else '#f3efd8'};color:{'#f0dfa0' if dark else '#575622'};padding:6px 12px;}}
    .context {{background:{fill};padding:4px 16px;}} .context label {{font-weight:bold;}}
    .permission-page {{padding:14px 34px 16px 34px;}}
    .permission-title {{font-size:{38 if large else 34}px;font-weight:800;color:{ink};}}
    .permission-lead {{font-size:{1.1 if large else 1.06}em;color:{ink};}}
    .permission-card {{background:{soft};border:1px solid {line};border-radius:14px;padding:10px 16px;}}
    .permission-row {{min-height:44px;}}
    .permission-row label {{font-size:{1.02 if large else 0.98}em;color:{ink};}}
    .permission-icon-badge {{background:{fill};border-radius:20px;min-width:38px;min-height:38px;}}
    button.permission-primary {{background:{teal};border-color:{teal};border-radius:12px;min-height:52px;}}
    button.permission-primary:hover,button.permission-primary:active {{background:{teal_dark};border-color:{teal_dark};}}
    button.permission-primary label {{color:#ffffff;font-size:1.08em;font-weight:700;}}
    button.permission-secondary {{background:{card};border:1px solid {line};border-radius:12px;min-height:48px;}}
    button.permission-secondary label {{color:{ink};font-size:1.02em;font-weight:600;}}
    .permission-denied-card {{background:{'#3a2525' if dark else '#fcf0f0'};border:1px solid {'#5a3535' if dark else '#efd6d6'};border-radius:14px;padding:12px 16px;}}
    .permission-denied-title {{font-size:1.12em;font-weight:800;color:{'#ffd2ce' if dark else '#8f2f2f'};}}
    .permission-denied-card label {{color:{'#ffd2ce' if dark else '#713030'};}}
    .camera-stage {{background:#0d1214;}}
    .camera-canvas {{background:#0d1214;}}
    .camera-hint {{background:{teal};border-radius:22px;padding:0 18px;min-height:42px;}}
    .camera-hint label {{color:#ffffff;font-weight:600;font-size:{0.98 if large else 0.94}em;}}
    .camera-bar {{background:#12181a;padding:8px 16px;min-height:86px;}}
    .camera-bar button {{background:#1d262a;border:1px solid #3a494e;min-height:48px;border-radius:12px;}}
    .camera-bar button:hover,.camera-bar button:active {{background:#28353a;}}
    .camera-bar button label {{color:#f3f8f7;font-weight:700;}}
    button.shutter {{background:transparent;border:4px solid #ffffff;border-radius:40px;min-width:72px;min-height:72px;padding:0;}}
    button.shutter:hover,button.shutter:active {{background:rgba(255,255,255,0.12);}}
    button.shutter:disabled {{border-color:#6c7a7e;background:transparent;}}
    .shutter-core {{background:#ffffff;border-radius:28px;min-width:48px;min-height:48px;}}
    button.shutter:disabled .shutter-core {{background:#6c7a7e;}}
    button.camera-control {{background:rgba(22,29,32,0.88);border:1px solid rgba(255,255,255,0.14);border-radius:16px;min-width:{92 if large else 84}px;min-height:78px;padding:8px 4px;}}
    button.camera-control label {{color:#f3f8f7;font-size:{0.86 if large else 0.8}em;font-weight:600;}}
    button.camera-control:hover,button.camera-control:active {{background:rgba(45,58,63,0.95);}}
    button.camera-control:checked,button.camera-control-on {{background:{teal};border-color:{teal};}}
    button.camera-control:checked:hover,button.camera-control-on:hover {{background:{teal_dark};border-color:{teal_dark};}}
    button.camera-control:disabled {{background:rgba(22,29,32,0.55);border-color:rgba(255,255,255,0.07);}}
    button.camera-control:disabled label {{color:#7f8f93;}}
    .camera-control-sub {{font-size:0.72em;font-weight:500;color:#b6c5c6;}}
    button.camera-control:disabled .camera-control-sub {{color:#718185;}}
    .ratio-badge {{background:rgba(255,255,255,0.13);border-radius:6px;padding:1px 7px;font-size:0.82em;font-weight:700;color:#f3f8f7;}}
    button.camera-control:checked .ratio-badge {{background:rgba(255,255,255,0.22);color:#ffffff;}}
    .camera-state-card {{background:#141b1e;border:1px solid #2c3a3e;border-radius:18px;padding:20px 24px;}}
    .camera-state-card label {{color:#eef5f4;}}
    .camera-state-title {{font-size:{1.4 if large else 1.3}em;font-weight:800;color:#f3f8f7;}}
    .camera-state-text {{font-size:{1.02 if large else 0.96}em;color:#aebdbc;}}
    .camera-state-card checkbutton {{min-height:48px;}}
    .camera-state-card checkbutton label {{color:#eef5f4;}}
    .camera-state-card check {{min-height:26px;min-width:26px;}}
    button.camera-state-action {{background:{teal};border-color:{teal};border-radius:10px;min-height:48px;}}
    button.camera-state-action label {{color:#ffffff;font-weight:700;}}
    button.camera-state-action:disabled {{background:#2b3538;border-color:#3a474b;}}
    button.camera-state-action:disabled label {{color:#7f8f93;}}
    button.camera-state-secondary {{background:#1d262a;border-color:#3a494e;border-radius:10px;min-height:48px;}}
    button.camera-state-secondary label {{color:#eef5f4;font-weight:600;}}
    button.camera-use {{background:{teal};border-color:{teal};border-radius:12px;min-height:52px;}}
    button.camera-use label {{color:#ffffff;font-weight:700;font-size:1.04em;}}
    button.camera-use:hover,button.camera-use:active {{background:{teal_dark};border-color:{teal_dark};}}
    .camera-review-note {{background:rgba(20,27,30,0.86);border:1px solid #2c3a3e;border-radius:20px;padding:0 16px;min-height:38px;}}
    .camera-review-note label {{color:#eef5f4;font-weight:600;font-size:0.92em;}}
    .camera-review-message {{background:#3a2424;border:1px solid #6b3c3c;border-radius:10px;padding:8px 14px;}}
    .camera-review-message label {{color:#ffd7d2;font-weight:600;}}
    .patient-page {{padding:0 18px 6px 18px;}}
    .patient-heading {{min-height:48px;}}
    .directory-page {{padding:0 4px 4px 4px;}}
    .directory-heading {{min-height:44px;}}
    .directory-title {{font-size:{31 if large else 28}px;font-weight:800;color:{ink};}}
    .directory-sub {{font-size:{0.94 if large else 0.88}em;color:{muted};}}
    .directory-count-pill {{background:{soft};border:1px solid {line};border-radius:18px;padding:0 14px;min-height:36px;}}
    .directory-count-pill label {{color:{teal};font-weight:700;font-size:{0.88 if large else 0.82}em;}}
    .directory-surface {{background:{card};border:1px solid {line};border-radius:16px;padding:{10 if large else 8}px {12 if large else 10}px;}}
    .directory-toolbar {{min-height:48px;}}
    entry.directory-search {{background:{soft};border:1px solid {line};border-radius:12px;min-height:48px;
      padding:0 12px;font-size:{1.02 if large else 0.96}em;color:{ink};}}
    entry.directory-search:focus {{border-color:{teal};box-shadow:inset 0 0 0 1px {teal};}}
    .view-switch {{background:{fill};border:1px solid {line};border-radius:12px;padding:2px;}}
    .view-switch button {{background:transparent;border:0;border-radius:9px;min-width:48px;min-height:48px;padding:0;box-shadow:none;}}
    .view-switch button:hover,.view-switch button:active {{background:{soft};}}
    .view-switch button.view-active {{background:{teal};}}
    .view-switch button.view-active:hover,.view-switch button.view-active:active {{background:{teal_dark};}}
    button.directory-refresh {{background:{card};border:1px solid {line};border-radius:12px;min-width:48px;min-height:48px;padding:0;box-shadow:none;}}
    button.directory-refresh:hover,button.directory-refresh:active {{background:{fill};border-color:{teal};}}
    .directory-list-head {{background:{soft};border-radius:9px;min-height:32px;padding:0 12px;}}
    .directory-list-head label {{font-size:{0.8 if large else 0.74}em;font-weight:700;letter-spacing:0.04em;color:{muted};}}
    button.directory-row {{background:{card};border:1px solid transparent;border-radius:12px;
      min-height:{52 if large else 48}px;padding:{8 if large else 7}px 12px;box-shadow:none;}}
    button.directory-row:hover {{background:{soft};border-color:{line};}}
    button.directory-row:active {{background:{fill};}}
    button.directory-card {{background:{soft};border:1px solid {line};border-radius:14px;
      min-height:{84 if large else 80}px;padding:{11 if large else 9}px 12px;box-shadow:none;}}
    button.directory-card:hover,button.directory-card:active {{background:{fill};border-color:{teal};}}
    button.directory-row label,button.directory-card label {{font-weight:normal;}}
    button.directory-row .directory-name,button.directory-card .directory-name {{font-size:{1.04 if large else 0.98}em;font-weight:800;color:{ink};}}
    button.directory-row .directory-id,button.directory-card .directory-id {{font-size:{0.82 if large else 0.78}em;font-weight:500;color:{muted};}}
    .directory-meta {{font-size:{0.92 if large else 0.86}em;font-weight:600;color:{muted};}}
    .directory-empty {{padding:32px 12px;}}
    .directory-empty-title {{font-size:{1.06 if large else 0.98}em;font-weight:700;color:{ink};}}
    .directory-nav {{min-height:48px;}}
    .patient-avatar {{border-radius:24px;min-width:48px;min-height:48px;}}
    .patient-avatar label {{font-weight:800;font-size:{1.0 if large else 0.94}em;}}
    .patient-avatar-lg {{border-radius:32px;min-width:64px;min-height:64px;}}
    .patient-avatar-lg label {{font-weight:800;font-size:{1.46 if large else 1.34}em;}}
    .patient-avatar-tone-0 {{background:{'#1e3b3a' if dark else '#e1f3ef'};}}
    .patient-avatar-tone-0 label {{color:{'#72dfd4' if dark else teal};}}
    .patient-avatar-tone-1 {{background:{'#223142' if dark else '#e8eff8'};}}
    .patient-avatar-tone-1 label {{color:{'#9fc3e8' if dark else '#405978'};}}
    .patient-avatar-tone-2 {{background:{'#382f25' if dark else '#f7efe5'};}}
    .patient-avatar-tone-2 label {{color:{'#e0b68b' if dark else '#654b39'};}}
    button.patient-back {{background:transparent;border:0;box-shadow:none;min-width:48px;min-height:48px;padding:0;border-radius:12px;}}
    button.patient-back:hover,button.patient-back:active {{background:{fill};}}
    .patient-title {{font-size:{1.9 if large else 1.7}em;font-weight:800;color:{ink};}}
    .patient-label {{font-size:{0.92 if large else 0.86}em;font-weight:700;color:{'#aebdbc' if dark else '#46525c'};}}
    entry.patient-entry {{background:{card};border:1px solid {line};border-radius:12px;min-height:46px;
      padding:0 14px;font-size:{1.04 if large else 0.98}em;color:{ink};}}
    entry.patient-entry:focus {{border-color:{teal};box-shadow:inset 0 0 0 1px {teal};}}
    button.sex-option {{background:{card};border:1px solid {line};border-radius:12px;min-height:{48 if large else 46}px;padding:0 12px;}}
    button.sex-option:hover {{background:{soft};border-color:{'#4a6b6b' if dark else '#b9d9d3'};}}
    button.sex-option.sex-active {{background:{'#1c3a38' if dark else '#d9f2ef'};border-color:{'#2f7f77' if dark else '#79cbc3'};}}
    button.sex-option.sex-active label {{color:{teal};font-weight:700;}}
    .sex-icon {{border-radius:15px;min-width:28px;min-height:28px;}}
    .sex-icon-active {{background:{teal};}}
    .keyboard {{background:{'#182226' if dark else '#ecf2f5'};padding:7px 10px;}}
    .keyboard button {{min-height:46px;min-width:0;padding:0 4px;border-radius:10px;
      background-color:{'#243136' if dark else '#fcfdfe'};
      border:1px solid {'#33454a' if dark else '#dfe8ec'};
      box-shadow:0 1px 1px {'rgba(0,0,0,0.25)' if dark else 'rgba(16,52,58,0.05)'};}}
    .keyboard button label {{font-size:{1.02 if large else 0.98}em;font-weight:600;color:{ink};}}
    .keyboard button:hover {{background-color:{'#2c3c41' if dark else '#f4f8fa'};}}
    .keyboard button.kbd-func {{background-color:{'#2b393e' if dark else '#dde5eb'};border-color:{'#3a4c51' if dark else '#d4dee5'};}}
    .keyboard button.kbd-func:hover,.keyboard button.kbd-func:active {{background-color:{'#34464c' if dark else '#d3dde5'};}}
    .keyboard button.kbd-func label {{color:{'#dcebe9' if dark else '#24343a'};font-weight:600;}}
    .keyboard button.kbd-primary {{background-image:linear-gradient(to bottom, #1a978c, #0c7d73);border-color:#0a6c64;}}
    .keyboard button.kbd-primary:hover,.keyboard button.kbd-primary:active {{background-image:linear-gradient(to bottom, #168a80, #096d64);}}
    .keyboard button.kbd-primary label {{color:#ffffff;font-weight:700;}}
    .keyboard button.kbd-active {{background-color:{teal};border-color:{teal};}}
    .keyboard button.kbd-active label {{color:#ffffff;}}
    .keyboard button.kbd-space label {{font-weight:500;}}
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
    .prefs-page {{padding:0;}}
    .prefs-title {{font-size:{34 if large else 30}px;font-weight:800;color:{ink};}}
    .prefs-sub {{font-size:{1.0 if large else 0.94}em;color:{muted};}}
    .prefs-sidebar {{background:{'#1b2a2c' if dark else '#eaf4f2'};border:1px solid {line};border-radius:16px;padding:8px;}}
    .prefs-nav {{background:transparent;border:1px solid transparent;border-radius:11px;min-height:44px;padding:0 12px;}}
    .prefs-nav:hover {{background:{fill};}}
    .prefs-nav label {{font-size:{1.0 if large else 0.94}em;font-weight:600;color:{ink};}}
    .prefs-nav-active {{background:{teal};border-color:{teal};}}
    .prefs-nav-active:hover {{background:{teal_dark};border-color:{teal_dark};}}
    .prefs-nav-active label {{color:#ffffff;font-weight:700;}}
    .prefs-nav-sep {{background:{line};min-height:1px;margin:0 10px;}}
    .prefs-back {{min-height:44px;border-radius:10px;padding:0 18px;}}
    .prefs-card {{background:{card};border:1px solid {line};border-radius:16px;}}
    .prefs-card viewport {{background:{card};}}
    .prefs-card-content {{padding:{18 if large else 16}px {22 if large else 20}px;}}
    .prefs-general {{padding:4px 12px 6px 12px;}}
    .prefs-banner {{background-image:linear-gradient(to right, #075f58, #0b7b70 58%, #0f9384);
      border:1px solid #075f58;border-radius:16px;}}
    .prefs-banner-content {{padding:{7 if large else 6}px 14px;}}
    .prefs-banner-icon {{background:#d9f0eb;border-radius:13px;}}
    .prefs-banner .prefs-banner-title {{font-size:{1.58 if large else 1.44}em;font-weight:800;color:#ffffff;}}
    .prefs-banner .prefs-banner-sub {{font-size:{0.9 if large else 0.84}em;color:rgba(255,255,255,0.86);}}
    .prefs-setting-card {{background:{card};border:1px solid {line};border-radius:14px;
      padding:{6 if large else 5}px 12px 5px 10px;
      box-shadow:0 1px 2px {'rgba(10,43,40,0.06)' if not dark else 'rgba(0,0,0,0.18)'};}}
    .prefs-setting-card:hover {{border-color:{'#4a6b6b' if dark else '#b9d9d3'};}}
    .prefs-setting-icon {{background:{'#203c3c' if dark else '#e1f3ef'};border-radius:12px;}}
    .prefs-setting-title {{font-size:{1.04 if large else 1.0}em;font-weight:700;color:{ink};}}
    .prefs-setting-sub {{font-size:{0.92 if large else 0.86}em;color:{muted};}}
    .prefs-setting-aa {{font-size:{1.34 if large else 1.24}em;font-weight:800;color:{teal};}}
    .prefs-configure {{padding:0 12px;}}
    .prefs-configure label {{color:{teal};font-weight:700;}}
    .prefs-section-title {{font-size:{1.86 if large else 1.72}em;font-weight:800;color:{ink};}}
    .prefs-section-sub {{font-size:{1.0 if large else 0.94}em;color:{muted};}}
    .prefs-row-aa {{font-size:{1.3 if large else 1.2}em;font-weight:800;color:{teal};}}
    .prefs-row-title {{font-size:{1.0 if large else 0.96}em;font-weight:700;color:{ink};}}
    .prefs-row-sub {{font-size:{0.88 if large else 0.84}em;color:{muted};}}
    .prefs-divider {{background:{line};min-height:1px;margin:2px 0;}}
    .prefs-control {{min-height:44px;border-radius:10px;padding:0 14px;}}
    .prefs-outline {{background:{card};border:1px solid {teal};}}
    .prefs-outline label {{color:{teal};font-weight:700;}}
    .prefs-outline:hover,.prefs-outline:active {{background:{fill};}}
    .prefs-dropdown {{background:{card};border:1px solid {line};border-radius:10px;min-height:44px;padding:0 14px;}}
    .prefs-dropdown label {{font-weight:600;color:{ink};}}
    .prefs-dropdown:hover,.prefs-dropdown:active {{background:{soft};border-color:{teal};}}
    combobox.prefs-combo button {{min-height:44px;border-radius:10px;padding:0 12px;}}
    .prefs-segment {{background:{fill};border:1px solid {line};border-radius:11px;padding:3px;}}
    .prefs-seg {{background:transparent;border:1px solid transparent;border-radius:8px;min-height:44px;padding:0 10px;}}
    .prefs-seg label {{font-size:{0.94 if large else 0.88}em;font-weight:600;color:{ink};}}
    .prefs-seg:hover {{background:{soft};}}
    .prefs-seg-active {{background:{teal};border-color:{teal};}}
    .prefs-seg-active:hover {{background:{teal_dark};border-color:{teal_dark};}}
    .prefs-seg-active label {{color:#ffffff;font-weight:700;}}
    switch {{background:{line};border:1px solid {line};border-radius:14px;min-width:48px;min-height:26px;padding:0;}}
    switch:checked {{background:{teal};border-color:{teal};}}
    switch slider {{background:#ffffff;border:0;border-radius:12px;min-width:24px;min-height:24px;margin:1px;box-shadow:none;}}
    switch:disabled {{opacity:0.45;}}
    .prefs-toggle-item {{min-height:48px;padding:0 4px;}}
    .prefs-toggle-item label {{font-size:{0.96 if large else 0.90}em;color:{ink};}}
    .prefs-footnote {{font-size:{0.84 if large else 0.80}em;color:{muted};}}
    .prefs-info-card {{background:{soft};border:1px solid {line};border-radius:12px;padding:12px 14px;}}
    .prefs-info-title {{font-size:{1.0 if large else 0.95}em;font-weight:700;color:{ink};}}
    .prefs-info-text {{font-size:{0.9 if large else 0.86}em;color:{muted};}}
    {motion}
    """.encode()


class Keyboard:
    """Touch keyboard with Gboard-style rows for every bundled script."""

    def __init__(self, root, tr):
        self.root, self.tr, self.entry = root, tr, None
        self.shift = self.symbols = self.punct = False
        self.lang = "en"
        self.numeric = False
        self.dark = False

    def hide(self):
        self.root.hide()
        self.entry = None

    def show(self, entry, numeric, language):
        if self.entry is entry and self.root.get_visible():
            return
        self.entry, self.numeric = entry, bool(numeric)
        self.lang = language if language in LANGUAGES else "en"
        self.shift = self.symbols = self.punct = False
        self.draw()
        GLib.idle_add(
            lambda: (entry.grab_focus(), False)[1] if entry.get_parent() else False
        )

    def _icon_color(self, primary=False, active=False):
        if primary or active:
            return "#ffffff"
        return "#dcebe9" if self.dark else "#33464d"

    def _row(self, indent=0, spacing=6):
        row = box(spacing=spacing)
        row.set_hexpand(True)
        if indent:
            row.set_margin_start(indent)
        self.root.add(row)
        return row

    def _key(
        self,
        row,
        caption,
        call,
        *,
        kind="normal",
        icon=None,
        accessible=None,
        expand=True,
        width=None,
        active=False,
        extra_class=None,
    ):
        w = Gtk.Button()
        css_class(w, "kbd-key")
        if kind == "func":
            css_class(w, "kbd-func")
        elif kind == "primary":
            css_class(w, "kbd-primary")
        if active:
            css_class(w, "kbd-active")
        if extra_class:
            css_class(w, extra_class)
        if icon:
            w.set_image(icon_image(icon, 20, self._icon_color(kind == "primary", active)))
            w.set_always_show_image(True)
        else:
            w.set_label(caption)
        w.set_focus_on_click(False)
        name = accessible if accessible is not None else (caption or "")
        w.get_accessible().set_name(name)
        if width:
            w.set_size_request(width, -1)
        w.connect("clicked", lambda *_: call())
        row.pack_start(w, expand, expand, 0)
        return w

    def _language_label(self):
        return LANGUAGES[self.lang][0].split(" ? ")[0]

    def _toggle(self, attr):
        setattr(self, attr, not getattr(self, attr))
        self.draw()

    def _toggle_symbols(self):
        self.symbols = not self.symbols
        self.punct = False
        self.shift = False
        self.draw()

    def _toggle_punct(self):
        self.punct = not self.punct
        self.symbols = False
        self.shift = False
        self.draw()

    def _char_row(self, chars, uppercase=False):
        row = self._row()
        for c in chars:
            shown = c.upper() if uppercase and self.lang == "en" else c
            self._key(row, shown, lambda v=shown: self.insert(v))
        return row

    def _draw_latin(self):
        row = self._row()
        for c in "qwertyuiop":
            shown = c.upper() if self.shift else c
            self._key(row, shown, lambda v=shown: self.insert(v))
        self._key(
            row,
            "",
            lambda: self.insert(None),
            kind="func",
            icon="delete",
            accessible=self.tr("Backspace"),
            expand=False,
            width=68,
        )

        row = self._row(indent=30)
        for c in "asdfghjkl":
            shown = c.upper() if self.shift else c
            self._key(row, shown, lambda v=shown: self.insert(v))
        self._key(
            row,
            "",
            self.advance,
            kind="primary",
            icon="enter",
            accessible=self.tr("Enter"),
            expand=False,
            width=96,
        )

        row = self._row()
        self._key(
            row,
            "",
            lambda: self._toggle("shift"),
            kind="func",
            icon="shift",
            accessible=self.tr("Shift"),
            expand=False,
            width=72,
            active=self.shift,
        )
        for c in "zxcvbnm":
            shown = c.upper() if self.shift else c
            self._key(row, shown, lambda v=shown: self.insert(v))
        self._key(row, ".", lambda: self.insert("."))
        self._key(
            row,
            "",
            self.hide,
            kind="func",
            icon="chevron-down",
            accessible=self.tr("Hide keyboard"),
            expand=False,
            width=72,
        )

        row = self._row()
        self._key(
            row,
            "?123",
            self._toggle_symbols,
            kind="func",
            accessible="?123",
            expand=False,
            width=84,
        )
        self._key(row, ",", lambda: self.insert(","), expand=False, width=68)
        self._key(
            row,
            self._language_label(),
            lambda: self.insert(" "),
            accessible=self.tr("Space"),
            extra_class="kbd-space",
        )
        self._key(
            row,
            "",
            self._toggle_punct,
            kind="func",
            icon="smile",
            accessible=self.tr("Symbols"),
            expand=False,
            width=64,
        )
        self._key(
            row,
            self.tr("Done"),
            self.hide,
            kind="primary",
            accessible=self.tr("Done"),
            expand=False,
            width=110,
        )

    def _draw_numeric(self):
        row = self._row()
        for digit in "1234567890":
            self._key(row, digit, lambda v=digit: self.insert(v))
        row = self._row()
        self._key(row, "+", lambda: self.insert("+"))
        self._key(
            row,
            "",
            lambda: self.insert(None),
            kind="func",
            icon="delete",
            accessible=self.tr("Backspace"),
        )
        self._key(
            row,
            "",
            self.advance,
            kind="primary",
            icon="enter",
            accessible=self.tr("Enter"),
        )
        self._key(
            row,
            self.tr("Done"),
            self.hide,
            kind="primary",
            accessible=self.tr("Done"),
        )

    def _draw_script(self, rows):
        for chars in rows:
            self._char_row(chars)
        row = self._row()
        self._key(
            row,
            "?123",
            self._toggle_symbols,
            kind="func",
            accessible="?123",
            expand=False,
            width=76,
        )
        self._key(
            row,
            "",
            lambda: self._toggle("shift"),
            kind="func",
            icon="shift",
            accessible=self.tr("Shift"),
            expand=False,
            width=58,
            active=self.shift,
        )
        self._key(row, ",", lambda: self.insert(","), expand=False, width=52)
        self._key(
            row,
            self._language_label(),
            lambda: self.insert(" "),
            accessible=self.tr("Space"),
            extra_class="kbd-space",
        )
        self._key(
            row,
            "",
            self._toggle_punct,
            kind="func",
            icon="smile",
            accessible=self.tr("Symbols"),
            expand=False,
            width=54,
        )
        self._key(
            row,
            "",
            lambda: self.insert(None),
            kind="func",
            icon="delete",
            accessible=self.tr("Backspace"),
            expand=False,
            width=58,
        )
        self._key(
            row,
            "",
            self.advance,
            kind="primary",
            icon="enter",
            accessible=self.tr("Enter"),
            expand=False,
            width=62,
        )
        self._key(
            row,
            self.tr("Done"),
            self.hide,
            kind="primary",
            accessible=self.tr("Done"),
            expand=False,
            width=78,
        )

    def _draw_mode_bottom(self, punct_active=False):
        row = self._row()
        back = self._toggle_symbols if self.symbols else self._toggle_punct
        self._key(
            row,
            "ABC",
            back,
            kind="func",
            accessible="ABC",
            expand=False,
            width=86,
        )
        self._key(row, ",", lambda: self.insert(","), expand=False, width=62)
        self._key(
            row,
            self._language_label(),
            lambda: self.insert(" "),
            accessible=self.tr("Space"),
            extra_class="kbd-space",
        )
        self._key(
            row,
            "",
            self._toggle_punct,
            kind="func",
            icon="smile",
            accessible=self.tr("Symbols"),
            expand=False,
            width=60,
            active=punct_active,
        )
        self._key(
            row,
            "",
            lambda: self.insert(None),
            kind="func",
            icon="delete",
            accessible=self.tr("Backspace"),
            expand=False,
            width=60,
        )
        self._key(
            row,
            "",
            self.advance,
            kind="primary",
            icon="enter",
            accessible=self.tr("Enter"),
            expand=False,
            width=64,
        )
        self._key(
            row,
            self.tr("Done"),
            self.hide,
            kind="primary",
            accessible=self.tr("Done"),
            expand=False,
            width=90,
        )

    def _draw_symbols(self):
        for chars in ("1234567890", ".,?!@#%+-/()", "'\"_:;=&"):
            self._char_row(chars)
        self._draw_mode_bottom()

    def _draw_punctuation(self):
        for chars in ("!@#$%^&*()-", "=+[]{};:'\"", "<>,.?/\\|`~"):
            self._char_row(chars)
        self._draw_mode_bottom(punct_active=True)

    def draw(self):
        clear(self.root)
        script = LANGUAGES[self.lang][1]
        if self.numeric:
            self._draw_numeric()
        elif self.symbols:
            self._draw_symbols()
        elif self.punct:
            self._draw_punctuation()
        elif script == "Latin":
            self._draw_latin()
        elif self.shift and script in MARKS:
            self._draw_script(MARKS[script])
        else:
            self._draw_script(KEYS[script])
        self.root.show_all()

    def advance(self):
        entry = self.entry
        if entry is None:
            return
        entries = []

        def walk(widget):
            if (
                isinstance(widget, Gtk.Entry)
                and widget.get_mapped()
                and widget.get_sensitive()
                and widget.get_editable()
            ):
                entries.append(widget)
            if isinstance(widget, Gtk.Container):
                for child in widget.get_children():
                    walk(child)

        walk(entry.get_toplevel())
        if entry in entries:
            index = entries.index(entry)
            if index + 1 < len(entries):
                entries[index + 1].grab_focus()
                return
        self.hide()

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


def initials(name):
    """Two-letter initials for the AMAR Connect-style avatar fallback."""
    return "".join(
        word[0] for word in str(name or "").split()[:2] if word
    ).upper() or "?"


def circular_pixbuf(path, size=48):
    """Crop a portrait to a square and mask it into a circular avatar."""
    try:
        src = GdkPixbuf.Pixbuf.new_from_file(str(path))
        width, height = src.get_width(), src.get_height()
        if not width or not height:
            return None
        scale = max(size / width, size / height)
        scaled_w, scaled_h = (
            max(size, round(width * scale)),
            max(size, round(height * scale)),
        )
        if (scaled_w, scaled_h) != (width, height):
            src = src.scale_simple(scaled_w, scaled_h, GdkPixbuf.InterpType.BILINEAR)
        if src is None:
            return None
        left, top = (scaled_w - size) // 2, (scaled_h - size) // 2
        square = src.new_subpixbuf(left, top, size, size).add_alpha(True, 0, 0, 0)
        channels = square.get_n_channels()
        stride = square.get_rowstride()
        pixels = bytearray(square.get_pixels())
        center = size / 2.0
        radius = (size - 0.5) / 2.0
        samples = 3
        total = samples * samples
        for row in range(size):
            for col in range(size):
                covered = 0
                for sy in range(samples):
                    y = row + (sy + 0.5) / samples - center
                    for sx in range(samples):
                        x = col + (sx + 0.5) / samples - center
                        if x * x + y * y <= radius * radius:
                            covered += 1
                index = row * stride + col * channels + 3
                if not covered:
                    pixels[index] = 0
                elif covered < total:
                    pixels[index] = int(pixels[index] * covered / total)
        return GdkPixbuf.Pixbuf.new_from_bytes(
            GLib.Bytes.new(bytes(pixels)),
            GdkPixbuf.Colorspace.RGB,
            True,
            8,
            size,
            size,
            stride,
        )
    except Exception:
        return None


def patient_avatar(name, photo_path=None, size=48, tone=0):
    """Circular portrait when available, otherwise initials like AMAR Connect."""
    if photo_path and Path(str(photo_path)).is_file():
        pix = circular_pixbuf(photo_path, size)
        if pix is not None:
            image = Gtk.Image.new_from_pixbuf(pix)
            image.set_size_request(size, size)
            image.set_halign(Gtk.Align.CENTER)
            image.set_valign(Gtk.Align.CENTER)
            css_class(image, "patient-avatar")
            if size >= 64:
                css_class(image, "patient-avatar-lg")
            return image
    holder = box()
    holder.set_size_request(size, size)
    holder.set_halign(Gtk.Align.CENTER)
    holder.set_valign(Gtk.Align.CENTER)
    holder.set_hexpand(False)
    holder.set_vexpand(False)
    css_class(holder, "patient-avatar")
    css_class(holder, f"patient-avatar-tone-{tone % 3}")
    if size >= 64:
        css_class(holder, "patient-avatar-lg")
    mark = label(initials(name), None, False)
    mark.set_halign(Gtk.Align.CENTER)
    mark.set_valign(Gtk.Align.CENTER)
    mark.set_xalign(0.5)
    mark.set_yalign(0.5)
    holder.pack_start(mark, True, True, 0)
    return holder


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


def bracket_corners(cr, x0, y0, x1, y1, arm=42, radius=26):
    """Trace four rounded corner brackets around a rectangle (viewfinder frame)."""
    cr.move_to(x0, y0 + radius + arm)
    cr.line_to(x0, y0 + radius)
    cr.arc(x0 + radius, y0 + radius, radius, math.pi, math.pi * 1.5)
    cr.line_to(x0 + radius + arm, y0)

    cr.move_to(x1 - radius - arm, y0)
    cr.line_to(x1 - radius, y0)
    cr.arc(x1 - radius, y0 + radius, radius, -math.pi / 2, 0)
    cr.line_to(x1, y0 + radius + arm)

    cr.move_to(x1, y1 - radius - arm)
    cr.line_to(x1, y1 - radius)
    cr.arc(x1 - radius, y1 - radius, radius, 0, math.pi / 2)
    cr.line_to(x1 - radius - arm, y1)

    cr.move_to(x0 + radius + arm, y1)
    cr.line_to(x0 + radius, y1)
    cr.arc(x0 + radius, y1 - radius, radius, math.pi / 2, math.pi)
    cr.line_to(x0, y1 - radius - arm)


def _rounded(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, math.pi * 1.5)
    cr.close_path()


def field_unit_art():
    """Vector illustration of the complete integrated AMAR Field Unit."""
    area = Gtk.DrawingArea()
    area.set_size_request(190, 190)
    area.set_halign(Gtk.Align.CENTER)
    area.set_valign(Gtk.Align.CENTER)

    def draw(widget, cr):
        w, h = widget.get_allocated_width(), widget.get_allocated_height()
        if w < 2 or h < 2:
            return False
        scale = min(w / 200.0, h / 200.0)
        cr.save()
        cr.translate((w - 200 * scale) / 2, (h - 200 * scale) / 2)
        cr.scale(scale, scale)

        # Soft ground shadow under the rugged case.
        cr.save()
        cr.translate(100, 184)
        cr.scale(1.0, 0.24)
        cr.arc(0, 0, 76, 0, math.tau)
        cr.set_source_rgba(0.09, 0.16, 0.18, 0.14)
        cr.fill()
        cr.restore()

        # Open lid housing and inner bezel.
        _rounded(cr, 22, 14, 156, 112, 14)
        cr.set_source_rgba(0.17, 0.22, 0.24, 1)
        cr.fill_preserve()
        cr.set_source_rgba(0.36, 0.45, 0.47, 0.9)
        cr.set_line_width(2)
        cr.stroke()
        _rounded(cr, 32, 24, 136, 88, 9)
        cr.set_source_rgba(0.09, 0.13, 0.15, 1)
        cr.fill()
        # Display screen with an ECG trace.
        _rounded(cr, 40, 32, 120, 72, 6)
        cr.set_source_rgba(0.04, 0.48, 0.44, 1)
        cr.fill()
        cr.set_source_rgba(0.12, 0.68, 0.60, 0.55)
        cr.set_line_width(2)
        _rounded(cr, 46, 38, 108, 60, 4)
        cr.stroke()
        cr.set_source_rgba(0.92, 0.98, 0.97, 1)
        cr.set_line_width(2.6)
        cr.set_line_cap(1)
        cr.set_line_join(1)
        cr.move_to(54, 72)
        cr.line_to(78, 72)
        cr.line_to(84, 62)
        cr.line_to(91, 81)
        cr.line_to(98, 56)
        cr.line_to(106, 77)
        cr.line_to(113, 68)
        cr.line_to(122, 68)
        cr.line_to(146, 68)
        cr.stroke()

        # Lower base with front panel and side bumpers.
        _rounded(cr, 18, 118, 164, 70, 13)
        cr.set_source_rgba(0.20, 0.26, 0.28, 1)
        cr.fill_preserve()
        cr.set_source_rgba(0.36, 0.45, 0.47, 0.9)
        cr.set_line_width(2)
        cr.stroke()
        _rounded(cr, 30, 132, 140, 42, 7)
        cr.set_source_rgba(0.13, 0.18, 0.20, 1)
        cr.fill()

        # Three integrated modules seated along the top of the base.
        for x, tint in ((34, (0.91, 0.95, 0.94, 1)), (78, (0.24, 0.32, 0.34, 1)), (118, (0.24, 0.32, 0.34, 1))):
            _rounded(cr, x, 114, 34, 28, 5)
            cr.set_source_rgba(*tint)
            cr.fill_preserve()
            cr.set_source_rgba(0.42, 0.51, 0.52, 0.8)
            cr.set_line_width(1.4)
            cr.stroke()
            cr.set_source_rgba(0.10, 0.68, 0.58, 1)
            cr.arc(x + 9, 123, 3, 0, math.tau)
            cr.fill()
            cr.set_source_rgba(0.48, 0.58, 0.60, 0.9)
            cr.rectangle(x + 16, 120, 12, 3)
            cr.fill()
            cr.rectangle(x + 9, 131, 19, 3)
            cr.fill()

        # Teal front latches and carry handle.
        for x in (40, 142):
            _rounded(cr, x, 158, 18, 22, 4)
            cr.set_source_rgba(0.05, 0.55, 0.50, 1)
            cr.fill()
            _rounded(cr, x + 5, 163, 8, 12, 2)
            cr.set_source_rgba(0.10, 0.19, 0.20, 0.8)
            cr.fill()
        cr.set_line_width(4)
        cr.set_line_cap(1)
        cr.set_source_rgba(0.17, 0.22, 0.24, 1)
        cr.move_to(76, 188)
        cr.curve_to(82, 198, 118, 198, 124, 188)
        cr.stroke()

        cr.restore()
        return False

    area.connect("draw", draw)
    return area


def permission_art():
    """Vector illustration for the camera permission page (no network asset)."""
    area = Gtk.DrawingArea()
    area.set_size_request(330, 320)
    area.set_halign(Gtk.Align.CENTER)
    area.set_valign(Gtk.Align.CENTER)

    def draw(widget, cr):
        w, h = widget.get_allocated_width(), widget.get_allocated_height()
        if w < 2 or h < 2:
            return False
        scale = min(w / 360.0, h / 340.0)
        cr.save()
        cr.translate((w - 360 * scale) / 2, (h - 340 * scale) / 2)
        cr.scale(scale, scale)

        # Soft circular backdrop.
        cr.set_source_rgba(0.84, 0.94, 0.92, 0.72)
        cr.arc(176, 172, 136, 0, math.tau)
        cr.fill()

        # Teal scan corners.
        cr.set_source_rgba(0.043, 0.561, 0.518, 1)
        cr.set_line_width(5)
        cr.set_line_cap(1)  # round
        bracket_corners(cr, 38, 46, 322, 300, 40, 28)
        cr.stroke()

        # Identity card, slightly tilted.
        cr.save()
        cr.translate(180, 162)
        cr.rotate(-0.09)
        cr.translate(-180, -162)
        _rounded(cr, 82, 116, 154, 98, 12)
        cr.set_source_rgba(0.1, 0.16, 0.18, 0.10)
        cr.fill()
        _rounded(cr, 80, 110, 154, 98, 12)
        cr.set_source_rgba(1, 1, 1, 1)
        cr.fill_preserve()
        cr.set_source_rgba(0.83, 0.89, 0.89, 1)
        cr.set_line_width(2)
        cr.stroke()
        # Avatar and shoulders.
        cr.set_source_rgba(0.62, 0.69, 0.71, 1)
        cr.arc(112, 145, 15, 0, math.tau)
        cr.fill()
        _rounded(cr, 91, 162, 42, 28, 13)
        cr.fill()
        # Detail lines.
        for y, width, colour in (
            (132, 66, (0.67, 0.73, 0.75, 1)),
            (149, 50, (0.80, 0.85, 0.86, 1)),
            (166, 60, (0.80, 0.85, 0.86, 1)),
        ):
            _rounded(cr, 140, y, width, 7, 3)
            cr.set_source_rgba(*colour)
            cr.fill()
        cr.restore()

        # Camera body and lens.
        _rounded(cr, 104, 190, 160, 100, 18)
        cr.set_source_rgba(0.09, 0.14, 0.16, 0.16)
        cr.fill()
        _rounded(cr, 100, 184, 160, 102, 18)
        cr.set_source_rgba(0.137, 0.196, 0.216, 1)
        cr.fill()
        _rounded(cr, 138, 165, 64, 30, 11)
        cr.set_source_rgba(0.137, 0.196, 0.216, 1)
        cr.fill()
        # Lens.
        cr.set_source_rgba(0.94, 0.97, 0.97, 1)
        cr.arc(180, 236, 36, 0, math.tau)
        cr.fill()
        cr.set_source_rgba(0.09, 0.14, 0.16, 1)
        cr.arc(180, 236, 30, 0, math.tau)
        cr.fill()
        cr.set_source_rgba(0.19, 0.27, 0.30, 1)
        cr.arc(180, 236, 20, 0, math.tau)
        cr.fill()
        cr.set_source_rgba(0.47, 0.60, 0.63, 0.65)
        cr.arc(172, 228, 6, 0, math.tau)
        cr.fill()
        # Small flash window.
        _rounded(cr, 230, 198, 17, 9, 4)
        cr.set_source_rgba(0.48, 0.58, 0.60, 1)
        cr.fill()

        # Teal shield with check mark.
        cr.save()
        cr.translate(266, 258)
        # Shadow.
        cr.move_to(0, -42)
        cr.curve_to(-14, -33, -25, -31, -34, -30)
        cr.line_to(-34, -8)
        cr.curve_to(-34, 15, -19, 30, 0, 41)
        cr.curve_to(19, 30, 34, 15, 34, -8)
        cr.line_to(34, -30)
        cr.curve_to(25, -31, 14, -33, 0, -42)
        cr.close_path()
        cr.set_source_rgba(0.04, 0.52, 0.48, 0.22)
        cr.fill()
        cr.translate(0, -3)
        cr.move_to(0, -42)
        cr.curve_to(-14, -33, -25, -31, -34, -30)
        cr.line_to(-34, -8)
        cr.curve_to(-34, 15, -19, 30, 0, 41)
        cr.curve_to(19, 30, 34, 15, 34, -8)
        cr.line_to(34, -30)
        cr.curve_to(25, -31, 14, -33, 0, -42)
        cr.close_path()
        cr.set_source_rgba(0.09, 0.68, 0.59, 1)
        cr.fill_preserve()
        cr.set_source_rgba(0.02, 0.42, 0.38, 1)
        cr.set_line_width(2)
        cr.stroke()
        cr.set_source_rgba(1, 1, 1, 1)
        cr.set_line_width(7)
        cr.set_line_cap(1)
        cr.set_line_join(1)
        cr.move_to(-15, 0)
        cr.line_to(-4, 11)
        cr.line_to(17, -11)
        cr.stroke()
        cr.restore()
        cr.restore()
        return False

    area.connect("draw", draw)
    return area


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
