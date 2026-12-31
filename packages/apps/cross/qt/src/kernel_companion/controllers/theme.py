"""Monochrome semantic design tokens exposed to QML, with dark and light palettes."""

from __future__ import annotations

import json
from pathlib import Path

from PySide6.QtCore import Property, QObject, Signal, Slot

DARK = {
    "bg": "#090909",
    "sidebarBg": "#0D0D0D",
    "surface": "#121212",
    "surfaceAlt": "#191919",
    "hover": "#232323",
    "text": "#F7F7F7",
    "textSecondary": "#A6A6A6",
    "textMuted": "#666666",
    "border": "#262626",
    "line": "#1D1D1D",
    "accent": "#F7F7F7",
    "accentSoft": "#282828",
    "accentHover": "#FFFFFF",
    "accentPressed": "#D8D8D8",
    "info": "#4CB8FF",
    "success": "#4ADE80",
    "warning": "#FACC15",
    "error": "#F87171",
    "onAccent": "#080808",
    "seriesPrimary": "#F7F7F7",
    "seriesSecondary": "#A6A6A6",
    "successSoft": "#123423",
    "successBorder": "#22543A",
    "successText": "#B7F7CF",
    "warningSoft": "#3A3012",
    "warningBorder": "#6B5718",
    "warningText": "#FDE68A",
    "canvasBg": "#0F0F0F",
    "gridLine": "#232323",
    "chartLine": "#202020",
    "figureBg": "#0B0B0B",
}

LIGHT = {
    "bg": "#F5F5F5",
    "sidebarBg": "#FAFAFA",
    "surface": "#FFFFFF",
    "surfaceAlt": "#F0F0F0",
    "hover": "#E5E5E5",
    "text": "#121212",
    "textSecondary": "#4B4B4B",
    "textMuted": "#8A8A8A",
    "border": "#DDDDDD",
    "line": "#E8E8E8",
    "accent": "#121212",
    "accentSoft": "#E4E4E4",
    "accentHover": "#000000",
    "accentPressed": "#343434",
    "info": "#0E93C4",
    "success": "#16A34A",
    "warning": "#B45309",
    "error": "#DC2626",
    "onAccent": "#FFFFFF",
    "seriesPrimary": "#121212",
    "seriesSecondary": "#626262",
    "successSoft": "#DCFCE7",
    "successBorder": "#86EFAC",
    "successText": "#15803D",
    "warningSoft": "#FEF3C7",
    "warningBorder": "#FBBF24",
    "warningText": "#92400E",
    "canvasBg": "#F8F8F8",
    "gridLine": "#E2E2E2",
    "chartLine": "#D8D8D8",
    "figureBg": "#FFFFFF",
}

PALETTES = {"dark": DARK, "light": LIGHT}


def settings_path() -> Path:
    return Path.home() / "Documents" / "kernel-companion" / "settings.json"


def load_mode() -> str:
    try:
        payload = json.loads(settings_path().read_text())
        if payload.get("theme") in PALETTES:
            return payload["theme"]
    except (OSError, json.JSONDecodeError):
        pass
    return "dark"


def _build_theme_class():
    changed = Signal()

    def _init(self, parent=None) -> None:
        QObject.__init__(self, parent)
        self._mode = load_mode()

    def _color(self, key: str) -> str:
        return PALETTES[self._mode][key]

    def _mode_get(self) -> str:
        return self._mode

    def _is_dark(self) -> bool:
        return self._mode == "dark"

    def _set_mode(self, mode: str) -> None:
        if mode not in PALETTES or mode == self._mode:
            return
        self._mode = mode
        try:
            settings_path().parent.mkdir(parents=True, exist_ok=True)
            settings_path().write_text(json.dumps({"theme": mode}) + "\n")
        except OSError:
            pass
        self.changed.emit()

    def _toggle(self) -> None:
        self.setMode("light" if self._mode == "dark" else "dark")

    attrs = {
        "__init__": _init,
        "_color": _color,
        "changed": changed,
        "mode": Property(str, _mode_get, notify=changed),
        "isDark": Property(bool, _is_dark, notify=changed),
        "setMode": Slot(str)(_set_mode),
        "toggle": Slot()(_toggle),
    }
    for key in DARK:
        attrs[key] = Property(str, lambda self, k=key: self._color(k), notify=changed)
    return type("Theme", (QObject,), attrs)


Theme = _build_theme_class()
