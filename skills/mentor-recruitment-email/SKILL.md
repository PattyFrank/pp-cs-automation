---
name: mentor-recruitment-email
description: Generates a 3-email mentor recruitment sequence (intro / follow-up / final) for a PatientPartner client onboarding. Personalized to the condition, the client brand, and the program specifics in the client's intake.yaml. Reuses voice-profile.md + audience.md so the emails sound like PatientPartner without any prompt tuning per run.
---

Generate a 3-email mentor recruitment sequence for a PatientPartner client.
Usage: `/mentor-recruitment-email [client-slug]`

`$ARGUMENTS`

---

## What this skill does

Drafts three emails the operations team would otherwise hand-write per client. The sequence:

1. **Email 1 — Intro / The Ask.** Recipient is a patient who's been through the condition. Goal: get them to consider becoming a paid mentor. Lead with empathy + the specific impact mentors have. End with a soft CTA.
2. **Email 2 — Follow-up / Social Proof.** Sent 5–7 days after Email 1 if no response. Include 1–2 specific outcome stats (from PP's proof-point bank) and a quote from an existing mentor.
3. **Email 3 — Final / Last Chance.** Sent ~14 days after Email 1. Short, direct, no pressure. "If now isn't the time, here's the link for later."

Each email comes with:
- 3 A/B subject line variants (per voice-profile rules)
- Preview text (the gray subject-line preview line)
- Body copy (HTML + plain-text versions)
- Send-day / send-time recommendation (defaults: Tue 10am ET, Thu 9am ET, Tue 11am ET)
- Required disclaimers and PV reporting line if the client is Rx

---

## Inputs

**Required (from intake.yaml):**
- `client.name`
- `client.legal_name`
- `product.brand_name`
- `product.condition`
- `product.therapy_area`
- `product.regulatory_class`
- `program.name`
- `program.mentor_compensation`
- `compliance.isi_text` (if Rx)
- `compliance.pv_email`
- `compliance.job_code`
- `audience.primary_persona`
- `audience.pain_points`

**Optional but improves output:**
- `voice.banned_phrases`, `voice.required_phrases`
- `program.launch_target_date` (drives urgency framing)
- `audience.decision_drivers`

**Brand context (always loaded):**
- `brand/voice-profile.md` — voice, tone, vocabulary
- `brand/audience.md` — ICP language, pain points, decision triggers
- `pp-brand-reference.md` — proof-point bank, compliance boilerplate

**Past examples (for style calibration):**
- `tests/anktiva-cobranded/` — past cobranded client output
- `tests/dupixent-cobranded/`

---

## Process

1. **Locate intake.** Read `client-onboarding/{client-slug}/intake.yaml`. If the file doesn't exist, ask the user for the client slug and offer to copy from `client-onboarding/_templates/intake.yaml`.

2. **Validate required fields.** If any required field is missing or empty, ask the user interactively for ONLY those fields. Do not re-ask for fields the user has already provided.

3. **Load brand context.** Read voice-profile, audience, and pp-brand-reference. Pull:
   - 2–3 proof-point stats relevant to the condition's therapy area
   - The voice tone guidance (formal score, bold score, vocab avoid list)
   - The audience.md pain-point language for the matching persona

4. **Draft Email 1 — Intro / The Ask.**
   - Subject: 3 variants (test: question / statement / specific stat)
   - Opener: empathy hook anchored to the patient's experience with `{condition}`
   - Body: 2–3 short paragraphs explaining the program, mentor compensation, and time commitment
   - CTA: soft — "Want to learn more? Reply or click below."
   - Sign-off: from "[Program Name] Team" (use `program.name`)

5. **Draft Email 2 — Follow-up / Social Proof.**
   - Subject: refers back to first email but doesn't say "follow-up" verbatim
   - Body: lead with a specific outcome ("Last year, mentors in [program] helped patients achieve X") + 1 mentor quote
   - CTA: medium — direct link to apply

6. **Draft Email 3 — Final / Last Chance.**
   - Subject: short, no urgency tricks. e.g., "One last note from {program.name}"
   - Body: 2 sentences max, no guilt, plus the link
   - Sign-off: simple

7. **Apply compliance.** If `regulatory_class` is "Rx":
   - Append ISI text block at the bottom of each email (verbatim from intake)
   - Add PV reporting footer line: "Report adverse events to {pv_email} or 1-800-FDA-1088"
   - Add MLR job code in email footer: `{compliance.job_code}`

8. **Apply voice rules.**
   - Strip any `voice.banned_phrases` from drafts (replace with neutral alternative)
   - Verify `voice.required_phrases` appear at least once across the sequence
   - Run final pass against voice-profile.md tone scores

9. **Output.** Write to `client-onboarding/{client-slug}/mentor-recruitment-email/`:
   - `email-1-intro.md`
   - `email-2-follow-up.md`
   - `email-3-final.md`
   - `subject-line-variants.md` (all 9 variants in one place for A/B testing setup)
   - `send-schedule.md` (recommended send times + day-of-week reasoning)
   - `README.md` (summary + handoff instructions for the operations team)

---

## Output Format (per email file)

```markdown
# Email {N} — {Title}

**Send timing:** {day, time, timezone}
**Send trigger:** {immediate | N days after Email N-1 if no reply}

## Subject line variants

A. {variant 1 — question style}
B. {variant 2 — statement style}
C. {variant 3 — specific stat / number}

## Preview text

{Preview line — appears next to subject in inbox preview, ~90 chars}

## Body (HTML)

{HTML body with proper <p>, <a>, <strong> tags. Inline-styled for email clients.}

## Body (plain-text)

{Plain-text fallback for email clients that block HTML.}

## Compliance footer (Rx only)

{ISI block + PV email + job code, verbatim from intake.yaml}

## Notes for reviewer

{Any caveats, "this assumes X", or things to double-check before sending}
```

---

## Quality bar

Before declaring done, verify:

- [ ] All 3 emails read like one coherent sequence (consistent voice, not three disconnected drafts)
- [ ] Each email has a clear, single CTA
- [ ] Subject lines avoid spam triggers ("free", "act now", excessive capitalization, exclamation points)
- [ ] Body lengths: Email 1 = 120–160 words; Email 2 = 100–130 words; Email 3 = 50–80 words
- [ ] No banned phrases from intake or voice-profile.md "avoid" list
- [ ] If Rx: ISI block + PV reporting line + job code appear in every email
- [ ] Voice-profile tone scores match (formal 6/10, bold 7/10 — not too casual)
- [ ] At least one specific stat from PP proof-point bank appears (68% / 71% / 73% / 90% / 133.5 days / <4 mo)
- [ ] No client-name typos (e.g., Sanofi vs. SANOFI vs. sanofi-aventis — match `client.legal_name`)

---

## Verification

To test this skill against a real past client:

1. Copy `client-onboarding/_templates/intake.yaml` to `client-onboarding/dupixent-test/intake.yaml`
2. Fill in Dupixent-specific fields (Sanofi, dupilumab, atopic dermatitis, dermatology, Rx)
3. Run `/mentor-recruitment-email dupixent-test`
4. Compare output to the actual mentor recruitment emails shipped for Dupixent
5. Score: ship-as-is / needs-edits / wrong
6. If "needs-edits" — fix this SKILL.md, not the output

Once 3 consecutive new clients use the output as-is with no edits, mark the skill **stable**.

---

## Reference proof-point bank (from pp-brand-reference.md)

Pull from these when injecting stats. Match to the therapy area when possible.

| Stat | Use when |
|---|---|
| 68% more starts | Adherence/initiation framing |
| 71% decision impact | Patient decision support framing |
| 73% connection rate | Mentor program scale framing |
| 90% confidence boost | Patient experience / outcomes framing |
| 133.5 more days on therapy | Persistence / pharmacoeconomics framing |
| <4 months to deployment | B2B / enterprise speed framing |

---

## Files in this skill folder

- `SKILL.md` — this file (the contract)
- `examples/` — past outputs against test clients (added as we run it)
