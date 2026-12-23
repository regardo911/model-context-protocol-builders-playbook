# Contributing

Something fails, or differs from the book? Open an issue with the chapter, the command you ran and what it printed. Take your keys out of the text first.

Sending a change? Run these in the main folder, with the environment from the README switched on:

    python -m pytest tests
    pip install ruff
    ruff check --select E4,E7,E9,F --ignore E741,F841 .

The tests that read a database are skipped until you set `DATABASE_URL` to a PostgreSQL server. Chapter 11 and `templates/my-connector` have their own tests: run `python -m pytest` in those two folders.

Some files appear in several chapter folders, so each folder works on its own. `COPIES` in `tests/test_chapters.py` lists the ones that must stay the same, and a test names a copy that doesn't match. Other files with the same name differ on purpose: each chapter adds to `server.py`, for example.
