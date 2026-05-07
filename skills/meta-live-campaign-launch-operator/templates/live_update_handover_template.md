# Meta Live Campaign Update Handover

**Author:** Manus AI  
**Date:** `YYYY-MM-DD`  
**Campaign:** `CAMPAIGN_NAME`  
**Campaign ID:** `CAMPAIGN_ID`

## Executive Summary

State exactly what changed, whether the campaign/ad sets/ads are active or paused, and whether final QA passed. Mention any review, processing, or rate-limit caveats clearly.

> **Destination URL confirmed:** `DESTINATION_URL`

## Final Object Map

| Level | Name | ID | Status / QA Result |
|---|---|---:|---|
| Campaign | `CAMPAIGN_NAME` | `CAMPAIGN_ID` | `ACTIVE/PAUSED/IN_REVIEW` |
| Existing Ad Set | `EXISTING_ADSET_NAME` | `EXISTING_ADSET_ID` | `STATUS`, `BUDGET` |
| Existing Ad | `EXISTING_AD_NAME` | `EXISTING_AD_ID` | `STATUS`, updated creative attached |
| Existing Updated Creative | `UPDATED_CREATIVE_NAME` | `UPDATED_CREATIVE_ID` | URL/headline confirmed |
| New Video | `NEW_VIDEO_NAME` | `NEW_VIDEO_ID` | `READY/PROCESSING` |
| New Thumbnail | `THUMBNAIL_NAME` | `THUMBNAIL_HASH` | Uploaded |
| New Ad Set | `NEW_ADSET_NAME` | `NEW_ADSET_ID` | `STATUS`, `BUDGET`, end date confirmed |
| New Creative | `NEW_CREATIVE_NAME` | `NEW_CREATIVE_ID` | URL/headline confirmed |
| New Ad | `NEW_AD_NAME` | `NEW_AD_ID` | `STATUS` |

## Confirmed Settings

| Setting | Existing Ad Set | New Ad Set |
|---|---:|---:|
| Daily Budget | `BUDGET` | `BUDGET` |
| Optimization | `EVENT/GOAL` | `EVENT/GOAL` |
| Pixel | `PIXEL_ID` | `PIXEL_ID` |
| Conversion Event | `PURCHASE/LEAD` | `PURCHASE/LEAD` |
| Location | `LOCATION` | `LOCATION` |
| End Date | `END_DATE` | `END_DATE` |
| Headline | `HEADLINE` | `HEADLINE` |
| Destination URL | Confirmed | Confirmed |

## QA Result

| QA Check | Result |
|---|---|
| Campaign status | Passed / Needs review |
| Existing ad set status and budget | Passed / Needs review |
| Existing ad status and creative | Passed / Needs review |
| New video status | Passed / Needs review |
| New ad set status, budget, and end date | Passed / Needs review |
| New ad status and creative | Passed / Needs review |
| URL on all creatives | Passed / Needs review |
| Headline on all creatives | Passed / Needs review |
| Tracking/pixel event | Passed / Needs manual verification |

## Notes and Blockers

Document any API rate limit, policy review, processing delay, partial success, or manual verification requirement. Do not hide uncertainty.

## Where to Find It in Ads Manager

| Search For | ID |
|---|---:|
| Campaign | `CAMPAIGN_ID` |
| Existing Ad | `EXISTING_AD_ID` |
| New Ad Set | `NEW_ADSET_ID` |
| New Ad | `NEW_AD_ID` |

## Launch Monitoring Checklist

| Timing | What to Check | Decision Rule |
|---|---|---|
| First 1–2 hours | Approval, learning, delivery status | Resolve policy or review blockers before changing budgets. |
| First meaningful spend per ad set | CTR, CPC, LPV rate, purchases/leads | Confirm traffic quality and tracking before judging creative. |
| First purchase/lead volume | Cost per result and downstream quality | Optimize for qualified outcomes, not only cheap results. |
| Daily until event/start date | Frequency, fatigue, comments, buyer quality | Shift budget only after enough data and clean tracking. |

## Recommended Next Action

State the single highest-leverage next action, such as checking approval in 30–60 minutes, verifying Pixel purchase events, or comparing ad-set performance after sufficient spend.
