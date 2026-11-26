#!/usr/bin/env python3
"""Zero-dependency runner for jobvetta/jobs-search-action."""
import html
import json
import os
import sys
import urllib.parse
import urllib.request


def post_json(url: str, payload: dict) -> None:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "Jobvetta-GitHub-Action/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        r.read()


def main() -> int:
    rapid_key = (os.environ.get("INPUT_RAPIDAPI_KEY") or "").strip()
    jv_key = (os.environ.get("INPUT_JOBVETTA_KEY") or "").strip()
    if not rapid_key and not jv_key:
        print(
            "::error::Provide either `rapidapi-key` (free at https://rapidapi.com/samarora/api/jobvetta-jobs) "
            "or `jobvetta-api-key` (free at https://www.jobvetta.com/dashboard#/api).",
            file=sys.stderr,
        )
        return 1

    q = (os.environ.get("INPUT_QUERY") or "").strip()
    loc = (os.environ.get("INPUT_LOCATION") or "").strip()
    company = (os.environ.get("INPUT_COMPANY") or "").strip()
    remote_only = (os.environ.get("INPUT_REMOTE_ONLY") or "false").strip().lower() in ("1", "true", "yes")
    days = max(1, min(365, int(os.environ.get("INPUT_DAYS") or "1")))
    limit = max(1, min(100, int(os.environ.get("INPUT_LIMIT") or "25")))
    out_file = (os.environ.get("INPUT_OUTPUT_FILE") or "jobs.json").strip()

    params = {"days": str(days), "limit": str(limit)}
    if q:
        params["q"] = q
    if loc:
        params["location"] = loc

    if rapid_key:
        base = "https://jobvetta-jobs.p.rapidapi.com"
        headers = {
            "X-RapidAPI-Key": rapid_key,
            "X-RapidAPI-Host": "jobvetta-jobs.p.rapidapi.com",
            "Accept": "application/json",
            "User-Agent": "Jobvetta-GitHub-Action/1.0",
        }
        if company:
            path = f"/companies/{urllib.parse.quote(company, safe='')}/jobs"
            if remote_only:
                params["remote"] = "1"
        elif remote_only:
            path = "/jobs/remote"
        else:
            path = "/jobs"
    else:
        base = "https://api.jobvetta.com/v1"
        headers = {
            "Authorization": f"Bearer {jv_key}",
            "Accept": "application/json",
            "User-Agent": "Jobvetta-GitHub-Action/1.0",
        }
        if company:
            path = f"/companies/{urllib.parse.quote(company, safe='')}/jobs"
            if remote_only:
                params["remote"] = "1"
        elif remote_only:
            path = "/jobs/remote"
        else:
            path = "/jobs"

    url = f"{base}{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    jobs = payload.get("jobs") or []
    total = int(payload.get("total") or len(jobs))

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            f.write(f"count={len(jobs)}\n")
            f.write(f"total={total}\n")
            f.write(f"json_path={out_file}\n")

    label_parts = [p for p in [q or None, f"at {company}" if company else None, f"in {loc}" if loc else None, "(Remote)" if remote_only else None] if p]
    heading = f"Jobvetta Jobs Alert ({' '.join(label_parts)} — last {days}d)"

    gh_sum = os.environ.get("GITHUB_STEP_SUMMARY")
    if gh_sum:
        lines = [f"### {heading}", f"Returned **{len(jobs)}** postings (out of **{total:,}** total matching active employer openings).", ""]
        if jobs:
            lines.append("| Role | Employer | Location | Work Model | Published Pay |")
            lines.append("| --- | --- | --- | --- | --- |")
            for j in jobs[:25]:
                title_md = f"[{j.get('title', 'Job opening')}]({j.get('url', 'https://www.jobvetta.com')})"
                lines.append(
                    f"| {title_md} | {j.get('company') or '—'} | {j.get('location') or '—'} | "
                    f"{j.get('work_model') or '—'} | {j.get('salary') or '—'} |"
                )
        with open(gh_sum, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    if not jobs:
        print(f"0 matching jobs for {heading}; skipping webhook notifications.")
        return 0

    top_items = jobs[:10]
    slack_url = (os.environ.get("INPUT_SLACK_WEBHOOK") or "").strip()
    if slack_url:
        bullet_lines = [
            f"• <{j.get('url')}|{j.get('title')}> — *{j.get('company') or 'Employer'}* ({j.get('location') or 'Global'})"
            + (f" · `{j['salary']}`" if j.get("salary") else "")
            for j in top_items
        ]
        post_json(slack_url, {"text": f"*{heading}*\n" + "\n".join(bullet_lines)})

    discord_url = (os.environ.get("INPUT_DISCORD_WEBHOOK") or "").strip()
    if discord_url:
        desc = "\n".join(
            f"• [**{j.get('title')}**]({j.get('url')}) — {j.get('company') or 'Employer'} ({j.get('location') or 'Global'})"
            for j in top_items
        )
        post_json(discord_url, {"content": f"**{heading}**\n{desc[:1900]}"})

    tg_token = (os.environ.get("INPUT_TELEGRAM_TOKEN") or "").strip()
    tg_chat = (os.environ.get("INPUT_TELEGRAM_CHAT") or "").strip()
    if tg_token and tg_chat:
        tg_lines = [f"<b>{html.escape(heading)}</b>"] + [
            f"• <a href=\"{html.escape(str(j.get('url') or ''))}\">{html.escape(str(j.get('title') or ''))}</a> — "
            f"{html.escape(str(j.get('company') or ''))} ({html.escape(str(j.get('location') or ''))})"
            for j in top_items
        ]
        post_json(
            f"https://api.telegram.org/bot{tg_token}/sendMessage",
            {"chat_id": tg_chat, "text": "\n".join(tg_lines), "parse_mode": "HTML", "disable_web_page_preview": True},
        )

    print(f"Fetched {len(jobs)} jobs (total matching: {total}) -> saved to {out_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
