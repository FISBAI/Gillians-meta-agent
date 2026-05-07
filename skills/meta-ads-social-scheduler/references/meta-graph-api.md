# Meta Graph API Reference

## Table of Contents
1. Authentication & Token Setup
2. Fetching Account IDs
3. Campaign Insights Endpoint
4. Ad Set Insights Endpoint
5. Currency Handling
6. Common Errors

---

## 1. Authentication & Token Setup

Store the token as `META_ACCESS_TOKEN` in project secrets. Use a **60-day extended token** (not the short-lived 1-hour token).

To generate a 60-day token:
1. Go to [developers.facebook.com/tools/explorer](https://developers.facebook.com/tools/explorer)
2. Select your app → Generate User Token → add `ads_read`, `ads_management`, `read_insights` permissions
3. Exchange for long-lived token:
```
GET https://graph.facebook.com/v19.0/oauth/access_token
  ?grant_type=fb_exchange_token
  &client_id={APP_ID}
  &client_secret={APP_SECRET}
  &fb_exchange_token={SHORT_TOKEN}
```

Set a calendar reminder to refresh the token every 55 days.

---

## 2. Fetching Account IDs

```
GET https://graph.facebook.com/v19.0/me/adaccounts?fields=id,name,currency&access_token={TOKEN}
```

Returns array of `{ id: "act_XXXXXXXXX", name: "...", currency: "USD"|"ZAR"|... }`.

Save each `id` — used in all subsequent calls.

---

## 3. Campaign Insights Endpoint

```
GET https://graph.facebook.com/v19.0/{ACCOUNT_ID}/campaigns
  ?fields=id,name,status,objective,insights.date_preset({DATE_PRESET}){spend,impressions,clicks,ctr,cpm,cpc,reach,frequency,actions,action_values,cost_per_action_type}
  &filtering=[{"field":"effective_status","operator":"IN","value":["ACTIVE"]}]
  &access_token={TOKEN}
```

**DATE_PRESET values:** `today`, `yesterday`, `last_7d`, `last_14d`, `last_30d`, `last_90d`, `this_month`, `last_month`

**Extracting leads from `actions`:**
```python
leads = sum(int(a["value"]) for a in actions if a["action_type"] in ["lead", "onsite_conversion.lead_grouped"])
```

**CPL calculation:**
```python
cpl = spend / leads if leads > 0 else None
```

---

## 4. Ad Set Insights Endpoint

```
GET https://graph.facebook.com/v19.0/{CAMPAIGN_ID}/adsets
  ?fields=id,name,status,insights.date_preset({DATE_PRESET}){spend,reach,ctr,cpm,actions,cost_per_action_type}
  &filtering=[{"field":"effective_status","operator":"IN","value":["ACTIVE","PAUSED"]}]
  &access_token={TOKEN}
```

---

## 5. Currency Handling

The API returns `spend` in the **account's billing currency** (check `currency` field from account info). If the account is billed in USD but the user works in ZAR:

```python
import requests

def get_usd_to_zar():
    try:
        r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=5)
        return r.json()["rates"]["ZAR"]
    except Exception:
        return 18.50  # fallback rate

rate = get_usd_to_zar()
spend_zar = spend_usd * rate
```

Always display the conversion rate used so the user can verify accuracy.

---

## 6. Common Errors

| Error | Cause | Fix |
|---|---|---|
| `#190 Invalid OAuth token` | Token expired | Refresh 60-day token |
| `#100 Invalid parameter` | Wrong account ID format | Must be `act_XXXXXXXXX` |
| `#200 Permission error` | Missing `ads_read` scope | Re-generate token with correct permissions |
| `#80004 Too many calls` | Rate limit hit | Add 1s delay between account fetches |
| Empty `insights` object | Campaign has no spend in date range | Check date preset; campaign may be new |
