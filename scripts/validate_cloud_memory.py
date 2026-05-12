#!/usr/bin/env python3
import json
import os
import sqlite3
import subprocess
from pathlib import Path

ROOT = Path('/home/ubuntu/eugenes-meta-agent')
DB = ROOT / 'data' / 'meta_agent_memory.sqlite'

def main():
    results = []
    results.append(('project_dir_exists', ROOT.exists(), str(ROOT)))
    results.append(('database_exists', DB.exists(), str(DB)))
    conn = sqlite3.connect(DB)
    tables = [r[0] for r in conn.execute("select name from sqlite_master where type='table' order by name")]
    required = {'memory_spaces','ad_assets','performance_snapshots','learning_notes','recommendations','weekly_runs'}
    results.append(('required_tables_present', required.issubset(set(tables)), ', '.join(tables)))
    spaces = conn.execute('select memory_key,business_name,funnel from memory_spaces order by memory_key').fetchall()
    results.append(('memory_spaces_present', {s[0] for s in spaces} == {'b2b','b2c','global'}, str(spaces)))
    notes_by_space = conn.execute('select memory_key,count(*) from learning_notes group by memory_key order by memory_key').fetchall()
    runs = conn.execute('select id,status,summary,error,report_path from weekly_runs order by id desc limit 3').fetchall()
    results.append(('learning_notes_by_space', True, str(notes_by_space)))
    results.append(('weekly_runs_recorded', len(runs) > 0, str(runs)))
    conn.close()
    cron = subprocess.run(['bash','-lc','crontab -l 2>/dev/null | grep eugenes-meta-agent || true'], capture_output=True, text=True).stdout.strip()
    results.append(('cron_installed', 'run_weekly_learning.sh' in cron, cron))
    private = ROOT / 'secrets.conf'
    mode = oct(private.stat().st_mode & 0o777) if private.exists() else 'missing'
    results.append(('secrets_placeholder_private', private.exists() and mode == '0o600', mode))
    account_cfg = ROOT / 'config' / 'accounts.json'
    try:
        cfg = json.loads(account_cfg.read_text())
        keys = [a.get('memory_key') for a in cfg.get('accounts', [])]
        results.append(('accounts_config_has_b2b_b2c', keys == ['b2b','b2c'], str(keys)))
    except Exception as e:
        results.append(('accounts_config_has_b2b_b2c', False, str(e)))
    print('EUGENE_META_AGENT_CLOUD_VALIDATION')
    for name, ok, detail in results:
        print(f'{name}: {"PASS" if ok else "FAIL"} :: {detail}')

if __name__ == '__main__':
    main()
