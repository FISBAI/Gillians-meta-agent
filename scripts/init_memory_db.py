#!/usr/bin/env python3
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path('/home/ubuntu/eugenes-meta-agent')
DB_PATH = ROOT / 'data' / 'meta_agent_memory.sqlite'
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

SCHEMA = [
    """CREATE TABLE IF NOT EXISTS memory_spaces (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        memory_key TEXT NOT NULL UNIQUE CHECK(memory_key IN ('b2b','b2c','global')),
        business_name TEXT NOT NULL,
        funnel TEXT NOT NULL,
        primary_goal TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS ad_assets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        memory_key TEXT NOT NULL CHECK(memory_key IN ('b2b','b2c')),
        meta_ad_id TEXT,
        campaign_id TEXT,
        adset_id TEXT,
        ad_name TEXT,
        campaign_name TEXT,
        adset_name TEXT,
        funnel_stage TEXT,
        offer_angle TEXT,
        creative_concept TEXT,
        headline TEXT,
        primary_text TEXT,
        cta TEXT,
        landing_page_url TEXT,
        created_by_agent INTEGER NOT NULL DEFAULT 0,
        source TEXT NOT NULL DEFAULT 'manual_or_meta',
        first_seen_at TEXT NOT NULL,
        last_seen_at TEXT NOT NULL,
        UNIQUE(memory_key, meta_ad_id)
    )""",
    """CREATE TABLE IF NOT EXISTS performance_snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        memory_key TEXT NOT NULL CHECK(memory_key IN ('b2b','b2c')),
        snapshot_start TEXT NOT NULL,
        snapshot_end TEXT NOT NULL,
        campaign_id TEXT,
        adset_id TEXT,
        ad_id TEXT,
        campaign_name TEXT,
        adset_name TEXT,
        ad_name TEXT,
        spend REAL DEFAULT 0,
        impressions INTEGER DEFAULT 0,
        reach INTEGER DEFAULT 0,
        frequency REAL DEFAULT 0,
        clicks INTEGER DEFAULT 0,
        inline_link_clicks INTEGER DEFAULT 0,
        landing_page_views INTEGER DEFAULT 0,
        leads INTEGER DEFAULT 0,
        complete_registrations INTEGER DEFAULT 0,
        initiate_checkouts INTEGER DEFAULT 0,
        purchases INTEGER DEFAULT 0,
        purchase_value REAL DEFAULT 0,
        cpm REAL,
        cpc REAL,
        ctr REAL,
        cost_per_lead REAL,
        cost_per_purchase REAL,
        raw_json TEXT,
        collected_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS learning_notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        memory_key TEXT NOT NULL CHECK(memory_key IN ('b2b','b2c','global')),
        note_type TEXT NOT NULL,
        title TEXT NOT NULL,
        evidence TEXT NOT NULL,
        lesson TEXT NOT NULL,
        confidence TEXT NOT NULL CHECK(confidence IN ('low','medium','high')),
        recommended_action TEXT,
        status TEXT NOT NULL DEFAULT 'active',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS weekly_runs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        run_started_at TEXT NOT NULL,
        run_finished_at TEXT,
        status TEXT NOT NULL,
        accounts_checked TEXT,
        summary TEXT,
        report_path TEXT,
        error TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS recommendations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        memory_key TEXT NOT NULL CHECK(memory_key IN ('b2b','b2c')),
        priority TEXT NOT NULL CHECK(priority IN ('urgent','high','medium','low','monitor')),
        category TEXT NOT NULL,
        diagnosis TEXT NOT NULL,
        recommendation TEXT NOT NULL,
        expected_impact TEXT,
        effort TEXT,
        status TEXT NOT NULL DEFAULT 'open',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )"""
]

def main():
    conn = sqlite3.connect(DB_PATH)
    try:
        for sql in SCHEMA:
            conn.execute(sql)
        now = utc_now()
        seed = [
            ('b2b', 'Van Studios', 'B2B', 'Qualified booked calls, sales-qualified leads, and B2B ticket purchases'),
            ('b2c', 'Funnel Junkies', 'B2C', 'Beginner lead generation, community growth, webinar registrations, and B2C purchases'),
            ('global', 'Eugene Meta Agent', 'Shared', 'Shared operating principles only; no mixed account performance facts')
        ]
        for memory_key, business_name, funnel, primary_goal in seed:
            conn.execute("""INSERT INTO memory_spaces(memory_key,business_name,funnel,primary_goal,created_at,updated_at)
                VALUES(?,?,?,?,?,?)
                ON CONFLICT(memory_key) DO UPDATE SET business_name=excluded.business_name, funnel=excluded.funnel,
                primary_goal=excluded.primary_goal, updated_at=excluded.updated_at""",
                (memory_key, business_name, funnel, primary_goal, now, now))
        conn.commit()
    finally:
        conn.close()
    print(f'Initialized memory database: {DB_PATH}')

if __name__ == '__main__':
    main()
