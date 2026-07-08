"""Settings Manager class for persisting non-theme settings.

Responsible for handling general settings like font size, scientific mode
active status, and storing them under the 'settings' key of data/preferences.json.
"""

import os
import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class SettingsManager:
    """Manages user configuration and preferences.
    
    Attributes:
        filepath (str): The absolute path to preferences.json.
        settings (Dict[str, Any]): Dictionary of settings.
    """

    def __init__(self, filepath: str) -> None:
        self.filepath: str = filepath
        self.settings: Dict[str, Any] = {
            "font_size": "medium",
            "scientific_mode": False
        }
        self.load_settings()

    def _read_prefs(self) -> Dict[str, Any]:
        """Safely read preferences from file."""
        if not os.path.exists(self.filepath):
            return {}
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            logger.error("JSON decode error when reading preferences file in SettingsManager.")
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

    def load_settings(self) -> None:
        """Load settings from preferences file."""
        prefs = self._read_prefs()
        saved_settings = prefs.get("settings", {})
        # Update defaults with saved values
        for k, v in saved_settings.items():
            self.settings[k] = v
        logger.info(f"Loaded settings: {self.settings}")

    def save_settings(self) -> None:
        """Save settings to preferences file without overwriting other keys."""
        prefs = self._read_prefs()
        prefs["settings"] = self.settings
        self._write_prefs(prefs)
        logger.info("Saved settings to preferences file.")

    def get_setting(self, key: str, default: Any = None) -> Any:
        """Retrieve a specific setting value."""
        return self.settings.get(key, default)

    def set_setting(self, key: str, value: Any) -> None:
        """Set a setting value and persist it."""
        self.settings[key] = value
        self.save_settings()
        logger.info(f"Setting updated: {key} = {value}")
