# Meta API Payload Patterns for Safe Paused Campaign Builds

Use this reference when writing campaign creation scripts for the `meta-safe-campaign-builder` skill. Keep scripts parameterized and avoid hardcoded user-specific IDs unless resuming a known partial build.

## Recommended Script State Model

Every script should write a JSON result file with this structure so later steps can resume safely.

```json
{
  "started_at": "ISO-8601 UTC timestamp",
  "api_version": "v20.0",
  "ad_account": "act_...",
  "status_intent": "PAUSED_ONLY",
  "objects": {
    "campaign_id": null,
    "adset_id": null,
    "video_id": null,
    "thumbnail_image_hash": null,
    "creative_id": null,
    "ad_id": null
  },
  "requests": [],
  "gets": [],
  "errors": [],
  "qa": {}
}
```

Always scrub `access_token` values before writing logs. Include failed responses because Meta error subcodes are often the fastest route to diagnosis.

## Campaign Payload Pattern

Use campaign-level status `PAUSED`. When using ad-set-level budget, do not also force campaign-level bid strategy unless Meta specifically requires it for that structure.

```python
campaign_payload = {
    "name": campaign_name,
    "objective": "OUTCOME_SALES",
    "status": "PAUSED",
    "buying_type": "AUCTION",
    "special_ad_categories": json.dumps([]),
}
```

## Ad Set Payload Pattern

Use minor currency units for `daily_budget`. For ZAR, R1,000 is usually `100000`. Put the conversion event in `promoted_object` and confirm the pixel ID before writing.

```python
adset_payload = {
    "name": adset_name,
    "campaign_id": campaign_id,
    "status": "PAUSED",
    "daily_budget": "100000",
    "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
    "billing_event": "IMPRESSIONS",
    "optimization_goal": "OFFSITE_CONVERSIONS",
    "promoted_object": json.dumps({
        "pixel_id": pixel_id,
        "custom_event_type": "PURCHASE"
    }),
    "attribution_spec": json.dumps([
        {"event_type": "CLICK_THROUGH", "window_days": 7},
        {"event_type": "VIEW_THROUGH", "window_days": 1}
    ]),
    "targeting": json.dumps({
        "age_min": 18,
        "age_max": 65,
        "geo_locations": {"countries": ["ZA"], "location_types": ["home", "recent"]},
        "targeting_automation": {"advantage_audience": 1}
    })
}
```

## Chunked Video Upload Pattern

For larger files, call `https://graph-video.facebook.com/{version}/act_{ad_account_id}/advideos` with upload phases.

```python
start = post_video("/act_{ad_account_id}/advideos", {
    "upload_phase": "start",
    "file_size": file_size
})

while start_offset != end_offset:
    transfer = post_video(
        "/act_{ad_account_id}/advideos",
        {"upload_phase": "transfer", "upload_session_id": session_id, "start_offset": start_offset},
        files={"video_file_chunk": open_chunk(...)}
    )
    start_offset = transfer["start_offset"]
    end_offset = transfer["end_offset"]

finish = post_video("/act_{ad_account_id}/advideos", {
    "upload_phase": "finish",
    "upload_session_id": session_id,
    "title": video_title,
    "name": video_name
})
```

After finish, query only safe fields first: `id,title,status,created_time`.

## Thumbnail Pattern

If Meta requires a thumbnail, extract a still frame and upload it as an ad image.

```bash
ffmpeg -y -ss 00:00:02 -i input_video.mov -frames:v 1 -q:v 2 thumbnail.jpg
```

```python
with open(thumbnail_path, "rb") as fh:
    image_resp = post(f"/{ad_account}/adimages", files={"filename": ("thumbnail.jpg", fh, "image/jpeg")})
image_hash = next(iter(image_resp["images"].values()))["hash"]
```

## Video Creative Payload Pattern

```python
object_story_spec = {
    "page_id": page_id,
    "instagram_user_id": instagram_actor_id,
    "video_data": {
        "video_id": video_id,
        "image_hash": image_hash,
        "title": headline,
        "message": primary_text,
        "link_description": description,
        "call_to_action": {"type": "SIGN_UP", "value": {"link": destination_url}}
    }
}

creative_payload = {
    "name": creative_name,
    "object_story_spec": json.dumps(object_story_spec)
}
```

## Paused Ad Payload Pattern

```python
ad_payload = {
    "name": ad_name,
    "adset_id": adset_id,
    "creative": json.dumps({"creative_id": creative_id}),
    "status": "PAUSED"
}
```

## Resume Logic

If a previous run created a campaign or ad set, the next script should load the result JSON and continue from `objects`. Never create a new campaign unless the user explicitly wants a duplicate test structure.

## Common Error Decisions

| Meta Error | Meaning | Next Step |
|---|---|---|
| `Please specify one of image_hash or image_url` | Video creative lacks thumbnail. | Upload thumbnail and retry creative once. |
| `app ... development mode` | App cannot create the ad creative post. | Stop; app must be public/live or finish manually. |
| `User request limit reached` | Ad account call limit. | Stop and retry later. |
| Invalid `processing_progress` field | Unsupported field request. | Query safe fields only. |
