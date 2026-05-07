# Eugene's Meta Agent

**Eugene's Meta Agent** is a public collection of reusable AI-agent skills for Meta ads, funnel optimisation, direct-response creative, VanX/GHL operations, reporting, content scheduling, and performance marketing workflows.

This repository is designed to help friends, collaborators, and operators understand how to structure a practical AI-powered marketing agent that focuses on **qualified leads, profitable sales, funnel conversion, creative testing, and disciplined execution** rather than vanity metrics.

## What is included

The repository currently includes **31 skills**. Each skill lives in its own folder under [`skills/`](skills/) and includes a `SKILL.md` file with the operating instructions for that workflow.

| Skill | Purpose |
|---|---|
| [`ad-copywriter`](skills/ad-copywriter/SKILL.md) | Write primary text, headlines, descriptions, retargeting copy, and conversion-focused variations. Use when creating new ads, refreshing copy, or ensuring message match across the funnel. |
| [`automated-video-editor`](skills/automated-video-editor/SKILL.md) | Automated short-form video editing and cloud content pipeline workflow. Use when ingesting Dropbox uploads, editing Reels/TikToks/Shorts, merging multiple clips into one video, adding captions/B-roll/music/audio cleanup, queueing staggered  |
| [`canva-mcp`](skills/canva-mcp/SKILL.md) | Guide for using the Canva MCP server integration. Use when creating, importing, exporting, or managing designs in the user's Canva account via MCP. Covers recommended workflows, import limits, template constraints, available tools, and crit |
| [`challenge-campaign-operator`](skills/challenge-campaign-operator/SKILL.md) | End-to-end Meta Ads campaign operator for Funnel Junkies 3-Day Challenge events. Use when planning, launching, reviewing, or optimising paid ad campaigns for any Funnel Junkies challenge (B2B or B2C). Covers campaign architecture, creative  |
| [`creative-strategist`](skills/creative-strategist/SKILL.md) | Turn campaign goals into image concepts, ad angles, and creative test matrices. Create briefs for image generation. Use when new ad creatives are needed, fatigue is detected, or testing new angles. |
| [`daily-growth-operator`](skills/daily-growth-operator/SKILL.md) | Run the daily review workflow, keep a prioritized improvement queue, and monitor unresolved issues. Use when executing daily marketing operations and task management. |
| [`funnel-junkies-video-publisher`](skills/funnel-junkies-video-publisher/SKILL.md) | Funnel Junkies short-form video editing, captioning, approval, and VanX/GHL Social Planner publishing workflow. Use for: processing raw phone or mic-recorded videos into captioned Reels, preserving original mic audio, preparing approval pac |
| [`funnel-message-match-auditor`](skills/funnel-message-match-auditor/SKILL.md) | Compare ad copy, landing page headline, form, thank-you page, and sales script to flag disconnects that hurt conversion quality. Use when diagnosing low conversion rates or poor lead quality. |
| [`ghl-funnel-inspector`](skills/ghl-funnel-inspector/SKILL.md) | Connect to GoHighLevel, inspect funnels, pages, forms, workflows, and conversion data. Map ads to pages and pages to outcomes. Use when diagnosing funnel performance or setting up tracking. |
| [`gws-best-practices`](skills/gws-best-practices/SKILL.md) | Best practices for using the gws CLI with supported Google Workspace services (Drive, Docs, Sheets, Slides). Use when performing any operation with the gws CLI. |
| [`landing-page-cro-analyst`](skills/landing-page-cro-analyst/SKILL.md) | Review landing page structure and identify test ideas. Compare split-test variants to improve conversion rates. Use when diagnosing low page conversion rates or planning A/B tests. |
| [`manus-api`](skills/manus-api/SKILL.md) | Manage Manus tasks, projects, and configuration via API, or leverage Manus agents to build automated bots and workflows. |
| [`meta-ads-analyzer`](skills/meta-ads-analyzer/SKILL.md) | Provides expert-level analysis and diagnosis for Meta Ads campaigns. Interpret performance data, identify root causes, ensure correct metric usage and data integrity, and generate actionable recommendations. |
| [`meta-ads-campaign-auditor`](skills/meta-ads-campaign-auditor/SKILL.md) | End-to-end Meta Ads campaign audit, landing page CRO review, and ad strategy report for Funnel Junkies challenge campaigns. Use when asked to review Meta Ads performance, diagnose CPP problems, analyse landing pages, build a campaign strate |
| [`meta-ads-performance-analyst`](skills/meta-ads-performance-analyst/SKILL.md) | Analyze Meta campaign, ad set, and ad-level performance to surface winners, losers, anomalies, fatigue, and budget inefficiencies. Use when reviewing daily or weekly ad performance, diagnosing CPL spikes, or evaluating split tests. |
| [`meta-ads-social-scheduler`](skills/meta-ads-social-scheduler/SKILL.md) | > |
| [`meta-live-campaign-launch-operator`](skills/meta-live-campaign-launch-operator/SKILL.md) | Reusable Meta Ads live campaign launch and update workflow. Use for: safely updating an existing Meta campaign, correcting ad destination URLs/headlines, uploading new video assets, creating additional ad sets/ads with budgets and end dates |
| [`meta-paid-ads-challenge-operator`](skills/meta-paid-ads-challenge-operator/SKILL.md) | Meta paid ads audit and challenge-launch operator for Funnel Junkies, Van Studios, and similar paid-ticket campaigns. Use when auditing Meta ad accounts, diagnosing cost per purchase, reviewing challenge funnels, preparing B2C/B2B campaign  |
| [`meta-safe-campaign-builder`](skills/meta-safe-campaign-builder/SKILL.md) | Safe Meta Ads campaign creation workflow via Graph API. Use for: validating Meta access tokens, creating paused campaigns/ad sets/ads, uploading videos with chunked upload, adding video thumbnails, QA-checking delivery status, diagnosing ap |
| [`music-prompter`](skills/music-prompter/SKILL.md) | MUST read this skill BEFORE entering generate mode for music tasks. Covers prompt crafting framework, structure syntax, and multi-clip strategy. |
| [`performance-reporting`](skills/performance-reporting/SKILL.md) | Produce clean daily and weekly reports, summarize what to do next, and spot trends. Use when generating executive summaries and action-oriented recommendations. |
| [`persistent-computing`](skills/persistent-computing/SKILL.md) | MUST read when user needs to run persistent services that WebDev cannot support (bots, game servers, self-hosted apps), or requires Docker, fixed IP, background jobs, heavy compute, or a reusable environment across sessions. MUST also read  |
| [`qualified-lead-scoring`](skills/qualified-lead-scoring/SKILL.md) | Score leads based on quality signals, not just lead price. Connect ad source to booking and sales quality. Use when evaluating campaign ROI or optimizing for downstream conversions. |
| [`skill-creator`](skills/skill-creator/SKILL.md) | Guide for creating or updating skills that extend Manus via specialized knowledge, workflows, or tool integrations. For any modification or improvement request, MUST first read this skill and follow its update workflow instead of editing fi |
| [`social-media-content-dashboard`](skills/social-media-content-dashboard/SKILL.md) | End-to-end workflow for building a social media Content Command Centre dashboard for a multi-brand business. Use when asked to build or extend a content configuration dashboard that controls channel routing, brand voice, post type mix, infl |
| [`split-test-evaluator`](skills/split-test-evaluator/SKILL.md) | Compare ad and landing page variants to determine likely winners and stop premature conclusions. Use when evaluating A/B tests or multivariate experiments. |
| [`vanx-meta-purchase-repair`](skills/vanx-meta-purchase-repair/SKILL.md) | Diagnose and repair Meta Pixel Purchase events in VanX/GHL funnels. Use for: purchase events not firing, wrong purchase values, Meta Events Manager showing zero purchases while VanX/GHL shows sales, confirmation-page tracking fixes, and fun |
| [`vanx-social-planner`](skills/vanx-social-planner/SKILL.md) | Post and schedule content to all connected social media channels via VanX Funnels (GoHighLevel) Social Planner API. Use when posting organic content, scheduling posts, running test posts, or automating weekly content distribution through Va |
| [`video-generator`](skills/video-generator/SKILL.md) | Professional AI video production workflow. Use when creating videos, short films, commercials, or any video content using AI generation tools. |
| [`weekly-content-operator`](skills/weekly-content-operator/SKILL.md) | Fully automated weekly content generation system for Funnel Junkies (B2C), VAN Studios (B2B), and ecomm_adventures (Brand). Use when the user asks to generate the weekly content pack, run the content automation, update the content schedule, |
| [`workshop-workbook-builder`](skills/workshop-workbook-builder/SKILL.md) | End-to-end workflow for creating professional workshop participant workbooks for Funnel Junkies events. Use when asked to build, update, or redesign a workshop manual, participant workbook, or training guide — covering content drafting, PDF |

## Recommended operating model

Use these skills as modular playbooks. A strong agent should first diagnose the problem, then choose the relevant skill, gather the right data, separate confirmed findings from assumptions, and only then recommend execution steps. For Meta ads and funnel work, the agent should evaluate **CPL, lead quality, landing-page conversion rate, booked-call quality, sales quality, and revenue outcome** together.

| Workflow Area | Recommended Skill Starting Points |
|---|---|
| Meta campaign analysis | `meta-ads-analyzer`, `meta-ads-performance-analyst`, `meta-ads-campaign-auditor` |
| Campaign planning and launch | `challenge-campaign-operator`, `meta-safe-campaign-builder`, `meta-live-campaign-launch-operator` |
| Creative and copy | `creative-strategist`, `ad-copywriter`, `split-test-evaluator` |
| Funnel and landing-page optimisation | `landing-page-cro-analyst`, `funnel-message-match-auditor`, `qualified-lead-scoring` |
| VanX/GHL workflows | `ghl-funnel-inspector`, `vanx-social-planner`, `vanx-meta-purchase-repair` |
| Reporting and daily operations | `daily-growth-operator`, `performance-reporting`, `weekly-content-operator` |

## Safety notes

This repo does **not** include live credentials, API keys, access tokens, or private environment variables. Any workflow that requires access to Meta, Google, VanX/GHL, or other platforms should use secure environment variables or the relevant platform’s official authentication flow. Never commit `.env` files, access tokens, customer data, lead lists, payment data, or private ad account credentials.

## How to use

Clone the repository, read the relevant `SKILL.md`, and adapt the workflow to your own agent environment. The skills are written as operational instructions rather than generic education, so they work best when paired with real campaign data, funnel metrics, and clear business objectives.

```bash
git clone https://github.com/<your-username>/eugenes-meta-agent.git
cd eugenes-meta-agent
find skills -name SKILL.md
```

## License

This repository is released under the MIT License. See [`LICENSE`](LICENSE) for details.
