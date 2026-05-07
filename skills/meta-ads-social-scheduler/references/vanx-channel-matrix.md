# VanX Channel Matrix & GHL Social Planner API

## Table of Contents
1. Fetching Connected Account IDs
2. Channel Routing Matrix (Funnel Junkies)
3. Scheduling a Post via API
4. Uploading Images to GHL Media Library
5. Story Posts
6. Carousel Posts
7. Common Errors & Limitations

---

## 1. Fetching Connected Account IDs

```python
import requests

GHL_KEY = "pit-XXXXXXXX"  # stored in VANX_API_KEY secret
LOCATION_ID = "XXXXXXXX"  # GHL sub-account location ID

headers = {"Authorization": f"Bearer {GHL_KEY}", "Version": "2021-07-28"}

r = requests.get(
    f"https://services.leadconnectorhq.com/social-media-posting/oauth/{LOCATION_ID}/accounts",
    headers=headers
)
accounts = r.json()["accounts"]
# Each account: { id, name, type: "facebook"|"instagram"|"tiktok"|"twitter"|"linkedin"|"pinterest"|"youtube" }
```

Save account IDs to a JSON config file so they don't need to be re-fetched every run.

---

## 2. Channel Routing Matrix (Funnel Junkies)

Update this table when accounts change. Fetch fresh IDs with the endpoint above.

| Account Name | Platform | Brand | Content Type |
|---|---|---|---|
| Work from NoWhere - Funnel Junkies | facebook | B2C | Feed + Stories |
| Experiences Matter | facebook | B2C | Feed |
| ecomm_adventures | instagram | BRAND | Feed + Stories + Reels |
| Van Studios | facebook | B2B | Feed + Reels |
| van studios | twitter | B2B | Feed |
| Van_Studio | pinterest | B2B | Feed + Carousels |
| Van studios LinkedIn | linkedin | B2B | Feed (long copy) |
| funnel_junkies TikTok | tiktok | REELS | Reels only (video required) |
| YouTube Shorts | youtube | REELS | Shorts only (video required) |

**Routing rules:**
- B2C feed posts → FJ Facebook + Experiences Matter + Twitter + Pinterest
- B2C stories → FJ Facebook stories + ecomm_adventures Instagram stories
- B2B feed posts → Van Studios Facebook + Twitter + Pinterest + LinkedIn
- IG brand posts → ecomm_adventures Instagram feed
- Carousels → FJ Facebook + Van Studios Facebook + ecomm_adventures IG + Pinterest
- Reels → TikTok + IG Reels + FJ Facebook Reels + Van Studios Facebook Reels + YouTube Shorts

---

## 3. Scheduling a Post via API

```python
import datetime

def schedule_post(account_ids: list, content: str, scheduled_at: datetime.datetime,
                  media_urls: list = None, post_type: str = "Feed"):
    payload = {
        "locationId": LOCATION_ID,
        "accountIds": account_ids,
        "content": content,
        "scheduledAt": scheduled_at.strftime("%Y-%m-%dT%H:%M:%S+02:00"),  # SAST
        "media": [{"url": url, "type": "photo"} for url in (media_urls or [])],
        "type": post_type,  # "Feed" | "Story" | "Reel"
    }
    r = requests.post(
        "https://services.leadconnectorhq.com/social-media-posting/posts",
        headers={**headers, "Content-Type": "application/json"},
        json=payload
    )
    return r.json()
```

**Critical:** `media` must always be present as an array — use `[]` when no image. Omitting it causes a 422 error.

**Scheduling slots (SAST):** 09:00, 11:00, 14:00, 16:00 — 4 posts per day.

---

## 4. Uploading Images to GHL Media Library

```python
def upload_image_to_ghl(image_url: str, filename: str) -> str:
    """Upload a remote image URL to GHL media library. Returns hosted URL."""
    r = requests.post(
        f"https://services.leadconnectorhq.com/medias/upload-file",
        headers=headers,
        json={
            "locationId": LOCATION_ID,
            "url": image_url,
            "name": filename,
            "type": "image/jpeg"
        }
    )
    return r.json().get("url", image_url)  # fallback to original URL if upload fails
```

Always upload images before scheduling — direct AI-generation URLs may expire.

---

## 5. Story Posts

Stories use the same endpoint with `"type": "Story"`. Keep story content short (1–2 sentences max). Story cadence: 5–6 per week per account, majority value posts, minority CTAs.

---

## 6. Carousel Posts

GHL Social Planner does not natively support multi-image carousel scheduling via API. Workaround:

1. Generate each carousel slide as a separate image (1080×1080)
2. Schedule as a single post with **multiple images** in the `media` array (up to 10)
3. Facebook and Instagram will render these as a swipeable carousel

```python
media = [{"url": slide_url, "type": "photo"} for slide_url in slide_urls]
# slide_urls[-1] should be the CTA/follow slide
```

Carousel cadence: 2 per week — Tuesday (AI/news topic) and Thursday (tips topic).

---

## 7. Common Errors & Limitations

| Error | Cause | Fix |
|---|---|---|
| 422 `media must be an array` | `media` field omitted | Always include `"media": []` |
| 401 Unauthorized | GHL API key expired | Regenerate in VanX → Settings → API Keys |
| TikTok 400 | Text-only post sent to TikTok | TikTok requires video; skip or use video file |
| YouTube 400 | Text-only post sent to YouTube | YouTube Shorts requires video; skip or use video file |
| Post not appearing | Scheduled time is in the past | Always schedule at least 15 min in the future |
