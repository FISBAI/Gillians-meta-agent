# Eugene’s Meta Agent — Cloud Memory Layer

This cloud layer adds persistent ad memory to **Eugene’s Meta Agent** on the attached cloud computer at `/home/ubuntu/eugenes-meta-agent`.

The memory is stored in `data/meta_agent_memory.sqlite` and is split into three memory spaces: **B2B**, **B2C**, and **Global**. **B2B** is for **Van Studios** performance learning. **B2C** is for **Funnel Junkies** performance learning. **Global** is only for shared operating principles and must not mix account-specific results.

## What it remembers

| Memory Area | Purpose |
|---|---|
| `ad_assets` | Ads the agent creates or sees in Meta, including angle, copy, creative concept, CTA, and landing page. |
| `performance_snapshots` | Weekly ad-level Meta performance data. |
| `learning_notes` | Lessons learned from winners, fatigue, waste, conversion bottlenecks, and tracking warnings. |
| `recommendations` | Optimization tasks generated from evidence. |
| `weekly_runs` | Automation run history, status, warnings, and report file paths. |

## Weekly learning job

The script `run_weekly_learning.sh` runs `scripts/weekly_ad_learning.py`. It expects private credentials in `secrets.conf` and account IDs in `config/accounts.json`.

To finish live Meta connection, copy `config/accounts.example.json` to `config/accounts.json`, add the real Meta ad account IDs, and add `META_ACCESS_TOKEN` to `secrets.conf`. The scheduled cron is safe to run before this is complete; it records a warning instead of failing silently.

## Memory separation rule

The agent must store account-specific performance lessons in the correct memory space only. B2B lessons from Van Studios must never be merged into Funnel Junkies B2C performance memory, and B2C lessons must never be merged into Van Studios B2B memory.
