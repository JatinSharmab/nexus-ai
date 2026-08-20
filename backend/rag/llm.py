import httpx

from config import OLLAMA_BASE_URL, OLLAMA_MODEL


class OllamaError(RuntimeError):
    pass


def chat_completion(
    messages: list[dict],
    temperature: float = 0.3,
    max_tokens: int = 500,
) -> str:
    url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/chat"
    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
            "top_p": 0.9,
        },
    }
    try:
        with httpx.Client(timeout=120.0) as client:
            response = client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPError as exc:
        raise OllamaError(
            "Could not reach Ollama. Make sure it is running and the model is pulled."
        ) from exc

    message = data.get("message") or {}
    content = (message.get("content") or "").strip()
    if not content:
        raise OllamaError("Ollama returned an empty response.")
    return content
