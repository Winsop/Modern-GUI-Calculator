"""Entry point for the Polished GUI Calculator.

Configures logging, creates Manager instances, locates data folders,
and starts the CustomTkinter GUI main event loop.
"""

import os
import sys
import logging
from calculator import CalculatorEngine
from history import HistoryManager
from settings import SettingsManager
from theme import ThemeManager
from ui import App

def main() -> None:
    # 1. Setup Logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )
    logger = logging.getLogger("main")
    logger.info("Initializing Polished GUI Calculator...")

    # 2. Establish absolute path directories
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    
    # 3. Preferences filepath
    pref_filepath = os.path.join(data_dir, "preferences.json")
    logger.info(f"Preferences storage path: {pref_filepath}")

    # 4. Instantiate engine and managers
    engine = CalculatorEngine()
    history_mgr = HistoryManager(pref_filepath)
    settings_mgr = SettingsManager(pref_filepath)
    theme_mgr = ThemeManager(pref_filepath)

    # 5. Initialize and launch UI window
    app = App(
        engine=engine,
        history_mgr=history_mgr,
        settings_mgr=settings_mgr,
        theme_mgr=theme_mgr
    )
    
    logger.info("Starting CustomTkinter main loop.")
    app.mainloop()

if __name__ == "__main__":
    main()
