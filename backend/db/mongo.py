from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database

from config import MONGODB_DB, MONGODB_URI

_client: MongoClient | None = None


def get_client() -> MongoClient:
    global _client
    if _client is None:
        _client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
    return _client


def get_db() -> Database:
    return get_client()[MONGODB_DB]


def users_collection() -> Collection:
    return get_db()["users"]


def chat_collection() -> Collection:
    return get_db()["chat_sessions"]


def ensure_indexes() -> None:
    users_collection().create_index("email", unique=True)
    chat_collection().create_index("session_id", unique=True)
    chat_collection().create_index([("user_id", 1), ("created_at", -1)])
