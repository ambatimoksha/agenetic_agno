import hashlib
import hmac
import os
import sqlite3
from pathlib import Path
import streamlit as st

_DB_PATH = str(Path(__file__).resolve().parent / "users.db")


def _hash_password(password: str, salt: bytes | None = None) -> str:
    if salt is None:
        salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}:{dk.hex()}"


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt_hex, dk_hex = stored_hash.split(":", 1)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(dk_hex)
    except (ValueError, AttributeError):
        return False
    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return hmac.compare_digest(actual, expected)


@st.cache_resource
def _get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(_DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_auth_db() -> None:
    conn = _get_connection()
    with conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                username      TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def get_user(username: str) -> sqlite3.Row | None:
    conn = _get_connection()
    return conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()


def register_user(username: str, password: str) -> tuple[sqlite3.Row | None, str | None]:
    clean_username = username.strip()
    if not clean_username:
        return None, "Username cannot be empty."
    if len(password) < 4:
        return None, "Password must be at least 4 characters long."
    if get_user(clean_username) is not None:
        return None, "Username already exists. Please log in or choose another name."

    password_hash = _hash_password(password)
    conn = _get_connection()
    with conn:
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (clean_username, password_hash),
        )
    return get_user(clean_username), None


def authenticate_user(username: str, password: str) -> tuple[sqlite3.Row | None, str | None]:
    clean_username = username.strip()
    if not clean_username or not password:
        return None, "Please enter both username and password."

    user = get_user(clean_username)
    if user is None or not _verify_password(password, user["password_hash"]):
        return None, "Invalid username or password."

    return user, None
