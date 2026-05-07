# Image Generation Guide

## Core Rule

Every image must be tied to: target audience → funnel stage → emotional trigger → offer angle → visual hook. Never generate generic "motivational" images. Every visual must earn attention and support the copy.

## Image Dimensions by Placement

| Placement | Dimensions | Aspect Ratio |
|---|---|---|
| Facebook Feed | 1200×628px | 1.91:1 |
| Instagram Feed (square) | 1080×1080px | 1:1 |
| Instagram Feed (portrait) | 1080×1350px | 4:5 |
| Instagram Story | 1080×1920px | 9:16 |
| LinkedIn | 1200×627px | 1.91:1 |

Default to **1080×1080** for all feed posts unless platform-specific dimensions are needed.

## Layout Style Rotation

Rotate through 8 layout styles to prevent visual fatigue. Cycle through them in order across the week's posts:

| Style # | Name | Description |
|---|---|---|
| 1 | Bold Text Overlay | Dark background, large white headline, minimal graphic element |
| 2 | Split Panel | Left: person/lifestyle photo, Right: text on brand colour background |
| 3 | Data Callout | Large number/stat as hero, supporting text below, brand accent colour |
| 4 | Quote Card | Stylised quote in large font, subtle background texture, attribution |
| 5 | Before/After | Two panels showing transformation, clear labels |
| 6 | Step List | Numbered steps on clean background, icon per step |
| 7 | Lifestyle Scene | Person in action (working, laptop, travel), text overlay at bottom |
| 8 | Minimal Clean | White/light background, single focal element, brand colour accent |

## Brand Colour Palettes

### Funnel Junkies (B2C)
- Primary: Deep navy `#0a0f1e`
- Accent: Orange `#f97316`
- Text: White `#ffffff`
- Secondary text: Light grey `#94a3b8`

### VAN Studios (B2B)
- Primary: Dark charcoal `#1a1a2e`
- Accent: Electric blue `#3b82f6`
- Text: White `#ffffff`
- Secondary: Silver `#64748b`

### ecomm_adventures (Brand)
- Primary: Deep teal `#0f4c5c`
- Accent: Coral `#ff6b6b`
- Text: White `#ffffff`
- Secondary: Sand `#f5e6d3`

## Image Prompt Template

```
[LAYOUT_STYLE] style social media post image for [BRAND].

Visual: [describe the main visual element — person, scene, graphic, etc.]
Text overlay: "[HOOK_TEXT]" in large bold font
Colour scheme: [brand primary] background, [brand accent] accent elements, white text
Mood: [professional/energetic/aspirational/urgent/educational]
Style: Modern, clean, high contrast, scroll-stopping
No stock photo clichés. No generic handshakes or laptop-on-beach.
Dimensions: 1080x1080px square format.
```

## Post-Type Visual Guidance

| Post Type | Visual Direction |
|---|---|
| Educational | Clean infographic style, numbered steps, icons |
| Social Proof | Real-looking result screenshot or testimonial card with photo |
| Problem Agitation | Dark/tense mood, person looking frustrated or stuck |
| CTA / Offer | Bold offer callout, price/value visible, urgency element |
| Behind the Scenes | Candid-style, workspace, process in action |
| Event Promotion | Event branding, dates prominent, excitement/energy |
| Reel Cover | Face close-up or bold text hook, high contrast |

## Parallel Image Generation

When generating 40+ images, use the `map` tool to parallelise:
- Split posts into batches of 10
- Generate each batch in parallel
- Collect results and handle failures gracefully (retry once, then skip)

## Image Naming Convention

```
{brand}_{week_num}_{post_type}_{sequence}.jpg
# Examples:
b2c_week18_educational_001.jpg
b2b_week18_proof_003.jpg
ig_week18_cta_001.jpg
```

## Quality Filters

Before accepting a generated image:
- Reject if it contains visible text errors or garbled words
- Reject if it looks like a generic stock photo
- Reject if brand colours are not present
- Accept if it would stop a scroll in 0.3 seconds

## Google Drive Upload Structure

```
Funnel Junkies (root)
└── Week {XX} — {Month} {Year}
    ├── B2C — Funnel Junkies
    │   ├── B2C_Content_Week{XX}.md
    │   └── Images/
    │       ├── b2c_week{XX}_educational_001.jpg
    │       └── ...
    ├── B2B — VAN Studios
    │   ├── B2B_Content_Week{XX}.md
    │   └── Images/
    └── Brand — ecomm_adventures
        ├── IG_Brand_Content_Week{XX}.md
        └── Images/
```

Root folder ID (Google Drive): `1mp3KlETTyr-pO88X_4oRxKSfVwLErGJd`
