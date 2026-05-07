#!/usr/bin/env python3
"""
Meta Ads Campaign Data Puller
Usage: python pull_campaign_data.py --account act_XXXXXXXXX [--keyword "challenge"] [--output /path/to/output.txt]
Extracts token from the running fj-content-dashboard server process automatically.
"""
import argparse
import json
import subprocess
import sys
import requests

BASE = "https://graph.facebook.com/v19.0"

INSIGHT_FIELDS = (
    "spend,impressions,reach,clicks,cpm,cpc,ctr,frequency,"
    "outbound_clicks,outbound_clicks_ctr,actions,cost_per_action_type"
)

AD_FIELDS = (
    "id,name,status,creative{link_url,object_url,object_story_spec,call_to_action},"
    f"insights.date_preset(maximum){{{INSIGHT_FIELDS}}}"
)


def get_token():
    pid = subprocess.run(
        "pgrep -f 'tsx watch server' | head -1",
        shell=True, capture_output=True, text=True
    ).stdout.strip()
    if not pid:
        sys.exit("ERROR: Server process not found. Is fj-content-dashboard running?")
    token = subprocess.run(
        f"cat /proc/{pid}/environ | tr '\\0' '\\n' | grep META_ACCESS_TOKEN | cut -d'=' -f2-",
        shell=True, capture_output=True, text=True
    ).stdout.strip()
    if not token:
        sys.exit("ERROR: META_ACCESS_TOKEN not found in server environment.")
    return token


def get_usd_to_zar():
    try:
        r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=5)
        return r.json()["rates"].get("ZAR", 18.5)
    except Exception:
        return 18.5


def get_account_currency(token, account_id):
    r = requests.get(f"{BASE}/{account_id}", params={
        "fields": "currency", "access_token": token
    }, timeout=15).json()
    return r.get("currency", "ZAR")


def extract_action(actions, action_types):
    for a in actions:
        if a.get("action_type") in action_types:
            return int(float(a.get("value", 0)))
    return 0


def pull_campaigns(token, account_id, keyword=None):
    campaigns = []
    url = f"{BASE}/{account_id}/campaigns"
    params = {
        "fields": (
            f"id,name,status,objective,created_time,start_time,stop_time,"
            f"insights.date_preset(maximum){{{INSIGHT_FIELDS}}}"
        ),
        "limit": 100,
        "access_token": token
    }
    while url:
        r = requests.get(url, params=params, timeout=30).json()
        if "error" in r:
            print(f"  API error: {r['error']['message']}")
            break
        campaigns.extend(r.get("data", []))
        url = r.get("paging", {}).get("next")
        params = {}
    if keyword:
        kw = keyword.lower()
        campaigns = [c for c in campaigns if kw in c.get("name", "").lower()]
    return campaigns


def pull_adsets(token, campaign_id, zar_rate, currency):
    adsets = requests.get(f"{BASE}/{campaign_id}/adsets", params={
        "fields": (
            f"id,name,status,targeting,optimization_goal,"
            f"insights.date_preset(maximum){{{INSIGHT_FIELDS}}}"
        ),
        "limit": 50,
        "access_token": token
    }, timeout=30).json().get("data", [])
    results = []
    for ads in adsets:
        ins = ads.get("insights", {}).get("data", [{}])[0] if ads.get("insights") else {}
        raw_spend = float(ins.get("spend", 0))
        spend_r = raw_spend * zar_rate if currency == "USD" else raw_spend
        actions = ins.get("actions", [])
        purchases = extract_action(actions, [
            "purchase", "offsite_conversion.fb_pixel_purchase", "omni_purchase"
        ])
        cpp_r = spend_r / purchases if purchases > 0 else 0
        results.append({
            "name": ads["name"],
            "status": ads["status"],
            "opt_goal": ads.get("optimization_goal", "?"),
            "spend_r": spend_r,
            "purchases": purchases,
            "cpp_r": cpp_r,
            "ctr": float(ins.get("ctr", 0)),
            "frequency": float(ins.get("frequency", 0)),
            "cpm_r": float(ins.get("cpm", 0)) * (zar_rate if currency == "USD" else 1),
        })
    return results


def format_report(campaigns, account_id, currency, zar_rate, keyword):
    lines = []
    lines.append(f"{'='*70}")
    lines.append(f"META ADS CAMPAIGN AUDIT")
    lines.append(f"Account: {account_id} | Currency: {currency} | USD/ZAR: {zar_rate:.2f}")
    if keyword:
        lines.append(f"Filter: '{keyword}'")
    lines.append(f"Campaigns found: {len(campaigns)}")
    lines.append(f"{'='*70}\n")

    total_spend = 0
    total_purchases = 0

    for c in campaigns:
        ins = c.get("insights", {}).get("data", [{}])[0] if c.get("insights") else {}
        raw_spend = float(ins.get("spend", 0))
        spend_r = raw_spend * zar_rate if currency == "USD" else raw_spend
        actions = ins.get("actions", [])
        purchases = extract_action(actions, [
            "purchase", "offsite_conversion.fb_pixel_purchase", "omni_purchase"
        ])
        leads = extract_action(actions, ["lead", "offsite_conversion.fb_pixel_lead"])
        lp_views = extract_action(actions, ["landing_page_view"])
        cpp_r = spend_r / purchases if purchases > 0 else 0
        cpl_r = spend_r / leads if leads > 0 else 0
        freq = float(ins.get("frequency", 0))
        ctr = float(ins.get("ctr", 0))
        cpm_r = float(ins.get("cpm", 0)) * (zar_rate if currency == "USD" else 1)
        impressions = int(ins.get("impressions", 0))
        reach = int(ins.get("reach", 0))

        total_spend += spend_r
        total_purchases += purchases

        lines.append(f"CAMPAIGN: {c['name']}")
        lines.append(f"Status: {c['status']} | {c.get('start_time','?')[:10]} → {c.get('stop_time','?')[:10]}")
        lines.append(f"Spend: R{spend_r:,.0f} | Impressions: {impressions:,} | Reach: {reach:,}")
        lines.append(f"Frequency: {freq:.2f}x | CPM: R{cpm_r:.2f}")
        lines.append(f"CTR: {ctr:.2f}% | CPC: R{float(ins.get('cpc',0))*(zar_rate if currency=='USD' else 1):.2f}")
        lines.append(f"Purchases: {purchases} | CPP: R{cpp_r:,.0f}")
        lines.append(f"Leads: {leads} | CPL: R{cpl_r:,.0f} | LP Views: {lp_views}")

        # Diagnosis
        if cpp_r > 0:
            if cpp_r > 500:
                lines.append(f"⚠️  DIAGNOSIS: CPP R{cpp_r:,.0f} is very high. Likely audience mismatch or no warm-up.")
            elif cpp_r > 200:
                lines.append(f"⚡ DIAGNOSIS: CPP R{cpp_r:,.0f} is above target. Review audience and LP.")
            else:
                lines.append(f"✅ DIAGNOSIS: CPP R{cpp_r:,.0f} is acceptable. Consider scaling.")

        if freq > 3.5:
            lines.append(f"⚠️  FATIGUE: Frequency {freq:.1f}x exceeds 3.5 — expand audience or pause.")

        lines.append("")

    # Summary
    blended_cpp = total_spend / total_purchases if total_purchases > 0 else 0
    lines.append(f"{'='*70}")
    lines.append(f"SUMMARY")
    lines.append(f"Total Spend: R{total_spend:,.0f}")
    lines.append(f"Total Purchases: {total_purchases}")
    lines.append(f"Blended CPP: R{blended_cpp:,.0f}")
    lines.append(f"{'='*70}")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Pull Meta Ads campaign data")
    parser.add_argument("--account", default="act_1193749564490832", help="Ad account ID")
    parser.add_argument("--keyword", default=None, help="Filter campaigns by keyword in name")
    parser.add_argument("--output", default=None, help="Output file path (optional)")
    args = parser.parse_args()

    print("Extracting Meta token from server...")
    token = get_token()
    print(f"Token found (first 20 chars): {token[:20]}...")

    print("Getting exchange rate...")
    zar_rate = get_usd_to_zar()

    print("Checking account currency...")
    currency = get_account_currency(token, args.account)
    print(f"Account: {args.account} | Currency: {currency} | USD/ZAR: {zar_rate:.2f}")

    kw_msg = f' matching "{args.keyword}"' if args.keyword else ''
    print(f"Pulling campaigns{kw_msg}...")
    campaigns = pull_campaigns(token, args.account, args.keyword)
    print(f"Found {len(campaigns)} campaigns")

    report = format_report(campaigns, args.account, currency, zar_rate, args.keyword)
    print("\n" + report)

    if args.output:
        with open(args.output, "w") as f:
            f.write(report)
        print(f"\nReport saved to {args.output}")


if __name__ == "__main__":
    main()
