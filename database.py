import sqlite3
from datetime import date

DB_PATH = "flashcards.db"


def _conn():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with _conn() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS words (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL,
                word        TEXT    NOT NULL,
                translation TEXT    NOT NULL
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS stats (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                correct INTEGER DEFAULT 0,
                total   INTEGER DEFAULT 0,
                date    TEXT    NOT NULL
            )
        """)


def add_word(user_id: int, word: str, translation: str):
    with _conn() as con:
        con.execute(
            "INSERT INTO words (user_id, word, translation) VALUES (?, ?, ?)",
            (user_id, word.strip(), translation.strip()),
        )


def get_all_words(user_id: int) -> list[tuple[str, str]]:
    with _conn() as con:
        rows = con.execute(
            "SELECT word, translation FROM words WHERE user_id = ? ORDER BY id",
            (user_id,),
        ).fetchall()
    return [(r["word"], r["translation"]) for r in rows]


def get_random_word(user_id: int) -> tuple[str, str] | None:
    with _conn() as con:
        row = con.execute(
            "SELECT word, translation FROM words WHERE user_id = ? ORDER BY RANDOM() LIMIT 1",
            (user_id,),
        ).fetchone()
    return (row["word"], row["translation"]) if row else None


def delete_word(user_id: int, word: str) -> bool:
    with _conn() as con:
        cur = con.execute(
            "DELETE FROM words WHERE user_id = ? AND LOWER(word) = LOWER(?)",
            (user_id, word.strip()),
        )
    return cur.rowcount > 0


def record_attempt(user_id: int, correct: bool):
    today = date.today().isoformat()
    with _conn() as con:
        row = con.execute(
            "SELECT id, correct, total FROM stats WHERE user_id = ? AND date = ?",
            (user_id, today),
        ).fetchone()
        if row:
            con.execute(
                "UPDATE stats SET correct = ?, total = ? WHERE id = ?",
                (row["correct"] + (1 if correct else 0), row["total"] + 1, row["id"]),
            )
        else:
            con.execute(
                "INSERT INTO stats (user_id, correct, total, date) VALUES (?, ?, 1, ?)",
                (user_id, 1 if correct else 0, today),
            )


def get_today_stats(user_id: int) -> tuple[int, int]:
    today = date.today().isoformat()
    with _conn() as con:
        row = con.execute(
            "SELECT correct, total FROM stats WHERE user_id = ? AND date = ?",
            (user_id, today),
        ).fetchone()
    return (row["correct"], row["total"]) if row else (0, 0)
