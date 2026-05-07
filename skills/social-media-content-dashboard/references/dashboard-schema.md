# Content Command Centre — Database Schema Reference

## Core Tables

### channels
Controls which social channels are active and how many posts/stories to create per week.
```sql
id, name, platform (facebook|instagram|linkedin|tiktok|youtube|twitter),
brand (b2c|b2b|brand), accountHandle, feedPostCount, storyCount,
enabled (bool), notes, createdAt, updatedAt
```

### postTypeConfig
Defines the content mix per brand — how many posts of each type per week.
```sql
id, brand (b2c|b2b|brand), postType (text), count (int),
copyAngle (text), destinationUrl, sortOrder, createdAt, updatedAt
```

### ctaConfig
Call-to-action templates per brand and platform.
```sql
id, brand, ctaType, ctaText, destinationUrl,
platform (facebook|instagram|linkedin|all), active (bool), createdAt, updatedAt
```

### brandVoice
Tone, keywords, audience, and offer positioning per brand.
```sql
id, brand (unique), tone, keywords, avoidWords,
targetAudience, primaryOffer, uniqueValueProp, createdAt, updatedAt
```

### contentSettings
Key-value store for global settings (schedule, hashtags, GHL location ID, etc.).
```sql
id, key (unique), value, label, description, updatedAt
```

### influencers
Influencers to follow for content inspiration.
```sql
id, name, platform, handle, niche, followerCount,
whyFollow, contentStyle, notes, active (bool), createdAt, updatedAt
```

### youtubeChannels
YouTube channels to research for hooks, slogans, and content ideas.
```sql
id, channelName, channelUrl, niche, subscriberCount,
researchFocus, notes, active (bool), createdAt, updatedAt
```

### researchSources
RSS feeds, Reddit, and blog sources for content research.
```sql
id, name, sourceType (rss|reddit|blog|newsletter|podcast),
url, category (ai|marketing|entrepreneurship|affiliate|nomad|local_sa|other),
enabled (bool), createdAt, updatedAt
```

### events
Promotions and special events with start/end dates and lead-time for content prep.
```sql
id, eventName, eventType (promotion|holiday|product_launch|webinar|challenge|other),
startDate (timestamp), endDate (timestamp), leadTimeDays (int),
description, offer, targetAudience, contentAngle, active (bool), createdAt, updatedAt
```

### specials
Day-of-week recurring specials with discount config and lead time.
```sql
id, specialName, dayOfWeek (0-6, 0=Sunday), leadTimeDays,
discountType (percentage|fixed|free_trial|bonus), discountValue,
description, offer, active (bool), createdAt, updatedAt
```

### automationLog
History of weekly content generation runs.
```sql
id, runDate (timestamp), status (success|partial|failed),
totalPosts, channelsProcessed, errors (text), notes, createdAt
```

## Seed Data Pattern

Seed all tables on server startup (non-blocking, check if empty first):
```typescript
async function seedDefaultData() {
  const existing = await db.listChannels();
  if (existing.length === 0) {
    // insert defaults
  }
}
seedDefaultData().catch(err => console.error("[Seed] Failed:", err));
```

## MySQL/TiDB Compatibility Notes

- Use `double` not `decimal` for float columns (TiDB compatibility)
- Use `int` not `integer` for integer columns
- Timestamps: store as `bigint` (Unix ms) for all business timestamps
- Import `double` from `drizzle-orm/mysql-core` alongside other column types
