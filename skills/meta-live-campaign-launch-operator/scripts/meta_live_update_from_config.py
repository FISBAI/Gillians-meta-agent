#!/usr/bin/env python3
"""Config-driven helper for Meta live campaign update workflows.

This script is intentionally conservative. It supports read-only preflight, payload preview,
and exact-ID batch QA. It also provides helper functions that can be copied into a task-
specific write script for approved live changes.

Usage examples:
  python meta_live_update_from_config.py --config live_update_config.json --mode preview
  python meta_live_update_from_config.py --config live_update_config.json --mode preflight
  python meta_live_update_from_config.py --config live_update_config.json --mode qa

The script never performs write calls unless a future operator intentionally extends it in a
campaign-specific script and has explicit user approval.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

API_VERSION_DEFAULT = "v20.0"


def load_config(path: Path) -> Dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    required = ["ad_account_id", "campaign_id", "api_version", "token_source", "output_dir"]
    missing = [k for k in required if not data.get(k)]
    if missing:
        raise SystemExit(f"Config missing required keys: {', '.join(missing)}")
    return data


def load_token(config: Dict[str, Any]) -> str:
    source = config.get("token_source", {})
    if source.get("env"):
        token = os.environ.get(source["env"], "").strip()
    elif source.get("file"):
        token = Path(source["file"]).read_text(encoding="utf-8").strip()
    else:
        token = ""
    if not token:
        raise SystemExit("No Meta token found. Use token_source.env or token_source.file.")
    return token


def graph_url(config: Dict[str, Any], path: str, *, video: bool = False) -> str:
    api_version = config.get("api_version") or API_VERSION_DEFAULT
    host = "https://graph-video.facebook.com" if video else "https://graph.facebook.com"
    path = path.lstrip("/")
    return f"{host}/{api_version}/{path}"


def scrub(obj: Any, token: str) -> Any:
    if isinstance(obj, dict):
        return {k: scrub(v, token) for k, v in obj.items() if k != "access_token"}
    if isinstance(obj, list):
        return [scrub(v, token) for v in obj]
    if isinstance(obj, str):
        return obj.replace(token, "[REDACTED]")
    return obj


def graph_get(config: Dict[str, Any], token: str, object_id: str, fields: str) -> Dict[str, Any]:
    r = requests.get(graph_url(config, object_id), params={"access_token": token, "fields": fields}, timeout=120)
    try:
        body = r.json()
    except Exception:
        body = {"raw": r.text[:3000]}
    return {"ok": r.ok, "status_code": r.status_code, "body": scrub(body, token)}


def batch_get(config: Dict[str, Any], token: str, requests_list: List[Dict[str, str]]) -> Dict[str, Any]:
    r = requests.post(
        graph_url(config, "/"),
        data={"access_token": token, "batch": json.dumps(requests_list)},
        timeout=120,
    )
    try:
        raw = r.json()
    except Exception:
        raw = {"raw": r.text[:3000]}
    parsed = []
    if r.ok and isinstance(raw, list):
        for item in raw:
            body_text = item.get("body", "{}")
            try:
                body = json.loads(body_text)
            except Exception:
                body = {"raw_body": body_text}
            parsed.append({"code": item.get("code"), "body": scrub(body, token)})
    return {"ok": r.ok, "status_code": r.status_code, "raw": scrub(raw, token), "parsed": parsed}


def extract_thumbnail(video_path: Path, out_path: Path, second: float = 1.0) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-ss", str(second), "-i", str(video_path), "-frames:v", "1", "-q:v", "2", str(out_path)]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return out_path


def build_preview(config: Dict[str, Any]) -> Dict[str, Any]:
    change = config.get("change", {})
    creative = config.get("creative", {})
    new_adset = config.get("new_adset", {})
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "intent": change.get("intent", "READ_ONLY_OR_DRAFT_UNTIL_USER_APPROVES"),
        "campaign_id": config.get("campaign_id"),
        "existing_objects": config.get("existing_objects", {}),
        "requested_url": creative.get("destination_url"),
        "requested_headline": creative.get("headline"),
        "new_video_path": creative.get("video_path"),
        "new_adset": {
            "name": new_adset.get("name"),
            "daily_budget_minor_units": new_adset.get("daily_budget_minor_units"),
            "end_time": new_adset.get("end_time"),
            "status_if_approved": new_adset.get("status_if_approved", "ACTIVE"),
        },
        "safety": {
            "requires_explicit_user_approval_for_writes": True,
            "activate_only_scoped_objects": True,
            "do_not_include_token_in_outputs": True,
        },
    }


def run_preflight(config: Dict[str, Any], token: str) -> Dict[str, Any]:
    ids = config.get("existing_objects", {})
    checks = {
        "campaign": (config["campaign_id"], "id,name,status,effective_status,objective"),
        "existing_adset": (ids.get("adset_id"), "id,name,status,effective_status,configured_status,daily_budget,start_time,end_time,promoted_object,targeting,attribution_spec"),
        "existing_ad": (ids.get("ad_id"), "id,name,status,effective_status,configured_status,creative,adset_id,campaign_id"),
        "existing_creative": (ids.get("creative_id"), "id,name,object_story_spec,status"),
    }
    result = {"generated_at": datetime.now(timezone.utc).isoformat(), "checks": {}}
    for label, (object_id, fields) in checks.items():
        if object_id:
            result["checks"][label] = graph_get(config, token, object_id, fields)
    return result


def run_qa(config: Dict[str, Any], token: str) -> Dict[str, Any]:
    ids = config.get("existing_objects", {}) | config.get("created_objects", {})
    batch = []
    labels = []
    fields_by_label = {
        "campaign_id": "id,name,status,effective_status,objective",
        "existing_adset_id": "id,name,status,effective_status,configured_status,daily_budget,start_time,end_time",
        "existing_ad_id": "id,name,status,effective_status,configured_status,creative,adset_id,campaign_id",
        "existing_creative_id": "id,name,object_story_spec,status",
        "new_adset_id": "id,name,status,effective_status,configured_status,daily_budget,start_time,end_time,promoted_object,targeting,attribution_spec",
        "new_ad_id": "id,name,status,effective_status,configured_status,creative,adset_id,campaign_id",
        "new_creative_id": "id,name,object_story_spec,status",
        "new_video_id": "id,title,status,created_time",
    }
    merged = {"campaign_id": config.get("campaign_id"), **ids}
    for key, fields in fields_by_label.items():
        object_id = merged.get(key)
        if object_id:
            labels.append(key)
            batch.append({"method": "GET", "relative_url": f"{object_id}?fields={fields}"})
    raw = batch_get(config, token, batch)
    return {"generated_at": datetime.now(timezone.utc).isoformat(), "labels": labels, "batch": batch, "result": raw}


def write_output(config: Dict[str, Any], mode: str, data: Dict[str, Any]) -> Path:
    out_dir = Path(config["output_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"meta_live_update_{mode}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    out_file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return out_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Meta live campaign update helper")
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--mode", required=True, choices=["preview", "preflight", "qa"])
    args = parser.parse_args()

    config = load_config(args.config)
    if args.mode == "preview":
        data = build_preview(config)
    else:
        token = load_token(config)
        data = run_preflight(config, token) if args.mode == "preflight" else run_qa(config, token)
    out_file = write_output(config, args.mode, data)
    print(json.dumps({"ok": True, "mode": args.mode, "output_file": str(out_file)}, indent=2))


if __name__ == "__main__":
    main()
