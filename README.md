# NexusAI

NexusAI is a local Retrieval-Augmented Generation (RAG) assistant for telecom support demos. It answers questions from your PDF knowledge base, cites the pages it used, and keeps per-user chat history.

The Groq cloud LLM is no longer used. Generation runs on **Ollama** on your machine.

## Architecture

```
React (NexusAI UI)
        │  REST + JWT
        ▼
FastAPI
  ├── Auth (register / login / JWT)
  ├── MongoDB (users + chat sessions)
  ├── PDF ingest → overlapping chunks
  ├── SentenceTransformers embeddings
  ├── FAISS cosine search
  └── Ollama (local LLM)
```

## Prerequisites

- Python 3.10+
- Node.js 18+
- [Ollama](https://ollama.com) installed and running
- MongoDB locally or MongoDB Atlas
- PDF files in `backend/knowledge_base_pdfs/`

Pull a local model once:

```bash
ollama pull llama3.2
```

## Quick start (local)

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env`:

- `MONGODB_URI` / `MONGODB_DB`
- `JWT_SECRET` (long random string)
- `OLLAMA_BASE_URL` (default `http://localhost:11434`)
- `OLLAMA_MODEL` (default `llama3.2`)
- `CORS_ORIGINS` (default `http://localhost:3000`)

Add PDFs, then start the API from the `backend` folder:

```bash
uvicorn app:app --reload
```

Health check: `GET http://localhost:8000/health`

### Frontend

```bash
cd frontend
npm install
npm start
```

Optional `frontend/.env`:

```
REACT_APP_API_URL=http://localhost:8000
```

Open `http://localhost:3000`, create an account, then chat.

## How RAG works

1. Each PDF page is extracted and split into overlapping word-boundary chunks (default 800 characters, 150 overlap).
2. Chunks are embedded with `all-MiniLM-L6-v2` and stored in a FAISS inner-product index (cosine similarity via normalized vectors).
3. The index is cached under `backend/data/` and rebuilt when PDFs change.
4. A query retrieves the top-k chunks above `MIN_SCORE`.
5. Recent conversation turns plus those chunks are sent to Ollama.
6. The API returns the reply and source citations (`filename`, page, score, snippet).

## API

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| GET | `/health` | no | Service status and chunk count |
| POST | `/auth/register` | no | Create account |
| POST | `/auth/login` | no | Login |
| GET | `/auth/me` | JWT | Current user |
| POST | `/chat` | JWT | RAG chat (optional `session_id`) |
| GET | `/sessions` | JWT | List your conversations |
| GET | `/history/{session_id}` | JWT | Load a conversation |
| DELETE | `/history/{session_id}` | JWT | Delete a conversation |

Chat request:

```json
{ "message": "How do I reset my SIM PIN?", "session_id": null }
```

Chat response includes `reply`, `session_id`, and `sources`.

## Tests

Backend (from `backend/`):

```bash
pytest
```

Frontend (from `frontend/`):

```bash
npm test -- --watchAll=false
```

## Docker

```bash
docker compose up --build
```

Then pull a model into the Ollama container:

```bash
docker compose exec ollama ollama pull llama3.2
```

Frontend: `http://localhost:3000`  
API: `http://localhost:8000`

Set `JWT_SECRET` in the environment before deploying. Do not commit `.env` files.

## Security notes

- Passwords are hashed with bcrypt.
- Sessions are scoped to the authenticated user.
- CORS origins are configured from the environment.
- Never commit API keys or JWT secrets.
- This is a demo system, not a production telecom platform.

## Project layout

```
backend/          FastAPI, RAG pipeline, tests
frontend/         React UI
docker-compose.yml
```
