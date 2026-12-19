# The missing commit · free WAL sample 1.0

Extract into an empty directory. From this folder use Python 3.11+ with sqlite3, a writable local temporary directory and WAL support. Tested on Linux with Python 3.12.14 / SQLite 3.53.1 and 3.13.5 / 3.46.1. No installation or real database needed.

    python test.py
    python generate.py
    python test.py rebuilt

Each test should print

    healthy {'integrity': 'ok', 'jobs': [1, 2]}
    wal-omitted {'integrity': 'ok', 'jobs': [1]}
    PASS: integrity missed committed job 2

A zero exit means both observations match expected.json. Generation creates a new rebuilt directory and refuses to overwrite it. The tests examine disposable copies. Use a fresh extraction to repeat generation.

Job 1 was checkpointed. Job 2 was committed while automatic checkpoints were disabled. While the connection stayed open and writes stopped, we copied just the main file and also took an SQLite online backup. The first copy is internally consistent at an earlier point in time. Closing the last connection before copying could hide the bug by checkpointing.

Try replacing the main-file copy in a scratch version with a second backup to a fresh destination. The omission test should turn red because both files now contain job 2. Keep the original expectations unchanged.

For your own test, record the acknowledged IDs outside SQLite before taking a snapshot. Restore to an isolated directory, run PRAGMA integrity_check and compare SELECT id FROM jobs ORDER BY id with those IDs. Use a supported snapshot method. Copying live sidecars separately can race writes. This demonstration covers one quiet writer and makes no guarantee about live recovery.

The optional [Owlbulb Recovery Test Kit for SQLite](https://recovery-test-kit.owlbulb.com/) adds four cases and command adapters. Everything needed for this exercise is here.

Independent product published by Owlbulb; not affiliated with or endorsed by the SQLite project.
