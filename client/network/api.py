from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Callable

from PyQt6.QtCore import QObject, pyqtSignal

from network.core import TcpClient
from network.requests import (
    RequestLoginDTO,
    RequestCreateUserDTO,
    RequestGetUserChatsDTO,
    RequestGetChatMessagesDTO,
    RequestSendMessageDTO,
    RequestCreateChatDTO,
)


class ServerAPI(QObject):
    """Ну короче чтобы юзать было проще все это, или типа того, я хз"""

    login_finished = pyqtSignal(bool, object, str)
    register_finished = pyqtSignal(bool, str)
    chats_loaded = pyqtSignal(bool, object, str)
    messages_loaded = pyqtSignal(int, bool, object, str)
    message_sent = pyqtSignal(int, int, bool, object, str)
    chat_created = pyqtSignal(bool, object, str)
    
    def __init__(self, tcp: TcpClient, parent=None):
        super().__init__(parent)
        self.tcp = tcp
        self._callbacks: dict[int, Callable[[int, Any], None]] = {}
        self.tcp.response_received.connect(self._on_response)
        self.tcp.request_failed.connect(self._on_request_failed)

    def send_(
        self,
        method: str,
        route: str,
        payload: dict | object,
        callback: Callable[[int, Any], None],
    ) -> None:
        request_id = self.tcp.send_request(method, route, payload)
        self._callbacks[request_id] = callback

    def on_response_(self, request_id: int, status: int, body: Any) -> None:
        callback = self._callbacks.pop(request_id, None)
        if callback:
            callback(status, body)

    def on_request_failed_(self, request_id: int, error: str) -> None:
        callback = self._callbacks.pop(request_id, None)
        if callback:
            callback(0, {"error": error})

    @staticmethod
    def error_text_(body: Any) -> str:
        if isinstance(body, dict):
            return str(body.get("message") or body.get("error") or "Ошибка сервера")
        return str(body) if body else "Не все идет по плану"

    def login(self, username: str, password: str) -> None:
        """Айдишник отдельно получать будем-с"""
        dto = RequestLoginDTO(username=username, password=password)

        def after_login(status: int, body: Any) -> None:
            if not (200 <= status < 300) or not isinstance(body, dict):
                self.login_finished.emit(False, {}, self._error_text(body))
                return

            token = body.get("token")
            if not token:
                self.login_finished.emit(False, {}, "Юзера токен переломлен пополам(сервер  не прислал токен) ")
                return

            def after_user(status2: int, user_body: Any) -> None:
                if not (200 <= status2 < 300) or not isinstance(user_body, dict):
                    self.login_finished.emit(False, {}, self._error_text(user_body))
                    return
                if "id" not in user_body or "username" not in user_body:
                    self.login_finished.emit(False, {}, "Сервер недоговаривает чего-то про юзера")
                    return

                session = {
                    "user": {
                        "id": int(user_body["id"]),
                        "username": str(user_body["username"]),
                        "full_name": str(user_body.get("full_name", "")),
                        "pfp_path": str(user_body.get("pfp_path", "")),
                    },
                    "token": str(token),
                }
                self.login_finished.emit(True, session, "")

            self._send("GET", f"/users/get_user/{username}/", {}, after_user)

        self._send("POST", "/users/login/", dto, after_login)
    def register(self, username: str, password: str) -> None:
        dto = RequestCreateUserDTO(
            username=username,
            password=password
        )

        def done(status: int, body: Any) -> None:
            success = 200 <= status < 300

            if success:
                message = (
                    body.get("message", "Аккаунт создан")
                    if isinstance(body, dict)
                    else "Аккаунт создан"
                )
            else:
                message = self._error_text(body)

            self.register_finished.emit(success, message)

        self._send(
            "POST",
            "/users/create_user/",
            dto,
            done
        )
    def get_user_chats(self, user_id: int, token: str) -> None:
        """Ожидает endpoint /chats/get_user_chats/ (верим что кто-то сделает его на сервере(не очень верим))."""
        dto = RequestGetUserChatsDTO(user_id=str(user_id), token=token)

        def done(status: int, body: Any) -> None:
            if not (200 <= status < 300):
                self.chats_loaded.emit(False, [], self._error_text(body))
                return
            raw_chats = body.get("chats", body) if isinstance(body, dict) else body
            chats = self._decode_object_collection(raw_chats)
            self.chats_loaded.emit(True, chats, "")

        self._send("GET", "/chats/get_user_chats/", dto, done)

    def get_chat_messages(self, chat_id: int, user_id: int, token: str) -> None:
        # Формат времени на сервере: DD.MM.YYYYTHH:MM:SS, пока так,лень щас с часовыми поясами разбираться. Как с сервером покончим будет все по плану
        from_time = "01.01.1970T00:00:00"
        dto = RequestGetChatMessagesDTO(
            user_id=str(user_id),
            token=token,
            chat_id=str(chat_id),
            time=from_time,
        )

        def done(status: int, body: Any) -> None:
            if not (200 <= status < 300):
                self.messages_loaded.emit(chat_id, False, [], self._error_text(body))
                return
            messages = self._decode_messages(body)
            self.messages_loaded.emit(chat_id, True, messages, "")

        self._send("GET", "/chats/get_chat_from/", dto, done)

    def send_message(
        self,
        chat_id: int,
        text: str,
        temp_message_id: int,
        user_id: int,
        token: str,
    ) -> None:
        dto = RequestSendMessageDTO(
            user_id=str(user_id),
            token=token,
            chat_id=str(chat_id),
            text=text,
            time=datetime.now().strftime("%d.%m.%YT%H:%M:%S"),
        )

        def done(status: int, body: Any) -> None:
            ok = 200 <= status < 300
            self.message_sent.emit(
                chat_id,
                temp_message_id,
                ok,
                body if isinstance(body, dict) else {},
                "" if ok else self._error_text(body),
            )

        self._send("POST", "/chats/create_message/", dto, done)

    def create_chat(self, title: str, is_group: bool, user_id: int, token: str) -> None:
        dto = RequestCreateChatDTO(
            user_id=str(user_id),
            token=token,
            title=title,
            is_group="true" if is_group else "false",
        )

        def done(status: int, body: Any) -> None:
            ok = 200 <= status < 300 and isinstance(body, dict) and body.get("chat_id") is not None
            if ok:
                self.chat_created.emit(True, body, "")
            elif 200 <= status < 300:
                self.chat_created.emit(
                    False,
                    body,
                    "Сервер бака, не вернул chat_id",
                )
            else:
                self.chat_created.emit(False, body, self._error_text(body))

        self._send("POST", "/chats/create_chat/", dto, done)

    @classmethod
    def decode_object_collection_(cls, raw: Any) -> list[dict[str, Any]]:
        if isinstance(raw, list):
            values = raw
        elif isinstance(raw, dict):
            values = [value for key, value in raw.items() if key != "message"]
        else:
            return []

        result = []
        for value in values:
            item = cls._decode_nested_object(value)
            if isinstance(item, dict):
                result.append(item)
        return result

    @classmethod
    def decode_messages_(cls, body: Any) -> list[dict[str, Any]]:
        raw = body.get("messages", body) if isinstance(body, dict) else body
        values = cls._decode_object_collection(raw)
        result = []
        for item in values:
            # Серверная модель называет поля user_id/text/create_at,
            # клиентская модель — sender_id/content/created_at. Надо бьы чееето сдеееелать, но ладно
            result.append({
                "id": int(item.get("id", 0)),
                "sender_id": int(item.get("sender_id", item.get("user_id", 0))),
                "content": str(item.get("content", item.get("text", ""))),
                "created_at": item.get("created_at", item.get("create_at")),
                "status": "READ",
            })
        return result

    @staticmethod
    def decode_nested_object_(value: Any) -> Any:
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return value