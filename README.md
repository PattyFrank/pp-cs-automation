# PatientPartner · Client Onboarding Agent

> **One XLSX intake. 22 ready-to-ship deliverables. Built for pharma, med-tech, and clinical-trial onboardings.**

Internal Claude-powered agent for PatientPartner's Client Success team. Converts the 22 hand-built deliverables of every new client onboarding into auto-generated assets driven by a single intake spreadsheet — landing pages, consent forms, mentor recruitment emails, mentee questionnaires, training modules, QBR reports, and dev handoff packages. What used to take 3 days of hand-customization ships in 10 minutes of agent work plus a single review pass.

---

## Repo layout

```
pp-cs-automation/
├── dashboard/                     # Interactive operations dashboard (HTML)
│   ├── index.html                 # main dashboard with sidebar nav, calendar awareness,
│   │                              #   drill-down drawers, ⌘K command palette,
│   │                              #   asset preview modals, smart-wired buttons
│   └── dashboard-shareable.html   # self-contained version (heatmap inlined as base64)
│
├── qbr/                           # QBR generator pipeline
│   ├── qbr_pipeline.py            # XLSX → YAML → Canva ops + heatmap PNG (Phase 1)
│   ├── qbr-data-schema.md         # 8-sheet schema · contract for the upload
│   ├── agent-calendar.md          # calendar-awareness contract (auto-detect quarter)
│   ├── render-heatmap.js          # Puppeteer US heatmap renderer
│   ├── heatmap-template.html      # standalone heatmap generator
│   ├── build-sample-xlsx.py       # builds OSSIO sample XLSX from canonical YAML
│   ├── package.json               # Puppeteer dep
│   ├── samples/                   # canonical fixtures (OSSIO, ReActiv8, XCOPRI)
│   │   ├── qbr-data-ossio-q4-2025.yaml
│   │   ├── qbr-data-reactiv8-q1-2026.yaml
│   │   ├── qbr-data-xcopri-q1-2026.yaml
│   │   └── ossio-q4-2025-sample.xlsx
│   └── examples/
│       └── ossio-q4-2025-heatmap.png   # Puppeteer-rendered heatmap output
│
├── skills/                        # Onboarding skill specs (Phase 1 of 21-skill plan)
│   ├── consent-form/              # Mentee consent form skill
│   │   ├── SKILL.md               # contract: format · variations · brand styling
│   │   ├── canonical-template.md  # fill-in-the-blank canonical with [VARIATION:] blocks
│   │   ├── canonical-examples/    # extracted real-world consent forms (CT/Rx/device)
│   │   └── header-assets/         # PP-branded header banner PNG
│   └── mentor-recruitment-email/  # 3-email recruitment sequence skill
│       └── SKILL.md
│
└── intake/                        # Client intake templates + research
    ├── intake-template.yaml       # canonical client intake schema
    ├── client-success-interview.md
    └── operations-interview.md
```

---

## What works today

### Dashboard
- 8-tab sidebar (Dashboard · Review queue · Intake form · Skills · Calendar · QBR · Settings)
- 6-client list with progress badges and status colors
- Calendar-aware UI auto-detects current/last-completed quarter
- Drill-down drawers on every client (22-deliverable matrix, MLR status, team)
- ⌘K command palette · notifications dropdown · asset preview modals
- Toast notification system + bulk-select on review queue
- Self-contained shareable HTML (drag onto Netlify Drop for an instant URL)

### QBR generator (Phase 1)
- XLSX upload → 100 Canva edit operations + heatmap PNG (~5 sec)
- Calendar awareness — auto-detects "last completed quarter"
- Verified end-to-end against OSSIO Q4 2025 sample
- 8-sheet data schema covers cover, metrics-at-a-glance, MoM, quarterly recap, notable stats, geography, ROI, narrative

### Consent form skill
- Canonical examples ingested (CT light · CT full US · CT full Canada)
- 4-dimensional variation matrix: regulatory class (trial/Rx/device/OTC) × region (US/CA/UK/EU/AU) × variant (light/full) × SMS opt-in
- Locked text blocks · brand styling spec (Title #59B6BE · H2 #1C4160 · HK Grotesk)
- PP banner header asset preserved byte-identical from source docs

### 21-skill master plan
- Phase 1 scaffolds: mentor-recruitment-email · rep-email · mentee-questionnaire · post-convo-survey · consent-form · reportable-events-form · mentor-recruitment-one-pager
- Each skill follows a standard contract: read brand voice → load intake → apply variations → output Markdown + handoff doc

---

## Roadmap

| Phase | Status | Deliverables |
|---|---|---|
| 1 — Quick Wins | In progress | 8 text-and-light-design skills, dashboard MVP, QBR Phase 1 |
| 2 — Extend existing skills | Queued | 5 skills (mentee/mentor landing pages, sign-up form, web integration, email mockup) |
| 3 — Design + Print | Queued | 3 skills (postcard, flyer, LMS mockup) |
| 4 — Complex integrations | Queued | 5 skills (training module PPT, Typeform logic, Qualtrics URL params, dev-handoff aggregator, live-version QA) |
| 5 — Meta-pipeline orchestrator | Queued | One command → all 21 skills run in dependency order |

QBR generator is on its own track:
- **Phase 1 (done):** XLSX → Canva ops + heatmap PNG
- **Phase 2 (in progress):** XLSX → Claude-designed HTML → Puppeteer PDF (no Canva dependency)

---

## Quick start

### Run the QBR pipeline against the sample

```bash
cd qbr
npm install                                   # installs puppeteer
pip3 install --user openpyxl pyyaml           # XLSX + YAML parsing
python3 qbr_pipeline.py samples/ossio-q4-2025-sample.xlsx
# → 5 artifacts in current dir, including ossio-q4-2025-heatmap.png
```

### Open the dashboard

```bash
open dashboard/index.html
```

Or share publicly: drop `dashboard/dashboard-shareable.html` onto [Netlify Drop](https://app.netlify.com/drop) for an instant public URL.

---

## Tech notes

- **No frontend framework** — dashboard is vanilla HTML+CSS+JS, ~210 KB, opens in any browser. Manrope + Poppins from Google Fonts, fallbacks to system stack.
- **Brand tokens** — PP teal `#74CCD3` · PP teal-deep `#59B6BE` · PP navy `#1C4160` / `#314D69` · Manrope (display + body) · HK Grotesk (consent forms)
- **Calendar awareness** — single `getCalendarContext()` function returns `{currentQuarter, lastCompletedQuarter, dayInQ, isFirstWeekOfQuarter, ...}` consumed by every skill needing time context
- **Smart click dispatcher** — universal `data-action` attribute system on the dashboard. Adding a new clickable element is one HTML attribute, no JS handler needed.

---

## Status

**v0.3 · auto-generated demo working end-to-end against OSSIO Q4 2025**
