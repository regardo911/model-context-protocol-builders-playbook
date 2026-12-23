# Daily signup report

This program reads the new signups from your customer database, asks Claude what stands out, and posts the report to Slack. No Slack? It saves the report in the `reports` folder.

## What you need

- Python 3.11 or later (if `python3` is older, type `python3.13` in step 2 of the setup)
- A PostgreSQL database with a `customers` table: `name`, `email`, `company`, `created_at`
- An Anthropic API key with credit, from platform.claude.com
- For Slack, a bot token and a channel ID

## Install

Follow [SETUP.md](SETUP.md). Its step 4 runs a demo on sample data, so you see a report before you fill in a key.

## Settings

Copy `example.env` to `.env` and fill it in.

| Name | What it is |
|---|---|
| `DATABASE_URL` | The address of your database. It starts with `postgresql://` |
| `ANTHROPIC_API_KEY` | Your Anthropic key |
| `SLACK_BOT_TOKEN`, `SLACK_CHANNEL_ID` | Where the report goes. Leave both out to save it to a file |

Two settings are in `coordinator.py`. A run stops before it calls Claude if the estimated cost is over `MAX_DOLLARS`. The `context` text tells Claude what your company sells, so put your own there.

## Use it

    python coordinator.py

The first run reads the signups of the last 24 hours. Later runs carry on from the last report. A good run ends with `Pipeline complete.` If nobody new signed up, you see `No new signups. Pipeline complete.` A run that fails ends with `Pipeline failed:`. The reason is on that line or above it. Fix that and run it again: a signup counts as reported only after the report is delivered.
