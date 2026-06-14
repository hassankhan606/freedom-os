"""
Memory Module
=============
Persistent memory for the AI-OS using SQLite (always available, zero-config,
zero-cost). If `chromadb` and `sentence-transformers` are installed, also
provides semantic (vector) search over long-term memory -- but the system
works perfectly without them.
"""

import sqlite3
import time
import json
import logging
from pathlib import Path

logger = logging.getLogger("Memory")

try:
    import chromadb
    from chromadb.utils import embedding_functions
    _VECTOR_AVAILABLE = True
except ImportError:
    _VECTOR_AVAILABLE = False


class Memory:
    def __init__(self, db_path: str = "data/memory.db", enable_vector: bool = True):
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init_tables()

        self.vector_enabled = enable_vector and _VECTOR_AVAILABLE
        if self.vector_enabled:
            try:
                vec_path = str(Path(db_path).parent / "vector_store")
                self.client = chromadb.PersistentClient(path=vec_path)
                self.embed_fn = embedding_functions.DefaultEmbeddingFunction()
                self.collection = self.client.get_or_create_collection(
                    name="long_term_memory", embedding_function=self.embed_fn
                )
                logger.info("Vector memory (ChromaDB) enabled.")
            except Exception as e:
                logger.warning(f"Vector memory disabled: {e}")
                self.vector_enabled = False
        else:
            logger.info("Vector memory not available (chromadb not installed). Using SQLite only.")

    # ------------------------------------------------------------------
    def _init_tables(self):
        c = self.conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp REAL NOT NULL
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS facts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE NOT NULL,
                value TEXT NOT NULL,
                updated_at REAL NOT NULL
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                content TEXT NOT NULL,
                created_at REAL NOT NULL
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                due_at REAL NOT NULL,
                done INTEGER DEFAULT 0
            )
        """)
        self.conn.commit()

    # ------------------------------------------------------------------
    # Conversation history
    # ------------------------------------------------------------------
    def add_message(self, session_id: str, role: str, content: str):
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO messages (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
            (session_id, role, content, time.time()),
        )
        self.conn.commit()

        if self.vector_enabled and role == "user":
            try:
                self.collection.add(
                    documents=[content],
                    ids=[f"{session_id}-{time.time()}"],
                    metadatas=[{"session_id": session_id, "role": role}],
                )
            except Exception as e:
                logger.debug(f"Vector add failed: {e}")

    def get_recent(self, session_id: str, limit: int = 10):
        c = self.conn.cursor()
        c.execute(
            "SELECT role, content FROM messages WHERE session_id=? ORDER BY id DESC LIMIT ?",
            (session_id, limit),
        )
        rows = c.fetchall()
        return [{"role": r, "content": cnt} for r, cnt in reversed(rows)]

    def semantic_search(self, query: str, n_results: int = 5):
        if not self.vector_enabled:
            return []
        try:
            res = self.collection.query(query_texts=[query], n_results=n_results)
            return res.get("documents", [[]])[0]
        except Exception as e:
            logger.debug(f"Semantic search failed: {e}")
            return []

    # ------------------------------------------------------------------
    # Key-value facts (user preferences, learned info)
    # ------------------------------------------------------------------
    def set_fact(self, key: str, value):
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO facts (key, value, updated_at) VALUES (?, ?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at",
            (key, json.dumps(value), time.time()),
        )
        self.conn.commit()

    def get_fact(self, key: str, default=None):
        c = self.conn.cursor()
        c.execute("SELECT value FROM facts WHERE key=?", (key,))
        row = c.fetchone()
        return json.loads(row[0]) if row else default

    # ------------------------------------------------------------------
    # Notes
    # ------------------------------------------------------------------
    def add_note(self, content: str, title: str = ""):
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO notes (title, content, created_at) VALUES (?, ?, ?)",
            (title, content, time.time()),
        )
        self.conn.commit()
        return c.lastrowid

    def list_notes(self):
        c = self.conn.cursor()
        c.execute("SELECT id, title, content, created_at FROM notes ORDER BY id DESC")
        return c.fetchall()

    def delete_note(self, note_id: int):
        c = self.conn.cursor()
        c.execute("DELETE FROM notes WHERE id=?", (note_id,))
        self.conn.commit()

    # ------------------------------------------------------------------
    # Reminders
    # ------------------------------------------------------------------
    def add_reminder(self, message: str, due_at: float):
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO reminders (message, due_at, done) VALUES (?, ?, 0)",
            (message, due_at),
        )
        self.conn.commit()
        return c.lastrowid

    def due_reminders(self):
        c = self.conn.cursor()
        now = time.time()
        c.execute("SELECT id, message, due_at FROM reminders WHERE due_at<=? AND done=0", (now,))
        rows = c.fetchall()
        for r in rows:
            c.execute("UPDATE reminders SET done=1 WHERE id=?", (r[0],))
        self.conn.commit()
        return rows

    def list_reminders(self):
        c = self.conn.cursor()
        c.execute("SELECT id, message, due_at, done FROM reminders ORDER BY due_at ASC")
        return c.fetchall()

    # ------------------------------------------------------------------
    def close(self):
        self.conn.close()
