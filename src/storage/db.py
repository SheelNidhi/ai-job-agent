import sqlite3
import os
from datetime import datetime
from loguru import logger

DB_PATH = os.getenv("DB_PATH", "jobs.db")


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS applied_jobs (
                job_id     TEXT PRIMARY KEY,
                status     TEXT,
                score      INTEGER,
                error      TEXT,
                applied_at TEXT
            );
            CREATE TABLE IF NOT EXISTS credentials (
                domain   TEXT PRIMARY KEY,
                email    TEXT,
                password TEXT
            );
        """)
    logger.info(f"DB ready: {DB_PATH}")


def is_already_applied(job_id: str) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT 1 FROM applied_jobs WHERE job_id=?", (job_id,)
        ).fetchone()
    return row is not None


def mark_applied(job_id: str, status: str, score: int = 0, error: str = ""):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO applied_jobs VALUES (?,?,?,?,?)",
            (job_id, status, score, error, datetime.utcnow().isoformat())
        )


def save_credential(domain: str, email: str, password: str):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO credentials VALUES (?,?,?)",
            (domain, email, password)
        )


def get_credential(domain: str):
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT email, password FROM credentials WHERE domain=?", (domain,)
        ).fetchone()
    return {"email": row[0], "password": row[1]} if row else None
