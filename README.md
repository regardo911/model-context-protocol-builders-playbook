# Model Context Protocol: The Builder's Playbook

**Build your own MCP servers. Copy the Python code from here: a first server, one that reads your database and GitHub, a pipeline that writes a signup report every morning, and the files for a paying client.**

Companion to the book, from [youcanbuildthings.com](https://youcanbuildthings.com).

An *MCP server* is a small program that gives an AI app like Claude a set of *tools*, such as "list the tables in my database". Claude picks the tool, and your server does the work (Chapter 2 explains both). There is one folder for each chapter from 4 to 12. Set it up once, then pick your starting point.

> Educational material, not business, legal, financial or security advice. [Read the disclaimer](DISCLAIMER.md).

![What the repo holds. Three steps: set it up once, open a chapter folder, point it at your own data. Next to them, terminal lines from the book. Below, every folder by chapter, from the first server to the files for a paying client.](docs/images/hero.png)

## Start here

### Set it up once

1. Click the green **Code** button, then **Download ZIP**, and unzip it. With git: `git clone https://github.com/regardo911/model-context-protocol-builders-playbook.git`
2. You need Python 3.11 or later and Node.js. Chapter 3 installs both. Open a terminal in the unzipped folder (type `cd` and a space, drag the folder onto the terminal window, press Enter) and run these three lines:

   ```bash
   python3.13 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

   Plain `python3` works too, if `python3 --version` says 3.11 or later. On Windows, in Command Prompt:

   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

This one environment runs every folder here. In a new terminal, run the activate line again, in the main folder. The chapter pages start there too. `cd ../..` takes you back from a chapter folder, and `cd ../../..` from a folder inside one.

### I'm on Chapter 4, or new to MCP

Ask the first server for the weather. It needs no key and no Claude app.

```bash
npx @modelcontextprotocol/inspector --cli python chapters/04-first-server/server.py --method tools/call --tool-name get_weather --tool-arg city=Lisbon
```

The first time, `npx` asks to download the Inspector, the test tool from Chapter 3. Type `y`. The answer is JSON, and the `"text"` line has the weather. Put in your own city. Then [Chapter 4's page](chapters/04-first-server/README.md) connects the server to Claude.

### I want Claude to read my own database

Any SQLite file works. Put its full path between the quotes:

```bash
npx @modelcontextprotocol/inspector --cli python chapters/05-workspace-server/server.py -e SQLITE_PATH="/full/path/to/your.db" --method tools/call --tool-name list_tables
```

You see each table with its number of rows. Then [Chapter 5's page](chapters/05-workspace-server/README.md) connects it to Claude Desktop, and covers PostgreSQL.

### I have a meeting with a paying client

```bash
python chapters/09-freelancer-toolkit/client-package/demo.py
```

It shows the signup pipeline in four steps on three sample customers, and saves a report. It needs no key and no database. Then [Chapter 9's page](chapters/09-freelancer-toolkit/README.md) has the scope document and the files to hand over.

### I finished the book and just want the files

They're in the table below.

## Where each file goes

| Folder here | Copy | To |
|---|---|---|
| `chapters/04-first-server` | `server.py` | your `first-server` folder |
| `chapters/05-workspace-server` | `server.py`, `github_tools.py`, `slack_tools.py` and `db_tools_sqlite.py` (for PostgreSQL, `db_tools.py` and [two changed lines](chapters/05-workspace-server/README.md#postgresql)) | your `workspace-server` folder |
| `chapters/06-production-server` | the whole folder | over your copy of the Chapter 5 folder, `production-server` |
| `chapters/07-custom-client` | the `.py` files | your `custom-client` folder |
| | `.mcp.json.example` | your project folder, renamed `.mcp.json`, for VS Code and Claude Code |
| `chapters/08-pipeline` | the whole folder | your `pipeline` folder, with `.env.example` renamed `.env` |
| `chapters/09-freelancer-toolkit` | `client-package/` | a folder for each paying client |
| | `client-database/` | one `.mcpb` file, for a client without a terminal |
| | `example-weather-mcp/` | PyPI, under a name of your own |
| | `scope-document.md` | your own documents, one for each job |
| `chapters/10-deploy` | the whole folder | over the Chapter 6 files. Railway, Fly.io or a container then runs it |
| | `deploy.yml` | `.github/workflows/` in your own project, for Fly.io |
| `chapters/11-secure-and-test` | the whole folder | over the Chapter 10 files |
| `chapters/12-skills` | `server.py`, `Dockerfile`, `requirements.txt`, `skills/` | over the Chapter 11 files |
| `templates/my-connector` (Appendix D) | the whole folder | a new folder for each service you connect |

If you changed a file yourself, compare before you copy over it. A Mac hides names that start with a dot: press Cmd+Shift+. in Finder to see them.

## Chapter map

| Chapter | What you build | What you run | It worked when |
|---|---|---|---|
| [4](chapters/04-first-server/README.md) | a weather server | the `get_weather` command above | you see the weather in your city |
| [5](chapters/05-workspace-server/README.md) | one server for your database, GitHub and Slack | the `list_tables` command above | you see your own tables |
| [6](chapters/06-production-server/README.md) | the same server with checks, limits, a log and a health page | `MCP_TRANSPORT=http python server.py` | the health page says `"database":"up"` |
| [7](chapters/07-custom-client/README.md) | your own client program, for Claude, OpenAI or a local model | `python client.py` | it lists the tools and your tables |
| [8](chapters/08-pipeline/README.md) | three servers and the program that runs them in order | `python coordinator.py` | the last line has `Pipeline complete.` |
| [9](chapters/09-freelancer-toolkit/README.md) | the files for a paying client | the `demo.py` command above | four steps, and the path of your report |
| [10](chapters/10-deploy/README.md) | the server in a container, then online | `docker run`, then `smoke_test.py` | `Smoke test passed: 5 tools OK`, or 7 with Slack |
| [11](chapters/11-secure-and-test/README.md) | tests, a file tool and a log check | `python -m pytest -q` | `7 passed`, or `6 passed, 1 skipped` without `DATABASE_URL` |
| [12](chapters/12-skills/README.md) | a skill that your server hands to Claude | the `skills/list` command on the page | `weekly-report` is in the list |

Chapters 1 and 2 are reading. Chapter 3 installs your tools.

## How it fits together

One server grows through the book, from Chapter 5 on, so copy the folder of the last chapter you finished. For Chapter 12, copy 11 first, then 12 over it.

![Five folders in a row, joined by arrows: 05 workspace-server, 06 production-server, 10 deploy, 11 secure-and-test and 12 skills, each with what it adds. Below, the other programs, three of them with the Chapter 9 folder made from each.](docs/images/folders.png)

## What it needs

- Python 3.11 or later (the book uses 3.13), and Node.js 22.23.4 or later, an even-numbered version, for the Inspector
- Docker Desktop, for PostgreSQL from Chapter 5 on and the container in Chapter 10
- `uv` (Chapter 3), for one step each in Chapters 6 and 9
- An Anthropic key with credit for Chapters 7 and 8, or an OpenAI key or Ollama for Chapter 7
- A GitHub token and a Slack bot token, only if you use those tools (Chapter 5)

The versions in `requirements.txt` are the ones these files were run with.

On Windows, in Command Prompt, write `set NAME=value` for `export NAME="value"`, `%NAME%` for `$NAME` and `%CD%` for `$PWD`. When a command starts with `NAME=value`, put that on its own `set` line first. When a line ends in `\`, type the next one on the same line. For a value in `'…'`, use `"…"` around it and `\"` inside.

## License

[MIT](LICENSE), © youcanbuildthings.com. Something broken? [CONTRIBUTING.md](CONTRIBUTING.md) says what to send.

Educational material only: try it on test data before you connect a real account.
