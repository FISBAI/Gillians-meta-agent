#!/usr/bin/env python3
"""Summarize Meta Marketing MCP insight JSON files into audit-ready CSV tables.

Usage:
  python summarize_meta_insights.py --input /path/to/result1.json /path/to/result2.json --output /tmp/meta_summary.csv

The script is intentionally tolerant of MCP wrapper formats. It extracts rows from common keys such as
`data`, `result.data`, and nested JSON strings, then normalizes common Meta insight fields.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any, Iterable


def load_json(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    obj = json.loads(text)
    # Some MCP outputs wrap JSON as a string field.
    if isinstance(obj, dict):
        for key in ("content", "result", "output"):
            value = obj.get(key)
            if isinstance(value, str):
                try:
                    return json.loads(value)
                except Exception:
                    pass
    return obj


def find_rows(obj: Any) -> list[dict[str, Any]]:
    if isinstance(obj, list) and all(isinstance(x, dict) for x in obj):
        return obj
    if isinstance(obj, dict):
        for key in ("data", "results", "insights"):
            value = obj.get(key)
            if isinstance(value, list):
                return [x for x in value if isinstance(x, dict)]
            if isinstance(value, dict):
                rows = find_rows(value)
                if rows:
                    return rows
        for value in obj.values():
            rows = find_rows(value)
            if rows:
                return rows
    return []


def action_value(row: dict[str, Any], action_type: str) -> float:
    actions = row.get("actions") or row.get("conversions") or []
    if not isinstance(actions, list):
        return 0.0
    total = 0.0
    for item in actions:
        if isinstance(item, dict) and item.get("action_type") == action_type:
            try:
                total += float(item.get("value", 0) or 0)
            except Exception:
                pass
    return total


def fnum(value: Any) -> float:
    try:
        return float(value or 0)
    except Exception:
        return 0.0


def normalize_row(source: Path, row: dict[str, Any]) -> dict[str, Any]:
    purchases = action_value(row, "purchase") or action_value(row, "omni_purchase")
    leads = action_value(row, "lead") or action_value(row, "onsite_conversion.lead_grouped")
    lpvs = action_value(row, "landing_page_view")
    spend = fnum(row.get("spend"))
    clicks = fnum(row.get("clicks"))
    impressions = fnum(row.get("impressions"))
    return {
        "source_file": str(source),
        "campaign_name": row.get("campaign_name", ""),
        "adset_name": row.get("adset_name", ""),
        "ad_name": row.get("ad_name", ""),
        "spend": round(spend, 2),
        "impressions": int(impressions),
        "clicks": int(clicks),
        "ctr": fnum(row.get("ctr")),
        "cpm": fnum(row.get("cpm")),
        "cpc": fnum(row.get("cpc")),
        "frequency": fnum(row.get("frequency")),
        "landing_page_views": lpvs,
        "leads": leads,
        "purchases": purchases,
        "cost_per_purchase": round(spend / purchases, 2) if purchases else "",
        "cost_per_lead": round(spend / leads, 2) if leads else "",
        "date_start": row.get("date_start", ""),
        "date_stop": row.get("date_stop", ""),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", nargs="+", required=True, help="Meta MCP result JSON files")
    parser.add_argument("--output", required=True, help="Output CSV path")
    args = parser.parse_args()

    rows: list[dict[str, Any]] = []
    for input_path in args.input:
        path = Path(input_path)
        obj = load_json(path)
        for row in find_rows(obj):
            rows.append(normalize_row(path, row))

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "source_file", "campaign_name", "adset_name", "ad_name", "spend", "impressions", "clicks",
        "ctr", "cpm", "cpc", "frequency", "landing_page_views", "leads", "purchases",
        "cost_per_purchase", "cost_per_lead", "date_start", "date_stop"
    ]
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {output}")


if __name__ == "__main__":
    main()
