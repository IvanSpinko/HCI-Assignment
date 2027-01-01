# Ivan Spinko 3151675
# Starts the Game of 21 application.
# Run: python main.py

import sys

from PyQt6.QtWidgets import QApplication

from main_window import MainWindow


# creates the application and shows the main window
def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
