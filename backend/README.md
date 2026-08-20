# NexusAI backend

FastAPI service for NexusAI: JWT auth, MongoDB sessions, FAISS retrieval, and Ollama generation.

Full setup instructions live in the [root README](../README.md).

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app:app --reload
pytest
```

Put PDF knowledge files in `knowledge_base_pdfs/`.
