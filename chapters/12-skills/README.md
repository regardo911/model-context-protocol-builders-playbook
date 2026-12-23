# Chapter 12: a skill that your server hands to Claude

A skill is a text file that tells Claude how to do a job. This one says how to write the weekly signup report. Four files go over your Chapter 11 server.

Start in the main folder. No folder of your own yet? Make one first: `cp -R chapters/11-secure-and-test ~/my-server`. Then:

```bash
cp -R chapters/12-skills/{Dockerfile,requirements.txt,server.py,skills} ~/my-server/
cd ~/my-server
npx @modelcontextprotocol/inspector --cli python server.py --method skills/list
```

`skill://weekly-report/SKILL.md` is in the answer. If your folder has an environment of its own, run `pip install -r requirements.txt` in it before the last line: skills need one more package. On Windows, copy the three files and the `skills` folder by hand.

If you changed `server.py` yourself, make the edits by hand: two imports and the `extensions` line in `server.py`, the first line of `requirements.txt`, and one `COPY` line in the `Dockerfile`.

The skill reads a PostgreSQL table called `customers` with a `created_at` column. For a job of your own, add a folder with a `SKILL.md` under `skills/`, and it's in the list the next time the server starts. Deploy again, and everyone connected to that server gets it.
