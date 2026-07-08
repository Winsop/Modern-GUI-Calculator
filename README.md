# Modern GUI Calculator

A modern, professional-grade desktop calculator application built in Python using **CustomTkinter**. Designed as a portfolio piece, it showcases clean object-oriented architecture, modular design, safe Abstract Syntax Tree (AST) expression evaluation, and persistent user settings.


## Features

- **Advanced Safe Evaluation**: Uses Python's `ast` parsing library to recursively validate math formulas, preventing execution of arbitrary code and restricting operations to allowed numbers, operators, and functions. Exponentiation is bounded to prevent CPU-hanging Denial of Service.
- **Modern Responsive Design**: Fully responsive layout using Tkinter grid weights. The UI automatically and fluidly resizes digits, buttons, display readouts, and panel dimensions.
- **Multi-Line Display**: Shows the previous formula steps alongside a running large display showing the active entry, supporting smooth horizontal scrolling for long equations.
- **Collapsible Drawer Sidebars**:
  - **Settings Panel**: Adjust application theme (Light/Dark/System), font scale sizing (Small/Medium/Large), and accessibility features.
  - **History Log**: Keeps a log of past successful calculations (persisted to disk), with single-click reload features and clipboard copies.
- **Scientific Mode Toggle**: Seamlessly expands standard layout to a 6-column grid featuring trigonometric (`sin`, `cos`, `tan`), logarithmic (`log`, `ln`), square root (`√`), exponents (`^`), and constants (`π`, `e`).
- **Comprehensive Keyboard Bindings**: Navigate, input, calculate, delete, and clear using standard keyboard mappings synchronized with button presses.
- **Accessibility Pass**: Custom high-contrast theme, scalable font configurations, and tab-key keyboard traversal with high-visibility purple border focus indicators.

---

## Architecture & Modular Design

Strict object-oriented separations ensure that logic, data, and layout modules are loosely coupled:

```mermaid
graph TD
    A[main.py] --> B[ui.py: App Class]
    B --> C[calculator.py: CalculatorEngine]
    B --> D[history.py: HistoryManager]
    B --> E[settings.py: SettingsManager]
    B --> F[theme.py: ThemeManager]
    C --> G[utils.py: Safe AST Evaluator]
    D -.-> H[(data/preferences.json)]
    E -.-> H
    F -.-> H
```

### Component Boundaries
- **`CalculatorEngine` (`calculator.py`)**: The single source of truth for expression states and result calculations. It remains independent of any graphical representation.
- **`HistoryManager` (`history.py`)**: Owns loaded calculations logs, logging successful expressions, and saving updates to the `preferences.json` file.
- **`ThemeManager` & `SettingsManager` (`theme.py`, `settings.py`)**: Jointly manage general user options, theme appearance, and high contrast settings in `preferences.json` using non-overlapping sub-keys.
- **`App` (`ui.py`)**: Serves strictly as the View/Controller. Renders the layout, updates widgets based on manager/engine returns, and handles user input events.
- **`utils.py`**: A helper library containing the AST evaluator.

---

## Directory Layout

```
.
├── main.py                 # App initialization, configures logging, and starts loop
├── ui.py                   # CustomTkinter GUI layout, panels, bindings, and indicators
├── calculator.py           # CalculatorEngine class: maintains formula expression state
├── history.py              # HistoryManager: saves, loads, and structures history list
├── settings.py             # SettingsManager: font size, scientific toggles, high-contrast
├── theme.py                # ThemeManager: light, dark, and system color mode switching
├── utils.py                # Helper library containing safe AST evaluation formulas
├── requirements.txt        # PIP dependencies list
├── README.md               # User documentation and developer specifications
├── data/
│   └── preferences.json    # JSON storage containing persisted user settings & history logs
└── tests/
    └── test_calculator.py  # Unit tests targeting the CalculatorEngine
```

---
## Technologies Used

- Python 3
- CustomTkinter
- Abstract Syntax Tree (AST)
- JSON
- Logging
- Pytest

---
## Installation & Setup

1. **Clone the project workspace directory.**
2. **Install the required packages**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the application**:
   ```bash
   python main.py
   ```

---

## Running Unit Tests

Unit tests are written using `pytest` and validate all edge cases of the calculator engine including:
- Basic operator precedence and parenthesis logic.
- Decimals and double decimal guards.
- Negative numbers and unary operators.
- Invalid syntax handling and Division by zero guards.
- Large exponents limits to prevent hangs.

Execute tests using:
```bash
pytest tests/test_calculator.py
```
## License

This project is licensed under the MIT License.
---
