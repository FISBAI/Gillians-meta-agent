#!/usr/bin/env python3
import json
import os
import sqlite3
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path('/home/ubuntu/eugenes-meta-agent')
DB_PATH = ROOT / 'data' / 'meta_agent_memory.sqlite'
REPORT_DIR = ROOT / 'reports'
ACCOUNTS_PATH = ROOT / 'config' / 'accounts.json'
RULES_PATH = ROOT / 'config' / 'learning_rules.json'
GRAPH_VERSION = 'v20.0'
REPORT_DIR.mkdir(exist_ok=True)
FIELDS = ','.join(['campaign_id','campaign_name','adset_id','adset_name','ad_id','ad_name','spend','impressions','reach','frequency','clicks','inline_link_clicks','cpm','cpc','ctr','actions','action_values','cost_per_action_type'])

def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def load_json(path, fallback):
    if not path.exists():
        return fallback
    return json.loads(path.read_text())

def scalar(row, key, default=0.0):
    try:
        return float(row.get(key, default) or default)
    except Exception:
        return default

def action_count(row, action_names):
    total = 0.0
    for item in row.get('actions', []) or []:
        if item.get('action_type') in action_names:
            try:
                total += float(item.get('value', 0) or 0)
            except Exception:
                pass
    return total

def action_value(row, action_names):
    total = 0.0
    for item in row.get('action_values', []) or []:
        if item.get('action_type') in action_names:
            try:
                total += float(item.get('value', 0) or 0)
            except Exception:
                pass
    return total

def cost_per_action(row, action_names):
    vals = []
    for item in row.get('cost_per_action_type', []) or []:
        if item.get('action_type') in action_names:
            try:
                vals.append(float(item.get('value', 0) or 0))
            except Exception:
                pass
    return min(vals) if vals else None

def fetch_meta_insights(ad_account_id, token, since, until):
    query = {'access_token': token, 'level': 'ad', 'time_range': json.dumps({'since': since, 'until': until}), 'fields': FIELDS, 'limit': 500}
    url = f'https://graph.facebook.com/{GRAPH_VERSION}/{ad_account_id}/insights?' + urllib.parse.urlencode(query)
    rows = []
    while url:
        with urllib.request.urlopen(url, timeout=60) as resp:
            payload = json.loads(resp.read().decode('utf-8'))
        rows.extend(payload.get('data', []))
        url = payload.get('paging', {}).get('next')
    return rows

def ensure_schema():
    os.system(f'{sys.executable} {ROOT / "scripts" / "init_memory_db.py"} >/dev/null')

def insert_snapshot(conn, memory_key, since, until, row):
    purchases = action_count(row, {'purchase','omni_purchase','offsite_conversion.fb_pixel_purchase'})
    leads = action_count(row, {'lead','onsite_conversion.lead_grouped','offsite_conversion.fb_pixel_lead'})
    regs = action_count(row, {'complete_registration','offsite_conversion.fb_pixel_complete_registration'})
    checkout = action_count(row, {'initiate_checkout','offsite_conversion.fb_pixel_initiate_checkout'})
    lpv = action_count(row, {'landing_page_view'})
    pvalue = action_value(row, {'purchase','omni_purchase','offsite_conversion.fb_pixel_purchase'})
    spend = scalar(row, 'spend')
    cpl = (spend / leads) if leads else cost_per_action(row, {'lead','onsite_conversion.lead_grouped','offsite_conversion.fb_pixel_lead'})
    cpp = (spend / purchases) if purchases else cost_per_action(row, {'purchase','omni_purchase','offsite_conversion.fb_pixel_purchase'})
    now = utc_now()
    conn.execute('''INSERT INTO ad_assets(memory_key, meta_ad_id, campaign_id, adset_id, ad_name, campaign_name, adset_name, first_seen_at, last_seen_at)
        VALUES(?,?,?,?,?,?,?,?,?)
        ON CONFLICT(memory_key, meta_ad_id) DO UPDATE SET campaign_id=excluded.campaign_id, adset_id=excluded.adset_id,
        ad_name=excluded.ad_name, campaign_name=excluded.campaign_name, adset_name=excluded.adset_name, last_seen_at=excluded.last_seen_at''',
        (memory_key, row.get('ad_id'), row.get('campaign_id'), row.get('adset_id'), row.get('ad_name'), row.get('campaign_name'), row.get('adset_name'), now, now))
    conn.execute('''INSERT INTO performance_snapshots(memory_key,snapshot_start,snapshot_end,campaign_id,adset_id,ad_id,campaign_name,adset_name,ad_name,spend,impressions,reach,frequency,clicks,inline_link_clicks,landing_page_views,leads,complete_registrations,initiate_checkouts,purchases,purchase_value,cpm,cpc,ctr,cost_per_lead,cost_per_purchase,raw_json,collected_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
        (memory_key, since, until, row.get('campaign_id'), row.get('adset_id'), row.get('ad_id'), row.get('campaign_name'), row.get('adset_name'), row.get('ad_name'), spend, int(float(row.get('impressions', 0) or 0)), int(float(row.get('reach', 0) or 0)), scalar(row, 'frequency'), int(float(row.get('clicks', 0) or 0)), int(float(row.get('inline_link_clicks', 0) or 0)), int(lpv), int(leads), int(regs), int(checkout), int(purchases), pvalue, scalar(row, 'cpm') or None, scalar(row, 'cpc') or None, scalar(row, 'ctr') or None, cpl, cpp, json.dumps(row), now))

def learn_for_memory(conn, memory_key, since, until, rules):
    min_spend = float(rules.get('minimum_spend_for_judgement', 250))
    rows = conn.execute('''SELECT ad_name,campaign_name,spend,impressions,clicks,inline_link_clicks,leads,purchases,purchase_value,ctr,cpc,cpm,frequency,cost_per_lead,cost_per_purchase FROM performance_snapshots WHERE memory_key=? AND snapshot_start=? AND snapshot_end=? AND spend>=? ORDER BY spend DESC''', (memory_key, since, until, min_spend)).fetchall()
    notes = []
    if not rows:
        notes.append(('monitor','Insufficient spend for strong judgement',f'No {memory_key.upper()} ads crossed the minimum spend threshold of {min_spend:.0f} during {since} to {until}.','Do not make major optimization decisions yet. Keep collecting data.','medium','Monitor until there is enough spend and conversion volume.'))
        return notes
    purchase_rows = [r for r in rows if (r[7] or 0) > 0]
    if purchase_rows:
        winner = sorted(purchase_rows, key=lambda r: (r[14] if r[14] is not None else 10**9))[0]
        notes.append(('winner','Best purchase efficiency this week',f'Ad "{winner[0]}" in campaign "{winner[1]}" produced {winner[7]} purchases from {winner[2]:.2f} spend at cost per purchase {winner[14]:.2f}.','Use this creative, angle, and audience as the benchmark before scaling or making new variants.','high','Create 2-3 close variants and protect budget from weaker ads.'))
    high_freq = [r for r in rows if (r[12] or 0) >= rules.get('fatigue_rules', {}).get('frequency_warning', 2.5)]
    if high_freq:
        worst = sorted(high_freq, key=lambda r: r[12] or 0, reverse=True)[0]
        notes.append(('fatigue','Creative fatigue watch',f'Ad "{worst[0]}" reached frequency {worst[12]:.2f} with CTR {worst[9] or 0:.2f}% during {since} to {until}.','High frequency can reduce response quality even if CPL looks acceptable.','medium','Prepare replacement hooks and monitor CTR/CPL next week.'))
    weak = [r for r in rows if (r[2] or 0) >= min_spend and not (r[6] or 0) and not (r[7] or 0)]
    if weak:
        spend = sum(r[2] or 0 for r in weak)
        notes.append(('waste','Spend without lead or purchase output',f'{len(weak)} ads spent a combined {spend:.2f} without recorded leads or purchases.','This may indicate weak creative/offer fit, poor landing page conversion, or tracking gaps.','medium','Audit the top-spend zero-output ads before increasing budget.'))
    return notes

def write_report(run_id, since, until, status, account_summaries, notes):
    path = REPORT_DIR / f'weekly_learning_{until}_{run_id}.md'
    lines = [f'# Eugene’s Meta Agent Weekly Learning Report — {until}', '', f'**Window:** {since} to {until}', '', f'**Status:** {status}', '', '## Account Summary', '', '| Memory | Business | Ads Collected | Spend | Purchases | Leads |', '|---|---|---:|---:|---:|---:|']
    for s in account_summaries:
        lines.append(f"| {s['memory_key'].upper()} | {s['business_name']} | {s['ads']} | {s['spend']:.2f} | {s['purchases']} | {s['leads']} |")
    lines += ['', '## New Learning Notes', '', '| Memory | Type | Title | Lesson | Recommended Action |', '|---|---|---|---|---|']
    for n in notes:
        lines.append(f"| {n['memory_key'].upper()} | {n['note_type']} | {n['title']} | {n['lesson']} | {n['recommended_action']} |")
    path.write_text('\n'.join(lines) + '\n')
    return str(path)

def main():
    ensure_schema()
    rules = load_json(RULES_PATH, {'learning_window_days': 7, 'minimum_spend_for_judgement': 250})
    accounts_config = load_json(ACCOUNTS_PATH, {'accounts': []})
    token = os.environ.get('META_ACCESS_TOKEN', '').strip()
    today = date.today()
    until = (today - timedelta(days=1)).isoformat()
    since = (today - timedelta(days=int(rules.get('learning_window_days', 7)))).isoformat()
    conn = sqlite3.connect(DB_PATH)
    run_id = conn.execute('INSERT INTO weekly_runs(run_started_at,status,accounts_checked,summary) VALUES(?,?,?,?)', (utc_now(), 'running', '', '')).lastrowid
    conn.commit()
    account_summaries, created_notes, errors = [], [], []
    try:
        if not accounts_config.get('accounts'):
            errors.append('Missing config/accounts.json. Copy config/accounts.example.json to config/accounts.json and add ad account IDs.')
        for acct in accounts_config.get('accounts', []):
            memory_key = acct['memory_key']
            business_name = acct.get('business_name', memory_key)
            ad_account_id = acct.get('meta_ad_account_id', '')
            rows = []
            if token and ad_account_id and 'REPLACE_WITH' not in ad_account_id:
                try:
                    rows = fetch_meta_insights(ad_account_id, token, since, until)
                except Exception as exc:
                    errors.append(f'{business_name}: Meta fetch failed: {exc}')
            else:
                errors.append(f'{business_name}: missing META_ACCESS_TOKEN or real ad account ID; no live Meta pull performed.')
            for row in rows:
                insert_snapshot(conn, memory_key, since, until, row)
            conn.commit()
            totals = conn.execute('''SELECT COUNT(*), COALESCE(SUM(spend),0), COALESCE(SUM(purchases),0), COALESCE(SUM(leads),0) FROM performance_snapshots WHERE memory_key=? AND snapshot_start=? AND snapshot_end=?''', (memory_key, since, until)).fetchone()
            for note_type, title, evidence, lesson, confidence, action in learn_for_memory(conn, memory_key, since, until, rules):
                now = utc_now()
                conn.execute('''INSERT INTO learning_notes(memory_key,note_type,title,evidence,lesson,confidence,recommended_action,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?)''', (memory_key, note_type, title, evidence, lesson, confidence, action, now, now))
                created_notes.append({'memory_key': memory_key, 'note_type': note_type, 'title': title, 'lesson': lesson, 'recommended_action': action})
            account_summaries.append({'memory_key': memory_key, 'business_name': business_name, 'ads': int(totals[0]), 'spend': float(totals[1]), 'purchases': int(totals[2]), 'leads': int(totals[3])})
            conn.commit()
        status = 'completed_with_warnings' if errors else 'completed'
        report_path = write_report(run_id, since, until, status, account_summaries, created_notes)
        conn.execute('UPDATE weekly_runs SET run_finished_at=?, status=?, accounts_checked=?, summary=?, report_path=?, error=? WHERE id=?', (utc_now(), status, json.dumps([a.get('business_name') for a in accounts_config.get('accounts', [])]), f'Created {len(created_notes)} learning notes. Warnings: {len(errors)}', report_path, '\n'.join(errors), run_id))
        conn.commit()
        print(report_path)
        if errors:
            print('WARNINGS:')
            print('\n'.join(errors))
    except Exception as exc:
        conn.execute('UPDATE weekly_runs SET run_finished_at=?, status=?, error=? WHERE id=?', (utc_now(), 'failed', str(exc), run_id))
        conn.commit()
        raise
    finally:
        conn.close()

if __name__ == '__main__':
    main()
