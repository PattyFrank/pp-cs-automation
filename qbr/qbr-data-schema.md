# QBR Data Schema — Master Template Mapping

**Canva Template:** `Template - QBR Performance Report` · 9 pages
**Template ID:** `DAHIRm97mVM`
**Edit URL:** https://www.canva.com/design/DAHIRm97mVM/edit
**Shortlink:** https://canva.link/v4q201d4em2trz8

This document maps every text/number/asset on the Canva template to a single field in a YAML data file. The team fills in this YAML (or uploads an XLSX that converts to it) once per client per quarter, and the agent regenerates the entire 9-page deck.

---

## Page-by-page field map

### Page 1 — Cover
| Canva element | Data field | Example |
|---|---|---|
| "Q[N] [YEAR]" big header | `report.quarter_label` | `"Q1 2026"` |
| Subtitle "Performance Report" | static | always `"Performance Report"` |
| Region suffix (optional, e.g., "US") | `report.region_suffix` | `"US"` or empty |
| Date range | `report.date_range` | `"January 1 - March 31, 2026"` |
| Client logo placement | `client.logo_url` | URL or asset ID |

### Page 2 — Table of Contents
Static page — only changes if the report adds/removes sections. The agent regenerates the page numbers automatically based on which sections are toggled on.

### Page 3 — Metrics at a Glance
Two columns side-by-side: **Quarter** and **All Time**.

For each of the 5 metrics, two values: count + conversion %.

| Canva element | Data field |
|---|---|
| Page header "Q[N] Metrics At A Glance" | derived from `report.quarter_label` |
| Quarter · Total Sign-Ups (count) | `metrics.quarter.sign_ups.count` |
| Quarter · Convos Initiated (count + %) | `metrics.quarter.convos_initiated.count` + `.pct` |
| Quarter · Convos Completed (count + %) | `metrics.quarter.convos_completed.count` + `.pct` |
| Quarter · Surveys Completed (count + %) | `metrics.quarter.surveys_completed.count` + `.pct` |
| Quarter · Ready for Next Step (count + %) | `metrics.quarter.ready_next.count` + `.pct` |
| All-Time · same 5 metrics | `metrics.all_time.*` (same shape) |

### Page 4 — MoM Breakdown
Three columns (one per month). Same 5 metrics each.

| Canva element | Data field |
|---|---|
| Month 1 header | `metrics.mom[0].month_name` |
| Month 1 · 5 metrics | `metrics.mom[0].sign_ups.count` etc. |
| Month 2 / Month 3 | `metrics.mom[1]` / `metrics.mom[2]` |

### Page 5 — Quarterly Recap (5-quarter trend)
Five columns (5 quarters). Same 5 metrics each.

| Canva element | Data field |
|---|---|
| Quarter labels (Q1 2025, Q2 2025, …) | `metrics.recap[0..4].quarter_label` |
| Per-quarter 5 metrics | `metrics.recap[0..4].sign_ups.count` etc. |

### Page 6 — Notable Stats
Four sub-sections, each with 1–4 stats.

**General Performance** (program-level stats)
| Canva element | Data field |
|---|---|
| "X%" (landing page conversion rate) | `notable.general.landing_page_conversion_pct` |
| "X% of all website traffic came…" | `notable.general.web_traffic_collateral_pct` |
| "X% of mentees indicated they are ready for next step" | `notable.general.ready_next_pct` |

**New Sign-Ups**
| Canva element | Data field |
|---|---|
| "X% did NOT have procedure scheduled" | `notable.signups.no_procedure_pct` |
| "X% do NOT have the implant" | `notable.signups.no_implant_pct` |
| "X% have spoken with doctor about treatment" | `notable.signups.spoke_with_doctor_pct` |

**Mentee Feedback** (3 stats with description text)
| Canva element | Data field |
|---|---|
| Stat 1: % + descriptor | `notable.feedback[0].pct` + `.description` |
| Stat 2: % + descriptor | `notable.feedback[1].pct` + `.description` |
| Stat 3: % + descriptor | `notable.feedback[2].pct` + `.description` |

**Mentor Information**
| Canva element | Data field |
|---|---|
| Active Mentors count | `notable.mentor.active_count` |
| Total Conversations | `notable.mentor.total_conversations` |
| Total Number of Messages | `notable.mentor.total_messages` |
| Satisfaction Rating (X.X / 5) | `notable.mentor.satisfaction_rating` |

### Page 7 — Sign-Ups per State + ROI
| Canva element | Data field |
|---|---|
| US heatmap (numbers per state) | `geographic.signups_by_state` (USPS abbr → count) |
| Program Reach: X U.S. States | derived from `signups_by_state` |
| ROI · Active Cases | `roi.active_cases` (optional) |
| ROI · Patients Implanted | `roi.implanted` (optional) |
| ROI · Pipeline | `roi.pipeline` (optional) |
| ROI · Total $ | `roi.total_revenue` (optional) |
| ROI · Per-case label | `roi.per_case_label` (optional) e.g., "(~$11k per case)" |
| Confirmed Consultations (alt format — OSSIO style) | `roi.confirmed_consults` (optional) |
| Estimated Revenue (alt format) | `roi.estimated_revenue` (optional) |

**Note:** ROI block is fully optional. XCOPRI has none. OSSIO has consults+revenue. ReActiv8 has cases/implanted/pipeline/ROI. Schema supports all three formats — agent renders whichever fields are populated.

### Page 8 — Performance Summary
| Canva element | Data field |
|---|---|
| Long narrative paragraph | `performance_summary.body` (Markdown allowed) |
| "Anonymous Quotes" callout (optional) | `performance_summary.quotes` (array of strings, optional) |

### Page 9 — Next Steps
| Canva element | Data field |
|---|---|
| Intro paragraph | `next_steps.intro` |
| Initiative 1 (title + body) | `next_steps.initiatives[0].title` + `.body` |
| Initiative 2 (title + body) | `next_steps.initiatives[1].title` + `.body` |
| Initiative 3 (title + body) | `next_steps.initiatives[2].title` + `.body` |
| Contact name | `contact.name` (filled per client from intake) |
| Contact title | `contact.title` (default: VP of Client Success) |
| Contact phone | `contact.phone` |
| Contact email | `contact.email` |

---

## Spreadsheet column schema (XLSX upload)

When the team uploads a spreadsheet, the agent maps these column headers to the YAML schema. Use the **Field Path** as the column header — the agent flattens the YAML to dotted notation.

**Sheet 1: `report_meta`**
| Column header | Notes |
|---|---|
| `client.name` | "OSSIO" / "ReActiv8 US" / "XCOPRI" |
| `client.logo_url` | URL to client logo |
| `report.quarter_label` | "Q1 2026" |
| `report.region_suffix` | "US" or blank |
| `report.date_range` | "January 1 - March 31, 2026" |

**Sheet 2: `metrics`**
| Column header | Notes |
|---|---|
| `metrics.quarter.sign_ups.count` | integer |
| `metrics.quarter.convos_initiated.count` | integer |
| `metrics.quarter.convos_initiated.pct` | percentage (0–100) |
| `metrics.quarter.convos_completed.count` | integer |
| `metrics.quarter.convos_completed.pct` | percentage |
| `metrics.quarter.surveys_completed.count` | integer |
| `metrics.quarter.surveys_completed.pct` | percentage |
| `metrics.quarter.ready_next.count` | integer |
| `metrics.quarter.ready_next.pct` | percentage |
| `metrics.all_time.*` | same 5 metrics, same shape |

**Sheet 3: `mom`** (3 rows — one per month)
| Column header | Notes |
|---|---|
| `month_name` | "January" |
| `sign_ups.count` | integer |
| `convos_initiated.count` / `.pct` | … |
| (same 5 metrics) | … |

**Sheet 4: `recap`** (5 rows — one per quarter)
| Column header | Notes |
|---|---|
| `quarter_label` | "Q1 2025" |
| Same 5 metric columns as `mom` | … |

**Sheet 5: `notable`** (single row, wide)
| Column header | Notes |
|---|---|
| `general.landing_page_conversion_pct` | 13 |
| `general.ready_next_pct` | 84 |
| `signups.no_procedure_pct` | 70 |
| `signups.no_implant_pct` | 100 |
| `signups.spoke_with_doctor_pct` | 82 |
| `feedback.0.pct` | 74 |
| `feedback.0.description` | "of mentees indicated that the mentor increased their motivation for treatment" |
| `feedback.1.pct`, `feedback.1.description` | … |
| `feedback.2.pct`, `feedback.2.description` | … |
| `mentor.active_count` | 24 |
| `mentor.total_conversations` | 437 |
| `mentor.total_messages` | 5018 |
| `mentor.satisfaction_rating` | 4.6 |

**Sheet 6: `geography`** (one row per state)
| Column header | Notes |
|---|---|
| `state` | USPS abbreviation (e.g., "TX") |
| `count` | integer |

**Sheet 7: `roi`** (single row, optional)
| Column header | Notes |
|---|---|
| `active_cases` | optional integer |
| `implanted` | optional integer |
| `pipeline` | optional integer |
| `total_revenue` | optional dollar amount |
| `per_case_label` | optional string |
| `confirmed_consults` | optional integer (OSSIO style) |
| `estimated_revenue` | optional dollar amount |

**Sheet 8: `narrative`**
| Column header | Notes |
|---|---|
| `performance_summary.body` | long-form text (Markdown OK) |
| `performance_summary.quotes` | newline-separated list (optional) |
| `next_steps.intro` | paragraph |
| `next_steps.initiatives.0.title` | initiative 1 title |
| `next_steps.initiatives.0.body` | initiative 1 body |
| `next_steps.initiatives.1.title`, `.body` | … |
| `next_steps.initiatives.2.title`, `.body` | … |

---

## End-to-end pipeline (`/qbr-generate {client} {quarter}`)

```
1. The team uploads <client>-<quarter>-qbr.xlsx via the dashboard
2. Agent parses XLSX → in-memory YAML matching the schema above
3. Agent validates required fields (cover, page 3, page 8 narrative)
4. Agent calls Canva MCP:
   a. resolve-shortlink → get template ID
   b. start-editing-transaction on a duplicated copy
   c. For each placeholder field, perform-editing-operations to set new value
   d. For the heatmap (page 7):
      - Inject signups_by_state into heatmap-template.html
      - Render to PNG (1120×600)
      - Upload as Canva asset
      - Replace the existing map element with the new asset
   e. commit-editing-transaction
5. Agent calls export-design → PDF + PPTX
6. Agent posts Slack message to #client-onboarding with:
   - Canva edit link (for the team to tweak if needed)
   - PDF download link
   - PPTX download link
7. Status: shipped — logged to QBR audit trail
```

**Time to first draft:** ~2–3 minutes (vs ~3–4 hours manual today).

---

## Files in this folder

- `qbr-data-schema.md` — this file (the contract)
- `heatmap-template.html` — modified US heatmap (Program Reach footer removed); accepts a `signups` object via JS injection
- `qbr-data-ossio-q4-2025.yaml` — sample populated YAML for the OSSIO Q4 2025 report (validates schema)
- `qbr-data-reactiv8-q1-2026.yaml` — sample for ReActiv8
- `qbr-data-xcopri-q1-2026.yaml` — sample for XCOPRI (no ROI section to validate optional handling)
