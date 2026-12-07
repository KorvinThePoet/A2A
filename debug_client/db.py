from models import Route, Method


routes = [
    Route("Create user", "/users/create_user/", Method.POST, {"username": "string", "password": "string", "email": "string"}),
    Route("Get user", "/users/get_user/{username:str}", Method.GET, {"username": "string"}),
    Route("Get all users", "/users/get_all/", Method.GET, {}),
    Route("Get my personal info", "/users/get_personal_info/", Method.GET, {"user_id": "string", "token": "string"}),
    Route("Login maafaka", "/users/login/", Method.POST, {"username": "string", "password": "string"}),
    
    Route("Create chat", "/chats/chat/", Method.POST, {"user_id": "string", "token": "string", "title": "string", "is_group": "string"}),
    Route("Create message", "/chats/message/", Method.POST, {"user_id": "string", "token": "string", "chat_id": "string", "text": "string"}),
    Route("Add user to chat", "/chats/add_user/", Method.POST, {"user_id": "string", "token": "string", "new_user_id": "string", "chat_id": "string"}),
    Route("Change user role", "/chats/user_role/", Method.PATCH, {"user_id": "string", "token": "string", "role": "string", "target_user_id": "string", "chat_id": "string"}),
    Route("Get chat from", "/chats/chat_from/", Method.GET, {"user_id": "string", "token": "string", "chat_id": "string", "time": "string"}),
    Route("Get chat", "/chats/chat/", Method.GET, {"user_id": "string", "token": "string", "chat_id": "string"}),
    Route("Get users chat", "/chats/users_chats/", Method.GET, {"user_id": "string", "token": "string"}),
    Route("Get chat", "/chats/users_in_chat/", Method.GET, {"user_id": "string", "token": "string", "chat_id": "string"}),
    Route("Delete Chat", "/chats/chat/", Method.DELETE, {"user_id": "string", "token": "string", "chat_id": "string"}),
    Route("Delete message", "/chats/message/", Method.DELETE, {"user_id": "string", "token": "string", "chat_id": "string", "message_id": "string"}),
]
