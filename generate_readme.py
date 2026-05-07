from pathlib import Path
import re

root = Path(__file__).resolve().parent
skills_dir = root / "skills"
rows = []
for skill_file in sorted(skills_dir.glob("*/SKILL.md")):
    name = skill_file.parent.name
    text = skill_file.read_text(errors="ignore")
    title = name.replace("-", " ").title()
    desc = ""
    m = re.search(r"description:\s*['\"]?(.+?)['\"]?\s*$", text, re.M)
    if m:
        desc = m.group(1).strip().strip('"').strip("'")
    else:
        first_heading = re.search(r"^#\s+(.+)$", text, re.M)
        if first_heading:
            title = first_heading.group(1).strip()
        para = re.search(r"\n\n([^#\n][^\n]{40,300})", text)
        if para:
            desc = para.group(1).strip()
    desc = desc.replace("|", "\\|")[:240]
    rows.append((name, title, desc))

skill_table = "\n".join(
    f"| [`{name}`](skills/{name}/SKILL.md) | {desc or 'Operational skill instructions and reference workflow.'} |"
    for name, title, desc in rows
)

readme = f"""# Eugene's Meta Agent

**Eugene's Meta Agent** is a public collection of reusable AI-agent skills for Meta ads, funnel optimisation, direct-response creative, VanX/GHL operations, reporting, content scheduling, and performance marketing workflows.

This repository is designed to help friends, collaborators, and operators understand how to structure a practical AI-powered marketing agent that focuses on **qualified leads, profitable sales, funnel conversion, creative testing, and disciplined execution** rather than vanity metrics.

## What is included

The repository currently includes **{len(rows)} skills**. Each skill lives in its own folder under [`skills/`](skills/) and includes a `SKILL.md` file with the operating instructions for that workflow.

| Skill | Purpose |
|---|---|
{skill_table}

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
"""

(root / "README.md").write_text(readme)
print(f"Wrote README.md with {len(rows)} skills")
