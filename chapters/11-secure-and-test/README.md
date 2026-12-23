# Chapter 11: tests, a file tool and a log check

The Chapter 10 server with a `tests` folder, two more tools and a log check. `file_tools.py` reads files, but only from the folders you allow, and lists which settings are present. `monitor.py` counts the errors in a log file.

```bash
cd chapters/11-secure-and-test
python -m pytest -q tests/test_db_tools.py tests/test_auth.py
```

`6 passed`, with no database. The seventh test starts the whole server, so give it a test database with at least one table, like the one from [Chapter 5's page](../05-workspace-server/README.md#postgresql). Never a real one.

```bash
DATABASE_URL="postgresql://postgres:devpass@localhost/mydb" python -m pytest -q
```

Now it's `7 passed`. To see a test fail, take `, **auth_options(["good"], "http://127.0.0.1:8080")` out of `tests/test_auth.py` and run the first `pytest` line again. Three tests fail, because the server now lets everybody in. Put it back.

Then try the file tool, a wrong database address and the log check:

```bash
npx @modelcontextprotocol/inspector --cli python server.py -e ALLOWED_DIRS="$PWD" --method tools/call --tool-name read_text_file --tool-arg path=/etc/passwd
npx @modelcontextprotocol/inspector --cli python server.py -e ALLOWED_DIRS="$PWD" --method tools/call --tool-name read_text_file --tool-arg path="$PWD/requirements.txt"
npx @modelcontextprotocol/inspector --cli python server.py -e DATABASE_URL="postgresql://localhost:1/wrong" --method tools/call --tool-name list_tables
python monitor.py mcp_server.log 60
```

| Command | What comes back |
|---|---|
| a file outside the folder | `Access denied: that path is outside the allowed folders.` |
| a file inside it | the text of `requirements.txt` |
| a wrong database address | `The database is not available.` and `"isError": true` |
| the log check | `2 errors`, one for each failed call in the last hour |

The WARNING lines above the answers are fine: most settings aren't set here. `monitor.py` counts error lines, and one unplanned failure writes two.

For each tool you add, copy a test in `tests/test_db_tools.py` and change it. The smoke test now calls three tools: build the container from this folder, as on [Chapter 10's page](../10-deploy/README.md), and it ends in `Smoke test passed: 7 tools OK`, or 9 with Slack. `fly.toml` and `deploy.yml` are in Chapter 10's folder.
