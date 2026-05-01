# Agent Calendar Awareness — How the Onboarding Agent Thinks About Time

Every skill in the agent reads from this single calendar context. Calendar logic lives in one place so a question like "what quarter are we in" always returns the same answer regardless of which skill is asking.

---

## Core context object

The agent computes this on every request from `Date.now()` and exposes it to all skills:

```javascript
{
  today:                  Date,                // the actual current date
  todayStr:               "Apr 30, 2026",      // human-readable
  currentQuarter:         "Q2 2026",           // the quarter we're IN right now
  lastCompletedQuarter:   "Q1 2026",           // the most recent fully-finished quarter
  quarterStart:           Date,                // first day of currentQuarter
  quarterEnd:             Date,                // last day of currentQuarter
  dayInQ:                 30,                  // day-of-quarter (1-92)
  daysLeftInQ:            61,                  // days remaining in currentQuarter
  isFirstWeekOfQuarter:   false                // true when dayInQ <= 14 (QBR cycle)
}
```

## Quarter math

Standard calendar quarters (PatientPartner doesn't run on a fiscal year):

| Quarter | Months | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|---|
| Q1 | Jan – Mar | 1, 2, 3 | | | |
| Q2 | Apr – Jun | | 4, 5, 6 | | |
| Q3 | Jul – Sep | | | 7, 8, 9 | |
| Q4 | Oct – Dec | | | | 10, 11, 12 |

```
currentQuarter = floor(month / 3) + 1
```

`lastCompletedQuarter` rolls back the year if currentQuarter is Q1.

---

## Skill-by-skill calendar rules

### `/qbr-generate` — auto-detects quarter

**Default behavior (no quarter arg):**
- Use `lastCompletedQuarter` (most recent fully-finished quarter)
- Pull data window: that quarter's start → end
- E.g., today is Apr 30 2026 → defaults to Q1 2026 (Jan 1 – Mar 31, 2026)

**Override:**
- `/qbr-generate {client} --quarter=q4-2025` → uses that quarter explicitly
- `/qbr-generate {client} --quarter=current` → in-progress current quarter (rare; usually only for board prep mid-quarter)

**Auto-scheduling:**
- On day 1 of every new quarter, agent queues a draft QBR for every active client whose contract requires one
- During `isFirstWeekOfQuarter`, dashboard shows a "QBRs ready to ship" banner with one-click generation

### `/onboard run {client}` — uses launch-target relative timing

- Reads `program.launch_target_date` from intake.yaml
- Calculates `days_until_launch` for ordering work
- Adjusts B2B copy framing:
  - `> 60 days`: relaxed framing
  - `30–60 days`: "launching this quarter" urgency
  - `< 30 days`: explicit countdown in copy ("launches in X days")
  - `< 14 days`: triggers "expedite mode" — flags missing dependencies

### `/dev-handoff {client}` — countdown to launch

- Opens "MLR window" 21 days before launch_target
- Opens "Dev handoff window" 14 days before launch_target
- If skill is run outside these windows, agent warns + asks for confirmation

### `/live-version-qa {client}` — opens 7 days before launch

- Won't run prematurely — needs landing pages live on staging first
- Auto-runs daily during launch week (T-7 → T-0)

### MLR review tracking

For every deliverable routed to client MLR:
- `submitted_at`: timestamp recorded
- Expected TAT: 4 days (configurable per client)
- If `today - submitted_at > expected TAT`: flag as **overdue** (red chip)
- If `today - submitted_at > 2x expected TAT`: escalate to Slack alert

### Recent-activity formatting

All timestamps render in relative form:
- `< 1 minute`: "just now"
- `< 1 hour`: "X minutes ago"
- `< 1 day`: "X hours ago" or "Xh ago" in compact UIs
- `< 7 days`: "X days ago" or "Xd ago"
- `≥ 7 days`: absolute date "Apr 21"

---

## Dashboard surfaces that read calendar context

| Surface | Calendar logic |
|---|---|
| Calendar context strip (top of dashboard) | Today + currentQuarter + lastCompletedQuarter + counts of upcoming launches/MLR |
| Timeline cards | Countdown chips (MLR due in X days, Launch in Y days, color tiered) |
| QBR Generator hero | Defaults to `lastCompletedQuarter`, button text auto-updates |
| QBR Generator past-reports list | Sorted reverse-chronological, highlight any quarter without a report |
| Calendar tab | All MLR windows, kickoffs, handoffs, launches placed by date |
| Notification badges | Anything with date < today + 7 days surfaces as a notification |

---

## Countdown urgency tiers

Used by `.cd-chip` color classes:

| Days until | Tier | Color | Use case |
|---|---|---|---|
| `< 0` (past) | `overdue` | red | MLR submission past TAT, missed launch |
| `0` to `3` | `urgent` | warning amber | Launch in 1-3 days, MLR due imminently |
| `4` to `14` | `soon` | info blue | Standard "this week / next week" planning |
| `≥ 15` | `far` | muted gray | Background awareness, not actionable yet |

---

## The why

Without calendar awareness, the agent would:
- Always ask "what quarter do you want?" (annoying friction)
- Generate stale or future-dated content with no anchor
- Miss obvious automations like "Q1 just ended, generate the QBRs"
- Have no sense of urgency — every deliverable looks equally important

With calendar awareness:
- `/qbr-generate ossio` "just works" — defaults to Q1 2026 because that's the only sane reporting window today
- Dashboard self-updates without a refresh — Apr 30 is different from May 1, and the UI reflects it
- The first 14 days of every quarter become a clear "ship the QBRs" window with a 1-click generate button
- Launches and MLR review windows have visible countdowns, so nothing slips silently

---

## Implementation notes

- Single source: `getCalendarContext()` in dashboard.html (JS) and identical logic in any backend skill
- Override for testing: `getCalendarContext(new Date('2026-01-05'))` to simulate "first week of Q1"
- Server-side: agent reads `today` from system clock at request time; never trust client-supplied dates for security-relevant decisions (compliance copyright years, etc.)
- Time zone: all times America/Los_Angeles by default (PatientPartner SF + remote team); display in user's local TZ via `Intl.DateTimeFormat`
