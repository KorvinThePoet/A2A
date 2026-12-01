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
        
        if chat.chat_id in self._cache:
            existing_chat = self._cache[chat.chat_id]
            existing_chat.title = chat.title
            existing_chat.users = chat.users
            existing_chat.messages = chat.messages

            self.db.save_chat(existing_chat)
            for msg in chat.messages:
                self.db.save_message(chat.chat_id, msg)
            return existing_chat
        else:
            self.chats.append(chat)
            self._cache[chat.chat_id] = chat

            self.db.save_chat(chat)
            for msg in chat.messages:
                self.db.save_message(chat.chat_id, msg)

            return chat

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

    def incoming_message(self, chat_id: int, message_data: dict):
        message = Message.from_dict(message_data)
        self.add_message(chat_id, message)
    def mark_message_as_sent(self, temp_message_id: int, true_message_id: int, true_created_time):
        self.db.update_message_id_time_status(temp_message_id,true_message_id, true_created_time, MessageStatus.READ)

    def close(self):
        self.db.close()