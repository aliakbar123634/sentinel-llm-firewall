import sqlite3
import json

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
            redacted_prompt TEXT,
            output_checked INTEGER DEFAULT 0,
            grounded_score REAL,
            output_verdict TEXT,
            unsupported_claims TEXT DEFAULT '[]',
            judge_reason TEXT,
            judge_model TEXT,
            latency_ms REAL,
            tokens_in INTEGER DEFAULT 0,
            tokens_out INTEGER DEFAULT 0,
            cost_usd REAL DEFAULT 0.0,
        ) 
        """)
    conn.commit()
    conn.close()


def save_trace(trace_data: dict):
    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO traces (trace_id, time, latency, verdict, tokens, cost, redacted_prompt , output_checked, grounded_score , output_verdict , unsupported_claims , judge_reason, judge_model , latency_ms , tokens_in , tokens_out , cost_usd )
        VALUES (?, ?, ?, ?, ?, ?, ? , ?, ?, ?, ?, ?, ? , ? , ? , ? , ?)
    """,
        (
            trace_data["trace_id"],
            trace_data["time"],
            trace_data["latency"],
            trace_data["verdict"],
            trace_data["tokens"],
            trace_data["cost"],
            trace_data["redacted_prompt"],
            1 if trace_data.get("output_checked") else 0,
            trace_data.get("grounded_score"),
            trace_data.get("output_verdict"),
            json.dumps(trace_data.get("unsupported_claims" , [])),
            trace_data.get("judge_reason"),
            trace_data.get("judge_model"),
            trace_data.get("latency_ms"),
            1 if trace_data.get("tokens_in") else 0,
            1 if trace_data.get("tokens_out") else 0,
            1 if trace_data.get("cost_usd") else 0.0
        ),
    )
    conn.commit()
    conn.close()



def get_trace(trace_id: str):
    conn = get_db_connection()

    trace = conn.execute(
        "SELECT * FROM traces WHERE trace_id = ?",
        (trace_id,)
    ).fetchone()

    conn.close()

    if trace is None:
        return None

    data = dict(trace)

    # SQLite INTEGER (0/1) to Python Boolean
    data["output_checked"] = bool(data.get("output_checked", 0))

    # JSON string to Python list
    data["unsupported_claims"] = json.loads(
        data.get("unsupported_claims") or "[]"
    )

    return data
