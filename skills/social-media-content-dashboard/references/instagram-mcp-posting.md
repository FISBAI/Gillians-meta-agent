# Instagram MCP Posting Reference

## Available Tools

List tools: `manus-mcp-cli tool list --server instagram`

Key tools:
- `get_account_info` — returns username, followers, account ID
- `create_instagram` — publish feed post or story
- `get_posts` — list recent posts
- `get_post_insights` — engagement metrics per post

## Posting a Feed Post

```bash
manus-mcp-cli tool call create_instagram --server instagram --input '{
  "image_url": "https://your-public-image-url.jpg",
  "caption": "Your caption text here #hashtags",
  "post_type": "feed"
}'
```

## Posting a Story

```bash
manus-mcp-cli tool call create_instagram --server instagram --input '{
  "image_url": "https://your-public-image-url.jpg",
  "post_type": "story"
}'
```

## Image Requirements

- **Feed post:** 1:1 square (1080×1080px) or 4:5 portrait (1080×1350px)
- **Story:** 9:16 vertical (1080×1920px)
- Image must be publicly accessible via HTTPS URL
- Use `manus-upload-file /path/to/image.png` to get a public URL before posting

## Workflow: Generate → Upload → Post

```bash
# 1. Generate image (via generate tool)
# 2. Upload to get public URL
manus-upload-file /home/ubuntu/webdev-static-assets/post_image.png
# Returns: https://storage.manus.im/...

# 3. Post via MCP
manus-mcp-cli tool call create_instagram --server instagram --input '{
  "image_url": "RETURNED_URL",
  "caption": "Caption text",
  "post_type": "feed"
}'
```

## Verifying Posts Were Published

After posting, verify in two ways:
1. Check the MCP result JSON — look for `id` field (post ID confirms success)
2. Open Instagram on phone → go to the account profile → most recent post should appear

## Scope Limitation

The Instagram MCP only posts to the **connected Instagram account**. It cannot:
- Post to Facebook Pages
- Post to LinkedIn
- Post to VanX Funnels / GHL social planner
- Post to TikTok or YouTube

For other channels, use the respective platform's API or VanX Funnels social planner directly.

## Common Pitfalls

| Pitfall | Fix |
|---|---|
| Image URL is a local file path | Must upload first with `manus-upload-file` to get HTTPS URL |
| Post appears to succeed but doesn't show | Check if the account requires business verification for API posting |
| Story disappears after 24 hours | Expected behaviour — stories are ephemeral by design |
