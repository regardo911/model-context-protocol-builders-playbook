# Chapter 10: put the server online

Everything a cloud platform needs to run the Chapter 6 server. `auth.py` checks a token on every call, `Dockerfile` puts the server in a container, and `smoke_test.py` checks it from outside. The two ignore files keep your `.env` out of the container and Git.

![Four checks on every call to your online server: the token (401 Unauthorized if it isn't on your list), the host name (421 Misdirected Request if it isn't yours), the query (one SELECT, 1 to 1,000 rows) and the database (30 seconds, nothing changed). Then the rows go back to Claude.](../../docs/images/request-path.png)

## At home first, in a container

Start PostgreSQL from [Chapter 5's page](../05-workspace-server/README.md#postgresql). Then make a token, and keep it in your password manager:

```bash
cd chapters/10-deploy
export MCP_TOKEN="$(openssl rand -hex 32)"
echo "$MCP_TOKEN"
```

In the same terminal, build the container and start it:

```bash
docker build -t mcp-server .
docker run --rm -p 8080:8080 \
  -e DATABASE_URL="postgresql://postgres:devpass@host.docker.internal/mydb" \
  -e VALID_TOKENS="$MCP_TOKEN" \
  -e PUBLIC_HOST=localhost \
  mcp-server
```

`host.docker.internal` is your own computer, seen from inside the container. Leave this running. In a second terminal, in the main folder, with your own token:

```bash
source .venv/bin/activate
cd chapters/10-deploy
MCP_TOKEN="your-token" python smoke_test.py http://localhost:8080/mcp
```

You see `Smoke test passed: 5 tools OK`. Now run the last line with a wrong token. You get a long traceback here and `401 Unauthorized` in the first terminal.

## Online

Copy the folder out of this repo first: each project gets a Git repository of its own.

**Railway.** Chapter 10 has the clicks. The first deploy fails with `A public server needs VALID_TOKENS and PUBLIC_HOST. Set both, then start again.` That's normal: set both, and `DATABASE_URL`, then deploy again. `PUBLIC_HOST` is the name Railway gives you, without `https://`. The health check path is `/health`.

**Fly.io.** Change `my-mcp-server` in both places in `fly.toml`, then run the commands from Chapter 10. To deploy on every push, put `deploy.yml` into `.github/workflows/` of that project. Chapter 10 says where its token goes.

On both, `DATABASE_URL` has to be a database the cloud can reach, not the one on your laptop. When it's up, use your own address:

```bash
MCP_TOKEN="your-token" python smoke_test.py https://your-project.up.railway.app/mcp
curl https://your-project.up.railway.app/health
```

The health page answers `{"status":"ok","database":"up"}`. `up` means the database answered when the server started.

## In Claude

Open Customize, then Connectors. Click "+ Add", then "Add custom connector", and enter the address that ends in `/mcp`. Set the sign-in method to "API key", paste your token, and send it as "Authorization: Bearer".

Give each paying client a token of their own, with commas between them in `VALID_TOKENS`. When a contract ends, take that one out and deploy again.
