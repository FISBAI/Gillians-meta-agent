# Meta Ads Live Integration Reference

## Token Setup Workflow

The Meta Graph API requires a **User Access Token** with `ads_read` and `ads_management` permissions.

### Getting the Token (2-minute process)
1. Go to https://developers.facebook.com/tools/explorer/
2. Create or select a Meta App (any app works — it's just the OAuth vehicle)
3. In the Permissions panel, add: `ads_read`, `ads_management`
4. Click **Generate Access Token** → approve the Facebook popup
5. Copy the token → save via `webdev_request_secrets` as `META_ACCESS_TOKEN`

### Extending to 60-day Token
Short-lived tokens expire in ~1 hour. After saving the short-lived token:
- Go back to Graph API Explorer → click the **ⓘ** icon next to the token
- Click **Extend Access Token** → copy the new token
- Update `META_ACCESS_TOKEN` secret with the 60-day token

### Validating the Token
```python
import urllib.request, json
TOKEN = "YOUR_TOKEN"
url = f"https://graph.facebook.com/v19.0/me/permissions?access_token={TOKEN}"
with urllib.request.urlopen(url) as r:
    data = json.loads(r.read())
    granted = [p["permission"] for p in data["data"] if p["status"] == "granted"]
    print("Granted:", granted)
# Must include: ads_read, ads_management
```

### Finding Ad Account IDs
```python
url = f"https://graph.facebook.com/v19.0/me/adaccounts?fields=id,name,account_status&access_token={TOKEN}"
# account_status: 1 = ACTIVE, 2 = DISABLED, 3 = UNSETTLED, 7 = PENDING_RISK_REVIEW
```

## Campaign Data Fetch Pattern

Fetch campaigns with insights in a single Graph API call using field expansion:

```typescript
const insightFields = "spend,impressions,inline_link_clicks,ctr,cpm,reach,frequency,actions,cost_per_action_type,cost_per_inline_link_click";
const campaignFields = `id,name,status,objective,insights.date_preset(${datePreset}){${insightFields}}`;
const url = `https://graph.facebook.com/v19.0/${accountId}/campaigns?fields=${campaignFields}&limit=30&access_token=${token}`;
```

**Date presets:** `today`, `yesterday`, `last_7d`, `last_14d`, `last_30d`, `last_month`, `this_month`

## Extracting Lead/Purchase Metrics from Actions Array

The `actions` field returns an array — extract by `action_type`:

```typescript
let leads = 0, purchases = 0;
for (const a of (ins?.actions || [])) {
  const v = parseInt(a.value || "0");
  if (["lead", "offsite_conversion.fb_pixel_lead"].includes(a.action_type)) leads = Math.max(leads, v);
  if (["purchase", "omni_purchase"].includes(a.action_type)) purchases = Math.max(purchases, v);
}
const cpl = leads > 0 && spend > 0 ? spend / leads : null;
```

## Active-Only Filter (Server-Side)

Always filter `status === "ACTIVE"` on the server before returning to frontend:
```typescript
const activeCampaigns = campaigns.filter(c => c.status === "ACTIVE");
```

## Ad-Set Drill-Down Pattern

```typescript
const url = `https://graph.facebook.com/v19.0/${campaignId}/adsets?fields=${adsetFields}&limit=20&access_token=${token}`;
```

## Common Pitfalls

| Pitfall | Fix |
|---|---|
| Token has no `ads_read` — only `public_profile` | Re-generate in Explorer with permissions explicitly ticked before clicking Generate |
| "Someone else needs to approve" error on System Users | System Users with Employee access need Admin approval. Use Graph API Explorer with your own Admin account instead |
| `manus-mcp-cli` works in sandbox but not in deployed app | MCP CLI is sandbox-only. Use Graph API directly with `META_ACCESS_TOKEN` in deployed server code |
| Short-lived token expires in 1 hour | Always extend to 60-day token immediately after getting the short-lived one |
| `read_insights` not in Explorer dropdown | It's not needed separately — `ads_read` includes insights access |

## AI Analysis Prompt Pattern (Strategic Recommendations)

When calling `invokeLLM` for campaign analysis, pass all campaign data as JSON and request structured output:

```typescript
const prompt = `You are a senior Meta Ads strategist. Analyse these campaigns and provide:
1. ad_performance_actions: 4 specific, prioritised actions to improve ad performance
2. creative_hooks: 4 new hook ideas based on what's working/failing
3. organic_content_ideas: 4 organic content ideas that mirror what's resonating in paid
4. audience_insights: 3 audience observations from the data
5. overall_diagnosis: 2-sentence summary of account health
6. priority_score: 1-10 urgency score

Campaign data: ${JSON.stringify(campaignData)}`;
```

Use `response_format: { type: "json_schema", ... }` for structured output.
