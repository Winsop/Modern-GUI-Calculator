"""Theme Manager class for theme persistence and control.

Responsible for handling light/dark/system mode selection
and applying it via CustomTkinter.
"""

import os
import json
import logging
import customtkinter
from typing import Dict, Any

logger = logging.getLogger(__name__)

class ThemeManager:
    """Manages system theme and color mode.
    
    Attributes:
        filepath (str): The absolute path to preferences.json.
        theme (str): Current active theme ('light', 'dark', 'system').
    """

    def __init__(self, filepath: str) -> None:
        self.filepath: str = filepath
        self.theme: str = "system"
        self.load_theme()

    def _read_prefs(self) -> Dict[str, Any]:
        """Safely read preferences from file."""
        if not os.path.exists(self.filepath):
            return {}
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            logger.error("JSON decode error when reading preferences file in ThemeManager.")
            return {}
        except Exception as e:
            logger.error(f"Error reading preferences file: {e}")
            return {}

    def _write_prefs(self, prefs: Dict[str, Any]) -> None:
        """Safely write preferences to file."""
        try:
            os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(prefs, f, indent=4, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error writing preferences file: {e}")

    def load_theme(self) -> None:
        """Load theme key from disk and apply it."""
        prefs = self._read_prefs()
        self.theme = prefs.get("theme", "system")
        logger.info(f"Loaded theme option: {self.theme}")
        self.apply_theme()

    def save_theme(self) -> None:
        """Save current theme choice to preferences.json."""
        prefs = self._read_prefs()
        prefs["theme"] = self.theme
        self._write_prefs(prefs)
        logger.info(f"Saved theme selection '{self.theme}' to file.")

    def set_theme(self, theme: str) -> None:
        """Update and apply appearance mode.

        Args:
            theme: The target theme name ('light', 'dark', 'system').
        """
        valid_themes = {"light", "dark", "system"}
        if theme not in valid_themes:
            logger.error(f"Invalid theme attempted: {theme}. Defaulting to system.")
            theme = "system"

        self.theme = theme
        self.apply_theme()
        self.save_theme()

    def apply_theme(self) -> None:
        """Apply current color mode configuration to CustomTkinter."""
        try:
            customtkinter.set_appearance_mode(self.theme)
            logger.info(f"Applied appearance theme: {self.theme}")
        except Exception as e:
            logger.error(f"Failed to apply appearance theme '{self.theme}': {e}")
