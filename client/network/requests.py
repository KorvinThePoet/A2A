from network.core import BaseDTO
from users.mymodels import User, Chat, MessagePigeon
from typing import List, Optional
from dataclasses import dataclass, asdict

#Пользователи

@dataclass
class RequestLoginDTO(BaseDTO):
   username: str
   password: str

@dataclass
class RequestCreateUserDTO(BaseDTO):
   username: str
   password: str

@dataclass
class RequestGetUserNameDTO(BaseDTO):
   user_id: int

@dataclass
class RequestGetUserInfoDTO(BaseDTO):
   user_id: int

#заглушечка
@dataclass
class RequestPongDTO(BaseDTO):
    body: int = 0

#Сообщения и чаты

@dataclass
class RequestSendMessageDTO(BaseDTO):
    message: MessagePigeon
    #Сдублировал с chats
    attacheck_files: str = ""

@dataclass
class RequestGetChatMembersDTO(BaseDTO):
    chat_id: int

@dataclass
class RequestGetChatMessagesDTO(BaseDTO):
    chat_id: int
    time: str

@dataclass
class RequestChangeUserRole(BaseDTO):
    chat_id: int
    time: str

@dataclass
class RequestCreateChatDTO(BaseDTO):
    title: str

@dataclass
class RequestAddUserToChatDTO(BaseDTO):
    new_user_id: int
    chat_id: int

#Never ever never
@dataclass
class RequestSendFile(BaseDTO):
    pass

@dataclass
class RequestDeleteChatDTO(BaseDTO):
    chat_id: int

@dataclass
class RequestDeleteMessageDTO(BaseDTO):
    message_id: int