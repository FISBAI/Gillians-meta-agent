---
name: ghl-funnel-inspector
description: Connect to GoHighLevel, inspect funnels, pages, forms, workflows, and conversion data. Map ads to pages and pages to outcomes. Use when diagnosing funnel performance or setting up tracking.
---

# GHL Funnel and Page Inspector

## Purpose
Connect to GoHighLevel (VanX Funnels), inspect funnels, pages, forms, workflows, and conversion data. Map ads to pages and pages to outcomes to ensure seamless tracking and automation.

## When to Use This Skill
- When diagnosing funnel performance issues (e.g., leads not entering workflows).
- When setting up tracking for new campaigns.
- When mapping ad performance to downstream CRM outcomes.
- When reviewing automation logic and opportunity pipelines.

## Inputs Required
- GoHighLevel API credentials or access to the VanX Funnels account.
- Funnel or page URLs to inspect.
- Specific workflows or forms to review.
- The desired outcome (e.g., booked call, lead capture).

## Step-by-Step Workflow

1. **Connect to GHL**: Authenticate and access the relevant sub-account.
2. **Inspect Funnels**: Review the structure of the funnel, including all steps and page URLs.
3. **Analyze Pages**: Check page settings, tracking codes (Meta Pixel, CAPI), and SEO metadata.
4. **Review Forms**: Ensure forms are correctly linked to workflows and capturing the necessary data.
5. **Examine Workflows**: Trace the automation logic from form submission to the final outcome (e.g., tagging, email sequences, pipeline updates).
6. **Check Pipelines**: Verify that opportunities are being created and moved correctly based on user actions.
7. **Map Data**: Correlate ad clicks/leads with GHL contacts and opportunity stages.

## Output Format
Provide a structured inspection report containing:
- **Funnel Overview**: A summary of the funnel steps and their purpose.
- **Tracking Status**: Confirmation that tracking codes are installed and firing correctly.
- **Automation Flow**: A map of the workflow logic from entry to exit.
- **Issues Identified**: Any broken links, missing tags, or failed automations.
- **Recommendations**: Actionable steps to fix issues or improve tracking.

## Decision Rules
- **Always verify tracking before making performance conclusions.** If tracking is broken, flag it immediately.
- Ensure all forms trigger the correct workflows and update the appropriate pipeline stages.
- Recommend automations (workflows, triggers, pipelines, tagging, follow-ups) that can be systemized inside VanX Funnels.

## Escalation Rules
- If API access is denied or credentials are invalid, request updated access.
- If a critical workflow is broken (e.g., leads are not receiving follow-up emails), escalate immediately.

## Templates & Resources
- `api/ghl-endpoints.md`: Reference for common GHL API endpoints.
- `scripts/pull-ghl-data.py`: (Optional) Script to pull funnel data via GHL API.
