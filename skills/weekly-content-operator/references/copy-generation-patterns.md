# Copy Generation Patterns

## Core Principle

Every post must have **message match** across: hook → caption → CTA → landing page. Never write copy in isolation. Always tie the hook to the offer and the CTA to the destination URL from the dashboard config.

## Awareness Level Mapping

Match copy style to the audience's awareness level per channel:

| Channel | Awareness Level | Copy Style |
|---|---|---|
| Facebook (B2C cold) | Problem-aware, solution-unaware | Problem agitation → solution reveal |
| Facebook (B2C warm retarget) | Solution-aware | Proof + urgency + direct offer |
| Instagram Feed | Unaware to problem-aware | Scroll-stopping hook + curiosity |
| Instagram Stories | Solution-aware | Direct, fast, swipe-up CTA |
| LinkedIn (B2B) | Problem-aware | Professional, ROI-focused, case study |
| Facebook (B2B) | Problem-aware | Pain point + outcome + credibility |

## Post Type Prompts

### Educational Post
```
Write a [platform] post for [brand] that teaches ONE actionable concept about [topic from trends].

Structure:
- Hook (first line, stops the scroll, asks a question or makes a bold claim)
- 3-5 short paragraphs or bullet points (max 2 lines each)
- Takeaway sentence
- CTA: [cta_text] → [destination_url]
- Hashtags: 5-8 relevant tags

Tone: [voice.tone]
Audience: [voice.targetAudience]
Power words to use: [voice.keywords]
Words to avoid: [voice.avoidWords]
```

### Social Proof / Testimonial Post
```
Write a [platform] post for [brand] that showcases a real result or transformation.

Structure:
- Hook: Start with the RESULT (e.g. "From R0 to R45,000 in 6 weeks")
- The before state (1-2 sentences)
- What changed (the mechanism/offer)
- The after state (specific, measurable)
- CTA: [cta_text] → [destination_url]

Do NOT use generic phrases like "amazing results" or "life-changing".
Use specific numbers and timeframes.
```

### Problem Agitation Post
```
Write a [platform] post for [brand] that agitates the core pain of [voice.targetAudience].

Structure:
- Hook: Name the pain directly (e.g. "Still posting every day with zero leads?")
- Agitate: Why this keeps happening (3 short bullets)
- Twist: What they're missing
- Tease the solution (don't give it away)
- CTA: [cta_text] → [destination_url]

Tone: Empathetic but direct. No fluff.
```

### CTA / Offer Post
```
Write a direct-response [platform] post for [brand] promoting: [voice.primaryOffer]

Structure:
- Hook: Lead with the outcome the reader gets
- Value stack: 3 specific things they get
- Objection handle: Address the #1 reason they'd say no
- Urgency/scarcity element (if event is active: [event_name])
- CTA: [cta_text] → [destination_url]

This is a conversion post. Be direct. No storytelling padding.
```

### Behind the Scenes Post
```
Write a [platform] post for [brand] that shows the real process behind [topic].

Structure:
- Hook: "Here's what [result] actually looks like behind the scenes"
- 3-4 short observations or steps (raw, honest, not polished)
- What this means for the reader
- Soft CTA: [cta_text]

Tone: Authentic, conversational, no corporate language.
```

### Event Promotion Post
```
Write a [platform] post for [brand] promoting: [event.eventName]
Offer: [event.offer]
Content angle: [event.contentAngle]

Structure:
- Hook: Lead with the transformation/outcome
- What it is (1 sentence)
- Who it's for (1 sentence, specific)
- What they get (3 bullets)
- Dates/urgency: [event.startDate] to [event.endDate]
- CTA: [cta_text] → [destination_url]
```

## Reel / Short Video Script Format

For video content (Instagram Reels, TikTok, Facebook Reels):

```
HOOK (0-3 seconds): [One sentence spoken to camera, bold claim or question]
PROBLEM (3-8 seconds): [Name the pain in 1-2 sentences]
SOLUTION TEASE (8-15 seconds): [Introduce the mechanism, don't reveal all]
PROOF (15-25 seconds): [One specific result or data point]
CTA (25-30 seconds): [Direct instruction: "Comment INFO below" / "Link in bio"]

VISUAL DIRECTIONS:
- Shot 1: [describe what's on screen]
- Shot 2: [describe what's on screen]
- Text overlay: [what text appears on screen]
- B-roll suggestion: [what supporting footage to use]
```

## Hook Formula Bank

Use these proven hook structures, filled with brand-specific content:

| Formula | Example |
|---|---|
| Bold claim | "Most people will never make money online. Here's why." |
| Curiosity gap | "The one thing stopping you from your first R10k month (it's not what you think)" |
| Specific result | "How I went from 0 to 847 leads in 30 days without paid ads" |
| Contrarian | "Stop posting motivational quotes. Do this instead." |
| Direct question | "Are you still trading time for money in 2026?" |
| Number hook | "5 reasons your Facebook ads are failing (and how to fix each one)" |
| Story opener | "3 months ago I had no idea what a funnel was. Today I run 4." |

## Hashtag Strategy

Pull `hashtag_strategy` from content settings. Default patterns:

- **B2C (Funnel Junkies):** Mix of broad (#onlinebusiness, #affiliatemarketing) + niche (#funneljunkies, #vanxfunnels) + SA-specific (#southafricanbusiness, #makemoneyonlinesa)
- **B2B (VAN Studios):** Professional (#digitalmarketing, #crm, #salesfunnel, #gohighlevel) + local (#vanstudios, #southafricamarketing)
- **Brand (ecomm_adventures):** Lifestyle (#digitalnomad, #locationfreedom, #remotelife) + business (#ecommerce, #dropshipping)

Cap at 8 hashtags per post for Facebook, 15 for Instagram.

## Quality Checklist Per Post

Before finalising any post, verify:
- [ ] Hook stops the scroll in the first 3 words
- [ ] No word from `avoidWords` list appears
- [ ] At least one power keyword from `keywords` list is used
- [ ] CTA matches the destination URL from config
- [ ] Post length is appropriate for platform (Facebook: 150-300 words, Instagram: 100-200 words, LinkedIn: 200-400 words)
- [ ] No generic phrases ("amazing", "life-changing", "incredible journey")
- [ ] Specific numbers or timeframes used where possible
