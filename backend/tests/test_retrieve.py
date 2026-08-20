import numpy as np

from rag.ingest import DocumentChunk
from rag.retrieve import retrieve_chunks
from rag.store import VectorStore


def test_empty_store_returns_nothing():
    store = VectorStore()
    query = np.ones((1, 3), dtype="float32")
    assert retrieve_chunks(store, query, k=3, min_score=0.0) == []


def test_search_filters_by_min_score():
    store = VectorStore()
    chunks = [
        DocumentChunk(text="reset wifi router", source="faq.pdf", page=1),
        DocumentChunk(text="billing cycle dates", source="billing.pdf", page=2),
    ]
    embeddings = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
        ],
        dtype="float32",
    )
    store.build(chunks, embeddings)

    query = np.array([[1.0, 0.0, 0.0]], dtype="float32")
    hits = retrieve_chunks(store, query, k=2, min_score=0.5)
    assert len(hits) == 1
    assert hits[0][0].source == "faq.pdf"
    assert hits[0][0].page == 1


def test_build_messages_includes_history_and_citations_shape():
    from rag.prompts import build_messages
    from rag.store import StoredChunk

    hits = [(StoredChunk(text="Plan speeds are up to 100 Mbps.", source="plans.pdf", page=3), 0.81)]
    history = [
        {"role": "user", "content": "Hi"},
        {"role": "assistant", "content": "Hello, how can I help?"},
    ]
    messages = build_messages("What is the plan speed?", hits, history, history_limit=8)
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"
    assert messages[2]["role"] == "assistant"
    assert "plans.pdf" in messages[-1]["content"]
    assert "What is the plan speed?" in messages[-1]["content"]
