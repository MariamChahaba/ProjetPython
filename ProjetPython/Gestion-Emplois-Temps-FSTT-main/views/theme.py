
import customtkinter as ctk
import sys

# Professional Green Theme Configuration
# Optimized for a clean, academic, and modern look

# --- Colors ---
BG_PRIMARY = "#f0fdf4"       # Very light mint green for main background
BG_SECONDARY = "#ffffff"     # White for cards and containers

PRIMARY_COLOR = "#16a34a"    # Standard Green (Success)
SECONDARY_COLOR = "#14532d"  # Dark Forest Green for headers
ACCENT_COLOR = "#ffffff"     # White accents
INPUT_BG = "#f9fafb"         # Light gray for inputs

TEXT_PRIMARY = "#1f2937"     # Dark Gray for main text
TEXT_SECONDARY = "#4b5563"   # Medium Gray for subtitles

# Button Colors
BUTTON_PRIMARY = "#16a34a"
BUTTON_PRIMARY_HOVER = "#15803d"
BUTTON_PRIMARY_TEXT = "#ffffff"

BUTTON_SECONDARY = "#f3f4f6"
BUTTON_SECONDARY_HOVER = "#e5e7eb"
BUTTON_SECONDARY_TEXT = "#1f2937"

BUTTON_DANGER = "#dc2626"
BUTTON_DANGER_HOVER = "#b91c1c"
BUTTON_DANGER_TEXT = "#ffffff"

BUTTON_SUCCESS = "#16a34a"
BUTTON_SUCCESS_HOVER = "#15803d"
BUTTON_SUCCESS_TEXT = "#ffffff"

BUTTON_WARNING = "#f59e0b"
BUTTON_WARNING_HOVER = "#d97706"
BUTTON_WARNING_TEXT = "#ffffff"

BUTTON_INFO = "#3b82f6"
BUTTON_INFO_HOVER = "#2563eb"
BUTTON_INFO_TEXT = "#ffffff"

INFO_COLOR = "#3b82f6"       # General Info Blue style


# Topbar
TOPBAR_COLOR = "#ffffff"
TOPBAR_HOVER = "#f0fdf4"

# Chart Colors
CHART_ACCENT_1 = "#3b82f6"   # Blue
CHART_ACCENT_2 = "#22c55e"   # Green
CHART_ACCENT_3 = "#a855f7"   # Purple
CHART_ACCENT_4 = "#f97316"   # Orange

# --- Fonts ---
FONT_FAMILY = "Arial"
FONT_WEIGHT_NORMAL = "normal"
FONT_WEIGHT_BOLD = "bold"

# --- Dimensions ---
RADIUS_SMALL = 4
RADIUS_MEDIUM = 8
RADIUS_LARGE = 12


class CTkToolTip:
    """
    Creates a ToolTip for a given widget
    (Inspired by standard tkinter ToolTip implementations but styled)
    """
    def __init__(self, widget, text, delay=300):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.tooltip_window = None
        self.id = None
        self.x = self.y = 0
        self.widget.bind("<Enter>", self.enter)
        self.widget.bind("<Leave>", self.leave)
        self.widget.bind("<ButtonPress>", self.leave)

    def enter(self, event=None):
        self.schedule()

    def leave(self, event=None):
        self.unschedule()
        self.hidetip()

    def schedule(self):
        self.unschedule()
        self.id = self.widget.after(self.delay, self.showtip)

    def unschedule(self):
        id = self.id
        self.id = None
        if id:
            self.widget.after_cancel(id)

    def showtip(self, event=None):
        x = y = 0
        x, y, cx, cy = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 20
        
        # Creates a toplevel window
        self.tooltip_window = ctk.CTkToplevel(self.widget)
        # Removes the window decorations
        self.tooltip_window.wm_overrideredirect(True)
        self.tooltip_window.wm_geometry(f"+{x}+{y}")
        
        # Tooltip content
        label = ctk.CTkLabel(
            self.tooltip_window, 
            text=self.text, 
            justify='left',
            font=("Arial", 12),
            text_color="#FFFFFF",
            fg_color="#333333",
            corner_radius=6,
            wraplength=300, # Wrap if very long
            padx=10,
            pady=5
        )
        label.pack()

    def hidetip(self):
        tw = self.tooltip_window
        self.tooltip_window = None
        if tw:
            tw.destroy()
