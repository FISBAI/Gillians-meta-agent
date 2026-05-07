# Content Strategy & Copy Generation Reference

## Table of Contents
1. Brand Voice
2. CTA Rules (Critical)
3. Post Structure by Type
4. Dynamic Topic Research
5. Reel Topic Framework
6. Carousel Structure
7. Image Generation Prompts

---

## 1. Brand Voice

**B2C (Funnel Junkies):** Aspirational, direct, beginner-friendly. Audience: people wanting to escape 9-5, start online businesses, travel while earning. Tone: motivational but practical, not hype. Niche: affiliate marketing, digital nomad lifestyle, online income.

**B2B (VAN Studios / VanX Funnels):** Professional, strategic, results-focused. Audience: business owners, marketers, entrepreneurs. Tone: authoritative, educational, data-informed. Niche: marketing automation, AI tools, business growth, GHL/CRM.

---

## 2. CTA Rules (Critical)

**NEVER use:**
- "Comment [WORD] below" — this is a bot trigger word; bots must be built before using this
- "Join our WhatsApp group"
- "DM me [WORD]"
- "Comment INFO / NOMAD / FREE / JOIN"

**ALWAYS use natural CTAs:**
- "Link in bio to get started"
- "Visit funneljunkies.co.za"
- "Follow for more tips like this"
- "Save this for later"
- "Share with someone who needs this"
- "Drop a question in the comments"
- "Read the full guide at [URL]"

---

## 3. Post Structure by Type

**B2C Feed Post (Facebook/Pinterest/Twitter):**
```
[Hook — 1 line that stops the scroll]

[Value body — 3-5 lines of practical insight]

[Natural CTA — 1 line]

[2-4 relevant hashtags]
```

**B2B Feed Post (LinkedIn — longer copy):**
```
[Bold opening statement]

[Context / problem statement — 2-3 lines]

[Insight or framework — 3-5 lines]

[Takeaway or action — 1-2 lines]

[Natural CTA]

[3-5 professional hashtags]
```

**Instagram Feed (ecomm_adventures — lifestyle/brand):**
Shorter. Focus on lifestyle, travel, freedom, visual storytelling. 2-3 lines max + hashtags.

**Story:**
1-2 lines only. Either a value tip or a soft CTA. No hashtags.

---

## 4. Dynamic Topic Research

Each week, fetch live topics from these sources before generating content:

```python
RSS_FEEDS = [
    "https://feeds.feedburner.com/entrepreneur/latest",
    "https://www.smartpassiveincome.com/feed/",
    "https://www.nichepursuits.com/feed/",
    "https://www.authorityhacker.com/feed/",
    "https://feeds.feedburner.com/DigitalMarketer",
    "https://techcrunch.com/feed/",
    "https://www.theverge.com/rss/index.xml",
    "https://feeds.arstechnica.com/arstechnica/index",
]

REDDIT_SOURCES = [
    "https://www.reddit.com/r/digitalnomad/top.json?t=week&limit=5",
    "https://www.reddit.com/r/affiliatemarketing/top.json?t=week&limit=5",
    "https://www.reddit.com/r/artificial/top.json?t=week&limit=5",
]
```

Extract 3-5 trending headlines from each. Pass to LLM to generate unique, non-repetitive topics for the week.

---

## 5. Reel Topic Framework

Generate 10 reel topics per week (5 B2C + 5 B2B) from live research. Topics must be:
- Tied to something that actually happened or is trending that week
- Specific enough to be credible (not generic "AI tips")
- Engaging enough to stop a scroll

**B2C reel angles (rotate through):**
- Travel + income story: "How [person type] earns [amount] while travelling [destination]"
- Affiliate marketing myth-busting: "Why most people fail at affiliate marketing (and what actually works)"
- Digital nomad reality: "What nobody tells you about working remotely from [location]"
- Tool/system reveal: "The exact system I use to [outcome] in [timeframe]"
- Beginner win: "How a complete beginner made their first [amount] online"

**B2B reel angles (rotate through):**
- AI news recap: "What happened in AI this week (and what it means for your business)"
- Tool spotlight: "[Tool name] just released [feature] — here's how to use it"
- Marketing insight: "The [metric/tactic] most business owners ignore that's costing them leads"
- Tech company update: "What [big tech company]'s latest move means for marketers"
- Quick win tip: "One [platform] change that doubled [metric] for our clients"

---

## 6. Carousel Structure

**Carousel 1 — AI/Tech News (Tuesday):**
- Slide 1: Bold headline "What happened in AI this week 🤖"
- Slides 2-5: One news item per slide — headline + 2-line summary
- Slide 6: CTA — "Follow [page] for weekly AI & tech updates"

**Carousel 2 — Tips (Thursday):**
- Slide 1: Bold headline "5 [topic] tips this week 💡"
- Slides 2-5: One tip per slide — tip number + title + 1-2 line explanation
- Slide 6: CTA — "Save this + follow for more tips every week"

Each slide = one 1080×1080 image. Schedule as multi-image post (GHL renders as carousel).

---

## 7. Image Generation Prompts

**Feed post (1080×1080, 1:1):**
```
{theme} lifestyle photography, {mood} atmosphere, {color_palette} color scheme,
professional quality, social media optimized, no text overlay, clean composition
```

**Reel cover (1080×1920, 9:16 vertical):**
```
Vertical social media thumbnail, {topic} theme, bold visual hook,
{color_palette} colors, cinematic quality, designed for TikTok/Instagram Reels,
no text overlay, high contrast
```

**Carousel slide (1080×1080, 1:1):**
```
Clean infographic style, {brand_color} accent, white or dark background,
minimal design, space for text overlay, professional, modern
```

Vary the color palette each week so the feed doesn't look repetitive. Rotate through: warm earth tones → cool blues/teals → bold orange/black → muted pastels → high-contrast monochrome.
