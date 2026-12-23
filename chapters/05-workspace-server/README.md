# Chapter 5: one server for your database, GitHub and Slack

Claude gets five tools from this server, or seven with a Slack token:

| Service | Tools | What it needs |
|---|---|---|
| Your database | `query_database`, `list_tables`, and the `db://schema` resource. They only read | a SQLite file, or PostgreSQL |
| GitHub | `list_recent_prs`, `search_github_code` | nothing for the pull requests of a public repo, a token for the rest |
| | `create_github_issue` writes: it opens an issue | a token with write access to Issues |
| Slack | `read_slack_channel` | a bot token, starting with `xoxb-` |
| | `send_slack_message` writes: it posts a message | the same bot token |

Everything below runs in this folder:

```bash
cd chapters/05-workspace-server
```

## Two sample customers first

```bash
sqlite3 test.db "CREATE TABLE customers(id INTEGER PRIMARY KEY, name TEXT, email TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP); INSERT INTO customers(name, email) VALUES ('Ada','ada@initech.com'),('Bo','bo@gmail.com');"
npx @modelcontextprotocol/inspector --cli python server.py --method tools/call --tool-name list_tables
npx @modelcontextprotocol/inspector --cli python server.py --method tools/call --tool-name query_database --tool-arg sql="SELECT * FROM customers"
```

You see `customers: 2 rows`, and then the rows. A Mac has `sqlite3` already. On Windows, `winget install SQLite.SQLite` gets it.

## Your own SQLite file

```bash
npx @modelcontextprotocol/inspector --cli python server.py -e SQLITE_PATH="/full/path/to/your.db" --method tools/call --tool-name list_tables
```

You see one line for each table. A long error with `unable to open database file` means the path is wrong. To ask in SQL, put the same `-e SQLITE_PATH=…` into the `query_database` line above, straight after `server.py`, and name a table of yours. The file is opened read-only, so a query can't change it.

## GitHub and Slack

```bash
npx @modelcontextprotocol/inspector --cli python server.py --method tools/call --tool-name list_recent_prs --tool-arg repo=modelcontextprotocol/python-sdk
```

That's a public repo, so you get its open pull requests without a token. For a private one, make a fine-grained token that can read it, type `export GITHUB_TOKEN="your-token"`, and add `-e GITHUB_TOKEN="$GITHUB_TOKEN"` after `server.py`. Slack works the same way, with `SLACK_BOT_TOKEN`, once the bot is in the channel. (Chapter 5 shows where you make both.) The Inspector doesn't pass your variables on, so each one needs its own `-e`.

## PostgreSQL

Docker Desktop runs it:

```bash
docker run --name mcp-postgres -e POSTGRES_PASSWORD=devpass -e POSTGRES_DB=mydb \
  -p 5432:5432 -d postgres:17
```

Give it ten seconds to start, then:

```bash
docker exec mcp-postgres psql -U postgres -d mydb -c "CREATE TABLE customers(id SERIAL PRIMARY KEY, \
  name TEXT, email TEXT, created_at TIMESTAMPTZ DEFAULT now()); \
  INSERT INTO customers(name, email) VALUES ('Ada','ada@initech.com'),('Bo','bo@gmail.com');"
```

In `server.py`, replace the `db_tools_sqlite` import and the `db =` line with these two:

```python
from db_tools import Database, register_db_tools

db = Database(os.environ.get("DATABASE_URL", "postgresql://localhost/mydb"))
```

```bash
npx @modelcontextprotocol/inspector --cli python server.py -e DATABASE_URL="postgresql://postgres:devpass@localhost/mydb" --method tools/call --tool-name list_tables
```

`customers: 2 rows` again. After you restart the computer, `docker start mcp-postgres` brings the database back.

Never point a new tool at a real database first. For a real one, make a user that can only read, and put that user in `DATABASE_URL`. Type this at the database's own prompt (for the container, `docker exec -it mcp-postgres psql -U postgres -d mydb`):

```sql
CREATE USER mcp_reader WITH PASSWORD 'pick-your-own';
GRANT SELECT ON ALL TABLES IN SCHEMA public TO mcp_reader;
```

## In Claude Desktop

[Chapter 4's page](../04-first-server/README.md) says where the config file is.

```json
{
  "mcpServers": {
    "workspace": {
      "command": "/full/path/to/model-context-protocol-builders-playbook/.venv/bin/python",
      "args": ["/full/path/to/model-context-protocol-builders-playbook/chapters/05-workspace-server/server.py"],
      "env": {
        "SQLITE_PATH": "/full/path/to/your.db",
        "GITHUB_TOKEN": "github_pat_your_token_here",
        "SLACK_BOT_TOKEN": "xoxb-your-token-here"
      }
    }
  }
}
```

On PostgreSQL, `DATABASE_URL` and its address replace the `SQLITE_PATH` line. Cut the lines you don't use, and leave no comma after the last one. Quit Claude Desktop, open it again, and ask: "List the tables in my database."

Rather keep the keys in a file? Copy `.env.example` to `.env`, fill it in, and delete the lines you don't use: GitHub refuses every call that has a made-up token. On SQLite, add `SQLITE_PATH=/full/path/to/your.db`. Then put this at the top of `server.py`:

```python
from dotenv import load_dotenv
load_dotenv()
```

## Add a service of your own

One file for each service. Copy `github_tools.py`, rename it, change the calls, and register it in `server.py` like the other three.
