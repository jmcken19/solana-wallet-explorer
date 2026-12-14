from contextlib import closing

import queries
from db import create_schema, get_connection, insert_transactions
from helius import fetch_transactions
from parser import parse_transactions


def main() -> None:
    print("Fetching transactions from Helius...")
    raw = fetch_transactions()
    print(f"  Got {len(raw)} raw records")

    rows = parse_transactions(raw)
    print(f"  Parsed {len(rows)} valid rows")

    with closing(get_connection()) as conn, conn:
        create_schema(conn)
        inserted = insert_transactions(conn, rows)
        print(f"  Inserted {inserted} new rows into DB\n")

        queries.summary_by_type(conn)
        queries.recent_transactions(conn)
        queries.failed_transactions(conn)


if __name__ == "__main__":
    main()
