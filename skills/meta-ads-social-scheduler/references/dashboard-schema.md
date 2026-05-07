# Meta Ads Dashboard — Schema & Procedure Reference

## Table of Contents
1. Database Tables
2. Key tRPC Procedures
3. Account Config (Spend Alert + CPL Target)
4. AI Suggestions Procedure
5. Performance Thresholds

---

## 1. Database Tables

All config is stored in the existing `content_settings` table using namespaced keys — no additional tables required.

```
content_settings
  setting_key   VARCHAR(255)  PK   e.g. "meta_spend_threshold_act_726904286989764"
  setting_value TEXT               e.g. "500"
```

**Key naming convention:**
- Spend alert: `meta_spend_threshold_{accountId}`
- CPL target:  `meta_cpl_target_{accountId}`

---

## 2. Key tRPC Procedures

```typescript
// Fetch live campaign data for one account
metaAds.getLiveDashboard.useQuery({ accountId, datePreset })
// Returns: { campaigns[], totalSpend, currency, sourceCurrency, usdToZar, error }

// Fetch ad sets for a campaign (drill-down)
metaAds.getAdSets.useQuery({ campaignId, datePreset })
// Returns: { adsets[] }

// Get AI suggestions for a campaign
metaAds.getAiSuggestions.useMutation()
// Input: { campaignName, objective, spend?, ctr?, cpm?, cpc?, context? }
// Returns: { hooks[], headlines[], diagnosis, priority_action }

// Get/set per-account config
metaAccountConfig.get.useQuery({ accountId })
metaAccountConfig.set.useMutation()
// Config: { dailySpendThreshold: number|null, cplTarget: number|null }

// Cross-account strategic recommendations
metaAds.getStrategicRecommendations.useMutation()
// Input: { accounts: [{ name, campaigns[], totalSpend, currency }] }
```

---

## 3. Account Config (Spend Alert + CPL Target)

The `AccountConfigPanel` component handles both fields inline on each account card.

**Spend alert logic:**
```typescript
const divisor = { today: 1, yesterday: 1, last_7d: 7, last_14d: 14, last_30d: 30, last_90d: 90 }[datePreset] ?? 30;
const dailyAvg = totalSpend / divisor;
const isOverBudget = savedSpend !== null && dailyAvg > savedSpend;
```

**CPL colour logic:**
```typescript
function cplColor(cpl: number | null, target: number | null): string {
  if (cpl === null) return "text-muted-foreground";
  if (target !== null) {
    if (cpl <= target) return "text-green-400";       // at or below target
    if (cpl <= target * 2) return "text-yellow-400";  // up to 2× target
    return "text-red-400";                            // above 2× target
  }
  // Generic fallback (no target set)
  if (cpl < 80) return "text-green-400";
  if (cpl < 200) return "text-yellow-400";
  return "text-red-400";
}
```

---

## 4. AI Suggestions Procedure

The `context` field is optional and used to inject fatigue-specific instructions:

```typescript
// Standard AI suggestions
getAiSuggestions.mutateAsync({ campaignName, objective, spend, ctr, cpm, cpc })

// Fatigue-specific hooks (triggered by ⚡ Hooks button on campaigns with frequency > 2.5)
getAiSuggestions.mutateAsync({
  campaignName: `[FATIGUE REFRESH] ${campaign.name}`,
  objective: campaign.objective,
  context: `This campaign has frequency ${frequency.toFixed(2)} indicating creative fatigue.
    Generate fresh replacement hooks and headlines for a fatigued audience.
    Focus on new angles, pattern interrupts, and scroll-stopping openers.`
})
```

---

## 5. Performance Thresholds

| Metric | Green | Yellow | Red |
|---|---|---|---|
| CTR | ≥ 1% | 0.5–1% | < 0.5% |
| Frequency | < 2.0 | 2.0–2.5 | > 2.5 (Fatigue badge) |
| CPL | ≤ target | ≤ 2× target | > 2× target |
| CPL (no target) | < R80 | R80–R200 | > R200 |

**Creative fatigue trigger:** frequency > 2.5 → show 🔥 Fatigue badge + ⚡ Hooks button.
