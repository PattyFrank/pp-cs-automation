#!/usr/bin/env python3
"""
build-sample-xlsx.py — Generates a sample QBR XLSX in the format the
agent expects on upload. Use as a Lidia-facing template.

Output: ossio-q4-2025-sample.xlsx
"""
import openpyxl
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "ossio-q4-2025-sample.xlsx"

wb = openpyxl.Workbook()
wb.remove(wb.active)  # remove default sheet

# ── report_meta ──
ws = wb.create_sheet("report_meta")
ws.append([
    "client.name", "client.legal_name", "client.logo_url",
    "report.quarter_label", "report.region_suffix", "report.date_range",
])
ws.append([
    "OSSIO", "OSSIO Inc.", "",
    "Q4 2025", "", "October 1 - December 31, 2025",
])

# ── metrics — Quarter + All-Time, side-by-side ──
ws = wb.create_sheet("metrics")
ws.append([
    "metrics.quarter.sign_ups.count",
    "metrics.quarter.convos_initiated.count", "metrics.quarter.convos_initiated.pct",
    "metrics.quarter.convos_completed.count", "metrics.quarter.convos_completed.pct",
    "metrics.quarter.surveys_completed.count", "metrics.quarter.surveys_completed.pct",
    "metrics.quarter.ready_next.count", "metrics.quarter.ready_next.pct",
    "metrics.all_time.sign_ups.count",
    "metrics.all_time.convos_initiated.count", "metrics.all_time.convos_initiated.pct",
    "metrics.all_time.convos_completed.count", "metrics.all_time.convos_completed.pct",
    "metrics.all_time.surveys_completed.count", "metrics.all_time.surveys_completed.pct",
    "metrics.all_time.ready_next.count", "metrics.all_time.ready_next.pct",
])
ws.append([
    50, 27, 54, 17, 63, 12, 71, 11, 92,
    368, 194, 53, 115, 59, 74, 64, 62, 84,
])

# ── mom — 3 months ──
ws = wb.create_sheet("mom")
ws.append([
    "month_name",
    "sign_ups.count",
    "convos_initiated.count", "convos_initiated.pct",
    "convos_completed.count", "convos_completed.pct",
    "surveys_completed.count", "surveys_completed.pct",
    "ready_next.count", "ready_next.pct",
])
ws.append(["October",  18, 10, 56, 6, 60, 5, 83, 5, 100])
ws.append(["November", 15, 7,  47, 5, 71, 3, 60, 3, 100])
ws.append(["December", 17, 10, 59, 6, 60, 4, 67, 3, 75 ])

# ── recap — 5 quarters ──
ws = wb.create_sheet("recap")
ws.append([
    "quarter_label",
    "sign_ups.count",
    "convos_initiated.count", "convos_initiated.pct",
    "convos_completed.count", "convos_completed.pct",
    "surveys_completed.count", "surveys_completed.pct",
    "ready_next.count", "ready_next.pct",
])
ws.append(["Q4 2024", 15,  6,  40, 2,  33, 1,  50, 1,  100])
ws.append(["Q1 2025", 120, 60, 50, 29, 48, 13, 45, 12, 92 ])
ws.append(["Q2 2025", 80,  41, 51, 18, 44, 16, 89, 14, 88 ])
ws.append(["Q3 2025", 87,  46, 53, 37, 80, 27, 73, 21, 78 ])
ws.append(["Q4 2025", 50,  27, 54, 17, 63, 12, 71, 11, 92 ])

# ── notable ──
ws = wb.create_sheet("notable")
ws.append([
    "general.landing_page_conversion_pct", "general.ready_next_pct",
    "feedback.0.pct", "feedback.0.description",
    "feedback.1.pct", "feedback.1.description",
    "mentor.active_count", "mentor.satisfaction_rating",
    "mentor.total_messages_all_time", "mentor.quarter_messages",
])
ws.append([
    3.6, 92,
    75, "of mentees indicated they would recommend the mentor program to others",
    90, "of mentees said they felt more connected to others with the condition",
    5, 4.4,
    1261, 89,
])

# ── geography — per-state rows ──
ws = wb.create_sheet("geography")
ws.append(["state", "count"])
states = {
    "AZ": 1, "CA": 7, "FL": 4, "GA": 1, "IA": 1, "IL": 1, "IN": 3, "KS": 1,
    "LA": 4, "ME": 1, "MI": 1, "MO": 2, "NC": 3, "NE": 1, "NV": 1, "NH": 1,
    "NJ": 1, "NY": 1, "OH": 2, "OK": 1, "PA": 3, "SC": 1, "SD": 1, "TN": 2,
    "TX": 3, "VT": 1, "WA": 1,
}
for state, count in states.items():
    ws.append([state, count])

# ── roi — OSSIO uses confirmed_consults format ──
ws = wb.create_sheet("roi")
ws.append([
    "format",
    "quarter.confirmed_consults", "quarter.estimated_revenue",
    "all_time.confirmed_consults", "all_time.estimated_revenue",
])
ws.append([
    "confirmed_consults",
    2, 6000,
    54, 162000,
])

# ── narrative ──
ws = wb.create_sheet("narrative")
ws.append([
    "performance_summary.body",
    "next_steps.intro",
    "next_steps.initiatives.0.title", "next_steps.initiatives.0.body",
    "next_steps.initiatives.1.title", "next_steps.initiatives.1.body",
    "next_steps.initiatives.2.title", "next_steps.initiatives.2.body",
    "contact.name", "contact.title", "contact.phone", "contact.email",
])
ws.append([
    """During Q4, the OSSIO Mentor Program continued to demonstrate strong effectiveness in moving patients toward action, with clear gains in readiness and engagement despite lower overall sign-up volume. Patient readiness for the next step increased from 78% to 92%, highlighting the program's growing efficacy in supporting high-intent patients. While overall sign-ups declined in Q4, this shift is expected and aligned with previously identified top-of-funnel constraints. Patient sentiment and program impact remain highly positive: 75% of mentees would recommend the program, and 90% felt more connected to others with the condition. 54 patient consults have been booked after speaking with a mentor.""",
    "As we move into the next quarter, the immediate focus is on finalizing the upcoming contract to ensure continuity and momentum.",
    "Launch new mentor testimonial ads",
    "Expand mentor supply and support anticipated increases in patient volume.",
    "Rebuild top-of-funnel exposure",
    "Take a more collaborative approach across paid media, HCP engagement, and OSSIO-led initiatives.",
    "Maintain strong internal funnel performance",
    "Continue emphasis on readiness, engagement quality, and patient follow-through.",
    "Lidia Chesnokova", "VP of Client Success", "(651) 235-1515", "lidia@patientpartner.com",
])

wb.save(OUT)
print(f"✓ Wrote {OUT}")
print(f"  Sheets: {wb.sheetnames}")
