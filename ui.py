"""User Interface module for the calculator.

Builds the display, button grids, sidebars, keyboard bindings, and accessibility
focus indicators using CustomTkinter. All state changes are forwarded to the managers/engine.
"""

import os
import logging
import tkinter as tk
import customtkinter as ctk
from typing import List, Dict, Any, Callable

# Import managers
from calculator import CalculatorEngine
from history import HistoryManager
from settings import SettingsManager
from theme import ThemeManager

logger = logging.getLogger(__name__)

class App(ctk.CTk):
    """Main window class representing the user interface."""

    def __init__(
        self,
        engine: CalculatorEngine,
        history_mgr: HistoryManager,
        settings_mgr: SettingsManager,
        theme_mgr: ThemeManager
    ) -> None:
        super().__init__()

        self.engine = engine
        self.history_mgr = history_mgr
        self.settings_mgr = settings_mgr
        self.theme_mgr = theme_mgr

        # Set title
        self.title("Polished GUI Calculator")
        
        # Load theme setting
        self.theme_mgr.apply_theme()

        # UI State variables
        self.settings_visible: bool = False
        self.history_visible: bool = False
        self.scientific_enabled: bool = self.settings_mgr.get_setting("scientific_mode", False)

        # Set window icon safely
        self._load_icon()

        # Initialize fonts (using CTkFont for dynamic scaling)
        self.formula_font = ctk.CTkFont(family="Segoe UI", size=20)
        self.display_font = ctk.CTkFont(family="Segoe UI", size=32, weight="bold")
        self.button_font = ctk.CTkFont(family="Segoe UI", size=18)
        self.label_font = ctk.CTkFont(family="Segoe UI", size=13)
        self.title_font = ctk.CTkFont(family="Segoe UI", size=16, weight="bold")

        # Apply initial font size setting
        font_size_setting = self.settings_mgr.get_setting("font_size", "medium")
        self._update_fonts_by_name(font_size_setting)

        # Configure Grid Layout for Main Window
        # Column 0: Settings Panel, Column 1: Calculator Main, Column 2: History Panel
        self.grid_columnconfigure(0, weight=0, minsize=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=0, minsize=0)
        self.grid_rowconfigure(0, weight=1)

        # Create components
        self._create_sidebars()
        self._create_main_calculator()

        # Adjust geometry based on initial panel states
        self.update_window_geometry()

        # Set minimum window size
        self.update_idletasks()
        self.minsize(380, 600)

        # Keyboard Bindings
        self.bind("<Key>", self._on_keyboard_press)
        # Ensure keyboard focus goes to the app window
        self.focus_set()

    def _load_icon(self) -> None:
        """Safely attempt to load calculator window icon."""
        try:
            icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "icon.ico")
            if os.path.exists(icon_path):
                self.iconbitmap(icon_path)
                logger.info(f"Loaded application icon from {icon_path}")
            else:
                logger.debug("Icon path not found; using default Tkinter icon.")
        except Exception as e:
            logger.warning(f"Could not load application icon: {e}")

    def _create_sidebars(self) -> None:
        """Construct settings and history container frames."""
        # --- Settings Panel ---
        self.settings_panel = ctk.CTkFrame(self, fg_color=("#E5E5EA", "#1E1E1E"), width=220, corner_radius=0)
        self.settings_panel.grid_propagate(False)

        # Settings Widgets
        settings_title = ctk.CTkLabel(self.settings_panel, text="Settings", font=self.title_font)
        settings_title.pack(anchor="w", padx=15, pady=(20, 15))

        # Appearance dropdown
        theme_label = ctk.CTkLabel(self.settings_panel, text="Theme Mode", font=self.label_font)
        theme_label.pack(anchor="w", padx=15, pady=(10, 2))
        self.theme_dropdown = ctk.CTkOptionMenu(
            self.settings_panel,
            values=["System", "Light", "Dark"],
            command=self._change_theme,
            font=self.label_font
        )
        self.theme_dropdown.set(self.theme_mgr.theme.capitalize())
        self.theme_dropdown.pack(fill="x", padx=15, pady=(0, 15))

        # Font size dropdown
        font_label = ctk.CTkLabel(self.settings_panel, text="Font Size", font=self.label_font)
        font_label.pack(anchor="w", padx=15, pady=(10, 2))
        self.font_dropdown = ctk.CTkOptionMenu(
            self.settings_panel,
            values=["Small", "Medium", "Large"],
            command=self._change_font_size,
            font=self.label_font
        )
        self.font_dropdown.set(self.settings_mgr.get_setting("font_size", "medium").capitalize())
        self.font_dropdown.pack(fill="x", padx=15, pady=(0, 15))

        # Scientific Mode Switch
        self.sci_switch = ctk.CTkSwitch(
            self.settings_panel,
            text="Scientific Mode",
            command=self._toggle_scientific,
            font=self.label_font
        )
        if self.scientific_enabled:
            self.sci_switch.select()
        self.sci_switch.pack(anchor="w", padx=15, pady=15)

        # High Contrast Switch
        self.hc_switch = ctk.CTkSwitch(
            self.settings_panel,
            text="High Contrast Theme",
            command=self._toggle_high_contrast,
            font=self.label_font
        )
        if self.settings_mgr.get_setting("high_contrast", False):
            self.hc_switch.select()
        self.hc_switch.pack(anchor="w", padx=15, pady=15)

        # Clear History Button
        clear_history_btn = ctk.CTkButton(
            self.settings_panel,
            text="Clear History",
            fg_color="#E74C3C",
            hover_color="#C0392B",
            text_color="#FFFFFF",
            command=self._clear_history_logs,
            font=self.label_font
        )
        clear_history_btn.pack(side="bottom", fill="x", padx=15, pady=25)

        # --- History Panel ---
        self.history_panel = ctk.CTkFrame(self, fg_color=("#E5E5EA", "#1E1E1E"), width=220, corner_radius=0)
        self.history_panel.grid_propagate(False)

        history_title = ctk.CTkLabel(self.history_panel, text="History Logs", font=self.title_font)
        history_title.pack(anchor="w", padx=15, pady=(20, 15))

        # Scrollable container for entries
        self.history_scroll = ctk.CTkScrollableFrame(self.history_panel, fg_color="transparent")
        self.history_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 15))
        
        self._refresh_history_list()

    def _create_main_calculator(self) -> None:
        """Construct the core calculator screen, display, and buttons grid."""
        # Main Frame in column 1
        self.main_calc_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_calc_frame.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)
        self.main_calc_frame.grid_rowconfigure(0, weight=0)  # Top Menu
        self.main_calc_frame.grid_rowconfigure(1, weight=1)  # Display area
        self.main_calc_frame.grid_rowconfigure(2, weight=4)  # Button keypad
        self.main_calc_frame.grid_columnconfigure(0, weight=1)

        # 1. Top navigation bar
        top_bar = ctk.CTkFrame(self.main_calc_frame, fg_color="transparent", height=45)
        top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        top_bar.grid_columnconfigure(0, weight=0)
        top_bar.grid_columnconfigure(1, weight=1)
        top_bar.grid_columnconfigure(2, weight=0)

        # Settings toggle button
        self.settings_btn = ctk.CTkButton(
            top_bar,
            text="⚙",
            width=36,
            height=36,
            fg_color="transparent",
            hover_color=("#E5E5EA", "#2C2C2E"),
            text_color=("#6C5CE7", "#A29BFE"),
            font=ctk.CTkFont(size=20),
            command=self._toggle_settings_panel
        )
        self.settings_btn.grid(row=0, column=0, sticky="w")
        self._setup_accessibility_focus(self.settings_btn)

        # Centered minimalist logo
        logo_label = ctk.CTkLabel(top_bar, text="GUI CALCULATOR", font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"))
        logo_label.grid(row=0, column=1, sticky="nsew")

        # History toggle button
        self.history_btn = ctk.CTkButton(
            top_bar,
            text="📜",
            width=36,
            height=36,
            fg_color="transparent",
            hover_color=("#E5E5EA", "#2C2C2E"),
            text_color=("#6C5CE7", "#A29BFE"),
            font=ctk.CTkFont(size=18),
            command=self._toggle_history_panel
        )
        self.history_btn.grid(row=0, column=2, sticky="e")
        self._setup_accessibility_focus(self.history_btn)

        # 2. Display screen area
        self.display_frame = ctk.CTkFrame(self.main_calc_frame, fg_color=("#E5E5EA", "#2C2C2E"), corner_radius=12)
        self.display_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 15))
        self.display_frame.grid_columnconfigure(0, weight=1)
        self.display_frame.grid_rowconfigure(0, weight=1)
        self.display_frame.grid_rowconfigure(1, weight=1)

        # Display Copy Button (micro-interaction)
        self.copy_btn = ctk.CTkButton(
            self.display_frame,
            text="📋",
            width=32,
            height=32,
            fg_color="transparent",
            hover_color=("#D1D1D6", "#3A3A3C"),
            text_color=("#6C5CE7", "#A29BFE"),
            font=ctk.CTkFont(size=16),
            command=self._copy_display_to_clipboard
        )
        self.copy_btn.place(x=8, y=8)
        self._setup_accessibility_focus(self.copy_btn)

        # Formula history line
        self.formula_label = ctk.CTkLabel(
            self.display_frame,
            text="",
            anchor="e",
            justify="right",
            text_color=("#7F8C8D", "#95A5A6"),
            font=self.formula_font
        )
        self.formula_label.grid(row=0, column=0, sticky="sew", padx=15, pady=(20, 2))

        # Main active result readout (uses Entry to make it scrollable/copyable, state is readonly)
        self.display_entry = ctk.CTkEntry(
            self.display_frame,
            justify="right",
            font=self.display_font,
            fg_color="transparent",
            border_width=0,
            state="readonly",
            text_color=("#000000", "#FFFFFF")
        )
        self.display_entry.grid(row=1, column=0, sticky="new", padx=15, pady=(0, 10))
        # Initial display content
        self._update_display_widgets("0")

        # 3. Keypad keypad_container
        self.keypad_container = ctk.CTkFrame(self.main_calc_frame, fg_color="transparent")
        self.keypad_container.grid(row=2, column=0, sticky="nsew")
        self.keypad_container.grid_rowconfigure(0, weight=1)
        self.keypad_container.grid_columnconfigure(0, weight=0, minsize=0) # Sci key grid
        self.keypad_container.grid_columnconfigure(1, weight=1)            # Std key grid

        # Construct scientific key frame
        self.scientific_frame = ctk.CTkFrame(self.keypad_container, fg_color="transparent")
        # Construct standard key frame
        self.standard_frame = ctk.CTkFrame(self.keypad_container, fg_color="transparent")

        self._build_keypad_grids()

    def _build_keypad_grids(self) -> None:
        """Initialize standard and scientific button containers."""
        # Clear frames if they had contents (useful on restyle)
        for widget in self.scientific_frame.winfo_children():
            widget.destroy()
        for widget in self.standard_frame.winfo_children():
            widget.destroy()

        colors = self._get_palette()

        # Configure standard buttons row/columns weights
        for r in range(5):
            self.standard_frame.rowconfigure(r, weight=1)
        for c in range(4):
            self.standard_frame.columnconfigure(c, weight=1)

        # Standard Key Definitions
        # Tuple format: (Text, Row, Col, Type: 'digit'/'op'/'special'/'equal')
        std_keys = [
            ("C", 0, 0, "special"), ("(", 0, 1, "special"), (")", 0, 2, "special"), ("⌫", 0, 3, "special"),
            ("7", 1, 0, "digit"),   ("8", 1, 1, "digit"),   ("9", 1, 2, "digit"),   ("÷", 1, 3, "op"),
            ("4", 2, 0, "digit"),   ("5", 2, 1, "digit"),   ("6", 2, 2, "digit"),   ("×", 2, 3, "op"),
            ("1", 3, 0, "digit"),   ("2", 3, 1, "digit"),   ("3", 3, 2, "digit"),   ("−", 3, 3, "op"),
            ("0", 4, 0, "digit"),   (".", 4, 1, "digit"),   ("=", 4, 2, "equal"),   ("+", 4, 3, "op")
        ]

        # Populate standard keys
        for txt, r, c, ktype in std_keys:
            btn = self._create_custom_btn(txt, ktype, self.standard_frame, colors)
            btn.grid(row=r, column=c, sticky="nsew", padx=4, pady=4)

        # Configure scientific buttons row/column weights
        for r in range(5):
            self.scientific_frame.rowconfigure(r, weight=1)
        for c in range(2):
            self.scientific_frame.columnconfigure(c, weight=1)

        # Scientific Key Definitions
        sci_keys = [
            ("sin", 0, 0), ("cos", 0, 1),
            ("tan", 1, 0), ("log", 1, 1),
            ("ln", 2, 0),  ("√", 2, 1),
            ("π", 3, 0),   ("e", 3, 1),
            ("^", 4, 0),   ("%", 4, 1)
        ]

        # Populate scientific keys
        for txt, r, c in sci_keys:
            # All scientific actions are operators/functions, mapped to op color styling
            btn = self._create_custom_btn(txt, "op", self.scientific_frame, colors)
            btn.grid(row=r, column=c, sticky="nsew", padx=4, pady=4)

        # Grid them inside container based on current layout setting
        if self.scientific_enabled:
            self.scientific_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
            self.keypad_container.grid_columnconfigure(0, weight=1, minsize=140)
        else:
            self.scientific_frame.grid_forget()
            self.keypad_container.grid_columnconfigure(0, weight=0, minsize=0)
            
        self.standard_frame.grid(row=0, column=1, sticky="nsew")

    def _create_custom_btn(
        self,
        text: str,
        btn_type: str,
        parent: ctk.CTkFrame,
        colors: Dict[str, Any]
    ) -> ctk.CTkButton:
        """Create a stylized CTkButton matching custom typography and theme colors.

        Args:
            text: Visual string label on the button.
            btn_type: Categorization used for coloring ('digit', 'op', 'special', 'equal').
            parent: Destination Tkinter container.
            colors: Custom palette mapping config.
        """
        # Select colors based on button type
        fg_col = colors.get(f"{btn_type}_fg")
        hover_col = colors.get(f"{btn_type}_hover")
        text_col = colors.get(f"{btn_type}_text")
        border_col = colors.get(f"{btn_type}_border_color", "#404040")
        b_width = colors.get(f"{btn_type}_border", 0)

        # Routing action click
        action: Callable[[], None]
        if text == "C":
            action = self.on_clear
        elif text == "⌫":
            action = self.on_backspace
        elif text == "=":
            action = self.on_calculate
        else:
            # Map visual click values to what CalculatorEngine.input expects
            input_val = text
            if text in {"sin", "cos", "tan", "log", "ln", "√"}:
                input_val = f"{text}("
            action = lambda: self.on_button_press(input_val)

        btn = ctk.CTkButton(
            parent,
            text=text,
            fg_color=fg_col,
            hover_color=hover_col,
            text_color=text_col,
            border_color=border_col,
            border_width=b_width,
            font=self.button_font,
            corner_radius=10,
            command=action
        )
        
        self._setup_accessibility_focus(btn)
        return btn

    def _setup_accessibility_focus(self, button: ctk.CTkButton) -> None:
        """Attach visible outline indicators to keys when focused via keyboard traversal."""
        # Highlight when focused, restore styling on focus out
        hc_active = self.settings_mgr.get_setting("high_contrast", False)
        focus_color = ("#000000", "#FFFFFF") if hc_active else ("#574BFC", "#A29BFE")
        
        button.bind("<FocusIn>", lambda e: button.configure(border_width=2, border_color=focus_color))
        button.bind("<FocusOut>", lambda e: button.configure(border_width=0))

    def _get_palette(self) -> Dict[str, Any]:
        """Generate theme tuples resolving light/dark settings dynamically."""
        hc_enabled = self.settings_mgr.get_setting("high_contrast", False)
        
        if hc_enabled:
            # Stark high contrast styling
            return {
                "digit_fg": ("#FFFFFF", "#000000"),
                "digit_hover": ("#D1D1D6", "#3A3A3C"),
                "digit_text": ("#000000", "#FFFFFF"),
                "digit_border": 2,
                "digit_border_color": ("#000000", "#FFFFFF"),
                
                "op_fg": ("#FFFFFF", "#000000"),
                "op_hover": ("#D1D1D6", "#3A3A3C"),
                "op_text": ("#000000", "#FFFFFF"),
                "op_border": 2,
                "op_border_color": ("#000000", "#FFFFFF"),
                
                "special_fg": ("#FFFFFF", "#000000"),
                "special_hover": ("#D1D1D6", "#3A3A3C"),
                "special_text": ("#000000", "#FFFFFF"),
                "special_border": 2,
                "special_border_color": ("#000000", "#FFFFFF"),
                
                "equal_fg": ("#000000", "#FFFFFF"),
                "equal_hover": ("#3A3A3C", "#D1D1D6"),
                "equal_text": ("#FFFFFF", "#000000"),
                "equal_border": 3,
                "equal_border_color": ("#000000", "#FFFFFF"),
            }
        else:
            # Polished default UI styling (Teal/Purple Accent)
            return {
                "digit_fg": ("#FFFFFF", "#2C2C2E"),
                "digit_hover": ("#E5E5EA", "#3A3A3C"),
                "digit_text": ("#000000", "#FFFFFF"),
                "digit_border": 0,
                
                "op_fg": ("#E5E5EA", "#3A3A3C"),
                "op_hover": ("#D1D1D6", "#48484A"),
                "op_text": ("#000000", "#FFFFFF"),
                "op_border": 0,
                
                "special_fg": ("#D1D1D6", "#48484A"),
                "special_hover": ("#C7C7CC", "#545456"),
                "special_text": ("#6C5CE7", "#A29BFE"),
                "special_border": 0,
                
                "equal_fg": ("#6C5CE7", "#6C5CE7"),
                "equal_hover": ("#574BFC", "#574BFC"),
                "equal_text": ("#FFFFFF", "#FFFFFF"),
                "equal_border": 0,
            }

    def _update_display_widgets(self, expression_text: str, formula_text: str = "") -> None:
        """Modify formula readout label and main screen text safely.

        Args:
            expression_text: Active entry or error state.
            formula_text: Preview showing history calculation steps.
        """
        # Format visual representation
        # E.g. empty output string displays zero
        display_val = expression_text if expression_text != "" else "0"
        
        # Insert text by toggling write state
        self.display_entry.configure(state="normal")
        self.display_entry.delete(0, tk.END)
        self.display_entry.insert(0, display_val)
        self.display_entry.configure(state="readonly")
        
        # Scroll right to make sure ending characters are visible
        self.display_entry.xview_moveto(1.0)
        
        # Update upper formula label
        self.formula_label.configure(text=formula_text)

    # --- Click Event Routers (Pass through to Engine) ---

    def on_button_press(self, value: str) -> None:
        """Forwards standard button input to the engine and re-renders display."""
        # Save previous formula logic if we had evaluated it
        expr = self.engine.input(value)
        self._update_display_widgets(expr)

    def on_clear(self) -> None:
        """Forwards clear event to engine."""
        expr = self.engine.clear()
        self._update_display_widgets(expr)

    def on_backspace(self) -> None:
        """Forwards backspace event to engine."""
        expr = self.engine.backspace()
        self._update_display_widgets(expr)

    def on_calculate(self) -> None:
        """Calls calculation evaluation, logs success, and updates panels."""
        prev_expr = self.engine.expression
        # Perform AST evaluation
        result = self.engine.calculate()
        
        if result != "Error":
            # Save calculations to history
            self.history_mgr.add_entry(prev_expr, result)
            self._refresh_history_list()
            self._update_display_widgets(result, f"{prev_expr} =")
        else:
            self._update_display_widgets("Error", prev_expr)

    # --- Clipboard Helper ---

    def _copy_display_to_clipboard(self) -> None:
        """Copy active result text to system clipboard with visual micro-interaction confirmation."""
        display_val = self.display_entry.get()
        if display_val and display_val != "Error":
            self.clipboard_clear()
            self.clipboard_append(display_val)
            self.update()
            
            # Temporary confirmation text replacement
            self.copy_btn.configure(text="✓")
            self.after(1200, lambda: self.copy_btn.configure(text="📋"))
            logger.info(f"Copied '{display_val}' to clipboard.")

    # --- Toggle sidebars ---

    def _toggle_settings_panel(self) -> None:
        """Slide Settings options in or out."""
        if self.settings_visible:
            self.settings_panel.grid_forget()
            self.settings_visible = False
            self.settings_btn.configure(fg_color="transparent")
        else:
            # If opposite panel is open, close it to keep design clean
            if self.history_visible:
                self._toggle_history_panel()

            self.settings_panel.grid(row=0, column=0, sticky="nsew")
            self.settings_visible = True
            # Visual click lock
            self.settings_btn.configure(fg_color=("#D1D1D6", "#2C2C2E"))
            
        self.update_window_geometry()

    def _toggle_history_panel(self) -> None:
        """Slide History logs in or out."""
        if self.history_visible:
            self.history_panel.grid_forget()
            self.history_visible = False
            self.history_btn.configure(fg_color="transparent")
        else:
            if self.settings_visible:
                self._toggle_settings_panel()

            self.history_panel.grid(row=0, column=2, sticky="nsew")
            self.history_visible = True
            self.history_btn.configure(fg_color=("#D1D1D6", "#2C2C2E"))
            
        self.update_window_geometry()

    def _toggle_scientific(self) -> None:
        """Add/remove extra scientific panel buttons from keypad grid."""
        self.scientific_enabled = not self.scientific_enabled
        self.settings_mgr.set_setting("scientific_mode", self.scientific_enabled)
        
        # Redraw grids
        self._build_keypad_grids()
        self.update_window_geometry()

    def _toggle_high_contrast(self) -> None:
        """Toggle accessibility high-contrast color scheme."""
        hc_active = not self.settings_mgr.get_setting("high_contrast", False)
        self.settings_mgr.set_setting("high_contrast", hc_active)
        
        # Redraw button grids with new palette
        self._build_keypad_grids()
        
        # Update focus binding configs
        # Recolor top frame buttons
        colors = self._get_palette()
        self._setup_accessibility_focus(self.settings_btn)
        self._setup_accessibility_focus(self.history_btn)
        self._setup_accessibility_focus(self.copy_btn)

    def _change_theme(self, choice: str) -> None:
        """Update and trigger theme manager changes."""
        self.theme_mgr.set_theme(choice.lower())

    def _change_font_size(self, choice: str) -> None:
        """Modify fonts and trigger layout updates."""
        font_size = choice.lower()
        self.settings_mgr.set_setting("font_size", font_size)
        self._update_fonts_by_name(font_size)

    def _update_fonts_by_name(self, size_name: str) -> None:
        """Alter existing CTkFont size configurations.

        Changes propagate to all widgets bound to these fonts.
        """
        if size_name == "small":
            self.formula_font.configure(size=16)
            self.display_font.configure(size=24)
            self.button_font.configure(size=14)
            self.label_font.configure(size=11)
            self.title_font.configure(size=14)
        elif size_name == "large":
            self.formula_font.configure(size=24)
            self.display_font.configure(size=40)
            self.button_font.configure(size=22)
            self.label_font.configure(size=15)
            self.title_font.configure(size=18)
        else: # medium
            self.formula_font.configure(size=20)
            self.display_font.configure(size=32)
            self.button_font.configure(size=18)
            self.label_font.configure(size=13)
            self.title_font.configure(size=16)

    def _clear_history_logs(self) -> None:
        """Wipes history items and re-renders scroll contents."""
        self.history_mgr.clear_history()
        self._refresh_history_list()

    def _refresh_history_list(self) -> None:
        """Re-draws elements inside scrollable history frame."""
        # Remove old history cards
        for widget in self.history_scroll.winfo_children():
            widget.destroy()

        history_items = self.history_mgr.get_history()

        if not history_items:
            empty_lbl = ctk.CTkLabel(
                self.history_scroll,
                text="No calculations yet",
                font=self.label_font,
                text_color=("#95A5A6", "#7F8C8D")
            )
            empty_lbl.pack(pady=20)
            return

        for idx, item in enumerate(history_items):
            # Create a history entry box/card
            card = ctk.CTkFrame(self.history_scroll, fg_color=("#FFFFFF", "#2C2C2E"), corner_radius=8)
            card.pack(fill="x", pady=4, padx=2)

            # Left side content: equation
            text_container = ctk.CTkFrame(card, fg_color="transparent")
            text_container.pack(side="left", fill="both", expand=True, padx=8, pady=6)

            eq_txt = f"{item['expression']}"
            res_txt = f"= {item['result']}"

            eq_lbl = ctk.CTkLabel(text_container, text=eq_txt, font=ctk.CTkFont(size=12), anchor="w", justify="left")
            eq_lbl.pack(fill="x")
            
            res_lbl = ctk.CTkLabel(
                text_container,
                text=res_txt,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=("#6C5CE7", "#A29BFE"),
                anchor="w",
                justify="left"
            )
            res_lbl.pack(fill="x")

            # Route clicking the card (or text inside it) to reload that expression
            reload_action = lambda i=item: self._reload_history_expression(i["expression"])
            card.bind("<Button-1>", lambda e, act=reload_action: act())
            eq_lbl.bind("<Button-1>", lambda e, act=reload_action: act())
            res_lbl.bind("<Button-1>", lambda e, act=reload_action: act())

            # Right side: copy button for card
            item_copy_btn = ctk.CTkButton(
                card,
                text="📋",
                width=24,
                height=24,
                fg_color="transparent",
                hover_color=("#D1D1D6", "#3A3A3C"),
                text_color=("#6C5CE7", "#A29BFE"),
                font=ctk.CTkFont(size=12),
                command=lambda r=item["result"]: self._copy_text_to_clipboard(r)
            )
            item_copy_btn.pack(side="right", padx=6, pady=6)
            self._setup_accessibility_focus(item_copy_btn)

    def _reload_history_expression(self, expression: str) -> None:
        """Loads a past expression back into the active engine display.

        Args:
            expression: The historic formula to reload.
        """
        self.engine.clear()
        
        # Load each character into the engine
        # Be careful: some items are multi-character tokens like sin(, log( etc.
        # We can reconstruct it character by character, or just assign it directly.
        # However, to maintain single source of truth and guards, we can set the expression directly.
        # But wait! Setting engine expression directly is safe here because it's already verified history.
        # Let's assign it directly to ensure perfect reload, and update display.
        self.engine.expression = expression
        self.engine._is_error_state = False
        self._update_display_widgets(expression)
        logger.info(f"Reloaded expression from history: '{expression}'")

    def _copy_text_to_clipboard(self, text: str) -> None:
        """Raw clip board copy helper."""
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        logger.info(f"Copied history result '{text}' to clipboard.")

    def update_window_geometry(self) -> None:
        """Dynamically scale width settings based on active panels configuration."""
        width = 380
        if self.scientific_enabled:
            width += 140
        if self.settings_visible:
            width += 220
        if self.history_visible:
            width += 220

        # Keep current height or default min
        height = self.winfo_height()
        if height < 600:
            height = 600

        self.geometry(f"{width}x{height}")

    # --- Keyboard Handler ---

    def _on_keyboard_press(self, event: tk.Event) -> None:
        """Process keyboard keyboard shortcuts, matching standard layouts."""
        char = event.char
        keysym = event.keysym

        logger.debug(f"Keyboard event: char='{char}', keysym='{keysym}'")

        if keysym == "Return":
            self.on_calculate()
        elif keysym == "BackSpace":
            self.on_backspace()
        elif keysym in {"Escape", "Delete"}:
            self.on_clear()
        elif char in "0123456789.()":
            self.on_button_press(char)
        elif char == "+":
            self.on_button_press("+")
        elif char == "-":
            self.on_button_press("−")
        elif char == "*":
            self.on_button_press("×")
        elif char == "/":
            self.on_button_press("÷")
        elif char == "^":
            self.on_button_press("^")
        elif char == "%":
            self.on_button_press("%")
        elif char == "p" or char == "P":
            # Short-key for Pi
            self.on_button_press("π")
        elif char == "e" or char == "E":
            # Short-key for e
            # Only trigger 'e' constant if focus isn't in an entry where user types normal letters
            self.on_button_press("e")
