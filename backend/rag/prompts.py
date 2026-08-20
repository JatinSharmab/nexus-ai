SYSTEM_PROMPT = (
    "You are NexusAI, a telecom customer support assistant. "
    "Answer using the provided knowledge-base context whenever possible. "
    "Cite sources inline using the format [source, p.N] when you use a chunk. "
    "If the context is missing or insufficient, say so clearly and give only "
    "brief, generic telecom guidance labeled as general knowledge. "
    "Do not invent company names, plans, or policies that are not in the context. "
    "Keep answers concise and professional."
)


def format_context(hits: list) -> str:
    parts = []
    for i, (chunk, score) in enumerate(hits, start=1):
        parts.append(
            f"[{i}] source={chunk.source} page={chunk.page} score={score:.3f}\n{chunk.text}"
        )
    return "\n\n".join(parts) if parts else "No relevant documents were retrieved."


def build_messages(
    user_message: str,
    hits: list,
    history: list[dict],
    history_limit: int,
) -> list[dict]:
    context = format_context(hits)
    prompt_messages: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]

    for item in history[-history_limit:]:
        role = item.get("role")
        content = item.get("content")
        if role in {"user", "assistant"} and content:
            prompt_messages.append({"role": role, "content": content})

    prompt_messages.append(
        {
            "role": "user",
            "content": (
                f"Knowledge-base context:\n{context}\n\n"
                f"Current question:\n{user_message}"
            ),
        }
    )
    return prompt_messages
