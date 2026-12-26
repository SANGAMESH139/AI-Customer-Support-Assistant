
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=36)
    question: str = Field(min_length=1, max_length=5000)


class ChatResponse(BaseModel):
    session_id: str
    question: str
    answer: str


class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    created_at: str


class ConversationResponse(BaseModel):
    session_id: str
    updated_at: str


class ChatHistoryResponse(BaseModel):
    session_id: str
    messages: list[MessageResponse]
