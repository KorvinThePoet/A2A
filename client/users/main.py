from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parent.parent))
from PyQt6.QtWidgets import QApplication
from users.login import LoginWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())
