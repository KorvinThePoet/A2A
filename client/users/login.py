import os
from PyQt6.QtWidgets import QWidget
from PyQt6 import uic
from users.main_window import MainWindow
from users.auth_windows import RegisterWindow, MailWindow
from users.mymodels import User
from network.api import ServerAPI

class LoginWindow(QWidget):
    def __init__(self, api: ServerAPI):
        super().__init__()
        self.api = api
        ui_path = os.path.join(os.path.dirname(__file__), "ui_files/login.ui")
        uic.loadUi(ui_path, self)

        self.login_btn.clicked.connect(self.handle_login)
        self.register_btn.clicked.connect(self.registr)
        self.mail_btn.clicked.connect(self.mail_pas)
    #Это лучше будет разобрать. Что то я не верю автору этой фигне(себе и богуизмашины)
    def handle_login(self):
        username = self.login.text().strip()
        password = getattr(self, "pass").text()
        self.main_win = MainWindow()
        self.main_win.show()
        self.login_btn.setEnabled(False)
        self.login_btn.setEnabled(False)
        self.api.login(username, password)
    #Этому тоже
    def on_login_finished_(self, ok: bool, session: dict, error: str):
        self.login_btn.setEnabled(True)
        user_data = session["user"]
        current_user = User.from_dict(user_data)
        self.main_win = MainWindow(
            api=self.api,
            current_user=current_user,
            token=session["token"],
        )
        self.main_win.show()
        self.close()
        self.deleteLater()
    def registr(self):
        self.register_win = RegisterWindow(self.api)
        self.register_win.show()
        self.close()
    #зашдущечка
    def mail_pas(self):
        self.mail_win = MailWindow()
        self.mail_win.show()
        self.close()
