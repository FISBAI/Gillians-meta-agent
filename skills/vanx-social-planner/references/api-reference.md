# VanX / GHL Social Planner API Reference

## Base URL
```
https://services.leadconnectorhq.com/social-media-posting
```

## Authentication
All requests require:
```
Authorization: Bearer <GHL_PRIVATE_INTEGRATION_KEY>
Version: 2021-07-28
Content-Type: application/json
```

The key must have these scopes:
- `socialplanner/post.write`
- `socialplanner/post.readonly`
- `socialplanner/account.readonly`
- `socialplanner/oauth.readonly`

---

## Endpoints

### GET Connected Accounts
```
GET /{locationId}/accounts
```
Returns all connected social media accounts for the location.

**Response fields per account:**
- `id` — account ID used in `accountIds` when posting
- `name` — display name
- `platform` — `facebook`, `instagram`, `tiktok`, `pinterest`, `youtube`, `linkedin`, `twitter`, `gmb`
- `type` — `page`, `profile`, `channel`
- `status` — `active`, `expired`, `disconnected`

**Filter for active only:**
```python
active = [a for a in accounts if a.get('status') == 'active']
```

### POST Create Post
```
POST /{locationId}/posts
```

**Required fields:**
```json
{
  "accountIds": ["<account_id>"],
  "type": "post",
  "userId": "<ghl_user_id>",
  "status": "scheduled",
  "scheduleDate": "2026-04-29T10:00:00Z"
}
```

**Optional fields:**
```json
{
  "summary": "Caption text with #hashtags",
  "media": [
    {
      "url": "https://cdn.example.com/image.jpg",
      "type": "image/jpeg"
    }
  ],
  "createdBy": "<ghl_user_id>",
  "followUpComment": "First comment text",
  "tiktokPostDetails": {
    "privacyLevel": "PUBLIC_TO_EVERYONE",
    "enableComment": true,
    "enableDuet": false
  },
  "pinterestPostDetails": {
    "title": "Pin title",
    "link": "https://yoursite.com",
    "boardIds": {}
  }
}
```

**`type` values:** `post` | `story` | `reel`
**`status` values:** `draft` | `scheduled` | `published`

**Important constraints:**
- Stories: `summary` (caption) is NOT supported for Instagram/Facebook stories
- Reels: require exactly 1 video file
- Facebook/LinkedIn: content OR media required (at least one)
- TikTok: requires `tiktokPostDetails.privacyLevel`
- `scheduleDate` must be a future UTC ISO 8601 timestamp

### GET Users (to get userId)
```
GET https://services.leadconnectorhq.com/users/?locationId={locationId}
```
Returns all users. Use the `id` field as `userId` in post payloads.

---

## Eugene's VanX Account Details

**Location ID:** `0v8hTB0RC0jAGJhoB4Jr` (VAN Studios sub-account)
**Eugene's User ID:** `pFeaeTg6P4b5E1S1Qjva`

### Active Connected Channels (as of Apr 2026)

| Account Name | Platform | Account ID |
|---|---|---|
| Work from NoWhere - Funnel Junkies | Facebook Page | `69f0cb665ff0f94b4c9da59a_0v8hTB0RC0jAGJhoB4Jr_723614524168665_page` |
| Van Studios | Facebook Page | `666d83aa8f5bbba3c14a4bcb_0v8hTB0RC0jAGJhoB4Jr_107714164912242_page` |
| Experiences Matter | Facebook Page | `666d83aa8f5bbba3c14a4bcb_0v8hTB0RC0jAGJhoB4Jr_experiences_page` |
| ecomm_adventures | Instagram | `666d83da817c7d20e1090f84_0v8hTB0RC0jAGJhoB4Jr_17841400335917199` |
| Funnel Junkies | TikTok | `6704fe0b82eb2877f6add6d4_0v8hTB0RC0jAGJhoB4Jr_tiktok` |
| Van_Studio | Pinterest | `6704fe2982eb2877f6add6dd_0v8hTB0RC0jAGJhoB4Jr_1011128691247486505_profile` |
| Funnel Junkies | YouTube | `youtube_fj_0v8hTB0RC0jAGJhoB4Jr` |

### Expired Channels (need reconnecting in VanX → Social Planner → Settings)
- LinkedIn — Van studios
- Twitter/X — van studios

---

## Common Errors

| Error | Cause | Fix |
|---|---|---|
| 401 Unauthorized | Token missing scope | Regenerate key with `socialplanner/post.write` scope |
| 422 Validation Error | Wrong field name or missing required field | Check `type`, `userId`, `accountIds` are present |
| "Caption not supported" | Story post with `summary` set | Remove `summary` for story posts |
| "scheduleDate required" | Status is `scheduled` but no date | Add `scheduleDate` as future UTC ISO timestamp |
