# Setup

1. Install Python 3.11 or later.
2. In this folder, run `python3 -m venv .venv && source .venv/bin/activate`
3. Run `pip install -r requirements.txt`
4. Run `python demo.py`. It needs no keys. You should see steps 1 to 4.
5. Run `cp example.env .env`. Fill in the database address and the Anthropic key.
   The database needs a `customers` table with `name`, `email`, `company`, and `created_at`.
6. Run `python coordinator.py`. It ends with `Pipeline complete.`
7. To run it every morning at 8, open `crontab -e` and add this line with your own path:

       0 8 * * * cd /path/to/this/folder && .venv/bin/python coordinator.py >> pipeline.log 2>&1
