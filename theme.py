# Maksym Marochko 3152029
# ADDITIONAL FEATURE: light and dark themes
# base font 14-16pt
FONT_SIZE_PT = 14
RESULT_FONT_SIZE_PT = 18


# dark theme
DARK_QSS = f"""
QMainWindow, QWidget#central {{ background-color: #1d5c3a; }}
QLabel {{ color: #ffffff; font-size: {FONT_SIZE_PT}pt; }}
QLabel#result {{
    font-size: {RESULT_FONT_SIZE_PT}pt; font-weight: bold;
    padding: 8px; border-radius: 8px;
}}
QGroupBox {{
    color: #ffffff; font-size: {FONT_SIZE_PT}pt; font-weight: bold;
    background-color: #164a30;
    border: 2px solid #3f8a60; border-radius: 8px;
    margin-top: 16px; padding: 8px;
}}
QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 4px; }}
QPushButton {{
    background-color: #f2c94c; color: #000000;
    font-size: {FONT_SIZE_PT}pt; font-weight: bold;
    border-radius: 6px; padding: 10px;
}}
QPushButton:hover {{ background-color: #f6d776; }}
QPushButton:disabled {{ background-color: #4f7a62; color: #a7bfb1; }}
QPushButton#new_round {{ background-color: #b7950b; color: #000000; }}
QPushButton#new_round:hover {{ background-color: #d4ab1b; }}
QPushButton#new_round:disabled {{ background-color: #4f7a62; color: #a7bfb1; }}
"""


# light theme
LIGHT_QSS = f"""
QMainWindow, QWidget#central {{ background-color: #e8f5e9; }}
QLabel {{ color: #1a1a1a; font-size: {FONT_SIZE_PT}pt; }}
QLabel#result {{
    font-size: {RESULT_FONT_SIZE_PT}pt; font-weight: bold;
    padding: 8px; border-radius: 8px;
}}
QGroupBox {{
    color: #1a1a1a; font-size: {FONT_SIZE_PT}pt; font-weight: bold;
    background-color: #ffffff;
    border: 2px solid #b0b0b0; border-radius: 8px;
    margin-top: 16px; padding: 8px;
}}
QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 4px; }}
QPushButton {{
    background-color: #2e7d32; color: #ffffff;
    font-size: {FONT_SIZE_PT}pt; font-weight: bold;
    border-radius: 6px; padding: 10px;
}}
QPushButton:hover {{ background-color: #43a047; }}
QPushButton:disabled {{ background-color: #c7d6c7; color: #6a7a6a; }}
QPushButton#new_round {{ background-color: #1b5e20; color: #ffffff; }}
QPushButton#new_round:hover {{ background-color: #276b2b; }}
QPushButton#new_round:disabled {{ background-color: #c7d6c7; color: #6a7a6a; }}
"""


THEMES = {"dark": DARK_QSS, "light": LIGHT_QSS}


# banner colour per theme and result
BANNER_COLORS = {
    "dark": {
        "player win": "#1e8449",
        "dealer win": "#c0392b",
        "push":       "#616a6b",
    },
    "light": {
        "player win": "#2e7d32",
        "dealer win": "#c62828",
        "push":       "#616161",
    },
}


# white text is readable on all banner colours in both themes
BANNER_TEXT_COLOR = "#ffffff"


# applies the theme
def apply_theme(widget, name):
    widget.setStyleSheet(THEMES.get(name, DARK_QSS))