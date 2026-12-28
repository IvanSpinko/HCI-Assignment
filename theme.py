# Maksym Marochko 3152029
# Light and dark themes
# base font 14-16pt
FONT_SIZE_PT = 14
RESULT_FONT_SIZE_PT = 18


# dark theme
DARK_QSS = f"""
QMainWindow, QWidget#central {{ background-color: #1d5c3a; }}
QLabel {{ color: #ffffff; font-size: {FONT_SIZE_PT}pt; }}
QLabel#result {{
    color: #ffffff;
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
"""


THEMES = {"dark": DARK_QSS}


# applies the theme
def apply_theme(widget, name):
    widget.setStyleSheet(THEMES.get(name, DARK_QSS))