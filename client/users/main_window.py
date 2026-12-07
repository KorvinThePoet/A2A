import os
import time
from typing import List, Optional
from PyQt6.QtWidgets import QWidget
from PyQt6 import uic
from PyQt6.QtCore import Qt
from users.mymodels import Chat, Message, User, MessageStatus
from users.chat_manager import ChatManager
from PyQt6.QtWidgets import QWidget, QSizePolicy
from datetime import datetime
from network.api import ServerAPI

class MainWindow(QWidget):
    def __init__(self, api: ServerAPI, current_user: User, token: str):
        super().__init__()
        ui_path = os.path.join(os.path.dirname(__file__), "ui_files/main.ui")
        uic.loadUi(ui_path, self)

        # Инициализируем менеджер данных и ID текущего открытого чата
        # а че id написано капсом, давай не будем повышать голос
        self.manager = ChatManager(current_user_id=current_user_id)

        # тут можно было просто
        # self.active_chat_id : int | None = None без всяких optional
        self.active_chat_id: Optional[int] = None
        #На часах 3.14, ура
        self.api = api
        self.current_user = current_user
        self.token = token
        self.manager = ChatManager(current_user_id=current_user.id)

        # 1. Создаем подложку-блокировщик на всё главное окно
        # че такое падлошка
        self.overlay = QWidget(self)
        self.overlay.setStyleSheet("background-color: rgba(0, 0, 0, 120);")
        self.overlay.hide()

        # 2. Загружаем попапы внутрь подложки
        # че блят
        popup_path = os.path.join(os.path.dirname(__file__), "ui_files/ChatOrGroup.ui")
        self.popup = QWidget(self.overlay)
        uic.loadUi(popup_path, self.popup)
        self.popup.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        create_chat_path = os.path.join(os.path.dirname(__file__), "ui_files/CreateChat.ui")
        self.create_chat_popup = QWidget(self.overlay)
        uic.loadUi(create_chat_path, self.create_chat_popup)
        self.create_chat_popup.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        create_group_path = os.path.join(os.path.dirname(__file__), "ui_files/CreateGroup.ui")
        self.create_group_popup = QWidget(self.overlay)
        uic.loadUi(create_group_path, self.create_group_popup)
        self.create_group_popup.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        group_settings_path = os.path.join(os.path.dirname(__file__), "ui_files/GroupSettings.ui")
        self.group_settings_popup = QWidget(self.overlay)
        uic.loadUi(group_settings_path, self.group_settings_popup)
        self.group_settings_popup.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        settings_path = os.path.join(os.path.dirname(__file__), "ui_files/Settings.ui")
        self.settings_popup = QWidget(self, Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        uic.loadUi(settings_path, self.settings_popup)
        self.settings_popup.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        chatMenu_path = os.path.join(os.path.dirname(__file__), "ui_files/ChatMenu.ui")
        self.chat_menu_popup = QWidget(self, Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        uic.loadUi(chatMenu_path, self.chat_menu_popup)
        self.chat_menu_popup.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        # Запоминаем ID чата, по которому нажали правой кнопкой
        # а если альцегемер
        self.selected_chat_id: Optional[int] = None

        self.chat_search_input.hide()
        self.search_btn.clicked.connect(self.toggle_chat_search)
        self.chat_search_input.textChanged.connect(self.filter_chats)

        self.chat_now.widget().layout().setAlignment(Qt.AlignmentFlag.AlignTop)


        # Привязываем кнопки
        # та ды што
        self.settings_btn.clicked.connect(self.open_settings_popup)
        self.createChat.clicked.connect(self.open_chat_or_group)
        self.popup.close_btn.clicked.connect(self.close_all_popups)
        self.popup.newChat_btn.clicked.connect(self.open_create_chat)
        self.popup.newGroup_btn.clicked.connect(self.open_create_group)
        self.create_group_popup.createGroup_btn.clicked.connect(self.open_group_settings)
        self.group_settings_popup.close_btn.clicked.connect(self.close_all_popups)
        self.create_group_popup.close_btn.clicked.connect(self.close_all_popups)
        self.create_chat_popup.close_btn.clicked.connect(self.close_all_popups)
        self.create_chat_popup.create_btn.clicked.connect(self.add_new_chat)
        self.run.clicked.connect(self.sendMessage)
        self.message.returnPressed.connect(self.sendMessage)
        self.settings_popup.exit_btn.clicked.connect(self.exit)
        #Мааааагияяяяяя
        self.api.chats_loaded.connect(self.on_chats_loaded)
        self.api.messages_loaded.connect(self.on_messages_loaded)
        self.api.message_sent.connect(self.on_message_sent)
        self.api.chat_created.connect(self.on_chat_created)
        #а тут спрашиваем у сервера, крутые ли мы.
        self.render_chat_list()
        self.api.get_user_chats(self.current_user.id, self.token)
        
        
        #в комментики это, может еще понадобится(и для истории)
        # # Пример: загрузка тестового JSON при старте (потом замените на ответ от сервера)
        # # ну ладно рас просиш мена
        # self.load_initial_data()
        # self.render_chat_list()


    def load_initial_data(self):
        sample_json = {
            "chats": [
                {
                    "chat_id": 1,
                    "title": "Arthur",
                    "users": [
                        {"id": 1, "username": "Arthur", "last_online": "30.11.2026T20:56:33"},
                        {"id": 2, "username": "Aslanbek", "last_online": "30.11.2026T20:56:33"}
                    ],
                    "messages": [
                        {"id": 1, "sender_id": 2, "content": "Hello!"},
                        {"id": 2, "sender_id": 1, "content": "Hey, how are you?"},
                        {"id": 3, "sender_id": 1, "content": "Hey?"},
                        {"id": 4, "sender_id": 1, "content": "YO why are you ignoring me?"},
                        {"id": 5, "sender_id": 2, "content": "Ди нах*й!"},
                        {"id": 6, "sender_id": 2, "content": "Зайбал писать!"},
                        {"id": 7, "sender_id": 1, "content": "I dont undrstnd u"}
                    ]
                },
                {
                    "chat_id": 2,
                    "title": "ДИНАСТИЯЯ",
                    "users": [
                        {"id": 1, "username": "Arthur", "last_online": "30.11.2026T20:56:33"},
                        {"id": 2, "username": "Aslanbek", "last_online": "30.11.2026T20:56:33"}
                    ],
                    "messages": [
                        {"id": 8, "sender_id": 2, "content": "Давалке МСК стерляю сиги кавбой!"},
                        {"id": 9, "sender_id": 2, "content": "я киню тебя точно также"},
                        {"id": 10, "sender_id": 2, "content": "только чуть чуть другой"},
                        {"id": 11, "sender_id": 2, "content": "Стеснялась все снимать "},
                        {"id": 12, "sender_id": 2, "content": "окей прикрой ебальник рукой?"},
                        {"id": 13, "sender_id": 2, "content": "Я смотрю в зеркало все"},
                        {"id": 14, "sender_id": 2, "content": "так же но не стану собой"},
                        {"id": 15, "sender_id": 1, "content": "Люблю маскву"},
                        {"id": 16, "sender_id": 1, "content": "но зайбали все москвоские шалавы!"},
                        {"id": 17, "sender_id": 1, "content": "В уродстве вижу красоту"},
                        {"id": 18, "sender_id": 1, "content": "В уродстве мая красота"},
                        {"id": 19, "sender_id": 1, "content": "Теперь на вы ведь ты давно уже не та"},
                        {"id": 20, "sender_id": 1, "content": "Давай я тебя порежу а ты мне выстрелишь в лоб"},
                        {"id": 21, "sender_id": 1, "content": "Мы психопаты флексим так как будто завтра умрём"},
                        {"id": 22, "sender_id": 1, "content": "Но это вряд ли поймал и белый дым чё-то чернит потолок"},
                        {"id": 23, "sender_id": 1, "content": "На время завязал теперь"},
                        {"id": 24, "sender_id": 1, "content": "Я курю так как будто никогда не умел чувство то, что я пиздец отупел"},
                        {"id": 25, "sender_id": 1, "content": "Ты не стреляешь давай дам прицел сумма большая как будто я даун"},
                        {"id": 26, "sender_id": 1, "content": "Бро не могу думать сегодня ты всё ещё там но не моя"},
                        {"id": 27, "sender_id": 1, "content": "Ты всё ещё тут но там не я мы делаем много но честно я знаю что буду непонят"},
                        {"id": 28, "sender_id": 1, "content": "ДИНАСТИИЯЯЯ"},
                    ]
                },
            ]
        }
        for chat in sample_json["chats"]:
            self.manager.load_chat_from_json(chat)
        self.render_chat_list()

    #Ну проверяем че да как по чату
    def on_chats_loaded(self, ok: bool, chats_data: list, error: str):
        if not ok:
            return

        for chat_data in chats_data:
            self.manager.load_chat_from_json(chat_data)

        self.render_chat_list()
        if self.manager.chats and self.active_chat_id is None:
            self.open_chat(self.manager.chats[0].chat_id)
    #Ну проверяем че да как по мессаджу
    def on_messages_loaded(self, chat_id: int, ok: bool, messages_data: list, error: str):
        if not ok:
            return

        messages = [Message.from_dict(data) for data in messages_data]
        self.manager.replace_messages(chat_id, messages)
        if self.active_chat_id == chat_id:
            self.render_messages(self.manager.get_messages(chat_id))
        self.render_chat_list()
    #Думаю не сложно догадаться что делают следующие две методы
    def on_chat_created(self, ok: bool, body: dict, error: str):
        if not ok:
            return
        chat = Chat(
            chat_id=int(body["chat_id"]),
            title=str(body.get("title", "Новый чат")),
            users=[self.current_user],
        )
        self.manager.upsert_chat(chat)
        self.render_chat_list()
        self.open_chat(chat.chat_id)
    
    def on_message_sent(self, chat_id: int, temp_id: int, ok: bool, body: dict, error: str):
        if ok:
            self.manager.confirm_message(chat_id, temp_id, body)
            if self.active_chat_id == chat_id:
                self.render_messages(self.manager.get_messages(chat_id))
            self.render_chat_list()
        else:
            self.manager.mark_message_as_waiting(chat_id, temp_id)
           
    def render_chat_list(self):
        """Отрисовывает левый список чатов из self.manager.chats"""
        scroll_layout = self.chats.widget().layout()
        if scroll_layout is None:
            return

        # Очищаем старые карточки, оставляя нижний Spacer
        while scroll_layout.count() > 1:
            item = scroll_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for chat in self.manager.chats:
            chat_item = QWidget()
            item_path = os.path.join(os.path.dirname(__file__), "ui_files/ChatItem.ui")
            uic.loadUi(item_path, chat_item)

            chat_item.name_label.setText(chat.title)
            last_text = chat.last_message.content if chat.last_message else "Нет сообщений"
            if len(last_text) < 14:
                chat_item.msg_label.setText(last_text)
            else:
                tmp_last_text = last_text[0:10] + "..."
                chat_item.msg_label.setText(tmp_last_text)
                

            chat_item.setCursor(Qt.CursorShape.PointingHandCursor)
            # Передаем именно chat.chat_id
            chat_item.mousePressEvent = lambda event, cid=chat.chat_id: (
                self.open_chat(cid) if event.button() == Qt.MouseButton.LeftButton else None
            )

            chat_item.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            chat_item.customContextMenuRequested.connect(
                lambda pos, widget=chat_item, cid=chat.chat_id: self.show_chat_menu(pos, widget, cid)
            )

            scroll_layout.insertWidget(scroll_layout.count() - 1, chat_item)

    def open_chat(self, chat_id: int):
        """Открывает чат по chat_id: берет сообщения из кэша и отрисовывает"""
        self.active_chat_id = chat_id
        chat = self.manager.get_chat(chat_id)
        if not chat:
            return

        self.username_label.setText(chat.title)
        
        # Здесь в будущем можно запускать фоновый запрос к серверу за новыми сообщениями
        #upd, теперь уже можно
        #messages = self.manager.get_messages(chat_id)
        self.render_messages(self.manager.get_messages(chat_id))
        self.api.get_chat_messages(chat_id, self.current_user.id, self.token)

    def render_messages(self, messages: List[Message]):
        """Очищает правую панель и рисует переданный список сообщений"""
        scroll_layout = self.chat_now.widget().layout()
        if scroll_layout is None:
            return

        while scroll_layout.count() > 1:
            item = scroll_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for msg in messages:
            self._append_message_widget(msg)

        self._scroll_to_bottom()


    def _append_message_widget(self, msg: Message):
        """Создает и вставляет один пузырь сообщения (свой или чужой)"""
        scroll_layout = self.chat_now.widget().layout()
        if scroll_layout is None:
            return

        is_mine = (msg.sender_id == self.manager.current_user_id)
        ui_file = "ui_files/outMessage.ui" if is_mine else "ui_files/inMessage.ui"
        align = Qt.AlignmentFlag.AlignRight if is_mine else Qt.AlignmentFlag.AlignLeft

        msg_widget = QWidget()
        item_path = os.path.join(os.path.dirname(__file__), ui_file)
        uic.loadUi(item_path, msg_widget)
        msg_widget.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        label = msg_widget.message_label
        label.setText(msg.content)
        label.setWordWrap(True)

        # Ограничиваем максимальную ширину текста (подберите под ширину окна чата)
        max_text_width = 600
        label.setMaximumWidth(max_text_width)
        label.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)

        # Принудительно вычисляем реальную высоту текста после переноса строк
        label.adjustSize()
        if label.hasHeightForWidth():
            real_height = label.heightForWidth(label.width())
            label.setMinimumHeight(real_height)

        # Снимаем жесткие ограничения с самого пузыря и обновляем его размер
        msg_widget.setMinimumHeight(0)
        msg_widget.setMaximumHeight(16777215)
        msg_widget.adjustSize()

        if scroll_layout.count() > 0:
            scroll_layout.insertWidget(scroll_layout.count() - 1, msg_widget, alignment=align)
        else:
            scroll_layout.addWidget(msg_widget, alignment=align)

            # Запрещаем QVBoxLayout растягивать пузырь по вертикали
        msg_widget.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        msg_widget.adjustSize()
        msg_widget.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)




    def _scroll_to_bottom(self):
        scrollbar = self.chat_now.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def sendMessage(self):
        if self.active_chat_id is None:
            self.message.clear()
            return

        text = self.message.text().strip()
        if not text:
            return

        chat = self.manager.get_chat(self.active_chat_id)
        if not chat:
            return

        temp_id = int(time.time() * 1000)
        # Создаем объект Message и сохраняем в кэш по active_chat_id
        new_msg = Message(
            id=temp_id,  # Временный ID до ответа от сервера
            sender_id=self.manager.current_user_id,
            content=text,
            status=MessageStatus.WAITING_TO_SEND
        )
        self.manager.add_message(self.active_chat_id, new_msg)

        # Отрисовываем новое сообщение в ленте и обновляем превью в списке слева
        self._append_message_widget(new_msg)
        self._scroll_to_bottom()
        self.render_chat_list()
        self.message.clear()
        #МАаааагия
        self.api.send_message(
            chat_id=self.active_chat_id,
            text=text,
            temp_message_id=temp_id,
            user_id=self.current_user.id,
            token=self.token,
        )

    #Вызывается когда сервер принял сообщение от клиента, и вернул одобрение с реальным id
    def serverApprovedMessage(self, chat_id: int, temp_id: int, real_id: int, created_at_iso: str):
        chat = self.manager.get_chat(chat_id)
        if not chat:
            return

        for msg in chat.messages:
            if msg.id == temp_id:
                msg.id = real_id
                msg.created_at = datetime.fromisoformat(created_at_iso.replace('Z', '+00:00'))
                self.manager.mark_message_as_sent(temp_id,real_id,created_at_iso)
                break

    def add_new_chat(self):
        chat_name = self.create_chat_popup.search_line.text().strip() or "Новый чат"

        # Формируем словарь, как если бы он пришел с сервера, и кладем в менеджер
        # а если бы артур все сделал то тагда не пришлос фармироват времены
        new_chat_data = {
            "chat_id": int(time.time() * 1000),  # Временный ID чата
            "title": chat_name,
            "users": [{"id": self.manager.current_user_id, "username": "Me"}],
            "messages": []
        }
        created_chat = self.manager.load_chat_from_json(new_chat_data)

        self.render_chat_list()
        self.open_chat(created_chat.chat_id)

        self.create_chat_popup.search_line.clear()
        self.close_all_popups()


    def show_centered_popup(self, target_widget):
        self.popup.hide()
        self.create_chat_popup.hide()
        self.create_group_popup.hide()
        self.group_settings_popup.hide()

        self.overlay.setGeometry(0, 0, self.width(), self.height())
        target_widget.adjustSize()

        x = (self.overlay.width() - target_widget.width()) // 2
        y = (self.overlay.height() - target_widget.height()) // 2
        target_widget.move(x, y)

        self.overlay.show()
        target_widget.show()
        self.overlay.raise_()
        target_widget.raise_()

    def open_chat_or_group(self):
        self.show_centered_popup(self.popup)

    def open_create_chat(self):
        self.show_centered_popup(self.create_chat_popup)
    def open_create_group(self):
        self.show_centered_popup(self.create_group_popup)

    def open_group_settings(self):
        self.show_centered_popup(self.group_settings_popup)

    def close_all_popups(self):
        self.popup.hide()
        self.create_chat_popup.hide()
        self.create_group_popup.hide()
        self.group_settings_popup.hide()
        self.overlay.hide()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'overlay') and self.overlay.isVisible():
            self.overlay.setGeometry(0, 0, self.width(), self.height())
            for widget in (self.popup, self.create_chat_popup, self.create_group_popup, self.group_settings_popup):
                if widget.isVisible():
                    x = (self.overlay.width() - widget.width()) // 2
                    y = (self.overlay.height() - widget.height()) // 2
                    widget.move(x, y)

    def open_settings_popup(self):
        self.settings_popup.adjustSize()
        pos = self.settings_btn.mapToGlobal(self.settings_btn.rect().bottomLeft())
        self.settings_popup.move(pos.x(), pos.y() + 5)
        self.settings_popup.show()

    def toggle_chat_search(self):
        if self.chat_search_input.isVisible():
            self.chat_search_input.clear()
            self.chat_search_input.hide()
        else:
            self.chat_search_input.show()
            self.chat_search_input.setFocus()

    def filter_chats(self, text):
        search_text = text.strip().lower()
        scroll_layout = self.chats.widget().layout()
        if scroll_layout is None:
            return

        for i in range(scroll_layout.count()):
            widget = scroll_layout.itemAt(i).widget()
            if widget is not None and hasattr(widget, 'name_label'):
                chat_name = widget.name_label.text().lower()
                widget.setVisible(search_text in chat_name)

    def exit(self):
        from login import LoginWindow
        self.loginWindow = LoginWindow()
        self.loginWindow.show()
        self.close()

    def show_chat_menu(self, pos, widget, chat_id: int):
        self.selected_chat_id = chat_id  # Сохраняем ID выбранного чата
        global_pos = widget.mapToGlobal(pos)

        self.chat_menu_popup.adjustSize()
        self.chat_menu_popup.move(global_pos)
        self.chat_menu_popup.show()


# кода много, но написано неплохо
# ставлю A за то что вернул телефон жи есть