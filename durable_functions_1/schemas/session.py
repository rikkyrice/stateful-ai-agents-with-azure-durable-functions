from pydantic import BaseModel

class UserContext(BaseModel):
    user_id: str
    input: str
    timestamp: str

class SessionId(BaseModel):
    name: str
    key: str

class SessionEntity(BaseModel):
    session_id: SessionId | None = None
