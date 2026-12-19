from contextlib import closing
import json
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile


def inspect(path):
    with tempfile.TemporaryDirectory() as temp:
        copy = Path(temp) / "copy.db"
        shutil.copyfile(path, copy)
        with closing(sqlite3.connect(copy.as_uri() + "?mode=ro", uri=True)) as db:
            return dict(integrity="\n".join(r[0] for r in db.execute("PRAGMA integrity_check")),
                        jobs=[r[0] for r in db.execute("SELECT id FROM jobs ORDER BY id")])


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "fixtures"
    expected = json.loads((root / "expected.json").read_text())
    for name in ("healthy", "wal-omitted"):
        actual = inspect(folder / (name + ".db"))
        print(name, actual)
        if actual != expected[name]:
            sys.exit(f"FAIL expected {expected[name]}")
    print("PASS: integrity missed committed job 2")
