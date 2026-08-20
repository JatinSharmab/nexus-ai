from pathlib import Path

from config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    EMBEDDING_MODEL,
    HISTORY_LIMIT,
    INDEX_DIR,
    MIN_SCORE,
    PDF_FOLDER,
    RETRIEVE_K,
)
from rag.embeddings import embed_texts
from rag.ingest import load_pdf_chunks
from rag.llm import chat_completion
from rag.prompts import build_messages
from rag.retrieve import retrieve_chunks
from rag.store import VectorStore, pdf_folder_fingerprint

store = VectorStore()


def build_or_load_index(pdf_folder: Path | None = None, index_dir: Path | None = None) -> int:
    pdf_folder = pdf_folder or PDF_FOLDER
    index_dir = index_dir or INDEX_DIR
    fingerprint = pdf_folder_fingerprint(pdf_folder)
    stamp_path = index_dir / "fingerprint.txt"

    if (
        stamp_path.exists()
        and stamp_path.read_text(encoding="utf-8").strip() == fingerprint
        and store.load(index_dir)
    ):
        return store.size

    chunks = load_pdf_chunks(pdf_folder, CHUNK_SIZE, CHUNK_OVERLAP)
    embeddings = embed_texts([c.text for c in chunks], EMBEDDING_MODEL)
    store.build(chunks, embeddings)
    store.save(index_dir)
    index_dir.mkdir(parents=True, exist_ok=True)
    stamp_path.write_text(fingerprint, encoding="utf-8")
    return store.size


def answer_question(user_message: str, history: list[dict]) -> tuple[str, list[dict]]:
    query_embedding = embed_texts([user_message], EMBEDDING_MODEL)
    hits = retrieve_chunks(store, query_embedding, RETRIEVE_K, MIN_SCORE)
    messages = build_messages(user_message, hits, history, HISTORY_LIMIT)
    reply = chat_completion(messages)
    sources = [
        {
            "source": chunk.source,
            "page": chunk.page,
            "score": round(score, 4),
            "snippet": chunk.text[:280],
        }
        for chunk, score in hits
    ]
    return reply, sources
