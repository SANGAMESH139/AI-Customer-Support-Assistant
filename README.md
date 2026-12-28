# AI Customer Support Assistant

A RAG-powered customer support chatbot built with Streamlit, FastAPI, LangChain, Google Gemini, FAISS, and SQLAlchemy.

**GitHub topics:** `python`, `rag`, `generative-ai`, `gemini`, `langchain`, `faiss`, `fastapi`, `streamlit`, `postgresql`

## Screenshots

### Chat interface

![AI customer support chatbot interface](screenshots/chatbot-home.png)

### Conversation history

![Conversation history and multiple chats](screenshots/conversation-history.png)

### RAG response

![Customer support answer generated from the FAQ](screenshots/chatbot-response.png)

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
requirements.txt      Python dependencies
```

The primary application entrypoints are `app/api.py` and `app/streamlit_app.py`. `frontend.py` is kept as a convenience wrapper for running the Streamlit interface.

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

## Verify the setup

Check the API health endpoint:

```powershell
curl.exe http://127.0.0.1:8000/
```

Check Streamlit:

```text
http://127.0.0.1:8501/_stcore/health
```

For a complete test, start both services, create a new chat, ask a FAQ question, switch conversations, and delete a conversation.

## Database

The app uses PostgreSQL when `DATABASE_URL` contains a reachable PostgreSQL database. If no database URL is configured or PostgreSQL is unavailable, it automatically falls back to local SQLite storage.

## Deploy

### Deploy the FastAPI backend to Vercel

1. Import the GitHub repository in Vercel.
2. Leave the framework preset as FastAPI.
3. Add these project environment variables:
   - `GOOGLE_API_KEY`: your Gemini API key
   - `GEMINI_MODEL`: `gemini-2.5-flash`
   - `DATABASE_URL`: a cloud PostgreSQL connection URL
4. Deploy and copy the generated Vercel URL.

Do not use SQLite as the persistent database in Vercel. Vercel functions are ephemeral, so chat history will not remain reliable unless `DATABASE_URL` points to an external PostgreSQL provider such as Neon or Supabase.

### Deploy the Streamlit frontend to Streamlit Community Cloud

1. Open Streamlit Community Cloud and deploy this repository.
2. Set the main file as `app/streamlit_app.py`.
3. Add an app secret named `CHAT_API_URL` with the deployed Vercel backend URL.

The Streamlit Cloud secret format is:

```toml
CHAT_API_URL = "https://your-project.vercel.app"
```

## Security

Never commit `.env` or API keys. A real API key must be stored locally or supplied through deployment secrets.
