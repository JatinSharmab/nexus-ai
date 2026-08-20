from __future__ import annotations

import hashlib
import json
import pickle
from dataclasses import asdict, dataclass
from pathlib import Path

import faiss
import numpy as np

from rag.ingest import DocumentChunk


@dataclass
class StoredChunk:
    text: str
    source: str
    page: int


class VectorStore:
    def __init__(self) -> None:
        self.index: faiss.Index | None = None
        self.chunks: list[StoredChunk] = []

    @property
    def size(self) -> int:
        return len(self.chunks)

    def build(self, chunks: list[DocumentChunk], embeddings: np.ndarray) -> None:
        self.chunks = [
            StoredChunk(text=c.text, source=c.source, page=c.page) for c in chunks
        ]
        if embeddings.size == 0:
            self.index = None
            return
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)
        self.index.add(embeddings)

    def search(self, query_embedding: np.ndarray, k: int) -> list[tuple[StoredChunk, float]]:
        if self.index is None or self.size == 0:
            return []
        k = min(k, self.size)
        scores, indices = self.index.search(query_embedding, k)
        results: list[tuple[StoredChunk, float]] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            results.append((self.chunks[int(idx)], float(score)))
        return results

    def save(self, index_dir: Path) -> None:
        index_dir.mkdir(parents=True, exist_ok=True)
        meta_path = index_dir / "chunks.pkl"
        index_path = index_dir / "faiss.index"
        with meta_path.open("wb") as handle:
            pickle.dump([asdict(c) for c in self.chunks], handle)
        if self.index is not None:
            faiss.write_index(self.index, str(index_path))
        elif index_path.exists():
            index_path.unlink()

    def load(self, index_dir: Path) -> bool:
        meta_path = index_dir / "chunks.pkl"
        index_path = index_dir / "faiss.index"
        if not meta_path.exists():
            return False
        with meta_path.open("rb") as handle:
            raw = pickle.load(handle)
        self.chunks = [StoredChunk(**item) for item in raw]
        if not self.chunks:
            self.index = None
            return True
        if not index_path.exists():
            return False
        self.index = faiss.read_index(str(index_path))
        return True


def pdf_folder_fingerprint(pdf_folder: Path) -> str:
    items = []
    if pdf_folder.exists():
        for path in sorted(pdf_folder.glob("*.pdf")):
            stat = path.stat()
            items.append(
                {"name": path.name, "size": stat.st_size, "mtime": int(stat.st_mtime)}
            )
    payload = json.dumps(items, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()
