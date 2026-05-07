# Content Mix Calculator

## Overview

The content mix is driven entirely by what is configured in the Content Command Centre dashboard. This reference explains how to translate dashboard config into a concrete weekly content plan.

## Step 1: Build Channel Map

Group enabled channels by brand:

```python
def build_channel_map(channels: list) -> dict:
    """Returns {brand: [channel, ...]} for enabled channels only."""
    result = {"b2c": [], "b2b": [], "brand": []}
    for ch in channels:
        brand = ch.get("brand", "b2c")
        result.setdefault(brand, []).append(ch)
    return result
```

## Step 2: Calculate Total Posts Per Brand

Sum feedPostCount across all enabled channels for each brand:

```python
def total_posts_for_brand(channels: list, brand: str) -> int:
    return sum(
        ch.get("feedPostCount", 0)
        for ch in channels
        if ch.get("brand") == brand and ch.get("enabled")
    )
```

**Example output from default config:**
| Brand | Channels | Posts/Week | Stories/Week |
|---|---|---|---|
| B2C (Funnel Junkies) | Facebook, Instagram | 20 | 10 |
| B2B (VAN Studios) | Facebook, LinkedIn | 20 | 5 |
| Brand (ecomm_adventures) | Instagram | 5 | 5 |

## Step 3: Build Post Type Distribution

Use the `postTypeConfig` table to determine how many posts of each type to generate per brand:

```python
def build_post_type_plan(post_types: list, brand: str, total: int) -> list:
    """
    Returns a list of (postType, count, copyAngle) tuples for the brand.
    Scales counts proportionally if total doesn't match sum.
    """
    brand_types = [pt for pt in post_types if pt["brand"] == brand]
    configured_total = sum(pt["count"] for pt in brand_types)

    plan = []
    for pt in brand_types:
        scaled = round((pt["count"] / configured_total) * total) if configured_total > 0 else 0
        plan.append({
            "type": pt["postType"],
            "count": scaled,
            "angle": pt.get("copyAngle", ""),
            "url": pt.get("destinationUrl", "")
        })
    return plan
```

**Default B2C post type distribution (20 posts):**
| Type | Count | Copy Angle |
|---|---|---|
| Educational | 5 | Teach one actionable concept |
| Social Proof / Testimonial | 4 | Real result, real person |
| Problem Agitation | 4 | Name the pain, amplify it |
| CTA / Offer | 4 | Direct offer with clear outcome |
| Behind the Scenes | 3 | Authenticity and process |

## Step 4: Assign Posts to Channels

Distribute posts across channels for the brand:

```python
def assign_posts_to_channels(posts: list, channels: list, brand: str) -> dict:
    """
    Returns {channel_name: [post, ...]} distributing posts evenly.
    Respects feedPostCount per channel.
    """
    brand_channels = [c for c in channels if c["brand"] == brand and c["enabled"]]
    if not brand_channels:
        return {}

    assignment = {c["name"]: [] for c in brand_channels}
    total_capacity = sum(c.get("feedPostCount", 0) for c in brand_channels)

    post_idx = 0
    for ch in brand_channels:
        count = ch.get("feedPostCount", 0)
        share = round((count / total_capacity) * len(posts)) if total_capacity > 0 else 0
        assignment[ch["name"]] = posts[post_idx:post_idx + share]
        post_idx += share

    return assignment
```

## Step 5: Schedule Posts Across the Week

Spread posts evenly across Monday–Friday (or Monday–Sunday based on `schedule_day` setting):

```python
from datetime import datetime, timedelta

def build_weekly_schedule(posts: list, start_date: datetime, days: int = 5) -> list:
    """
    Assigns a publish_date to each post, spread evenly across `days` days.
    Returns posts with publish_date added.
    """
    if not posts:
        return []

    posts_per_day = max(1, len(posts) // days)
    scheduled = []
    day_offset = 0
    count_today = 0

    for i, post in enumerate(posts):
        publish_date = start_date + timedelta(days=day_offset)
        post["publish_date"] = publish_date.strftime("%Y-%m-%d")
        post["publish_time"] = "09:00" if count_today == 0 else "15:00"
        scheduled.append(post)
        count_today += 1
        if count_today >= posts_per_day and day_offset < days - 1:
            day_offset += 1
            count_today = 0

    return scheduled
```

## Step 6: Inject Active Events and Specials

Replace or supplement posts with event-specific content when promotions are active:

```python
def inject_event_content(posts: list, active_events: list, specials: list) -> list:
    """
    Replaces the last N posts with event-specific posts.
    N = number of active events (max 3 replacements per brand).
    """
    if not active_events and not specials:
        return posts

    injected = list(posts)
    replace_idx = len(posts) - 1

    for event in active_events[:3]:
        if replace_idx < 0:
            break
        injected[replace_idx] = {
            **injected[replace_idx],
            "type": "Event Promotion",
            "event_name": event["eventName"],
            "event_offer": event.get("offer", ""),
            "content_angle": event.get("contentAngle", ""),
            "inject_reason": f"Active promotion: {event['eventName']}"
        }
        replace_idx -= 1

    return injected
```

## Full Content Plan Output Format

Each post in the final plan should have:
```python
{
    "id": "b2c_001",
    "brand": "b2c",
    "channel": "Funnel Junkies Facebook",
    "platform": "facebook",
    "type": "Educational",
    "copy_angle": "Teach one actionable concept",
    "publish_date": "2026-05-04",
    "publish_time": "09:00",
    "hook": "",        # filled by LLM
    "caption": "",     # filled by LLM
    "cta": "",         # filled by LLM
    "hashtags": [],    # filled by LLM
    "image_prompt": "", # filled by LLM
    "image_path": "",  # filled by image generator
    "drive_url": "",   # filled after upload
}
```
