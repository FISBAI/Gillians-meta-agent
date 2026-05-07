# Meta Live Update Operational Notes

Use this reference when executing a live Meta campaign update where duplicate creation, wrong URL, accidental activation, or rate limits would create business risk.

## Preferred Object Strategy

| Change Type | Preferred Strategy | Reason |
|---|---|---|
| Destination URL change | Create a new creative and attach it to the existing ad. | Keeps a clean audit trail and avoids relying on in-place creative mutation. |
| Headline change | Create a new creative with the corrected headline. | Prevents partial updates and preserves reporting lineage. |
| New video test | Create a separate video, thumbnail, creative, ad set, and ad. | Keeps reporting clean and isolates creative performance. |
| Budget addition | Add budget at ad-set level unless existing structure clearly uses CBO. | Avoids unintentionally changing other ad sets. |
| Event cutoff | Use end-of-day in the relevant timezone when the user says finish on event-start day. | Prevents delivery from stopping at 00:00 on the event date. |
| Activation | Activate only scoped objects after explicit approval. | Prevents accidental spend from unrelated legacy objects. |

## Minimal Final QA Fields

Use exact-ID reads or a batch request. Avoid broad ad account queries when the account is near rate limits.

| Object | Fields |
|---|---|
| Campaign | `id,name,status,effective_status,objective` |
| Ad set | `id,name,status,effective_status,configured_status,daily_budget,start_time,end_time,promoted_object,targeting,attribution_spec` |
| Ad | `id,name,status,effective_status,configured_status,creative,adset_id,campaign_id` |
| Creative | `id,name,object_story_spec,status` |
| Video | `id,title,status,created_time` |

## Rate-Limit Recovery Pattern

If a write script partially succeeds and then Meta returns a user request limit, immediately save the result JSON. Read the saved IDs before doing anything else. Then run the smallest batch QA possible for the exact campaign, ad set, ad, creative, and video IDs that matter.

Do not run broad campaign, ad set, or ads list calls during recovery. Do not rerun a non-idempotent creation script unless it explicitly detects existing objects and resumes safely.

## Handover Must Include

The handover should make it easy for Eugene to find the campaign in Ads Manager and understand whether money can spend. Include object IDs, status, budget, URL, headline, end date, QA result, caveats, and the next monitoring action.
