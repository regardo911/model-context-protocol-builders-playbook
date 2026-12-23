# starts the programs of each chapter the way its README does, then checks what they answer.
# needs no key and no internet. the tests that read a database are skipped until DATABASE_URL is set to a
# PostgreSQL server. they make their own database on it, companion_repo_test, and drop it at the end.
import asyncio
import json
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from contextlib import closing
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import asyncpg
import pytest

from mcp import Client, StdioServerParameters
from mcp.types import ElicitResult

CHAPTERS = Path(__file__).parent.parent / "chapters"
FIRST = CHAPTERS / "04-first-server"
WORKSPACE = CHAPTERS / "05-workspace-server"
PRODUCTION = CHAPTERS / "06-production-server"
CLIENT = CHAPTERS / "07-custom-client"
PIPELINE = CHAPTERS / "08-pipeline"
PACKAGE = CHAPTERS / "09-freelancer-toolkit" / "client-package"
BUNDLE = CHAPTERS / "09-freelancer-toolkit" / "client-database"
DEPLOY = CHAPTERS / "10-deploy"
SECURE = CHAPTERS / "11-secure-and-test"
SKILLS = CHAPTERS / "12-skills"

NO_DATABASE = "postgresql://localhost:1/none"

# the book prints these once and uses them again later. fix one copy, then fix the others
COPIES = [
    (PRODUCTION, [BUNDLE], "db_tools.py tooling.py"),
    (PRODUCTION, [DEPLOY, SECURE], "db_tools.py github_tools.py slack_tools.py tooling.py"),
    (DEPLOY, [SECURE], "auth.py requirements.txt Dockerfile .dockerignore .gitignore"),
    (PIPELINE, [PACKAGE], "action_server.py analysis_server.py coordinator.py data_server.py"),
]


def program(folder: Path, name: str = "server.py", **env: str) -> StdioServerParameters:
    return StdioServerParameters(command=sys.executable, args=[name], cwd=folder, env=env)


def clean_env(**extra: str) -> dict[str, str]:
    """your shell without your keys, so a test can't spend your money or post to your slack"""
    private = ("ANTHROPIC", "OPENAI", "SLACK", "GITHUB", "DATABASE_URL", "VALID_TOKENS", "PUBLIC_HOST", "MCP_")
    return {k: v for k, v in os.environ.items() if not k.startswith(private)} | extra


def run(folder: Path, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args], cwd=folder, env=clean_env(**env), capture_output=True, text=True, timeout=120
    )


def copy(folder: Path, target: Path) -> Path:
    """work on a copy, without the .env you may have filled in"""
    return shutil.copytree(folder, target, ignore=shutil.ignore_patterns(".env", "last_run.json", "reports"))


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(scope="module")
def database():
    address = os.environ.get("DATABASE_URL")
    if not address:
        pytest.skip("set DATABASE_URL to a PostgreSQL server")
    mine = urlsplit(address)._replace(path="/companion_repo_test").geturl()

    async def execute(url: str, *statements: str) -> None:
        conn = await asyncpg.connect(url)
        try:
            for statement in statements:
                await conn.execute(statement)
        finally:
            await conn.close()

    drop = "DROP DATABASE IF EXISTS companion_repo_test WITH (FORCE)"
    asyncio.run(execute(address, drop, "CREATE DATABASE companion_repo_test"))
    asyncio.run(execute(mine, (PIPELINE / "customers.sql").read_text()))
    yield mine
    asyncio.run(execute(address, drop))


@pytest.fixture
def claude_stand_in():
    """answers like the claude api, always with the same text. it checks the wiring, not the analysis"""

    class Reply(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers["content-length"]))
            message = {
                "id": "msg_1", "type": "message", "role": "assistant", "model": "stand-in",
                "content": [{"type": "text", "text": "Three signups use a company address."}],
                "stop_reason": "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": 1, "output_tokens": 1},
            }  # fmt: skip
            body = json.dumps(message).encode()
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    web = HTTPServer(("127.0.0.1", 0), Reply)
    threading.Thread(target=web.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{web.server_port}"
    web.shutdown()


def test_copied_files_match():
    different = [
        f"{folder.relative_to(CHAPTERS)}/{name}"
        for source, folders, names in COPIES
        for folder in folders
        for name in names.split()
        if (folder / name).read_bytes() != (source / name).read_bytes()
    ]
    assert different == []


@pytest.mark.anyio
async def test_ch04_has_two_tools_and_a_resource():
    async with Client(program(FIRST)) as client:
        assert [tool.name for tool in (await client.list_tools()).tools] == ["get_weather", "get_forecast"]
        assert "Tokyo" in (await client.read_resource("weather://cities")).contents[0].text


@pytest.mark.anyio
async def test_ch05_reads_the_sqlite_file_you_name(tmp_path):
    path = tmp_path / "shop.db"
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE orders (id INTEGER)")
        db.executemany("INSERT INTO orders VALUES (?)", [(1,), (2,), (3,)])
        db.commit()
    async with Client(program(WORKSPACE, SQLITE_PATH=str(path))) as client:
        assert (await client.call_tool("list_tables")).content[0].text == "orders: 3 rows"
        refused = await client.call_tool("query_database", {"sql": "DELETE FROM orders"})
    assert refused.is_error
    assert "Only SELECT queries are allowed." in refused.content[0].text


@pytest.mark.anyio
async def test_ch06_refuses_drop_table_and_logs_it(tmp_path):
    log = tmp_path / "server.log"
    async with Client(program(PRODUCTION, DATABASE_URL=NO_DATABASE, LOG_FILE=str(log))) as client:
        refused = await client.call_tool("query_database", {"query": {"sql": "DROP TABLE customers"}})
    assert refused.is_error
    assert "Only SELECT queries are allowed" in refused.content[0].text
    assert "rejected arguments: ['query.sql']" in log.read_text()


@pytest.mark.anyio
@pytest.mark.parametrize("action, content, left", [("accept", {"yes": True}, 1), ("decline", None, 2)])
async def test_ch06_deletes_only_after_a_yes(action, content, left):
    async def answer(context, params):
        return ElicitResult(action=action, content=content)

    async with Client(program(PRODUCTION, "ask_first.py"), elicitation_callback=answer) as client:
        await client.call_tool("delete_customer", {"customer_id": 1})
        assert (await client.call_tool("count_customers")).structured_content == {"result": left}


def test_ch07_client_lists_the_tables(database, tmp_path):
    folder = copy(CLIENT, tmp_path / "custom-client")  # the server writes its log where the client runs
    done = run(folder, "client.py", MCP_SERVER=str(PRODUCTION / "server.py"), DATABASE_URL=database)
    assert "customers: 5 rows" in done.stdout, done.stderr


def test_ch08_second_run_finds_nothing_new(database, claude_stand_in, tmp_path):
    folder = copy(PIPELINE, tmp_path / "pipeline")
    env = {"DATABASE_URL": database, "ANTHROPIC_API_KEY": "stand-in", "ANTHROPIC_BASE_URL": claude_stand_in}
    first = run(folder, "coordinator.py", **env)
    assert "Got 5 records" in first.stdout, first.stderr
    assert len(list((folder / "reports").glob("signups-*.md"))) == 1
    second = run(folder, "coordinator.py", **env)
    assert "No new signups. Pipeline complete." in second.stdout, second.stderr


def test_ch09_demo_runs_without_a_key(tmp_path):
    folder = copy(PACKAGE, tmp_path / "client-package")
    done = run(folder, "demo.py")
    assert "1. Data server returned 3 customers" in done.stdout, done.stderr
    assert "4. Action server: Analysis saved to" in done.stdout
    assert len(list((folder / "reports").glob("signups-*.md"))) == 1


def test_ch10_wont_go_public_without_a_token():
    done = run(DEPLOY, "server.py", MCP_TRANSPORT="http", HOST="0.0.0.0", LOG_FILE="")
    assert done.returncode == 1
    assert "A public server needs VALID_TOKENS and PUBLIC_HOST." in done.stderr


@pytest.mark.parametrize("folder, tools", [(DEPLOY, 5), (SECURE, 7)], ids=["ch10", "ch11"])
def test_smoke_test_needs_the_right_token(database, folder, tools):
    with closing(socket.socket()) as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = {"MCP_TRANSPORT": "http", "PORT": str(port), "VALID_TOKENS": "good", "DATABASE_URL": database, "LOG_FILE": ""}
    server = subprocess.Popen([sys.executable, "server.py"], cwd=folder, env=clean_env(**env))
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=1).close()
                break
            except (urllib.error.URLError, OSError):
                time.sleep(0.2)
        address = f"http://127.0.0.1:{port}/mcp"
        assert f"Smoke test passed: {tools} tools OK" in run(folder, "smoke_test.py", address, MCP_TOKEN="good").stdout
        assert run(folder, "smoke_test.py", address, MCP_TOKEN="wrong").returncode != 0
    finally:
        server.terminate()
        server.wait(timeout=20)


@pytest.mark.anyio
async def test_ch12_serves_the_skill(tmp_path):
    folder = copy(SECURE, tmp_path / "server")
    shutil.copytree(SKILLS, folder, dirs_exist_ok=True)
    async with Client(program(folder, DATABASE_URL=NO_DATABASE, LOG_FILE="")) as client:
        assert len((await client.list_tools()).tools) == 7
        skill = await client.read_resource("skill://weekly-report/SKILL.md")
    assert "Write the weekly signup report." in skill.contents[0].text
