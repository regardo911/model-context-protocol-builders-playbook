# my-connector

An MCP server for one outside service, with three tools to fill in: `get_items`, `create_item` and `get_status`.

1. Copy this folder and give the copy your own name. Change `my-connector` in `server.py` to match.
2. In the copy, make an environment and install the packages:

       python3.13 -m venv .venv
       source .venv/bin/activate
       pip install -r requirements.txt pytest==9.2.0

3. In `server.py`, replace each `Not built yet` with a call to your service. Read its key with `os.environ["API_KEY"]`.
4. Try one tool:

       npx @modelcontextprotocol/inspector --cli python server.py -e API_KEY="your-key" \
         --method tools/call --tool-name get_status

5. Run `python -m pytest -q`. The test for each tool you built fails, because it still expects `Not built yet`. Write in the answer you expect now.

Some clients want a container. After the first line, put your key in `.env`. Then build the image and ask it for its tools:

    cp .env.example .env
    docker build -t my-connector .
    npx @modelcontextprotocol/inspector --cli docker run -i --rm --env-file .env my-connector --method tools/list

Before the server goes online, bring in `auth.py` and the startup lines from Chapter 10's `server.py`.
