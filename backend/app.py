from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from auth import (
    authenticate_user,
    create_access_token,
    create_user,
    get_current_user,
)
from config import CORS_ORIGINS, OLLAMA_MODEL
from db.mongo import ensure_indexes
from db.sessions import (
    create_session,
    delete_session,
    get_session,
    list_sessions,
    save_message,
)
from models.schemas import (
    ChatRequest,
    ChatResponse,
    LoginRequest,
    RegisterRequest,
    SourceCitation,
    TokenResponse,
    UserPublic,
)
from rag.llm import OllamaError
from rag.pipeline import answer_question, build_or_load_index


@asynccontextmanager
async def lifespan(_: FastAPI):
    ensure_indexes()
    chunk_count = build_or_load_index()
    print(f"NexusAI index ready with {chunk_count} chunks")
    yield


app = FastAPI(
    title="NexusAI",
    description="Local RAG telecom support assistant powered by Ollama and FAISS.",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/health")
def health():
    from rag.pipeline import store

    return {
        "status": "ok",
        "product": "NexusAI",
        "model": OLLAMA_MODEL,
        "chunks": store.size,
    }


@app.post("/auth/register", response_model=TokenResponse)
def register(req: RegisterRequest):
    user = create_user(req.email, req.password, req.name)
    token = create_access_token(user["id"], user["email"])
    return TokenResponse(access_token=token, user=UserPublic(**user))


@app.post("/auth/login", response_model=TokenResponse)
def login(req: LoginRequest):
    user = authenticate_user(req.email, req.password)
    token = create_access_token(user["id"], user["email"])
    return TokenResponse(access_token=token, user=UserPublic(**user))


@app.get("/auth/me", response_model=UserPublic)
def me(current_user: dict = Depends(get_current_user)):
    return UserPublic(**current_user)


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, current_user: dict = Depends(get_current_user)):
    if req.session_id:
        session = get_session(req.session_id, current_user["id"])
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found.",
            )
        session_id = req.session_id
        history = session.get("messages", [])
    else:
        session_id = create_session(current_user["id"], title=req.message[:60])
        history = []

    save_message(session_id, "user", req.message)

    try:
        reply, sources = answer_question(req.message, history)
    except OllamaError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    save_message(session_id, "assistant", reply, sources=sources)
    return ChatResponse(
        reply=reply,
        session_id=session_id,
        sources=[SourceCitation(**item) for item in sources],
    )


@app.get("/sessions")
def sessions(current_user: dict = Depends(get_current_user)):
    return list_sessions(current_user["id"])


@app.get("/history/{session_id}")
def history(session_id: str, current_user: dict = Depends(get_current_user)):
    session = get_session(session_id, current_user["id"])
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found.",
        )
    return session


@app.delete("/history/{session_id}")
def reset_history(session_id: str, current_user: dict = Depends(get_current_user)):
    if not delete_session(session_id, current_user["id"]):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found.",
        )
    return {"message": "Chat history cleared"}
