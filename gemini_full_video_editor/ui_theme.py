"""Light/dark, MusicBar-style theme for every tkinter tool (TaoF fork).

install() is called once from the package __init__ (same place as i18n and
ui_fit), so every tool window gets the theme without touching tool logic:
tk.Tk / tk.Toplevel creation is wrapped and the ttk styles below are applied
to the new window. Palette: near-black background, layered dark surfaces,
mint-green accent with a violet secondary, Segoe UI text.
"""

from __future__ import annotations

import json
import os
import tkinter as tk
from tkinter import ttk
from typing import Any

from .paths import APP_DIR

FONT = "Segoe UI"
SETTINGS_PATH = APP_DIR / "videoai_ui.settings.json"

PALETTES = {
    "dark": {
        "BG": "#0f1115", "SURFACE": "#161a21", "CARD": "#1c212b",
        "CARD_HOVER": "#242b38", "BORDER": "#2b323f", "TEXT": "#f2f4f8",
        "MUTED": "#9aa3b2", "ACCENT": "#2ee6a8", "ACCENT_DARK": "#0b3d2c",
        "ACCENT_TEXT": "#06231a", "ACCENT_HOVER": "#5ff0bd",
        "VIOLET": "#8b5cf6", "DANGER": "#f87171",
    },
    "light": {
        "BG": "#f4f6f9", "SURFACE": "#ffffff", "CARD": "#ffffff",
        "CARD_HOVER": "#eef4f1", "BORDER": "#d7dee8", "TEXT": "#17202b",
        "MUTED": "#5f6b7a", "ACCENT": "#0a9d6e", "ACCENT_DARK": "#c9f2e2",
        "ACCENT_TEXT": "#ffffff", "ACCENT_HOVER": "#0bb57e",
        "VIOLET": "#7c3aed", "DANGER": "#dc2626",
    },
}

BG = SURFACE = CARD = CARD_HOVER = BORDER = TEXT = MUTED = ""
ACCENT = ACCENT_DARK = ACCENT_TEXT = ACCENT_HOVER = VIOLET = DANGER = ""
_mode = {"current": "dark"}


def current_mode() -> str:
    return _mode["current"]


def _saved_mode() -> str:
    env = os.environ.get("VIDEOAI_THEME", "").strip().lower()
    if env in PALETTES:
        return env
    try:
        data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("theme") in PALETTES:
            return str(data["theme"])
    except (OSError, ValueError):
        pass
    return "dark"


def set_mode(mode: str, save: bool = True) -> str:
    """Switch palette (module colour globals follow) and remember the choice
    in videoai_ui.settings.json next to the language setting."""
    if mode not in PALETTES:
        mode = "dark"
    _mode["current"] = mode
    globals().update(PALETTES[mode])
    if save:
        try:
            data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                data = {}
        except (OSError, ValueError):
            data = {}
        data["theme"] = mode
        try:
            SETTINGS_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except OSError:
            pass
    return mode


set_mode(_saved_mode(), save=False)

_installed = {"done": False}


def apply_theme(root: tk.Misc) -> None:
    try:
        root.configure(background=BG)
    except tk.TclError:
        pass
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(".", background=BG, foreground=TEXT, font=(FONT, 10),
                    bordercolor=BORDER, focuscolor=ACCENT)
    style.configure("TFrame", background=BG)
    style.configure("Surface.TFrame", background=SURFACE)
    style.configure("Card.TFrame", background=CARD)
    style.configure("TLabel", background=BG, foreground=TEXT)
    style.configure("Muted.TLabel", background=BG, foreground=MUTED)
    style.configure("Card.TLabel", background=CARD, foreground=TEXT)
    style.configure("CardMuted.TLabel", background=CARD, foreground=MUTED)
    style.configure("Title.TLabel", background=BG, foreground=TEXT, font=(FONT, 20, "bold"))
    style.configure("Accent.TLabel", background=BG, foreground=ACCENT, font=(FONT, 20, "bold"))
    style.configure("Heading.TLabel", background=BG, foreground=TEXT, font=(FONT, 12, "bold"))

    style.configure("TButton", background=CARD, foreground=TEXT, bordercolor=BORDER,
                    relief="flat", padding=(12, 7), font=(FONT, 10))
    style.map("TButton",
              background=[("active", CARD_HOVER), ("pressed", BORDER), ("disabled", SURFACE)],
              foreground=[("disabled", MUTED)])
    style.configure("Accent.TButton", background=ACCENT, foreground=ACCENT_TEXT,
                    font=(FONT, 10, "bold"), padding=(14, 8))
    style.map("Accent.TButton",
              background=[("active", ACCENT_HOVER), ("pressed", ACCENT), ("disabled", SURFACE)],
              foreground=[("disabled", MUTED)])

    for widget in ("TEntry", "TCombobox", "TSpinbox"):
        style.configure(widget, fieldbackground=SURFACE, background=SURFACE, foreground=TEXT,
                        bordercolor=BORDER, arrowcolor=MUTED, insertcolor=TEXT, padding=6)
        style.map(widget, fieldbackground=[("readonly", SURFACE), ("disabled", BG)],
                  foreground=[("disabled", MUTED)])
    style.configure("TCheckbutton", background=BG, foreground=TEXT, indicatorbackground=SURFACE,
                    indicatorforeground=ACCENT)
    style.map("TCheckbutton", background=[("active", BG)],
              indicatorbackground=[("selected", ACCENT_DARK)])
    style.configure("TRadiobutton", background=BG, foreground=TEXT, indicatorbackground=SURFACE,
                    indicatorforeground=ACCENT)
    style.map("TRadiobutton", background=[("active", BG)],
              indicatorbackground=[("selected", ACCENT_DARK)])

    style.configure("TNotebook", background=BG, bordercolor=BORDER)
    style.configure("TNotebook.Tab", background=SURFACE, foreground=MUTED,
                    padding=(14, 7), font=(FONT, 10))
    style.map("TNotebook.Tab",
              background=[("selected", CARD), ("active", CARD_HOVER)],
              foreground=[("selected", ACCENT)])

    style.configure("Treeview", background=SURFACE, fieldbackground=SURFACE, foreground=TEXT,
                    bordercolor=BORDER, rowheight=26)
    style.configure("Treeview.Heading", background=CARD, foreground=TEXT,
                    font=(FONT, 10, "bold"), relief="flat", padding=6)
    style.map("Treeview", background=[("selected", ACCENT_DARK)],
              foreground=[("selected", TEXT)])
    style.map("Treeview.Heading", background=[("active", CARD_HOVER)])

    style.configure("TLabelframe", background=BG, bordercolor=BORDER)
    style.configure("TLabelframe.Label", background=BG, foreground=ACCENT, font=(FONT, 10, "bold"))
    style.configure("TSeparator", background=BORDER)
    style.configure("TProgressbar", background=ACCENT, troughcolor=SURFACE, bordercolor=BORDER)
    style.configure("Horizontal.TScale", background=BG, troughcolor=SURFACE)
    style.configure("Vertical.TScale", background=BG, troughcolor=SURFACE)
    for orient in ("Vertical", "Horizontal"):
        style.configure(f"{orient}.TScrollbar", background=CARD, troughcolor=BG,
                        bordercolor=BG, arrowcolor=MUTED)
        style.map(f"{orient}.TScrollbar", background=[("active", CARD_HOVER)])

    # Plain tk widgets read these defaults.
    for pattern, value in (
        ("*Text.background", SURFACE), ("*Text.foreground", TEXT),
        ("*Text.insertBackground", TEXT), ("*Text.selectBackground", ACCENT_DARK),
        ("*Listbox.background", SURFACE), ("*Listbox.foreground", TEXT),
        ("*Listbox.selectBackground", ACCENT_DARK),
        ("*Canvas.background", BG),
        ("*Menu.background", CARD), ("*Menu.foreground", TEXT),
        ("*Menu.activeBackground", CARD_HOVER), ("*Menu.activeForeground", TEXT),
    ):
        try:
            root.option_add(pattern, value)
        except tk.TclError:
            pass


def install() -> None:
    if _installed["done"]:
        return
    _installed["done"] = True
    for cls in (tk.Tk, tk.Toplevel):
        original = cls.__init__

        def wrapped(self: Any, *args: Any, _original: Any = original, **kwargs: Any) -> None:
            _original(self, *args, **kwargs)
            try:
                apply_theme(self)
            except tk.TclError:
                pass

        cls.__init__ = wrapped  # type: ignore[method-assign]
