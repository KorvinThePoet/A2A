from network.core import BaseDTO
from typing import List, Optional
from users.mymodels import User, Chat, MessagePigeon
from dataclasses import dataclass, asdict

#Пользователи

@dataclass
class ResponseLoginDTO(BaseDTO):
   user_id: int
   token: str

@dataclass
class ResponseCreateUserDTO(BaseDTO):
   user_id: int

@dataclass
class ResponseGetUserNameDTO(BaseDTO):
   user_name: str

@dataclass
class ResponseGetUserInfoDTO(BaseDTO):
   user_info: str

#заглушечка, но короче, че скажет сервак будет в статусе как нибудь
@dataclass
class ResponsePongDTO(BaseDTO):
    status: str

#Сообщения и чаты

@dataclass
class ResponseSendMessageDTO(BaseDTO):
    status: str

@dataclass
class ResponseGetChatMembersDTO(BaseDTO):
    users: List[User]
    roles: List[str]

@dataclass
class ResponseGetChatMessagesDTO(BaseDTO):
    messages: List[MessagePigeon]

@dataclass
class ResponseChangeUserRole(BaseDTO):
    status: str

@dataclass
class ResponseCreateChatDTO(BaseDTO):
    status: str

@dataclass
class ResponseAddUserToChatDTO(BaseDTO):
    status: str

#Never ever never
@dataclass
class ResponseSendFile(BaseDTO):
    pass

@dataclass
class ResponseDeleteChatDTO(BaseDTO):
    status: str

@dataclass
class ResponseDeleteMessageDTO(BaseDTO):
    status: str