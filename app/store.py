import sqlite3

DB_PATH = "app/sentinel.db"


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS traces (
            trace_id TEXT PRIMARY KEY,
            time TEXT,
            latency REAL,
            verdict TEXT,
            tokens INTEGER,
            cost REAL,
            redacted_prompt TEXT
        ) 
        """)
    conn.commit()
    conn.close()


def save_trace(trace_data: dict):
    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO traces (trace_id, time, latency, verdict, tokens, cost, redacted_prompt)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """,
        (
            trace_data["trace_id"],
            trace_data["time"],
            trace_data["latency"],
            trace_data["verdict"],
            trace_data["tokens"],
            trace_data["cost"],
            trace_data["redacted_prompt"],
        ),
    )
    conn.commit()
    conn.close()


def get_trace(trace_id: str):
    conn = get_db_connection()
    trace = conn.execute(
        "SELECT * FROM traces WHERE trace_id = ?", (trace_id,)
    ).fetchone()
    conn.close()
    if trace is None:
        return None
    return dict(trace)