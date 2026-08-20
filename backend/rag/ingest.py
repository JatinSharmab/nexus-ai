from dataclasses import dataclass
from pathlib import Path

from PyPDF2 import PdfReader

from rag.chunking import chunk_text


@dataclass
class DocumentChunk:
    text: str
    source: str
    page: int


def load_pdf_chunks(
    pdf_folder: Path,
    chunk_size: int,
    overlap: int,
) -> list[DocumentChunk]:
    if not pdf_folder.exists():
        return []

    chunks: list[DocumentChunk] = []
    for pdf_file in sorted(pdf_folder.glob("*.pdf")):
        try:
            reader = PdfReader(str(pdf_file))
        except Exception:
            continue

        for page_number, page in enumerate(reader.pages, start=1):
            extracted = page.extract_text() or ""
            for piece in chunk_text(extracted, chunk_size, overlap):
                chunks.append(
                    DocumentChunk(
                        text=piece,
                        source=pdf_file.name,
                        page=page_number,
                    )
                )
    return chunks
