# Daily Meta Ads Digest — Scheduled Task Setup

## Overview

The daily digest runs every morning, pulls campaign data from both Meta ad accounts, runs AI analysis, and sends a summary notification to the owner's Manus inbox.

## Step 1: Add the Scheduled Endpoint to the App

Add a POST endpoint in the `scheduled` router that accepts the digest payload:

```typescript
// In server/routers.ts — inside the scheduled router
metaDigest: publicProcedure
  .input(z.object({
    summary: z.string(),
    topAction: z.string(),
    accountsAnalysed: z.number(),
    totalSpend: z.number(),
  }))
  .mutation(async ({ input }) => {
    await notifyOwner({
      title: `📊 Daily Meta Ads Digest — R${input.totalSpend.toFixed(2)} spent`,
      content: `**Top Action:** ${input.topAction}\n\n${input.summary}\n\n*${input.accountsAnalysed} accounts analysed*`,
    });
    return { ok: true };
  }),
```

**Important:** Use `publicProcedure` not `protectedProcedure` — scheduled tasks authenticate via cookie, not user session.

## Step 2: Save Checkpoint and Deploy

The scheduled task communicates with the **deployed** app via HTTP. It will not work against the dev server. Deploy before creating the scheduled task.

## Step 3: Create the Scheduled Task

```
Schedule: Daily at 8:00 AM (user's timezone)
Prompt: Pull Meta Ads campaign data for Funnel Junkies (act_726904286989764) and VAN Studios (act_346135523826276) using the META_ACCESS_TOKEN env var. Analyse performance for the last 7 days. Identify the single highest-priority action. POST the result to $SCHEDULED_TASK_ENDPOINT_BASE/api/trpc/scheduled.metaDigest using curl with Cookie: app_session_id=$SCHEDULED_TASK_COOKIE.
```

## Step 4: Schedule via Manus `schedule` Tool

```
type: cron
cron: 0 0 8 * * *   (8:00 AM daily)
repeat: true
name: Daily Meta Ads Digest
```

## Scheduled Task Prompt Template

```
You are a Meta Ads performance analyst. Do the following:

1. Fetch active campaigns from Meta Graph API for these accounts:
   - Funnel Junkies: act_726904286989764
   - VAN Studios: act_346135523826276
   Use token from env: META_ACCESS_TOKEN (if available) or use the meta-marketing MCP server.
   Date range: last 7 days.

2. For each account, calculate: total spend, avg CTR, avg CPM, total leads, avg CPL.

3. Identify the single highest-priority action across both accounts (e.g. "Pause campaign X — CPL R450 vs target R150", "Increase budget on campaign Y — CTR 4.2% and CPL R89").

4. Write a 3-sentence summary of overall account health.

5. POST the result using curl (not Python requests) to:
   $SCHEDULED_TASK_ENDPOINT_BASE/api/trpc/scheduled.metaDigest
   with header: Cookie: app_session_id=$SCHEDULED_TASK_COOKIE
   Body: {"json": {"summary": "...", "topAction": "...", "accountsAnalysed": 2, "totalSpend": 0.00}}
```

## Verification

After the first run, check the Manus notification inbox for the digest message. The automation log page in the dashboard will also show the run entry.
