from datetime import datetime, timezone
from uuid import uuid4

from db.mongo import chat_collection


def _iso(value) -> str | None:
    if value is None:
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)


def create_session(user_id: str, title: str = "New chat") -> str:
    session_id = str(uuid4())
    now = datetime.now(timezone.utc)
    chat_collection().insert_one(
        {
            "session_id": session_id,
            "user_id": user_id,
            "title": title,
            "messages": [],
            "created_at": now,
            "updated_at": now,
        }
    )
    return session_id


def get_session(session_id: str, user_id: str) -> dict | None:
    return chat_collection().find_one(
        {"session_id": session_id, "user_id": user_id},
        {"_id": 0},
    )


def save_message(
    session_id: str,
    role: str,
    content: str,
    sources: list | None = None,
) -> None:
    message = {
        "role": role,
        "content": content,
        "timestamp": datetime.now(timezone.utc),
    }
    if sources is not None:
        message["sources"] = sources

    update = {
        "$push": {"messages": message},
        "$set": {"updated_at": datetime.now(timezone.utc)},
    }
    if role == "user":
        session = chat_collection().find_one({"session_id": session_id}, {"messages": 1})
        if session and not session.get("messages"):
            update["$set"]["title"] = content[:60]

    chat_collection().update_one({"session_id": session_id}, update)


def list_sessions(user_id: str) -> list[dict]:
    cursor = (
        chat_collection()
        .find(
            {"user_id": user_id},
            {"_id": 0, "session_id": 1, "title": 1, "created_at": 1, "updated_at": 1},
        )
        .sort("updated_at", -1)
    )
    sessions = []
    for item in cursor:
        sessions.append(
            {
                "session_id": item["session_id"],
                "title": item.get("title") or "New chat",
                "created_at": _iso(item.get("created_at")),
                "updated_at": _iso(item.get("updated_at")),
            }
        )
    return sessions


def delete_session(session_id: str, user_id: str) -> bool:
    result = chat_collection().delete_one(
        {"session_id": session_id, "user_id": user_id}
    )
    return result.deleted_count > 0
