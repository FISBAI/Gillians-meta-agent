#!/usr/bin/env bash
set -euo pipefail
cd /home/ubuntu/eugenes-meta-agent
if [ -f /home/ubuntu/eugenes-meta-agent/secrets.conf ]; then
  set -a
  source /home/ubuntu/eugenes-meta-agent/secrets.conf
  set +a
fi
python3 /home/ubuntu/eugenes-meta-agent/scripts/weekly_ad_learning.py >> /home/ubuntu/eugenes-meta-agent/logs/weekly_learning.log 2>&1
