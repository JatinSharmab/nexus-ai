from rag.store import StoredChunk, VectorStore


def retrieve_chunks(
    store: VectorStore,
    query_embedding,
    k: int,
    min_score: float,
) -> list[tuple[StoredChunk, float]]:
    hits = store.search(query_embedding, k=k)
    return [(chunk, score) for chunk, score in hits if score >= min_score]
