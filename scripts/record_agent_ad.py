#!/usr/bin/env python3
import argparse
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('/home/ubuntu/eugenes-meta-agent')
DB_PATH = ROOT / 'data' / 'meta_agent_memory.sqlite'

def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def main():
    parser = argparse.ArgumentParser(description='Record an ad concept or created ad into Eugene Meta Agent memory.')
    parser.add_argument('--memory', choices=['b2b', 'b2c'], required=True)
    parser.add_argument('--ad-name', required=True)
    parser.add_argument('--campaign-name', default='')
    parser.add_argument('--funnel-stage', default='')
    parser.add_argument('--offer-angle', default='')
    parser.add_argument('--creative-concept', default='')
    parser.add_argument('--headline', default='')
    parser.add_argument('--primary-text', default='')
    parser.add_argument('--cta', default='')
    parser.add_argument('--landing-page-url', default='')
    args = parser.parse_args()
    ts = now()
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''INSERT INTO ad_assets(memory_key,ad_name,campaign_name,funnel_stage,offer_angle,creative_concept,headline,primary_text,cta,landing_page_url,created_by_agent,source,first_seen_at,last_seen_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
        (args.memory,args.ad_name,args.campaign_name,args.funnel_stage,args.offer_angle,args.creative_concept,args.headline,args.primary_text,args.cta,args.landing_page_url,1,'agent_created',ts,ts))
    conn.commit()
    conn.close()
    print(f'Recorded {args.memory.upper()} ad memory: {args.ad_name}')

if __name__ == '__main__':
    main()
