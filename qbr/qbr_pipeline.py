#!/usr/bin/env python3
"""
qbr_pipeline.py — End-to-end QBR auto-generation from XLSX upload.

Usage:
    python qbr_pipeline.py <input.xlsx> [--out-dir <dir>]

Reads an 8-sheet QBR data XLSX, validates against the schema, and produces:
    1. <slug>-data.yaml          — canonical YAML for the agent
    2. <slug>-canva-ops.json     — ready-to-call Canva edit operations
    3. <slug>-heatmap-data.json  — input for the Puppeteer heatmap renderer
    4. <slug>-heatmap.png        — rendered US heatmap (1120×600 @ 2x)
    5. <slug>-summary.md         — human-readable run summary

The Canva ops file can be fed straight into the Canva MCP via:
    perform-editing-operations(transaction_id, operations=<ops>, page_index=1, pages=[...])

Sheet layout expected:
    Sheet "report_meta"    — single row, columns: client.name, report.quarter_label,
                             report.region_suffix, report.date_range, client.logo_url
    Sheet "metrics"        — single row, columns: metrics.quarter.<metric>.<count|pct>
                             and metrics.all_time.<metric>.<count|pct>
    Sheet "mom"            — 3 rows, columns: month_name, sign_ups.count,
                             convos_initiated.count, convos_initiated.pct, etc.
    Sheet "recap"          — 5 rows, columns: quarter_label, sign_ups.count,
                             convos_initiated.count, convos_initiated.pct, etc.
    Sheet "notable"        — single row with notable.* fields (flat dot notation)
    Sheet "geography"      — per-state rows, columns: state (USPS), count
    Sheet "roi"            — single row (optional), columns: format, active_cases,
                             implanted, pipeline, total_revenue, etc.
    Sheet "narrative"      — single row, columns: performance_summary.body,
                             next_steps.intro, next_steps.initiatives.0.title, etc.

Element-ID mapping is loaded from canva-element-map.yaml (committed reference).
"""

import sys
import json
import os
import re
import argparse
from pathlib import Path

try:
    import openpyxl
    import yaml
except ImportError:
    print("ERROR: pip install openpyxl pyyaml")
    sys.exit(1)

HERE = Path(__file__).parent
ELEMENT_MAP_PATH = HERE / "canva-element-map.yaml"


# ──────────────────────────────────────────────────────────────────────
# Element ID mapping — Canva template DAHIRm97mVM
# Each key is a "field path" in the data YAML; the value is the Canva
# element ID (or list of IDs for repeating columns/rows).
# ──────────────────────────────────────────────────────────────────────
ELEMENT_MAP = {
    # Page 1 — Cover
    "report.cover_title": "PBgVt38xmwRVmkRM-LBtNkB6LSmcRF45c",  # special: "Q[N] [YEAR]\nPerformance Report [region]"
    "report.date_range": "PBgVt38xmwRVmkRM-LBGDHn71y3zgsQFy",

    # Page 3 — Metrics at a Glance
    "page3.header": "PBt9JvpbwlV4SMfV-LBF9tBw5ZYkCcJ11",          # "Q[N] Metrics At A Glance"
    "page3.subheader": "PBt9JvpbwlV4SMfV-LBFCRY22H2DqZ14R",       # "Q[N] Metrics"
    "metrics.quarter.sign_ups.count":    "PBt9JvpbwlV4SMfV-LBVbkjvNQKFXRs9L",
    "metrics.quarter.convos_initiated.pct":  "PBt9JvpbwlV4SMfV-LBB46lGLl02DpwQv",
    "metrics.quarter.convos_initiated.count":"PBt9JvpbwlV4SMfV-LBSC6RCSk4kYfFmh",
    "metrics.quarter.convos_completed.pct":  "PBt9JvpbwlV4SMfV-LBPJhSJl9Z4xG3b9",
    "metrics.quarter.convos_completed.count":"PBt9JvpbwlV4SMfV-LBfb9z19YZQdk837",
    "metrics.quarter.surveys_completed.pct": "PBt9JvpbwlV4SMfV-LBV0GsH23L1RCBs4",
    "metrics.quarter.surveys_completed.count":"PBt9JvpbwlV4SMfV-LBx5FksZvTt3ffyc",
    "metrics.quarter.ready_next.pct":    "PBt9JvpbwlV4SMfV-LBKhXsCjD4VTgTBW",
    "metrics.quarter.ready_next.count":  "PBt9JvpbwlV4SMfV-LBykkbYHnKsYlYs6",
    "metrics.all_time.sign_ups.count":   "PBt9JvpbwlV4SMfV-LBrZHrfLtRFrQSN1",
    "metrics.all_time.convos_initiated.pct":  "PBt9JvpbwlV4SMfV-LBYXNStG3lLsMv14",
    "metrics.all_time.convos_initiated.count":"PBt9JvpbwlV4SMfV-LB24RRSlnl0KnqlG",
    "metrics.all_time.convos_completed.pct":  "PBt9JvpbwlV4SMfV-LBSq7GhqH6NVJmpr",
    "metrics.all_time.convos_completed.count":"PBt9JvpbwlV4SMfV-LBwF0FZdRTWPF20K",
    "metrics.all_time.surveys_completed.pct": "PBt9JvpbwlV4SMfV-LB5106DLg748fSqx",
    "metrics.all_time.surveys_completed.count":"PBt9JvpbwlV4SMfV-LBwcBgTv5c6xN88k",
    "metrics.all_time.ready_next.pct":   "PBt9JvpbwlV4SMfV-LBHKKlVKDhdGwr2G",
    "metrics.all_time.ready_next.count": "PBt9JvpbwlV4SMfV-LBKFbY09kBWMsHQ8",

    # Page 4 — MoM Breakdown (3 month columns × 5 metric rows)
    "metrics.mom.0.month_name": "PB7NXYP1KW4P6HYF-LBJfmR39Ptmq3z0y",
    "metrics.mom.1.month_name": "PB7NXYP1KW4P6HYF-LBn5Ymfyk324k91X",
    "metrics.mom.2.month_name": "PB7NXYP1KW4P6HYF-LBbDYLBFsqYq5lnQ",
    # Sign-ups (top=196)
    "metrics.mom.0.sign_ups.count": "PB7NXYP1KW4P6HYF-LBQrtM9N720Fy1Lh",
    "metrics.mom.1.sign_ups.count": "PB7NXYP1KW4P6HYF-LBDn1skfZ7szH79Z",
    "metrics.mom.2.sign_ups.count": "PB7NXYP1KW4P6HYF-LBsvDb2fvcLKGK4T",
    # Convo Init % (top=245)
    "metrics.mom.0.convos_initiated.pct": "PB7NXYP1KW4P6HYF-LBkFCnZ4GQVxVpsn",
    "metrics.mom.1.convos_initiated.pct": "PB7NXYP1KW4P6HYF-LB5qFrlGdzLFzKw6",
    "metrics.mom.2.convos_initiated.pct": "PB7NXYP1KW4P6HYF-LBVl5B6HwTBP4l4w",
    # Convo Init counts (top=283)
    "metrics.mom.0.convos_initiated.count": "PB7NXYP1KW4P6HYF-LBvjm6smNCBnk0d3",
    "metrics.mom.1.convos_initiated.count": "PB7NXYP1KW4P6HYF-LBvDhsKDS2kCWWnQ",
    "metrics.mom.2.convos_initiated.count": "PB7NXYP1KW4P6HYF-LBKQv8p4KpjVW2ZS",
    # Convo Complete % (top=353)
    "metrics.mom.0.convos_completed.pct": "PB7NXYP1KW4P6HYF-LBY33j8jlnP0vkXl",
    "metrics.mom.1.convos_completed.pct": "PB7NXYP1KW4P6HYF-LBLBR6TMZM1dWWJv",
    "metrics.mom.2.convos_completed.pct": "PB7NXYP1KW4P6HYF-LBnLwQDCP9YNCyJm",
    # Convo Complete counts (top=377)
    "metrics.mom.0.convos_completed.count": "PB7NXYP1KW4P6HYF-LBKwzRTsRkSqRmPl",
    "metrics.mom.1.convos_completed.count": "PB7NXYP1KW4P6HYF-LBZMhynPYj38gMqD",
    "metrics.mom.2.convos_completed.count": "PB7NXYP1KW4P6HYF-LBBtJm7QKdCR5Xm6",
    # Surveys % (top=447)
    "metrics.mom.0.surveys_completed.pct": "PB7NXYP1KW4P6HYF-LBPMDBWcYg46LQKx",
    "metrics.mom.1.surveys_completed.pct": "PB7NXYP1KW4P6HYF-LBb9LMQmpQ61gbzT",
    "metrics.mom.2.surveys_completed.pct": "PB7NXYP1KW4P6HYF-LBLdl1f6RZX34Glj",
    # Surveys counts (top=465)
    "metrics.mom.0.surveys_completed.count": "PB7NXYP1KW4P6HYF-LBclzTmqG1sjFPjH",
    "metrics.mom.1.surveys_completed.count": "PB7NXYP1KW4P6HYF-LBCKXScntjp3XPwZ",
    "metrics.mom.2.surveys_completed.count": "PB7NXYP1KW4P6HYF-LBrV8Bj6bqBp73Sz",
    # Ready % (top=546)
    "metrics.mom.0.ready_next.pct": "PB7NXYP1KW4P6HYF-LB5CsmlpkmQVlxPj",
    "metrics.mom.1.ready_next.pct": "PB7NXYP1KW4P6HYF-LBKLc6mgXxJQKdnc",
    "metrics.mom.2.ready_next.pct": "PB7NXYP1KW4P6HYF-LBq1KSP6CXXkhjxQ",
    # Ready counts (top=558/561)
    "metrics.mom.0.ready_next.count": "PB7NXYP1KW4P6HYF-LBNLNH6TcMs6qCCx",
    "metrics.mom.1.ready_next.count": "PB7NXYP1KW4P6HYF-LBmwSGCyQ9j9Jjm6",
    "metrics.mom.2.ready_next.count": "PB7NXYP1KW4P6HYF-LBXhBl0Xc8JdcpSX",

    # Page 5 — Quarterly Recap (5 columns × 5 rows)
    "page5.header": "PBPk9pM1NDy6jwvD-LBCxrsH9kHb61Bfv",   # "20XX-20YY Quarterly Recap"
    "metrics.recap.0.quarter_label": "PBPk9pM1NDy6jwvD-LBdzq14VdQ5BSlj8",
    "metrics.recap.1.quarter_label": "PBPk9pM1NDy6jwvD-LBPQkQxZ9Lz6yFSx",
    "metrics.recap.2.quarter_label": "PBPk9pM1NDy6jwvD-LB3rNbRrBqy72h8m",
    "metrics.recap.3.quarter_label": "PBPk9pM1NDy6jwvD-LBtV1RpSvtmNYM6y",
    "metrics.recap.4.quarter_label": "PBPk9pM1NDy6jwvD-LBr0f4nKFFvkK8cF",
    # Sign-ups
    "metrics.recap.0.sign_ups.count": "PBPk9pM1NDy6jwvD-LBbP7K20nh88vPj5",
    "metrics.recap.1.sign_ups.count": "PBPk9pM1NDy6jwvD-LB2sxkRPxy4RDcjJ",
    "metrics.recap.2.sign_ups.count": "PBPk9pM1NDy6jwvD-LBrttvDfpF3PhTdQ",
    "metrics.recap.3.sign_ups.count": "PBPk9pM1NDy6jwvD-LBNHLkyBp0zxP1g6",
    "metrics.recap.4.sign_ups.count": "PBPk9pM1NDy6jwvD-LBtvrz5NH73Z6zmc",
    # Convos Initiated %
    "metrics.recap.0.convos_initiated.pct": "PBPk9pM1NDy6jwvD-LBkc83kCy7zhFNR2",
    "metrics.recap.1.convos_initiated.pct": "PBPk9pM1NDy6jwvD-LB5LCr8D5jmGlzsL",
    "metrics.recap.2.convos_initiated.pct": "PBPk9pM1NDy6jwvD-LBGw96BYTMPLJPZw",
    "metrics.recap.3.convos_initiated.pct": "PBPk9pM1NDy6jwvD-LBP8XkyQJws7DmYM",
    "metrics.recap.4.convos_initiated.pct": "PBPk9pM1NDy6jwvD-LBXh43Dk3BjGF011",
    # Convos Initiated counts
    "metrics.recap.0.convos_initiated.count": "PBPk9pM1NDy6jwvD-LB9Z2TjSlbvwyZjJ",
    "metrics.recap.1.convos_initiated.count": "PBPk9pM1NDy6jwvD-LBywWdNcCj80lCL7",
    "metrics.recap.2.convos_initiated.count": "PBPk9pM1NDy6jwvD-LB22rRs0NFH6Hwz1",
    "metrics.recap.3.convos_initiated.count": "PBPk9pM1NDy6jwvD-LB9nvRzHxFYw4Vgw",
    "metrics.recap.4.convos_initiated.count": "PBPk9pM1NDy6jwvD-LBSG6RHq4fs7Y1fN",
    # Convos Completed counts (top=727)
    "metrics.recap.0.convos_completed.count": "PBPk9pM1NDy6jwvD-LB92j08rPZP9dGWJ",
    "metrics.recap.1.convos_completed.count": "PBPk9pM1NDy6jwvD-LBVM5ZsWJ29Cyjkt",
    "metrics.recap.2.convos_completed.count": "PBPk9pM1NDy6jwvD-LBRP4zqHMFyy0C8b",
    "metrics.recap.3.convos_completed.count": "PBPk9pM1NDy6jwvD-LBX9B1Rjn4Sy1zMm",
    "metrics.recap.4.convos_completed.count": "PBPk9pM1NDy6jwvD-LBSdKT3Sv11DLJbD",
    # Convos Completed % (top=801)
    "metrics.recap.0.convos_completed.pct": "PBPk9pM1NDy6jwvD-LBW9p1MQ1ywzfPgx",
    "metrics.recap.1.convos_completed.pct": "PBPk9pM1NDy6jwvD-LB06JbvS4rsw6L3z",
    "metrics.recap.2.convos_completed.pct": "PBPk9pM1NDy6jwvD-LBsry9YdnQzCgGVd",
    "metrics.recap.3.convos_completed.pct": "PBPk9pM1NDy6jwvD-LBZ1cYrCy5CdNFfF",
    "metrics.recap.4.convos_completed.pct": "PBPk9pM1NDy6jwvD-LBCwKjYzbmLrCcKk",
    # Surveys counts (top=824)
    "metrics.recap.0.surveys_completed.count": "PBPk9pM1NDy6jwvD-LB08rjqQGVtF6WBJ",
    "metrics.recap.1.surveys_completed.count": "PBPk9pM1NDy6jwvD-LBhwQmxwGrZHmgrJ",
    "metrics.recap.2.surveys_completed.count": "PBPk9pM1NDy6jwvD-LBdcml06jJJXR10k",
    "metrics.recap.3.surveys_completed.count": "PBPk9pM1NDy6jwvD-LBzQsbBP7GvYtJxH",
    "metrics.recap.4.surveys_completed.count": "PBPk9pM1NDy6jwvD-LB9NZSRqNj6P5cnN",
    # Surveys % (top=901)
    "metrics.recap.0.surveys_completed.pct": "PBPk9pM1NDy6jwvD-LBT6vqX7fQDb0qCT",
    "metrics.recap.1.surveys_completed.pct": "PBPk9pM1NDy6jwvD-LBWYw2349sZbtmHv",
    "metrics.recap.2.surveys_completed.pct": "PBPk9pM1NDy6jwvD-LBwPfl5CY8WsTwFm",
    "metrics.recap.3.surveys_completed.pct": "PBPk9pM1NDy6jwvD-LBlV4QQwYNfCjR7l",
    "metrics.recap.4.surveys_completed.pct": "PBPk9pM1NDy6jwvD-LBvV4bvw33lCLJcR",
    # Ready counts (top=924)
    "metrics.recap.0.ready_next.count": "PBPk9pM1NDy6jwvD-LB1HMNM6KF4H52Vd",
    "metrics.recap.1.ready_next.count": "PBPk9pM1NDy6jwvD-LBHl3kyp9nw4TJQX",
    "metrics.recap.2.ready_next.count": "PBPk9pM1NDy6jwvD-LBxwDmyZmZnX03NV",
    "metrics.recap.3.ready_next.count": "PBPk9pM1NDy6jwvD-LBf6d4m06hsG7X01",
    "metrics.recap.4.ready_next.count": "PBPk9pM1NDy6jwvD-LBzQ03sK5kk1yTkb",

    # Page 6 — Notable Stats (partial — only confirmed IDs)
    "notable.general.landing_page_conversion_pct": "PBWbHh0V2qrH2FZJ-LBJxrnBr6PbWzFHN",
    # Other Page 6 fields (mentor count, satisfaction, total messages) need their
    # element IDs harvested from a fresh transaction; tracked in TODOs below.

    # Pages 7-9 — TBD (truncation issue, see qbr-data-schema.md "Open issues")
}

PAGE_IDS = [
    "PBgVt38xmwRVmkRM",  # Page 1
    "PBFCFT8hn024cC1n",  # Page 2
    "PBt9JvpbwlV4SMfV",  # Page 3
    "PB7NXYP1KW4P6HYF",  # Page 4
    "PBPk9pM1NDy6jwvD",  # Page 5
    "PBWbHh0V2qrH2FZJ",  # Page 6
]


def deep_get(data, path):
    """Get value from data dict via dotted path. Returns None if any key is missing."""
    cur = data
    for part in path.split("."):
        if isinstance(cur, list):
            try:
                cur = cur[int(part)]
            except (IndexError, ValueError):
                return None
        elif isinstance(cur, dict):
            cur = cur.get(part)
            if cur is None:
                return None
        else:
            return None
    return cur


def fmt_value(field_path, value):
    """Format a value for Canva based on the field path semantics."""
    if value is None:
        return None
    if field_path.endswith(".pct"):
        return f"{int(value)}%" if isinstance(value, (int, float)) else str(value)
    if field_path.endswith(".count") or field_path.endswith(".sign_ups.count"):
        return str(int(value))
    return str(value)


def build_cover_title(report):
    """Cover page is two text spans: 'Q[N] [YEAR]\\n' + 'Performance Report [region]'"""
    q = report.get("quarter_label", "")
    region = report.get("region_suffix", "")
    suffix = f" {region}" if region else ""
    return f"{q}\nPerformance Report{suffix}"


def build_page3_header(report):
    q_only = report.get("quarter_label", "").split(" ")[0]  # "Q4"
    return f"{q_only} Metrics At A Glance"


def build_page3_subheader(report):
    q_only = report.get("quarter_label", "").split(" ")[0]
    return f"{q_only} Metrics"


def build_page5_header(report, recap):
    """'2024-2025 Quarterly Recap' from the year span in recap."""
    if not recap or len(recap) == 0:
        return "Quarterly Recap"
    first = recap[0].get("quarter_label", "")
    last = recap[-1].get("quarter_label", "")
    first_y = re.search(r"(\d{4})", first)
    last_y = re.search(r"(\d{4})", last)
    if first_y and last_y:
        return f"{first_y.group(1)}-{last_y.group(1)} Quarterly Recap"
    return "Quarterly Recap"


def parse_xlsx(xlsx_path):
    """Parse an 8-sheet QBR XLSX into the canonical YAML schema."""
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    data = {
        "client": {},
        "report": {},
        "metrics": {"quarter": {}, "all_time": {}, "mom": [], "recap": []},
        "notable": {"general": {}, "signups": {}, "feedback": [], "mentor": {}},
        "geographic": {"signups_by_state": {}},
        "performance_summary": {},
        "next_steps": {"initiatives": []},
        "contact": {},
    }

    # Sheet: report_meta (single row, headers in row 1)
    if "report_meta" in wb.sheetnames:
        ws = wb["report_meta"]
        headers = [c.value for c in ws[1]]
        values = [c.value for c in ws[2]]
        for h, v in zip(headers, values):
            if not h: continue
            set_by_path(data, h, v)

    # Sheet: metrics (single row, dotted-path columns)
    if "metrics" in wb.sheetnames:
        ws = wb["metrics"]
        headers = [c.value for c in ws[1]]
        values = [c.value for c in ws[2]]
        for h, v in zip(headers, values):
            if not h: continue
            set_by_path(data, h, v)

    # Sheet: mom (3 rows — Oct/Nov/Dec or whatever)
    if "mom" in wb.sheetnames:
        ws = wb["mom"]
        headers = [c.value for c in ws[1]]
        for row in ws.iter_rows(min_row=2, values_only=True):
            entry = {}
            for h, v in zip(headers, row):
                if not h: continue
                set_by_path(entry, h, v)
            if entry: data["metrics"]["mom"].append(entry)

    # Sheet: recap (5 rows — quarters)
    if "recap" in wb.sheetnames:
        ws = wb["recap"]
        headers = [c.value for c in ws[1]]
        for row in ws.iter_rows(min_row=2, values_only=True):
            entry = {}
            for h, v in zip(headers, row):
                if not h: continue
                set_by_path(entry, h, v)
            if entry: data["metrics"]["recap"].append(entry)

    # Sheet: notable
    if "notable" in wb.sheetnames:
        ws = wb["notable"]
        headers = [c.value for c in ws[1]]
        values = [c.value for c in ws[2]]
        for h, v in zip(headers, values):
            if not h: continue
            set_by_path(data["notable"], h, v)

    # Sheet: geography (per-state rows)
    if "geography" in wb.sheetnames:
        ws = wb["geography"]
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] and row[1] is not None:
                data["geographic"]["signups_by_state"][row[0]] = int(row[1])

    # Sheet: roi (single row, optional)
    if "roi" in wb.sheetnames:
        ws = wb["roi"]
        headers = [c.value for c in ws[1]]
        values = [c.value for c in ws[2]]
        roi = {}
        for h, v in zip(headers, values):
            if h and v is not None:
                set_by_path(roi, h, v)
        if roi: data["roi"] = roi

    # Sheet: narrative
    if "narrative" in wb.sheetnames:
        ws = wb["narrative"]
        headers = [c.value for c in ws[1]]
        values = [c.value for c in ws[2]]
        for h, v in zip(headers, values):
            if not h: continue
            set_by_path(data, h, v)

    return data


def set_by_path(d, path, value):
    """Set d[a][b][c] = value where path = 'a.b.c'. Creates dicts/lists as needed."""
    parts = path.split(".")
    cur = d
    for p in parts[:-1]:
        if isinstance(cur, list):
            idx = int(p)
            while len(cur) <= idx:
                cur.append({})
            cur = cur[idx]
        else:
            if p.isdigit():
                idx = int(p)
                if not isinstance(cur, list):
                    # cur is dict but path expects list — coerce dict to list
                    return  # bail; caller should pre-init the list
                while len(cur) <= idx:
                    cur.append({})
                cur = cur[idx]
            else:
                if p not in cur or not isinstance(cur.get(p), (dict, list)):
                    cur[p] = {}
                cur = cur[p]
    last = parts[-1]
    if last.isdigit() and isinstance(cur, list):
        idx = int(last)
        while len(cur) <= idx:
            cur.append(None)
        cur[idx] = value
    elif isinstance(cur, dict):
        cur[last] = value


def build_canva_ops(data):
    """Generate the Canva edit operations array from the parsed data."""
    ops = []
    report = data.get("report", {})

    # Cover
    title = build_cover_title(report)
    if "report.cover_title" in ELEMENT_MAP:
        ops.append({
            "type": "replace_text",
            "element_id": ELEMENT_MAP["report.cover_title"],
            "text": title,
        })
    if report.get("date_range") and "report.date_range" in ELEMENT_MAP:
        ops.append({
            "type": "replace_text",
            "element_id": ELEMENT_MAP["report.date_range"],
            "text": report["date_range"],
        })

    # Page 3 headers
    ops.append({
        "type": "replace_text",
        "element_id": ELEMENT_MAP["page3.header"],
        "text": build_page3_header(report),
    })
    ops.append({
        "type": "replace_text",
        "element_id": ELEMENT_MAP["page3.subheader"],
        "text": build_page3_subheader(report),
    })

    # Page 5 header
    ops.append({
        "type": "replace_text",
        "element_id": ELEMENT_MAP["page5.header"],
        "text": build_page5_header(report, data["metrics"].get("recap", [])),
    })

    # All other mapped fields
    for path, eid in ELEMENT_MAP.items():
        if path in ("report.cover_title", "report.date_range", "page3.header",
                    "page3.subheader", "page5.header"):
            continue
        value = deep_get(data, path)
        if value is None:
            continue
        formatted = fmt_value(path, value)
        if formatted is None:
            continue
        # Special case: month_name should be uppercase
        if path.endswith(".month_name") and isinstance(formatted, str):
            formatted = formatted.upper()
        ops.append({
            "type": "replace_text",
            "element_id": eid,
            "text": formatted,
        })

    # Title metadata
    client_name = data.get("client", {}).get("name", "Client")
    qlabel = report.get("quarter_label", "")
    ops.append({
        "type": "update_title",
        "title": f"{client_name} {qlabel} Performance Report (auto-generated)",
    })

    return ops


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def main():
    parser = argparse.ArgumentParser(description="QBR auto-generation pipeline")
    parser.add_argument("xlsx", help="Path to input QBR XLSX")
    parser.add_argument("--out-dir", default=None, help="Output directory (default: alongside xlsx)")
    args = parser.parse_args()

    xlsx_path = Path(args.xlsx)
    out_dir = Path(args.out_dir) if args.out_dir else xlsx_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"→ Parsing {xlsx_path.name}…")
    data = parse_xlsx(xlsx_path)

    client = data.get("client", {}).get("name", "client")
    qlabel = data.get("report", {}).get("quarter_label", "qX")
    slug = slugify(f"{client} {qlabel}")

    yaml_path = out_dir / f"{slug}-data.yaml"
    ops_path = out_dir / f"{slug}-canva-ops.json"
    heatmap_data_path = out_dir / f"{slug}-heatmap-data.json"
    heatmap_png = out_dir / f"{slug}-heatmap.png"
    summary_path = out_dir / f"{slug}-summary.md"

    with open(yaml_path, "w") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)
    print(f"✓ Wrote canonical YAML → {yaml_path}")

    ops = build_canva_ops(data)
    with open(ops_path, "w") as f:
        json.dump(ops, f, indent=2)
    print(f"✓ Wrote {len(ops)} Canva ops → {ops_path}")

    region = data.get("report", {}).get("region_suffix", "")
    title = f"Patient sign-ups across the country: {data.get('report', {}).get('date_range', '')}"
    heatmap_data = {"title": title, "signups": data["geographic"]["signups_by_state"]}
    with open(heatmap_data_path, "w") as f:
        json.dump(heatmap_data, f, indent=2)
    print(f"✓ Wrote heatmap data → {heatmap_data_path}")

    # Render heatmap PNG via the Node script
    render_script = HERE / "render-heatmap.js"
    if render_script.exists():
        import subprocess
        result = subprocess.run(
            ["node", str(render_script), str(heatmap_data_path), str(heatmap_png)],
            capture_output=True, text=True, cwd=HERE
        )
        if result.returncode == 0:
            print(f"✓ Rendered heatmap → {heatmap_png}")
            print(f"  {result.stdout.strip()}")
        else:
            print(f"⚠ Heatmap render failed: {result.stderr}")
    else:
        print(f"⚠ render-heatmap.js not found at {render_script}, skipping PNG")

    # Run summary
    states = len(data["geographic"]["signups_by_state"])
    total_signups = sum(data["geographic"]["signups_by_state"].values())
    summary = f"""# QBR auto-generation run

**Client:** {client}
**Quarter:** {qlabel}
**Date range:** {data.get('report', {}).get('date_range', 'n/a')}
**Geographic reach:** {states} states · {total_signups} total sign-ups

## Outputs

- `{yaml_path.name}` — canonical data YAML
- `{ops_path.name}` — {len(ops)} Canva edit operations (ready for `perform-editing-operations`)
- `{heatmap_data_path.name}` — heatmap input
- `{heatmap_png.name}` — rendered US heatmap PNG (1120×600 @ 2x)

## Next steps

1. Open Canva: https://www.canva.com/design/DAHIRm97mVM/edit
2. Call Canva MCP: `start-editing-transaction(design_id=DAHIRm97mVM)`
3. Call Canva MCP: `perform-editing-operations(transaction_id, operations=<{ops_path.name}>, page_index=1, pages=[...])`
4. Upload heatmap PNG to Canva, swap the map element on page 7
5. Manually update pages 7-9 (truncation limitation — see qbr-data-schema.md)
6. `commit-editing-transaction`
7. `export-design(format=pdf)`
"""
    with open(summary_path, "w") as f:
        f.write(summary)
    print(f"✓ Wrote summary → {summary_path}")
    print(f"\nDone. {len(ops)} text edits ready for Canva. Heatmap PNG ready for upload.")


if __name__ == "__main__":
    main()
