# AI Customer Support Assistant

A RAG-powered customer support chatbot built with Streamlit, FastAPI, LangChain, Google Gemini, FAISS, and SQLAlchemy.

## Features

- Persistent conversations and chat history
- New-chat and recent-chat navigation
- Delete-conversation support
- FAQ retrieval using FAISS
- Conversation-aware Gemini responses
- Fast direct FAQ matching for common questions
- PostgreSQL support with SQLite fallback

## Project structure

```text
app/
  api.py              FastAPI chat and conversation endpoints
  db.py               SQLAlchemy database configuration
  rag_chain.py        Retrieval and Gemini response pipeline
  retriever.py        FAISS retriever
  streamlit_app.py    Streamlit chat interface
data/
  company_faq.txt     Source FAQ knowledge base
frontend.py           Streamlit entrypoint wrapper
api.py                Development API entrypoint
requirements.txt      Python dependencies
```

## Setup

1. Create and activate a virtual environment.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Create the local environment file.

```powershell
Copy-Item .env.example .env
```

3. Add a valid Google Gemini API key to `.env`.

4. Build the FAISS index.

```powershell
python -m app.vector_store
```

5. Start the API.

```powershell
python -m uvicorn app.api:app --host 127.0.0.1 --port 8000
```

6. Start Streamlit in a second terminal.

```powershell
python -m streamlit run app\streamlit_app.py
```

Open `http://127.0.0.1:8501`.

## Database

The app uses PostgreSQL when `DATABASE_URL` contains a reachable PostgreSQL database. If no database URL is configured or PostgreSQL is unavailable, it automatically falls back to local SQLite storage.

## Security

Never commit `.env` or API keys. A real API key must be stored locally or supplied through deployment secrets.
