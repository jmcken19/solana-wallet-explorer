import sys
from contextlib import closing

import queries
from db import create_schema, get_connection, insert_transactions
from helius import fetch_transactions
from parser import parse_transactions


def main(wallet: str) -> None:
    print(f"Analyzing wallet {wallet[:8]}...")
    raw = fetch_transactions(wallet)
    print(f"  Fetched {len(raw)} transactions from chain")

    rows = parse_transactions(raw)
    if raw and not rows:
        raise RuntimeError("Could not parse any of the returned transactions.")
    print(f"  Processed {len(rows)} valid entries")

    with closing(get_connection()) as conn, conn:
        create_schema(conn)
        with conn.cursor() as cur:
            # Keep concurrent replacements from mixing data from different wallets.
            cur.execute("LOCK TABLE transactions IN SHARE ROW EXCLUSIVE MODE")
            cur.execute("DELETE FROM transactions")
        inserted = insert_transactions(conn, rows)
        print(f"  Saved {inserted} new records\n")

        queries.summary_by_type(conn)
        queries.recent_transactions(conn)
        queries.failed_transactions(conn)


if __name__ == "__main__":
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        sys.exit("Error: no wallet address provided")
    main(sys.argv[1].strip())
