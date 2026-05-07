#!/usr/bin/env python3
"""
Funnel Junkies — Meta Ads Campaign Data Pull
Usage: python3 pull_campaign_data.py [campaign_keyword]
Default keyword: "3day" — finds all 3-Day Challenge campaigns
"""
import requests
import json
import subprocess
import sys

# ── Config ──────────────────────────────────────────────────────────────────
ACCOUNTS = {
    "Funnel Junkies": "act_726904286989764",
    "Van Technologies": "act_1193749564490832",
}
BASE = "https://graph.facebook.com/v19.0"
KEYWORD = sys.argv[1].lower() if len(sys.argv) > 1 else "3day"

# ── Token ────────────────────────────────────────────────────────────────────
def get_token():
    pid_result = subprocess.run(
        "pgrep -f 'tsx watch server' | head -1",
        shell=True, capture_output=True, text=True
    )
    pid = pid_result.stdout.strip()
    if not pid:
        raise RuntimeError("Server process not found. Is the dev server running?")
    env_result = subprocess.run(
        f"cat /proc/{pid}/environ | tr '\\0' '\\n' | grep META_ACCESS_TOKEN | cut -d'=' -f2-",
        shell=True, capture_output=True, text=True
    )
    token = env_result.stdout.strip()
    if not token:
        raise RuntimeError("META_ACCESS_TOKEN not found in server environment.")
    return token

# ── Exchange rate ─────────────────────────────────────────────────────────────
def get_usd_to_zar():
    try:
        r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=5)
        return r.json()["rates"].get("ZAR", 18.5)
    except:
        return 18.5

# ── API helper ────────────────────────────────────────────────────────────────
def api(path, params, token):
    params["access_token"] = token
    r = requests.get(f"{BASE}/{path}", params=params, timeout=30)
    return r.json()

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    TOKEN = get_token()
    ZAR = get_usd_to_zar()
    print(f"✓ Token loaded | USD/ZAR: {ZAR:.2f}")

    insight_fields = (
        "spend,impressions,reach,clicks,cpm,cpc,ctr,frequency,"
        "outbound_clicks,outbound_clicks_ctr,actions,cost_per_action_type"
    )
    campaign_fields = (
        f"id,name,status,objective,created_time,start_time,stop_time,"
        f"insights.date_preset(maximum){{{insight_fields}}}"
    )

    for account_name, account_id in ACCOUNTS.items():
        print(f"\n{'='*60}")
        print(f"Account: {account_name} ({account_id})")
        print(f"{'='*60}")

        data = api(f"{account_id}/campaigns", {
            "fields": campaign_fields, "limit": 50
        }, TOKEN)

        campaigns = data.get("data", [])
        matches = [c for c in campaigns if KEYWORD in c.get("name", "").lower()]
        print(f"Found {len(matches)} campaigns matching '{KEYWORD}'")

        for c in matches:
            ins = c.get("insights", {}).get("data", [{}])[0] if c.get("insights") else {}
            spend_r = float(ins.get("spend", 0)) * ZAR
            purchases = next(
                (int(a["value"]) for a in ins.get("actions", [])
                 if a["action_type"] in ("purchase", "offsite_conversion.fb_pixel_purchase")), 0
            )
            cpp = spend_r / purchases if purchases > 0 else 0
            ctr = float(ins.get("ctr", 0))
            freq = float(ins.get("frequency", 0))

            print(f"\n  [{c['status']}] {c['name']}")
            print(f"  Dates: {c.get('start_time','?')[:10]} → {c.get('stop_time','?')[:10]}")
            print(f"  Spend: R{spend_r:,.0f} | Purchases: {purchases} | CPP: R{cpp:,.0f}")
            print(f"  CTR: {ctr:.2f}% | Freq: {freq:.1f}x | CPM: R{float(ins.get('cpm',0))*ZAR:.2f}")

            # Ads
            ad_fields = (
                "id,name,status,creative{link_url,object_url,object_story_spec,call_to_action},"
                f"insights.date_preset(maximum){{{insight_fields}}}"
            )
            ads = api(f"{c['id']}/ads", {"fields": ad_fields, "limit": 30}, TOKEN).get("data", [])
            lps = set()
            for ad in ads:
                cr = ad.get("creative", {})
                lp = (cr.get("link_url") or cr.get("object_url") or
                      cr.get("object_story_spec", {}).get("link_data", {}).get("link") or
                      cr.get("call_to_action", {}).get("value", {}).get("link"))
                if lp:
                    lps.add(lp)
                ai = ad.get("insights", {}).get("data", [{}])[0] if ad.get("insights") else {}
                ad_spend = float(ai.get("spend", 0)) * ZAR
                ad_purchases = next(
                    (int(a["value"]) for a in ai.get("actions", [])
                     if a["action_type"] in ("purchase", "offsite_conversion.fb_pixel_purchase")), 0
                )
                print(f"    [{ad['status']}] {ad['name']}")
                print(f"      Spend: R{ad_spend:,.0f} | CTR: {float(ai.get('ctr',0)):.2f}% | Purchases: {ad_purchases}")
                if lp:
                    print(f"      → {lp}")

            if lps:
                print(f"  Landing pages: {', '.join(lps)}")

if __name__ == "__main__":
    main()
