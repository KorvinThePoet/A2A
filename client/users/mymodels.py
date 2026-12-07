from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List, Optional
import enum
"""
    0 - READ: прочитано / принято сервером
    1 - SENT_UNREAD: отправлено, но не прочитано (фича на будущее)
    2 - WAITING_TO_SEND: в очереди на отправку
"""
class MessageStatus(enum.Enum):
    READ = 0
    SENT_UNREAD = 1
    WAITING_TO_SEND = 2
@dataclass
class User:
    id: int
    username: str

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(id = data["id"], username = data["username"])


@dataclass
class Message:
    id: int
    sender_id: int
    content: str
    status: MessageStatus
    created_at: Optional[datetime] = None
    @classmethod
    def from_dict(cls, data: dict) -> "Message":
        ts = data.get("created_at")
        if ts and isinstance(ts, str):
            # парсинг ISO 8601 формата
            ts = datetime.fromisoformat(ts.replace('Z', '+00:00'))
        return cls(id = data["id"],
                   sender_id = data["sender_id"],
                   content = data["content"],
                   created_at = ts,
                   status= MessageStatus.READ
                   )
#Это те, которые сервер посылает клиенту, а клиент серверу
@dataclass 
class MessagePigeon:
    temp_id: int
    sender_id: int
    content: str
    created_at: Optional[datetime] = None
    @classmethod
    def from_dict(cls, data: dict) -> "Message":
        ts = data.get("created_at")
        if ts and isinstance(ts, str):
            # парсинг ISO 8601 формата
            ts = datetime.fromisoformat(ts.replace('Z', '+00:00'))
        return cls(id = data["id"],
                   sender_id = data["sender_id"],
                   content = data["content"],
                   created_at = ts,
                   status= MessageStatus.READ
                   )
@dataclass
class Chat:
    chat_id: int
    title: str
    messages: List[Message] = field(default_factory=list)
    users: List[User] = field(default_factory=list)
    unread_count: int = 0
    admin: bool = True

    @property
    def last_message(self) -> Optional[Message]:
        return self.messages[-1] if self.messages else None

    @classmethod
    def from_dict(cls, data: dict) -> "Chat":
        return cls(
            chat_id = data["chat_id"],
            title = data["title"],
            messages = [Message.from_dict(m) for m in data.get("messages", [])],
            users = [User.from_dict(u) for u in data.get("users", [])],
            unread_count = data.get("unread_count", 0),
            admin = data.get("admin", True)
        )
