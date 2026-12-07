from typing import Dict, List, Optional
from users.mymodels import Chat, Message, MessageStatus
from cash.database import DatabaseManager
class ChatManager:
    def __init__(self, current_user_id: int, db_path: str = "..\cash\chat_cash.db"):
        self.current_user_id = current_user_id
        self.db = DatabaseManager(db_path)
        self.chats: List[Chat] = self.db.get_all_chats()
        self._cache: Dict[int, Chat] = {chat.chat_id: chat for chat in self.chats}
        for chat in self.chats:
            chat.messages = self.db.get_messages_for_chat(chat.chat_id)
    def load_chat_from_json(self, json_data: dict) -> Chat:
        chat = Chat.from_dict(json_data)
        return self.upsert_chat(chat)
    def upsert_chat(self, chat: Chat) -> Chat:
        existing = self._cache.get(chat.chat_id)
        if existing is None:
            existing = chat
            self.chats.append(existing)
            self._cache[chat.chat_id] = existing
        else:
            existing.title = chat.title
            if chat.users:
                existing.users = chat.users
            if chat.messages:
                known_ids = {message.id for message in existing.messages}
                existing.messages.extend(m for m in chat.messages if m.id not in known_ids)
                existing.messages.sort(key=lambda m: (m.created_at.timestamp() if m.created_at else 0, m.id))

        self.db.save_chat(existing)
        for message in existing.messages:
            self.db.save_message(existing.chat_id, message)
        return existing
    def replace_messages(self, chat_id: int, messages: list[Message]) -> None:
        chat = self._cache.get(chat_id)
        if chat is None:
            return

        # Пока не удаляем локальные сообщения, которые ещё могут ожидать отправки.
        server_ids = {message.id for message in messages}
        local_pending = [
            m for m in chat.messages
            if m.status == MessageStatus.WAITING_TO_SEND and m.id not in server_ids
        ]
        chat.messages = messages + local_pending
        chat.messages.sort(key=lambda m: (m.created_at.timestamp() if m.created_at else 0, m.id))
        for message in messages:
            self.db.save_message(chat_id, message)
    # def load_chat_from_json(self, json_data: dict) -> Chat:
    #     chat = Chat.from_dict(json_data)
        
    #     if chat.chat_id in self._cache:
    #         existing_chat = self._cache[chat.chat_id]
    #         existing_chat.title = chat.title
    #         existing_chat.users = chat.users
    #         existing_chat.messages = chat.messages

    #         self.db.save_chat(existing_chat)
    #         for msg in chat.messages:
    #             self.db.save_message(chat.chat_id, msg)
    #         return existing_chat
    #     else:
    #         self.chats.append(chat)
    #         self._cache[chat.chat_id] = chat

    #         self.db.save_chat(chat)
    #         for msg in chat.messages:
    #             self.db.save_message(chat.chat_id, msg)

    #         return chat

    def get_chat(self, chat_id: int) -> Optional[Chat]:
        return self._cache.get(chat_id)

    def get_messages(self, chat_id: int) -> List[Message]:
        chat = self._cache.get(chat_id)
        return chat.messages if chat else []

    def add_message(self, chat_id: int, message: Message):
        chat = self._cache.get(chat_id)
        if chat:
            chat.messages.append(message)
            self.db.save_message(chat_id, message)

    # def incoming_message(self, chat_id: int, message_data: dict):
    #     message = Message.from_dict(message_data)
    #     self.add_message(chat_id, message)
    # def mark_message_as_sent(self, temp_message_id: int, true_message_id: int, true_created_time):
    #     self.db.update_message_id_time_status(temp_message_id,true_message_id, true_created_time, MessageStatus.READ)
    def confirm_message(self, chat_id: int, temp_id: int, response: dict) -> None:
        chat = self._cache.get(chat_id)
        if chat is None:
            return

        message = next((m for m in chat.messages if m.id == temp_id), None)
        if message is None:
            return

        real_id = response.get("id")
        raw_created_at = response.get("created_at", response.get("create_at"))
        if real_id is not None:
            old_id = message.id
            message.id = int(real_id)
            message.status = MessageStatus.SENT_UNREAD
            if raw_created_at:
                message.created_at = Message.from_dict({
                    "id": message.id,
                    "sender_id": message.sender_id,
                    "content": message.content,
                    "created_at": raw_created_at,
                    "status": "SENT_UNREAD",
                }).created_at
            self.db.update_message_id_time_status(
                old_id,
                message.id,
                raw_created_at or "",
                MessageStatus.SENT_UNREAD,
            )
        else:
            # Если сервер пока возвращает только {"message":"..."},
            # подтверждаем отправку, но временный id оставить придётся(как йода говорить начинает, 3.43)
            message.status = MessageStatus.SENT_UNREAD
            self.db.save_message(chat_id, message)

    def mark_message_as_waiting(self, chat_id: int, temp_id: int) -> None:
        chat = self._cache.get(chat_id)
        if chat is None:
            return
        for message in chat.messages:
            if message.id == temp_id:
                message.status = MessageStatus.WAITING_TO_SEND
                self.db.save_message(chat_id, message)
                break
    def close(self):
        self.db.close()