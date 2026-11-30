"""Print the five seed-bank query results without changing the database."""

import argparse
from contextlib import closing
import csv
from pathlib import Path
import re
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
DEFAULT_DATABASE = HERE.parent / "database" / "seedbank.db"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE)
    args = parser.parse_args()

    try:
        sql = (HERE / "test_queries.sql").read_text(encoding="utf-8")
        preamble, *blocks = re.split(r"^-- (\d+\. .+)$", sql, flags=re.MULTILINE)
        titles = blocks[::2]
        if preamble.strip() or [title.split(".", 1)[0] for title in titles] != list("12345"):
            raise ValueError("test_queries.sql must contain five numbered query headings")

        uri = args.database.resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as conn:
            writer = csv.writer(sys.stdout, lineterminator="\n")
            for number, (title, statement) in enumerate(zip(titles, blocks[1::2]), 1):
                rows = conn.execute(statement)
                if number > 1:
                    print()
                print(title)
                writer.writerow(column[0] for column in rows.description)
                writer.writerows(rows)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(1, f"Could not run queries on {args.database}: {error}\n")


if __name__ == "__main__":
    main()
