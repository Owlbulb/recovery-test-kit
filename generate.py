"""Create a quiescent WAL source and two standalone snapshots."""
from contextlib import closing, contextmanager
from pathlib import Path
import shutil
import sqlite3
import tempfile


@contextmanager
def source(folder):
    path = folder / "source.db"
    with closing(sqlite3.connect(path)) as db:
        db.execute("PRAGMA page_size=4096")
        if db.execute("PRAGMA journal_mode=WAL").fetchone() != ("wal",):
            raise RuntimeError("WAL unavailable")
        db.execute("PRAGMA wal_autocheckpoint=0")
        db.executescript("""
            CREATE TABLE jobs(id INTEGER PRIMARY KEY);
            INSERT INTO jobs VALUES(1);
        """)
        if db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone() != (0, 0, 0):
            raise RuntimeError("checkpoint failed")
        db.execute("INSERT INTO jobs VALUES(2)")
        db.commit()
        if (folder / "source.db-wal").stat().st_size <= 32:
            raise RuntimeError("expected WAL frames")
        yield path, db  # Keep connection open until both snapshots exist.


def generate(out):
    out.mkdir()
    with tempfile.TemporaryDirectory() as temp, source(Path(temp)) as (path, db):
        shutil.copyfile(path, out / "wal-omitted.db")
        with closing(sqlite3.connect(out / "healthy.db")) as dest:
            db.backup(dest)


if __name__ == "__main__":
    generate(Path("rebuilt"))
