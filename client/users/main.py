from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parent.parent))
from PyQt6.QtWidgets import QApplication
from network.core import TcpClient
from network.api import ServerAPI
from users.login import LoginWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    tcp = TcpClient(host="127.0.0.1", port=8080)
    api = ServerAPI(tcp)
    tcp.connect_to_host()
    window = LoginWindow()
    window.show()
    app.aboutToQuit.connect(tcp.disconnect_from_host)
    sys.exit(app.exec())
