
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db import Base, engine, get_db
from app.models import Conversation, ChatMessage as DBChatMessage
from app.rag_chain import get_rag_response


# Create database tables when the API starts.
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Customer Support Assistant",
    description="RAG chatbot with Gemini, FAISS and PostgreSQL persistent memory",
    version="3.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request and response schemas
class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=36)
    question: str = Field(min_length=1, max_length=5000)


class ChatResponse(BaseModel):
    session_id: str
    question: str
    answer: str


class ConversationResponse(BaseModel):
    session_id: str
    created_at: str
    updated_at: str


class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    created_at: str


class ChatHistoryResponse(BaseModel):
    session_id: str
    messages: list[MessageResponse]


@app.get("/")
def home():
    return {
        "message": "AI Customer Support Assistant API is running!",
        "database": "PostgreSQL",
        "version": "3.0.0"
    }


# Create a new conversation
@app.post("/conversations", response_model=ConversationResponse)
def create_conversation(db: Session = Depends(get_db)):

    session_id = str(uuid4())

    conversation = Conversation(
        session_id=session_id
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return ConversationResponse(
        session_id=conversation.session_id,
        created_at=conversation.created_at.isoformat(),
        updated_at=conversation.updated_at.isoformat()
    )


# Get all saved conversations
@app.get("/conversations", response_model=list[ConversationResponse])
def get_conversations(db: Session = Depends(get_db)):

    conversations = (
        db.query(Conversation)
        .order_by(Conversation.updated_at.desc())
        .all()
    )

    return [
        ConversationResponse(
            session_id=c.session_id,
            created_at=c.created_at.isoformat(),
            updated_at=c.updated_at.isoformat()
        )
        for c in conversations
    ]


# Chat using PostgreSQL conversation history
@app.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):

    conversation = db.query(Conversation).filter(
        Conversation.session_id == request.session_id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found. Create a conversation first."
        )

    try:
        # Retrieve the most recent 8 messages.
        previous_messages = (
            db.query(DBChatMessage)
            .filter(
                DBChatMessage.session_id == request.session_id
            )
            .order_by(
                DBChatMessage.created_at.desc(),
                DBChatMessage.id.desc()
            )
            .limit(8)
            .all()
        )

        previous_messages.reverse()

        chat_history = [
            {
                "role": message.role,
                "content": message.content
            }
            for message in previous_messages
        ]

        # Generate answer using the existing RAG pipeline.
        answer = get_rag_response(
            question=request.question,
            chat_history=chat_history
        )

        # Save user question.
        user_message = DBChatMessage(
            id=str(uuid4()),
            session_id=request.session_id,
            role="user",
            content=request.question
        )

        # Save assistant response.
        assistant_message = DBChatMessage(
            id=str(uuid4()),
            session_id=request.session_id,
            role="assistant",
            content=answer
        )

        db.add(user_message)
        db.add(assistant_message)

        conversation.updated_at = datetime.now(timezone.utc)

        db.commit()

        return ChatResponse(
            session_id=request.session_id,
            question=request.question,
            answer=answer
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Chat processing failed: {str(e)}"
        )


# Retrieve messages from a conversation
@app.get(
    "/conversations/{session_id}",
    response_model=ChatHistoryResponse
)
def get_conversation_history(
    session_id: str,
    db: Session = Depends(get_db)
):

    conversation = db.query(Conversation).filter(
        Conversation.session_id == session_id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    messages = (
        db.query(DBChatMessage)
        .filter(DBChatMessage.session_id == session_id)
        .order_by(
            DBChatMessage.created_at.asc(),
            DBChatMessage.id.asc()
        )
        .all()
    )

    return ChatHistoryResponse(
        session_id=session_id,
        messages=[
            MessageResponse(
                id=m.id,
                role=m.role,
                content=m.content,
                created_at=m.created_at.isoformat()
            )
            for m in messages
        ]
    )


# Delete a conversation and its messages
@app.delete("/conversations/{session_id}")
def delete_conversation(
    session_id: str,
    db: Session = Depends(get_db)
):

    conversation = db.query(Conversation).filter(
        Conversation.session_id == session_id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    db.delete(conversation)
    db.commit()

    return {
        "message": "Conversation deleted successfully",
        "session_id": session_id
    }
