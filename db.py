import psycopg2
import psycopg2.extras

from config import DATABASE_URL


def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("Set DATABASE_URL before running the PostgreSQL CLI.")
    return psycopg2.connect(DATABASE_URL)


def create_schema(conn) -> None:
    sql = """
        CREATE TABLE IF NOT EXISTS transactions (
            signature   TEXT PRIMARY KEY,
            block_time  INTEGER,
            slot        INTEGER,
            fee         INTEGER,
            status      TEXT,
            source      TEXT,
            type        TEXT,
            description TEXT,
            token_in    TEXT,
            token_out   TEXT,
            amount_out  REAL,
            amount_in   REAL
        )
    """
    with conn.cursor() as cur:
        cur.execute(sql)


def insert_transactions(conn, rows: list[dict]) -> int:
    if not rows:
        return 0

    sql = """
        INSERT INTO transactions
            (signature, block_time, slot, fee, status, source, type,
             description, token_in, token_out, amount_out, amount_in)
        VALUES %s
        ON CONFLICT (signature) DO NOTHING
        RETURNING 1
    """
    template = """
        (%(signature)s, %(block_time)s, %(slot)s, %(fee)s, %(status)s,
         %(source)s, %(type)s, %(description)s, %(token_in)s, %(token_out)s,
         %(amount_out)s, %(amount_in)s)
    """
    with conn.cursor() as cur:
        inserted = psycopg2.extras.execute_values(cur, sql, rows, template=template, fetch=True)
    return len(inserted)
