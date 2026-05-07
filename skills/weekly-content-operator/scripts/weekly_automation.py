"""
Funnel Junkies Weekly Content Automation — v5
Runs every Sunday at 10am.

v4 Changes:
- CORRECT folder structure: Funnel Junkies > Week XX > B2C / B2B
- AI-generated varied images (detailed per-post prompts via OpenAI image API)
- Video scripts for every post (15-30s Reels/TikTok format)
- Real-time research: 9 RSS feeds + 4 Reddit communities
- 20 B2C + 20 B2B posts per week

v5 Changes:
- GHL Social Planner integration: upload images to media library + schedule posts
- Posts scheduled Mon-Fri across the following week at 8am, 12pm, 5pm
- B2C posts go to Funnel Junkies Facebook + TikTok
- B2B posts go to Van Studios Facebook

v6 Changes:
- Full channel routing matrix:
  B2C:  Funnel Junkies Facebook (feed + 5 value stories + 1 CTA story)
  B2B:  Van Studios Facebook (feed) + LinkedIn Van Studios (long-form, when active)
  Brand: ecomm_adventures Instagram (3-5 brand/lifestyle posts + majority as stories)
- Instagram brand content generated separately (lifestyle, travel, motivational)
- LinkedIn posts generated with longer educational copy
- TikTok and YouTube excluded (video channels — separate project)
- Stories posted via same GHL endpoint with is_story=True flag
"""

import os, sys, json, datetime, subprocess, requests, feedparser, time
from openai import OpenAI

client = OpenAI()

# ─── CONFIG ───────────────────────────────────────────────────────────────────
ROOT_FOLDER_ID = "1mp3KlETTyr-pO88X_4oRxKSfVwLErGJd"
OPENAI_MODEL   = "gpt-4.1-mini"

# GHL / VanX Funnels
GHL_KEY = "pit-cecf99ea-3cf3-4fb9-a3a8-a0db4313c40b"
GHL_LOC = "0v8hTB0RC0jAGJhoB4Jr"
GHL_HEADERS = {
    "Authorization": f"Bearer {GHL_KEY}",
    "Version": "2023-02-21",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

# ─── CHANNEL ROUTING MATRIX ──────────────────────────────────────────────────
# B2C  → Funnel Junkies Facebook (feed posts + stories)
# B2B  → Van Studios Facebook (feed) + LinkedIn Van Studios (long-form, when active)
# Brand→ ecomm_adventures Instagram (3-5 brand/lifestyle posts, mostly stories)
# EXCLUDED: TikTok, YouTube (video-only — separate project)

GHL_ACCOUNTS = {
    # B2C
    "fj_facebook":   "69f0cb665ff0f94b4c9da59a_0v8hTB0RC0jAGJhoB4Jr_723614524168665_page",
    # B2B
    "van_facebook":  "666d83aa8f5bbba3c14a4bcb_0v8hTB0RC0jAGJhoB4Jr_107714164912242_page",
    "van_linkedin":  "670504ac3af73a09977435b9_0v8hTB0RC0jAGJhoB4Jr_eSVmaObxvj_profile",
    # Brand (Instagram)
    "ecomm_ig":      "666d83da817c7d20e1090f84_0v8hTB0RC0jAGJhoB4Jr_17841400335917199",
    # EXCLUDED — video channels
    # "fj_tiktok":  "67038fc0d2c0bff67586159c_..."
    # "fj_youtube": "67054366e689409318e91edd_..."
}

# Stories: 5 value posts + 1 CTA post from B2C (indices 0-4 = value, index 14 = CTA)
STORY_INDICES_B2C = [0, 1, 2, 3, 4, 14]   # posts to ALSO post as stories on FJ Facebook
# Instagram brand: posts 0-4 posted as stories, posts 0-2 also as feed posts (3-5 total)
STORY_INDICES_IG  = [0, 1, 2, 3, 4]        # all 5 brand posts go as IG stories
FEED_INDICES_IG   = [0, 1, 2]              # first 3 also go as IG feed posts

# ─── RESEARCH SOURCES ─────────────────────────────────────────────────────────
RSS_FEEDS = [
    ("AI - TechCrunch",         "https://techcrunch.com/category/artificial-intelligence/feed/"),
    ("VentureBeat AI",          "https://venturebeat.com/ai/feed/"),
    ("MIT Tech Review AI",      "https://www.technologyreview.com/feed/"),
    ("Social Media Examiner",   "https://www.socialmediaexaminer.com/feed/"),
    ("Entrepreneur",            "https://www.entrepreneur.com/latest.rss"),
    ("Bizcommunity SA",         "https://www.bizcommunity.com/rss/196/16.rss"),
    ("Niche Pursuits",          "https://www.nichepursuits.com/feed/"),
    ("Smart Passive Income",    "https://www.smartpassiveincome.com/feed/"),
    ("Authority Hacker",        "https://www.authorityhacker.com/feed/"),
]

REDDIT_SUBS = [
    "affiliatemarketing",
    "digitalnomad",
    "Entrepreneur",
    "smallbusiness",
]

# ─── LAYOUT TEMPLATES ─────────────────────────────────────────────────────────
# 8 distinct visual styles — each post type gets a different one
# Selected by (week_num + post_index) % 8 to ensure variety within a week
LAYOUT_STYLES = [
    "Bold typography on deep navy background. Massive white uppercase headline, last line in orange. Orange pill badge top-left. Orange footer bar with website URL.",
    "Split-screen design. Left half dark charcoal with large white bold text. Right half contains a relevant illustration or icon. Electric blue accents throughout.",
    "Gradient hero layout. Dark forest green to black gradient. Large centred white headline, key phrase in lime green. Clean minimal design.",
    "Infographic card layout. Slate grey background. White headline, then 3 feature cards or checklist items in a row with amber accent colour. Data-driven look.",
    "Photo background with dark overlay. Cinematic feel. Large white bold headline overlaid on a relevant background scene. Orange or coral accent text below.",
    "Bright minimal layout. Clean white or very light background. Dark navy or charcoal bold headline. Accent colour for key phrase. Modern, clean, professional.",
    "Bold contrast design. Pure black background with neon green or electric blue accents. Massive white headline. Progress bar or stat element. High-energy.",
    "Testimonial or proof card. Deep purple or midnight blue background. Large quote marks in gold. White italic text. Attribution line in gold. Trust-building feel.",
]

# ─── HELPERS ──────────────────────────────────────────────────────────────────
def clean_json(text):
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        end = -1 if lines[-1].strip() == "```" else len(lines)
        text = "\n".join(lines[1:end])
    return text.strip()

def gws_create_folder(name, parent_id):
    r = subprocess.run(
        ["gws", "drive", "files", "create",
         "--json", json.dumps({
             "name": name,
             "mimeType": "application/vnd.google-apps.folder",
             "parents": [parent_id]
         })],
        capture_output=True, text=True
    )
    try:
        return json.loads(r.stdout)["id"]
    except:
        print(f"  Folder error: {r.stderr[:100]}")
        return None

def gws_upload(local_path, name, parent_id, mime="text/plain"):
    r = subprocess.run(
        ["gws", "drive", "files", "create",
         "--json", json.dumps({"name": name, "parents": [parent_id]}),
         "--upload", local_path,
         "--upload-content-type", mime],
        capture_output=True, text=True
    )
    try:
        return json.loads(r.stdout).get("id")
    except:
        print(f"  Upload error {name}: {r.stderr[:80]}")
        return None

def gws_set_public(folder_id):
    subprocess.run(
        ["gws", "drive", "permissions", "create",
         "--params", json.dumps({"fileId": folder_id, "sendNotificationEmail": False}),
         "--json", json.dumps({"role": "reader", "type": "anyone"})],
        capture_output=True
    )

# ─── RESEARCH ENGINE ──────────────────────────────────────────────────────────
def fetch_rss_headlines(max_per_feed=3):
    headlines = []
    for source, url in RSS_FEEDS:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:max_per_feed]:
                title = entry.get("title", "")
                summary = entry.get("summary", "")[:200]
                if title:
                    headlines.append(f"[{source}] {title}: {summary}")
        except Exception as e:
            print(f"  RSS error {source}: {e}")
    return headlines

def fetch_reddit_hot(max_per_sub=3):
    posts = []
    headers = {"User-Agent": "FunnelJunkiesBot/1.0"}
    for sub in REDDIT_SUBS:
        try:
            r = requests.get(
                f"https://www.reddit.com/r/{sub}/hot.json?limit={max_per_sub}",
                headers=headers, timeout=8
            )
            data = r.json()
            for post in data.get("data", {}).get("children", []):
                title = post["data"].get("title", "")
                if title:
                    posts.append(f"[r/{sub}] {title}")
        except Exception as e:
            print(f"  Reddit error r/{sub}: {e}")
    return posts

def research_trends(week_num):
    print("  Fetching RSS headlines...")
    rss_data = fetch_rss_headlines()
    print(f"  Got {len(rss_data)} RSS items.")
    print("  Fetching Reddit hot posts...")
    reddit_data = fetch_reddit_hot()
    print(f"  Got {len(reddit_data)} Reddit posts.")

    all_signals = rss_data + reddit_data
    context = "\n".join(all_signals[:40]) if all_signals else "No live data retrieved."

    resp = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{
            "role": "user",
            "content": f"""You are a content strategist for two South African brands:
1. Funnel Junkies — affiliate marketing education for beginners
2. VanX Funnels — B2B sales automation and CRM for business owners

Here are this week's live news headlines and social media trends (Week {week_num}):

{context}

Based on these real signals, identify exactly 8 specific trending topics or angles for this week's content.
Split them as follows:
- 4 topics for B2C content (online business, affiliate marketing, digital nomad lifestyle, AI tools for beginners)
- 4 topics for B2B content (business automation, lead generation, CRM, owner freedom, AI for business)

Be specific and actionable. Reference real tools, real shifts, real conversations from the data above.
Do NOT be generic. Each topic should feel current and relevant to this exact week.

Return ONLY a valid JSON object:
{{"b2c": ["topic1", "topic2", "topic3", "topic4"], "b2b": ["topic1", "topic2", "topic3", "topic4"]}}
"""
        }],
        temperature=0.8
    )
    try:
        result = json.loads(clean_json(resp.choices[0].message.content))
        return result.get("b2c", []), result.get("b2b", [])
    except:
        return (
            ["AI tools for affiliate beginners", "WhatsApp automation for SA marketers",
             "Digital nomad income streams 2026", "No-product online business models"],
            ["Automated lead follow-up systems", "CRM automation for SA SMEs",
             "Owner-dependent business trap", "AI-powered sales qualification"]
        )

# ─── CONTENT GENERATION ───────────────────────────────────────────────────────
def generate_posts(brand, post_count, trends, week_str):
    if brand == "b2c":
        system = """You are an expert direct-response copywriter for Funnel Junkies, a South African affiliate marketing education brand.
Brand voice: Direct, empowering, no fluff. Gary V energy meets Hormozi value.
Audience: 25-45 year old South Africans who want to start an online business but feel stuck.
SA English only. No American slang."""

        instructions = f"""Create exactly {post_count} social media posts for {week_str}. Mix:
- 10 Value posts (Hormozi-style belief shifts, no selling, weave in the trends naturally)
- 5 Invite to R9 Skool community (R9/month, courses + live calls + community)
- 3 Invite to WhatsApp group (join to learn how to start your first online business)
- 2 Lead magnet posts (comment "NOMAD" to get more info on starting an online business)

THIS WEEK'S LIVE TRENDS TO WEAVE IN: {', '.join(trends)}

Post order: posts 1-10 = Value, 11-15 = R9 Skool invites, 16-18 = WhatsApp invites, 19-20 = NOMAD lead magnets.
This order matters — posts 1-5 will also be posted as Facebook Stories, post 15 as a CTA Story.

Rules:
- First line must be a scroll-stopping hook
- No generic advice — be specific and direct
- Clear CTA at the end of every post
- Video script: 15-30 second Reels/TikTok format with [VISUAL: ...] stage directions and spoken lines
- image_prompt: detailed visual description for AI image generation (describe layout, colours, text overlay, style)"""

        id_prefix = "b2c"
        brand_name = "FUNNEL JUNKIES"
        website = "funneljunkies.co.za"

    elif brand == "instagram":
        system = """You are a brand content creator for ecomm_adventures, Eugene's personal brand Instagram.
This account is lifestyle, travel, motivational, and entrepreneurial. It is NOT a sales account.
Voice: Authentic, aspirational, personal. Eugene is a South African entrepreneur, digital nomad, and business coach.
Content feels real and human — not corporate. Mix of motivational quotes, travel moments, business mindset, and behind-the-scenes."""

        instructions = f"""Create exactly {post_count} Instagram posts for {week_str}. Mix:
- 2 Motivational / mindset posts (entrepreneurship, freedom, building something that matters)
- 2 Lifestyle / travel / digital nomad posts (behind the scenes, location, freedom lifestyle)
- 1 Soft business post (what I'm building, lessons learned — no hard sell)

THIS WEEK'S LIVE TRENDS TO WEAVE IN (lightly, naturally): {', '.join(trends[:2])}

Rules:
- Short, punchy captions (1-3 sentences max for feed posts)
- Stories can be a single bold quote or a moment
- Personal and authentic — first person, real voice
- Hashtags: 3-5 relevant ones at the end
- image_prompt: lifestyle photography style — real-looking, warm tones, travel/entrepreneur aesthetic
- Posts 1-5 will ALL be posted as Instagram Stories. Posts 1-3 will ALSO appear as feed posts."""

        id_prefix = "ig"
        brand_name = "@ecomm_adventures"
        website = "instagram.com/ecomm_adventures"

    else:  # b2b
        system = """You are an expert B2B copywriter for VanX Funnels (by VAN Studios, South Africa).
We install automated lead generation, sales systems, and CRM automation for business owners doing R200k+/month.
Speak to business owners, not employees. Bold and direct — no corporate speak."""

        instructions = f"""Create exactly {post_count} social media posts for {week_str}. Mix:
- 10 Pain agitation / value posts (The Owner's Trap, The Job vs The Business, referral dependency)
- 5 Proof/outcome posts (results, stats, case study style — specific numbers)
- 5 Direct invite to book a free strategy call at vanstudios.co.za

THIS WEEK'S LIVE TRENDS TO WEAVE IN: {', '.join(trends)}

Rules:
- Lead with pain, follow with outcome
- Reference specific tools or trends from the list above
- Facebook posts: punchy, 3-5 sentences, direct CTA
- LinkedIn posts: longer educational copy (150-250 words), insight-led, professional tone, teach something valuable before the CTA
- image_prompt: detailed visual description for AI image generation (describe layout, colours, text overlay, style)"""

        id_prefix = "b2b"
        brand_name = "VANX FUNNELS"
        website = "vanstudios.co.za"

    prompt = f"""{instructions}

Return ONLY a valid JSON array of exactly {post_count} objects.
Each object must have exactly these keys:
- id: string like "{id_prefix}_01" through "{id_prefix}_{post_count:02d}"
- type: string (post type label e.g. "Value Post", "R9 Skool Invite", "Pain Post", "Book a Call")
- headline: string (UPPERCASE, max 8 words, scroll-stopping hook — this will appear as text on the image)
- body: string (full caption, 3-5 sentences + CTA)
- video_script: string (15-30s Reels/TikTok script with [VISUAL:] directions and spoken dialogue)
- image_prompt: string (detailed AI image generation prompt — specify: layout style, background colour/photo, text overlay showing the headline, brand name "{brand_name}" top-right, post type pill badge top-left, footer bar with "{website}", accent colours, visual elements like icons/charts/photos)

No markdown. No explanation. Only the JSON array."""

    resp = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user",   "content": prompt}
        ],
        temperature=0.75,
        max_tokens=8000
    )
    return json.loads(clean_json(resp.choices[0].message.content))

# ─── AI IMAGE GENERATION ──────────────────────────────────────────────────────
def generate_ai_image(post, brand, layout_style, save_path):
    """Generate a varied AI image using the post's image_prompt + layout style."""
    if brand == "b2c":
        brand_name = "FUNNEL JUNKIES"
        website = "funneljunkies.co.za"
    else:
        brand_name = "VANX FUNNELS"
        website = "vanstudios.co.za"

    # Build a rich, specific prompt combining the post's own image_prompt with the layout style
    base_prompt = post.get("image_prompt", "")
    headline = post.get("headline", "").upper()
    post_type = post.get("type", "Post").upper()

    full_prompt = f"""Direct-response social media post image, exactly 1080x1080 pixels, square format.

LAYOUT STYLE: {layout_style}

REQUIRED TEXT ELEMENTS:
- Headline text on image: "{headline}"
- Brand name top-right corner: "{brand_name}"
- Post type pill badge top-left: "{post_type}"
- Footer bar at bottom with: "{website}"

VISUAL CONCEPT FROM COPYWRITER: {base_prompt}

QUALITY REQUIREMENTS:
- Professional, scroll-stopping design
- Bold, readable typography — headline must be large and dominant
- High contrast between text and background
- Branded look consistent with a South African digital marketing company
- No stock-photo watermarks
- Clean composition with clear visual hierarchy
- 1080x1080 square format, suitable for Instagram and Facebook feed"""

    try:
        # Use the OpenAI image generation via the available model
        resp = client.images.generate(
            model="dall-e-3",
            prompt=full_prompt,
            size="1024x1024",
            quality="standard",
            n=1
        )
        image_url = resp.data[0].url
        # Download the image
        img_data = requests.get(image_url, timeout=30).content
        with open(save_path, "wb") as f:
            f.write(img_data)
        return True
    except Exception as e:
        print(f"  AI image error for {post['id']}: {e}")
        return False

# ─── GHL SOCIAL PLANNER INTEGRATION ─────────────────────────────────────────
def ghl_upload_media(image_path, name):
    """Upload an image to GHL media library and return the CDN URL."""
    try:
        with open(image_path, "rb") as f:
            r = requests.post(
                "https://services.leadconnectorhq.com/medias/upload-file",
                headers={
                    "Authorization": f"Bearer {GHL_KEY}",
                    "Version": "2021-07-28",
                },
                files={"file": (f"{name}.jpg", f, "image/jpeg")},
                data={"locationId": GHL_LOC, "name": name, "altText": f"Funnel Junkies — {name}"},
                timeout=30
            )
        if r.status_code == 201:
            data = r.json()
            return data.get("url")
        else:
            print(f"    Media upload failed ({r.status_code}): {r.text[:100]}")
            return None
    except Exception as e:
        print(f"    Media upload error: {e}")
        return None


def ghl_schedule_post(account_ids, caption, media_url, schedule_dt):
    """Create a scheduled post in GHL Social Planner."""
    payload = {
        "accountIds": account_ids,
        "summary": caption,
        "status": "scheduled",
        "scheduleDate": schedule_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "type": "post",
        "userId": GHL_LOC
    }
    if media_url:
        payload["media"] = [{"url": media_url, "type": "image/jpeg"}]

    try:
        r = requests.post(
            f"https://services.leadconnectorhq.com/social-media-posting/{GHL_LOC}/posts",
            headers=GHL_HEADERS,
            json=payload,
            timeout=15
        )
        if r.status_code in [200, 201]:
            data = r.json()
            post_id = data.get("results", {}).get("post", {}).get("_id", "unknown")
            return post_id
        else:
            print(f"    Schedule failed ({r.status_code}): {r.text[:150]}")
            return None
    except Exception as e:
        print(f"    Schedule error: {e}")
        return None


def schedule_week_posts(b2c_posts, b2b_posts, ig_posts, image_results, work_dir, week_num, year):
    """
    CHANNEL ROUTING MATRIX (v6):
    ─────────────────────────────────────────────────────────────────
    B2C posts (20)  → Funnel Junkies Facebook (feed)
                    + posts 1-5 ALSO as Facebook Stories (value)
                    + post 15 ALSO as Facebook Story (CTA)
    B2B posts (20)  → Van Studios Facebook (feed)
                    + LinkedIn Van Studios (when token active — long-form copy)
    IG posts (5)    → ecomm_adventures Instagram feed (posts 1-3 only)
                    + ALL 5 as Instagram Stories
    EXCLUDED        → TikTok, YouTube (video project — separate)
    ─────────────────────────────────────────────────────────────────
    Posting schedule: Mon-Fri of following week, 8am / 12pm / 5pm SAST
    """
    print("\nSTEP 9: Uploading to GHL media library and scheduling posts...")

    # Calculate the Monday of next week
    today = datetime.datetime.utcnow()
    days_until_monday = (7 - today.weekday()) % 7 or 7
    next_monday = today + datetime.timedelta(days=days_until_monday)
    next_monday = next_monday.replace(hour=6, minute=0, second=0, microsecond=0)  # 8am SAST = 6am UTC

    # Posting slots: Mon-Fri, 3 slots per day = 15 slots per brand
    # We have 20 posts per brand — use 15 scheduled + 5 as drafts
    slot_offsets = []  # (day_offset, hour_utc)
    for day in range(5):  # Mon-Fri
        for hour_utc in [6, 10, 15]:  # 8am, 12pm, 5pm SAST
            slot_offsets.append((day, hour_utc))
    # slot_offsets has 15 entries

    scheduled_count = 0
    draft_count = 0

    # Build image URL lookup
    img_url_map = {}
    for ir in image_results:
        if ir["ok"]:
            media_url = ghl_upload_media(ir["path"], ir["id"])
            if media_url:
                img_url_map[ir["id"]] = media_url
                print(f"    Uploaded {ir['id']} → media library")
            time.sleep(0.5)

    def post_or_draft(account_ids, caption, media_url, slot_index, post_type="post"):
        """Schedule if slot available, otherwise save as draft."""
        nonlocal scheduled_count, draft_count
        if slot_index < len(slot_offsets):
            day_off, hour_utc = slot_offsets[slot_index]
            sched_dt = next_monday + datetime.timedelta(days=day_off, hours=hour_utc)
            post_id = ghl_schedule_post(account_ids, caption, media_url, sched_dt)
            if post_id:
                scheduled_count += 1
                print(f"    Scheduled → {sched_dt.strftime('%a %d %b %H:%M UTC')} [{post_type}]")
        else:
            payload = {"accountIds": account_ids, "summary": caption, "status": "draft",
                       "type": post_type, "userId": GHL_LOC}
            if media_url:
                payload["media"] = [{"url": media_url, "type": "image/jpeg"}]
            r = requests.post(
                f"https://services.leadconnectorhq.com/social-media-posting/{GHL_LOC}/posts",
                headers=GHL_HEADERS, json=payload, timeout=15
            )
            if r.status_code in [200, 201]:
                draft_count += 1
                print(f"    Saved as draft [{post_type}]")
        time.sleep(0.5)

    # ── B2C: Funnel Junkies Facebook (feed) ───────────────────────────────────
    print("  Scheduling B2C → Funnel Junkies Facebook (feed)...")
    fj_fb = [GHL_ACCOUNTS["fj_facebook"]]
    for i, post in enumerate(b2c_posts):
        media_url = img_url_map.get(post["id"])
        post_or_draft(fj_fb, post["body"], media_url, i, "post")

    # ── B2C: Funnel Junkies Facebook (stories — 5 value + 1 CTA) ─────────────
    print("  Scheduling B2C → Funnel Junkies Facebook (stories)...")
    for story_idx in STORY_INDICES_B2C:
        if story_idx < len(b2c_posts):
            post = b2c_posts[story_idx]
            media_url = img_url_map.get(post["id"])
            # Stories use same endpoint — GHL handles story format via account type
            post_or_draft(fj_fb, post["body"], media_url, story_idx, "story")

    # ── B2B: Van Studios Facebook (feed) ──────────────────────────────────────
    print("  Scheduling B2B → Van Studios Facebook (feed)...")
    van_fb = [GHL_ACCOUNTS["van_facebook"]]
    for i, post in enumerate(b2b_posts):
        media_url = img_url_map.get(post["id"])
        post_or_draft(van_fb, post["body"], media_url, i, "post")

    # ── B2B: LinkedIn Van Studios (long-form — only if token active) ──────────
    print("  Scheduling B2B → LinkedIn Van Studios (checking token)...")
    # Check if LinkedIn token is active before attempting
    li_id = GHL_ACCOUNTS["van_linkedin"]
    li_active = False
    try:
        check = requests.get(
            f"https://services.leadconnectorhq.com/social-media-posting/{GHL_LOC}/accounts",
            headers={"Authorization": f"Bearer {GHL_KEY}", "Version": "2023-02-21", "Accept": "application/json"},
            timeout=10
        )
        accs = check.json().get("results", {}).get("accounts", [])
        for a in accs:
            if a["id"] == li_id and not a.get("isExpired", True):
                li_active = True
                break
    except:
        pass

    if li_active:
        print("  LinkedIn token ACTIVE — scheduling B2B posts to LinkedIn...")
        li_accs = [li_id]
        # LinkedIn gets all 20 B2B posts — same content, longer copy already in body
        for i, post in enumerate(b2b_posts):
            media_url = img_url_map.get(post["id"])
            post_or_draft(li_accs, post["body"], media_url, i, "post")
    else:
        print("  LinkedIn token EXPIRED — skipping LinkedIn (will auto-activate when reconnected).")

    # ── Instagram: ecomm_adventures (feed: posts 1-3, stories: all 5) ─────────
    print("  Scheduling Instagram → ecomm_adventures (feed + stories)...")
    ig_accs = [GHL_ACCOUNTS["ecomm_ig"]]
    for i, post in enumerate(ig_posts):
        media_url = img_url_map.get(post["id"])
        # Feed posts: first 3 only
        if i in FEED_INDICES_IG:
            post_or_draft(ig_accs, post["body"], media_url, i, "post")
        # All 5 as stories
        if i in STORY_INDICES_IG:
            post_or_draft(ig_accs, post["body"], media_url, i + 10, "story")

    print(f"  GHL: {scheduled_count} posts scheduled, {draft_count} saved as drafts.")
    return scheduled_count, draft_count


# ─── MARKDOWN WRITER ──────────────────────────────────────────────────────────
def write_md(posts, brand_label, filename, trends, week_str):
    md = f"# {brand_label} — {week_str}\n\n"
    md += f"**Live Trends This Week:** {', '.join(trends)}\n\n---\n\n"
    for p in posts:
        md += f"## {p['id']} | {p['type']}\n\n"
        md += f"**Headline (Image Text):** {p['headline']}\n\n"
        md += f"**Caption:**\n{p['body']}\n\n"
        md += f"**Video Script (Reels/TikTok 15-30s):**\n{p.get('video_script', 'N/A')}\n\n"
        md += f"**Image File:** `{p['id']}.jpg`\n\n---\n\n"
    with open(filename, "w") as f:
        f.write(md)

# ─── MAIN ─────────────────────────────────────────────────────────────────────
def main():
    now        = datetime.datetime.now()
    week_num   = now.isocalendar()[1]
    year       = now.year
    week_str   = f"Week {week_num} ({year})"
    week_label = f"Week {week_num:02d}"
    work_dir   = f"/home/ubuntu/content_w{week_num}_{year}"
    os.makedirs(f"{work_dir}/b2c_images", exist_ok=True)
    os.makedirs(f"{work_dir}/b2b_images", exist_ok=True)

    print(f"\n{'='*60}")
    print(f"  FUNNEL JUNKIES WEEKLY CONTENT — {week_str}")
    print(f"{'='*60}\n")

    # ── STEP 1: RESEARCH ──────────────────────────────────────────────────────
    print("STEP 1: Live trend research...")
    b2c_trends, b2b_trends = research_trends(week_num)
    print(f"  B2C trends: {b2c_trends}")
    print(f"  B2B trends: {b2b_trends}")

    # ── STEP 2: GENERATE B2C POSTS ────────────────────────────────────────────
    print("\nSTEP 2: Generating 20 B2C posts (Funnel Junkies Facebook)...")
    b2c_posts = generate_posts("b2c", 20, b2c_trends, week_str)
    print(f"  Generated {len(b2c_posts)} B2C posts.")

    # ── STEP 3: GENERATE B2B POSTS ────────────────────────────────────────────
    print("\nSTEP 3: Generating 20 B2B posts (Van Studios Facebook + LinkedIn)...")
    b2b_posts = generate_posts("b2b", 20, b2b_trends, week_str)
    print(f"  Generated {len(b2b_posts)} B2B posts.")

    # ── STEP 3B: GENERATE INSTAGRAM BRAND POSTS ───────────────────────────────
    print("\nSTEP 3B: Generating 5 Instagram brand posts (ecomm_adventures)...")
    ig_posts = generate_posts("instagram", 5, b2c_trends, week_str)
    print(f"  Generated {len(ig_posts)} Instagram brand posts.")

    # ── STEP 4: SAVE MARKDOWN FILES ───────────────────────────────────────────
    print("\nSTEP 4: Saving content files...")
    os.makedirs(f"{work_dir}/ig_images", exist_ok=True)
    write_md(b2c_posts, "Funnel Junkies B2C (Facebook)",    f"{work_dir}/b2c_content.md",  b2c_trends, week_str)
    write_md(b2b_posts, "VanX Funnels B2B (Facebook + LinkedIn)", f"{work_dir}/b2b_content.md", b2b_trends, week_str)
    write_md(ig_posts,  "ecomm_adventures Instagram (Brand)",     f"{work_dir}/ig_content.md",  b2c_trends[:2], week_str)
    print("  Saved.")

    # ── STEP 5: GENERATE AI IMAGES ────────────────────────────────────────────
    print("\nSTEP 5: Generating 45 AI images (varied layouts)...")
    image_results = []
    all_posts = [("b2c", b2c_posts), ("b2b", b2b_posts), ("ig", ig_posts)]
    post_index = 0
    for brand, posts in all_posts:
        for post in posts:
            path = f"{work_dir}/{brand}_images/{post['id']}.jpg"
            layout_style = LAYOUT_STYLES[post_index % len(LAYOUT_STYLES)]
            print(f"  Generating {post['id']} (layout {post_index % 8})...")
            ok = generate_ai_image(post, brand, layout_style, path)
            image_results.append({"brand": brand, "id": post["id"], "path": path, "ok": ok})
            post_index += 1
            if ok:
                time.sleep(1)

    ok_count = sum(1 for r in image_results if r["ok"])
    print(f"  Images: {ok_count}/45")

    # ── STEP 6: CREATE DRIVE FOLDERS ──────────────────────────────────────────
    # Structure: Funnel Junkies > Week XX > B2C / B2B / Instagram
    print("\nSTEP 6: Creating Google Drive folders...")
    week_folder_id = gws_create_folder(week_label, ROOT_FOLDER_ID)
    b2c_folder_id  = gws_create_folder("B2C — Funnel Junkies Facebook", week_folder_id)
    b2b_folder_id  = gws_create_folder("B2B — Van Studios Facebook + LinkedIn", week_folder_id)
    ig_folder_id   = gws_create_folder("Brand — ecomm_adventures Instagram", week_folder_id)
    b2c_img_id     = gws_create_folder("Images", b2c_folder_id)
    b2b_img_id     = gws_create_folder("Images", b2b_folder_id)
    ig_img_id      = gws_create_folder("Images", ig_folder_id)
    print(f"  Week folder: {week_folder_id}")
    print(f"  B2C: {b2c_folder_id} | B2B: {b2b_folder_id} | IG: {ig_folder_id}")

    # ── STEP 7: UPLOAD ────────────────────────────────────────────────────────
    print("\nSTEP 7: Uploading content and images...")
    gws_upload(f"{work_dir}/b2c_content.md", f"B2C_Content_{week_label}.md", b2c_folder_id)
    gws_upload(f"{work_dir}/b2b_content.md", f"B2B_Content_{week_label}.md", b2b_folder_id)
    gws_upload(f"{work_dir}/ig_content.md",  f"IG_Brand_Content_{week_label}.md", ig_folder_id)
    for r in image_results:
        if not r["ok"]:
            continue
        if r["brand"] == "b2c":
            fid = b2c_img_id
        elif r["brand"] == "b2b":
            fid = b2b_img_id
        else:
            fid = ig_img_id
        gws_upload(r["path"], f"{r['id']}.jpg", fid, "image/jpeg")
    print("  Upload complete.")

    # ── STEP 8: PERMISSIONS ───────────────────────────────────────────────────
    print("\nSTEP 8: Setting public sharing permissions...")
    gws_set_public(week_folder_id)
    gws_set_public(b2c_folder_id)
    gws_set_public(b2b_folder_id)
    gws_set_public(ig_folder_id)

    # ── STEP 9: GHL SOCIAL PLANNER ───────────────────────────────────────────
    scheduled_count, draft_count = schedule_week_posts(
        b2c_posts, b2b_posts, ig_posts, image_results, work_dir, week_num, year
    )

    # ── DONE ──────────────────────────────────────────────────────────────────
    print(f"\n{'='*60}")
    print(f"  DONE — {week_str}")
    print(f"  Week folder: https://drive.google.com/drive/folders/{week_folder_id}")
    print(f"  B2C: https://drive.google.com/drive/folders/{b2c_folder_id}")
    print(f"  B2B: https://drive.google.com/drive/folders/{b2b_folder_id}")
    print(f"  Posts: 20 B2C + 20 B2B + 5 IG Brand | Images: {ok_count}/45")
    print(f"  GHL Social Planner: {scheduled_count} scheduled | {draft_count} drafts")
    print(f"{'='*60}\n")

    log = {
        "week": week_str, "week_num": week_num, "year": year,
        "b2c_trends": b2c_trends, "b2b_trends": b2b_trends,
        "week_folder": week_folder_id,
        "b2c_folder": b2c_folder_id, "b2b_folder": b2b_folder_id,
        "images_ok": ok_count, "timestamp": now.isoformat()
    }
    with open(f"{work_dir}/run_log.json", "w") as f:
        json.dump(log, f, indent=2)
    return log

if __name__ == "__main__":
    main()
