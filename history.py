"""History Manager class for persistent calculation logs.

Responsible for loading, saving, appending, and clearing calculations
under the 'history' key in data/preferences.json.
"""

import os
import json
import logging
from datetime import datetime
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class HistoryManager:
    """Manages the history of calculations and persists them to preferences.json.
    
    Attributes:
        filepath (str): The absolute path to preferences.json.
        history (List[Dict[str, str]]): List of past calculations.
    """

    def __init__(self, filepath: str) -> None:
        self.filepath: str = filepath
        self.history: List[Dict[str, str]] = []
        self.load_history()

    def _read_prefs(self) -> Dict[str, Any]:
        """Safely read preferences from file."""
        if not os.path.exists(self.filepath):
            return {}
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            logger.error("JSON decode error when reading preferences file. Initializing fresh.")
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

    def load_history(self) -> None:
        """Load history list from disk."""
        prefs = self._read_prefs()
        self.history = prefs.get("history", [])
        logger.info(f"Loaded {len(self.history)} history entries.")

    def save_history(self) -> None:
        """Save history list to disk without overwriting other keys."""
        prefs = self._read_prefs()
        prefs["history"] = self.history
        self._write_prefs(prefs)
        logger.info("Saved calculation history to preferences file.")

    def add_entry(self, expression: str, result: str) -> None:
        """Add a calculation entry to history and save it.

        Args:
            expression: The math formula that was evaluated.
            result: The final result of the calculation.
        """
        # Exclude error calculations from history
        if result == "Error" or not expression.strip():
            return

        entry = {
            "expression": expression,
            "result": result,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        # Insert at the beginning so it's ordered most-recent-first
        self.history.insert(0, entry)
        
        # Limit history size to e.g. 50 entries
        if len(self.history) > 50:
            self.history = self.history[:50]
            
        self.save_history()

    def get_history(self) -> List[Dict[str, str]]:
        """Return the calculation logs."""
        return self.history

    def clear_history(self) -> None:
        """Wipe calculation logs and save update to file."""
        self.history = []
        self.save_history()
        logger.info("Cleared calculation history.")
