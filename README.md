# Jobvetta Live Employer Jobs Search & Alerts — GitHub Action

Search **6.5M+ active job openings** across **238,000+ official company career portals** in **242 countries** in ~0.3 seconds — and send daily job alerts or B2B company hiring signals straight to **Slack, Discord, Telegram, GitHub Step Summaries, or JSON artifacts** for **$0 hosting cost**.

Zero browser scraping, zero residential proxies, and zero broken selectors.

---

## 60-Second Setup (100% Free)

1. **Get your free API key (`25 requests/day`, `$0/mo`):**
   - **Option A (Recommended — RapidAPI):** Subscribe to the free **`BASIC ($0/mo)`** plan on [**Jobvetta Jobs on RapidAPI**](https://rapidapi.com/samarora/api/jobvetta-jobs) and copy your `X-RapidAPI-Key` into your repo's *Settings → Secrets and variables → Actions* as **`RAPIDAPI_KEY`**.
   - **Option B (Direct):** Grab a free Bearer key at [jobvetta.com/dashboard#/api](https://www.jobvetta.com/dashboard#/api) as `JOBVETTA_API_KEY`.
2. **Add `.github/workflows/job-alerts.yml` to any repository:**

```yaml
name: Daily Employer Job Alerts

on:
  schedule:
    - cron: "0 13 * * *" # Every morning at 09:00 EDT / 13:00 UTC
  workflow_dispatch:

jobs:
  alerts:
    runs-on: ubuntu-latest
    steps:
      - name: Fetch fresh 24h employer jobs & notify Discord / Slack
        uses: jobvetta/jobs-search-action@v1
        with:
          rapidapi-key: ${{ secrets.RAPIDAPI_KEY }}
          query: "machine learning engineer"
          location: "United States"
          days: "1"
          limit: "25"
          discord-webhook-url: ${{ secrets.DISCORD_WEBHOOK_URL }} # optional
```

Every run automatically renders a formatted **Markdown table of live jobs** on your GitHub Actions **Summary** tab and writes `jobs.json` (`outputs.json-path`) for downstream steps.

---

## Copy-Paste Workflow Presets

### 1. Verified Remote Tech Jobs → Telegram Bot
```yaml
- uses: jobvetta/jobs-search-action@v1
  with:
    rapidapi-key: ${{ secrets.RAPIDAPI_KEY }}
    query: "backend engineer"
    remote-only: "true"
    days: "1"
    telegram-bot-token: ${{ secrets.TELEGRAM_BOT_TOKEN }}
    telegram-chat-id: ${{ secrets.TELEGRAM_CHAT_ID }}
```

### 2. B2B Competitor / Target Account Hiring Signals → Slack
```yaml
- uses: jobvetta/jobs-search-action@v1
  with:
    rapidapi-key: ${{ secrets.RAPIDAPI_KEY }}
    company: "Datadog"
    query: "account executive"
    days: "7"
    slack-webhook-url: ${{ secrets.SLACK_WEBHOOK_URL }}
```

---

## Inputs

| Input | Required | Default | Description |
| --- | :---: | --- | --- |
| `rapidapi-key` | *One key required* | `""` | Free RapidAPI key from [RapidAPI Hub](https://rapidapi.com/samarora/api/jobvetta-jobs) |
| `jobvetta-api-key` | *One key required* | `""` | Direct Jobvetta key (`jvk_...`) from [jobvetta.com](https://www.jobvetta.com/dashboard#/api) |
| `query` | No | `"software engineer"` | Role, skill, or keyword |
| `location` | No | `"United States"` | City, state, or country (`New York`, `London, UK`, `Canada`, `Bengaluru`) |
| `company` | No | `""` | Filter to one of 238,000+ employers (`Cisco Systems`, `Oracle`, `Datadog`) |
| `remote-only` | No | `"false"` | Set `"true"` for verified Remote openings only |
| `days` | No | `"1"` | Posted within last `1–365` days |
| `limit` | No | `"25"` | Max jobs returned (`1–100`) |
| `slack-webhook-url` | No | `""` | Slack Incoming Webhook URL |
| `discord-webhook-url` | No | `""` | Discord Webhook URL |
| `telegram-bot-token` | No | `""` | Telegram Bot Token |
| `telegram-chat-id` | No | `""` | Telegram Chat ID |
| `output-file` | No | `"jobs.json"` | Output JSON file path |

## Outputs

- `count`: Number of jobs returned in this run
- `total`: Total matching active jobs in the Jobvetta index
- `json-path`: Path to the saved JSON array (`jobs.json`)

## Links

- **1-Click Starter Template Repo:** [github.com/jobvetta/daily-job-alerts](https://github.com/jobvetta/daily-job-alerts)
- **RapidAPI Hub (`BASIC $0/mo`):** [rapidapi.com/samarora/api/jobvetta-jobs](https://rapidapi.com/samarora/api/jobvetta-jobs)
- **REST & Hosted MCP Docs:** [jobvetta.com/docs](https://www.jobvetta.com/docs)
