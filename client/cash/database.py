import sqlite3
from typing import List, Optional
from datetime import datetime
from users.mymodels import Chat, Message, User, MessageStatus

class DatabaseManager:

    #Инициализация

    def __init__(self, db_path: str = "chat_cash.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.create_tables_()

    def create_tables_(self):
        cursor = self.conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                chat_id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                admin INTEGER DEFAULT 1
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_users (
                chat_id INTEGER,
                user_id INTEGER,
                PRIMARY KEY (chat_id, user_id),
                FOREIGN KEY (chat_id) REFERENCES chats(chat_id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY,
                chat_id INTEGER NOT NULL,
                sender_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT,
                status INTEGER DEFAULT 2,
                FOREIGN KEY (chat_id) REFERENCES chats(chat_id) ON DELETE CASCADE,
                FOREIGN KEY (sender_id) REFERENCES users(id)
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_chat_id 
            ON messages(chat_id, created_at)
        """)

        self.conn.commit()

    #Работа с чатами

    def save_chat(self, chat: Chat):
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO chats (chat_id, title, admin)
            VALUES (?, ?, ?)
        """, (chat.chat_id, chat.title, int(chat.admin)))

        for user in chat.users:
            self.save_user(user)
            cursor.execute("""
                INSERT OR IGNORE INTO chat_users (chat_id, user_id)
                VALUES (?, ?)
            """, (chat.chat_id, user.id))

        self.conn.commit()

    def get_all_chats(self) -> List[Chat]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM chats")
        chats_data = cursor.fetchall()

        chats = []
        for row in chats_data:
            chat = Chat(
                chat_id=row["chat_id"],
                title=row["title"],
                admin=bool(row["admin"]),
                messages=[],
                users=self.get_chat_users(row["chat_id"])
            )
            chats.append(chat)
        return chats

    def get_chat_users(self, chat_id: int) -> List[User]:
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT u.* FROM users u
            JOIN chat_users cu ON u.id = cu.user_id
            WHERE cu.chat_id = ?
        """, (chat_id,))
        return [
            User(id=row["id"], username=row["username"])
            for row in cursor.fetchall()
        ]

    # Работа с пользователями

    def save_user(self, user: User):
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO users (id, username)
            VALUES (?, ?)
        """, (user.id, user.username))
        self.conn.commit()

    # Работа с сообщениями

    def save_message(self, chat_id: int, message: Message):
        cursor = self.conn.cursor()
        created_at_str = message.created_at.isoformat() if message.created_at else None
        status_val = message.status.value if isinstance(message.status, MessageStatus) else message.status

        cursor.execute("""
            INSERT OR REPLACE INTO messages 
            (id, chat_id, sender_id, content, created_at, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (message.id, chat_id, message.sender_id, message.content, created_at_str, status_val))
        self.conn.commit()
    #Обновляет данные о сообщении(для подтверждения отправки)
    def update_message_id_time_status(self, old_id: int, new_id: int, new_created_at_iso: str, new_status: MessageStatus):
        cursor = self.conn.cursor()
        
        cursor.execute("""
            UPDATE messages 
            SET id = ?, created_at = ?, status = ?
            WHERE id = ?
        """, (new_id, new_created_at_iso, new_status.value, old_id))

        self.conn.commit()

    def get_messages_for_chat(self, chat_id: int) -> List[Message]:
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM messages
            WHERE chat_id = ?
            ORDER BY created_at ASC, id ASC
        """, (chat_id,))

        messages = []
        for row in cursor.fetchall():
            created_at = None
            if row["created_at"]:
                created_at = datetime.fromisoformat(row["created_at"])

            msg = Message(
                id=row["id"],
                sender_id=row["sender_id"],
                content=row["content"],
                created_at=created_at,
                status=MessageStatus(row["status"])
            )
            messages.append(msg)
        return messages
    
    def close(self):
        self.conn.close()