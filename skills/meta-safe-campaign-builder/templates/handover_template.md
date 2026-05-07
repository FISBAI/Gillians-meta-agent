# Meta Campaign Setup Handover

**Prepared for:** {{user_or_business}}  
**Prepared by:** Manus AI  
**Date:** {{date}}

## Executive Summary

{{Summarize what was created, what remains paused, and whether the setup is complete or blocked. State clearly whether any live spend can occur.}}

## Created Objects

| Object | Status | ID / Value | Notes |
|---|---:|---|---|
| Ad Account | {{status}} | `{{ad_account_id}}` | {{notes}} |
| Campaign | {{status}} | `{{campaign_id}}` | {{campaign_name}} |
| Ad Set | {{status}} | `{{adset_id}}` | {{adset_name}} |
| Pixel | {{status}} | `{{pixel_id}}` | Event: `{{event_name}}` |
| Uploaded Video | {{status}} | `{{video_id}}` | {{video_title}} |
| Thumbnail Image Hash | {{status}} | `{{image_hash}}` | {{notes}} |
| Creative | {{status}} | `{{creative_id_or_blocker}}` | {{notes}} |
| Ad | {{status}} | `{{ad_id_or_blocker}}` | {{notes}} |

## Confirmed Campaign Configuration

| Area | Configuration |
|---|---|
| Campaign objective | `{{objective}}` |
| Buying type | `{{buying_type}}` |
| Campaign status | `{{campaign_status}}` |
| Ad set status | `{{adset_status}}` |
| Budget | `{{daily_budget_minor_units}}` = {{budget_human}} |
| Bid strategy | `{{bid_strategy}}` |
| Billing event | `{{billing_event}}` |
| Optimization goal | `{{optimization_goal}}` |
| Conversion event | `{{conversion_event}}` |
| Pixel ID | `{{pixel_id}}` |
| Attribution | {{attribution}} |
| Geo | {{geo}} |
| Age | {{age_range}} |
| Audience style | {{audience_summary}} |
| Landing page | {{landing_page_url}} |

## Creative Payload Prepared

| Creative Element | Prepared Value |
|---|---|
| Page ID | `{{page_id}}` |
| Instagram actor ID | `{{instagram_actor_id}}` |
| Video ID | `{{video_id}}` |
| Thumbnail hash | `{{image_hash}}` |
| CTA | `{{cta}}` |
| Destination | {{landing_page_url}} |
| Headline | {{headline}} |
| Description | {{description}} |

## Ad Copy Ready To Use

**Primary Text:**

> {{primary_text}}

**Headline:** {{headline}}

**Description:** {{description}}

**CTA:** {{cta}}

## Blocker Diagnosis

{{If blocked, explain the exact Meta error code/subcode/title/message. If not blocked, state that no blocker was found.}}

| Error Field | Value |
|---|---|
| Error code | `{{error_code}}` |
| Error subcode | `{{error_subcode}}` |
| Error title | `{{error_title}}` |
| Error message | `{{error_message}}` |

## Recommended Next Action

| Priority | Action | Owner | Reason |
|---:|---|---|---|
| Urgent | {{action}} | {{owner}} | {{reason}} |
| High | {{action}} | {{owner}} | {{reason}} |
| Monitor | {{action}} | {{owner}} | {{reason}} |

## Manual Completion Instructions If Needed

| Step | Instruction |
|---:|---|
| 1 | Open the correct ad account in Meta Ads Manager. |
| 2 | Find campaign `{{campaign_name}}`. |
| 3 | Open ad set `{{adset_name}}`. |
| 4 | Create or review ad `{{ad_name}}`. |
| 5 | Use the confirmed Facebook Page and Instagram identity. |
| 6 | Select uploaded video `{{video_id}}` or matching title. |
| 7 | Apply the thumbnail, copy, headline, CTA, and URL above. |
| 8 | Keep the ad **paused** until QA is complete. |
| 9 | Activate only after explicit user approval and tracking QA. |

## QA Notes

{{Summarize direct API QA. Include campaign/ad set/ad statuses, video readiness, tracking/pixel confirmation, and any rate-limit limitations.}}

## First 24-Hour Monitoring Plan

| Monitoring Area | Target / Watchpoint |
|---|---|
| Spend pacing | Confirm delivery matches budget and does not overspend. |
| Outbound CTR | Use as hook indicator, not final success metric. |
| Landing-page view rate | Watch click-to-page-load drop-off. |
| Conversion event | Confirm pixel event fires correctly. |
| Cost per result | Track primary conversion efficiency. |
| Lead or buyer quality | Confirm downstream commercial intent. |
| Creative fatigue | Prepare replacement variants before fatigue appears. |

## Final Status

{{State whether complete, partially complete, blocked, or ready for launch. Include the safest next action.}}
