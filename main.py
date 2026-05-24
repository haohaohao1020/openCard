import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from game_window import GameWindow


def main():
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    window = GameWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
