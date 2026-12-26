
from fastapi import FastAPI
from pydantic import BaseModel
from app.rag_chain import get_rag_response

app = FastAPI(
    title="AI Customer Support Assistant",
    description="RAG-powered customer support API using Gemini and FAISS",
    version="1.0.0"
)


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    question: str
    answer: str


@app.get("/")
def home():
    return {
        "message": "AI Customer Support Assistant API is running!"
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    answer = get_rag_response(request.question)

    return {
        "question": request.question,
        "answer": answer
    }
