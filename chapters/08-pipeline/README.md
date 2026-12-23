# Chapter 8: the signup report

A pipeline that reads the new signups from your database, has Claude write a short report, and posts it to Slack or saves it as a file.

![One run of the pipeline: data_server.py, analysis_server.py and action_server.py in a row, with what can stop the run at each: nobody new, an estimate over MAX_DOLLARS, or an error from Slack. At the end, coordinator.py writes last_run.json.](../../docs/images/pipeline.png)

You need the PostgreSQL container from [Chapter 5's page](../05-workspace-server/README.md#postgresql) and an Anthropic key with credit. Chapter 8 has the costs.

```bash
cd chapters/08-pipeline
docker exec mcp-postgres createdb -U postgres pipeline
docker exec -i mcp-postgres psql -U postgres -d pipeline < customers.sql
cp .env.example .env
```

The third line answers `CREATE TABLE` and `INSERT 0 5`: five made-up signups. Now open `.env` and put in your key. For Slack, fill in your bot token and channel ID, and add the bot to the channel. To get the report as a file, delete those two lines. Then:

```bash
python coordinator.py
```

It ends in `Pipeline complete.`, with the report in `reports/` or in your channel. Do this the day you load the sample: the first run reads the last 24 hours. Run it again, and it says `No new signups. Pipeline complete.` It keeps its place in `last_run.json`. Delete that file to start over.

**See the cost limit work.** Set `MAX_DOLLARS` in `coordinator.py` to `0.01`, delete `last_run.json`, and run it. It says `Pipeline failed: Estimated cost …` and stops at step 2, before Claude is called. Then put `0.10` back.

## Every morning at 8

Type `crontab -e` and add this line, with your own path in both places:

```
0 8 * * * cd /full/path/to/model-context-protocol-builders-playbook/chapters/08-pipeline && /full/path/to/model-context-protocol-builders-playbook/.venv/bin/python coordinator.py >> pipeline.log 2>&1
```

On Windows, Chapter 8 has the Task Scheduler line.

## Your own data

| To change | Edit |
|---|---|
| where the signups come from | the address in `.env`, and the query in `data_server.py` |
| what the report looks at | the instructions for Claude in `analysis_server.py` |
| what your company sells | the `context` text in `coordinator.py` |
