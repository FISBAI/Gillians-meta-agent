# Dashboard Config Integration

## Overview

The Content Command Centre dashboard (fj-content-dashboard) exposes all config via tRPC endpoints. The weekly automation script should pull live config from the deployed dashboard API instead of using hardcoded values. This makes the operator fully driven by what Eugene configures in the UI.

## Dashboard API Base URL

The deployed dashboard URL is stored in the scheduled task environment as `$SCHEDULED_TASK_ENDPOINT_BASE`. In manual runs, use the deployed URL directly:
```
https://fjcontentdash-x66d2a99.manus.space
```

## Authentication

All config endpoints are `protectedProcedure` — they require a session cookie. In scheduled task context, use `$SCHEDULED_TASK_COOKIE`. In manual runs, the user must be logged in.

For the weekly automation script running as a scheduled task, pass the cookie in all requests:
```python
HEADERS = {
    "Cookie": f"app_session_id={os.environ.get('SCHEDULED_TASK_COOKIE', '')}",
    "Content-Type": "application/json"
}
```

## Fetching Config via tRPC HTTP

tRPC queries use GET with `input` as a URL-encoded JSON param:

```python
import urllib.request, urllib.parse, json

BASE = os.environ.get("SCHEDULED_TASK_ENDPOINT_BASE", "https://fjcontentdash-x66d2a99.manus.space")

def trpc_query(procedure: str, input_data: dict = None) -> dict:
    url = f"{BASE}/api/trpc/{procedure}"
    if input_data:
        url += "?input=" + urllib.parse.quote(json.dumps({"json": input_data}))
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read())
    return data.get("result", {}).get("data", {}).get("json", {})
```

## Available Config Endpoints

### Channels (post counts per channel)
```python
channels = trpc_query("channels.list")
# Returns: [{id, name, platform, brand, feedPostCount, storyCount, enabled, accountHandle}]
# Filter: [c for c in channels if c["enabled"]]
```

### Brand Voice (tone, keywords, audience per brand)
```python
fj_voice = trpc_query("brandVoice.get", {"brand": "b2c"})
van_voice = trpc_query("brandVoice.get", {"brand": "b2b"})
# Returns: {tone, keywords, avoidWords, targetAudience, primaryOffer, uniqueValueProp}
```

### Post Type Config (content mix per brand)
```python
post_types = trpc_query("postTypeConfig.list")
# Returns: [{brand, postType, count, copyAngle, destinationUrl}]
# Group by brand: {b2c: [...], b2b: [...]}
```

### CTA Config (call-to-action templates)
```python
ctas = trpc_query("ctaConfig.list")
# Returns: [{brand, ctaType, ctaText, destinationUrl, platform, active}]
# Filter: [c for c in ctas if c["active"]]
```

### Active Events (promotions with lead time)
```python
events = trpc_query("events.list")
now_ms = int(time.time() * 1000)
active_events = [
    e for e in events
    if e["active"]
    and e["startDate"] - (e["leadTimeDays"] * 86400000) <= now_ms <= e["endDate"]
]
```

### Active Specials (day-of-week recurring)
```python
specials = trpc_query("specials.list")
today_dow = datetime.now().weekday()  # 0=Monday in Python, 0=Sunday in DB
active_specials = [s for s in specials if s["active"]]
```

### Influencers (for inspiration context)
```python
influencers = trpc_query("influencers.list")
active_influencers = [i for i in influencers if i["active"]]
# Use names/handles as context in copy prompts
```

### Research Sources (RSS/Reddit feeds)
```python
sources = trpc_query("researchSources.list")
enabled_sources = [s for s in sources if s["enabled"]]
# Use URLs for trend research
```

### Content Settings (global key-value config)
```python
settings = trpc_query("contentSettings.list")
settings_map = {s["key"]: s["value"] for s in settings}
# Keys: schedule_day, schedule_time, default_language, hashtag_strategy, ai_creativity_level
```

## Building the Config Object

Assemble all config into a single dict at the start of the automation run:

```python
def fetch_dashboard_config() -> dict:
    channels = [c for c in trpc_query("channels.list") if c.get("enabled")]
    post_types = trpc_query("postTypeConfig.list")
    ctas = [c for c in trpc_query("ctaConfig.list") if c.get("active")]
    fj_voice = trpc_query("brandVoice.get", {"brand": "b2c"})
    van_voice = trpc_query("brandVoice.get", {"brand": "b2b"})
    events = trpc_query("events.list")
    specials = trpc_query("specials.list")
    influencers = [i for i in trpc_query("influencers.list") if i.get("active")]
    sources = [s for s in trpc_query("researchSources.list") if s.get("enabled")]
    settings_list = trpc_query("contentSettings.list")
    settings = {s["key"]: s["value"] for s in settings_list}

    now_ms = int(time.time() * 1000)
    active_events = [
        e for e in events
        if e.get("active") and
        e["startDate"] - (e.get("leadTimeDays", 7) * 86400000) <= now_ms <= e["endDate"]
    ]

    return {
        "channels": channels,
        "post_types": post_types,
        "ctas": ctas,
        "brand_voice": {"b2c": fj_voice, "b2b": van_voice},
        "active_events": active_events,
        "specials": [s for s in specials if s.get("active")],
        "influencers": influencers,
        "research_sources": sources,
        "settings": settings,
    }
```

## Fallback When Dashboard is Unavailable

Always provide hardcoded fallback defaults in case the dashboard API is unreachable:

```python
try:
    config = fetch_dashboard_config()
    print("[Config] Loaded from dashboard API")
except Exception as e:
    print(f"[Config] Dashboard unavailable ({e}), using defaults")
    config = DEFAULT_CONFIG  # hardcoded fallback dict
```

## Using Config in Copy Generation

Pass the config into the LLM system prompt:

```python
def build_system_prompt(brand: str, config: dict) -> str:
    voice = config["brand_voice"].get(brand, {})
    events_str = ", ".join(e["eventName"] for e in config["active_events"]) or "None"
    influencers_str = ", ".join(i["handle"] for i in config["influencers"][:5]) or "None"
    ctas = [c for c in config["ctas"] if c["brand"] == brand]
    cta_str = " | ".join(f"{c['ctaText']} → {c['destinationUrl']}" for c in ctas[:3])

    return f"""You are a social media copywriter for {brand.upper()}.

TONE: {voice.get('tone', 'motivational, direct, results-focused')}
POWER KEYWORDS: {voice.get('keywords', '')}
AVOID: {voice.get('avoidWords', '')}
TARGET AUDIENCE: {voice.get('targetAudience', '')}
PRIMARY OFFER: {voice.get('primaryOffer', '')}
UNIQUE VALUE PROP: {voice.get('uniqueValueProp', '')}

ACTIVE PROMOTIONS: {events_str}
INSPIRATION ACCOUNTS: {influencers_str}
CTAs TO USE: {cta_str}

Write posts that match the tone exactly. Never use words in the AVOID list."""
```
