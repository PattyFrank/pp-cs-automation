---
name: mentee-consent-form
description: Generates a Mentee Consent Form (.docx) for a PatientPartner client onboarding. Adapts to the client's regulatory class (clinical trial, pharma, med device) and region (US / CA / EU). Mirrors the canonical PatientPartner format — Title (PP teal #59B6BE, 30pt), Heading-2 sections (PP navy #1C4160, bold), HK Grotesk body, exact bold/italic emphasis pattern. Two deliverables: (1) approved .docx, (2) Figma mockup with annotations [Phase 2 — to be added].
---

Generate a Mentee Consent Form for a PatientPartner client onboarding.
Usage: `/mentee-consent-form [client-slug]`

`$ARGUMENTS`

---

## Canonical examples (source of truth)

Three real consent forms were ingested and dumped to `canonical-examples/`:

| File | Type | Region | Notable |
|---|---|---|---|
| `CT20-extracted.md` | Clinical Trial · light variant | US | Stripped: no Text/phone, no Participant Info section, simple signature |
| `BI-USA-extracted.md` | Clinical Trial · full | US | Adds Text/phone + Participant Info + Consent Confirmation |
| `BI-CAN-extracted.md` | Clinical Trial · full | Canada | Same as US but "PatientPartner Site may contact" (vs "PatientPartner may contact") + "Patient ID (or Study ID)" + no "(if enrolled in study)" qualifier |

Always diff a new generation against the appropriate canonical example before declaring done.

---

## Format spec — applies to every output

### Brand styling (verified from docx XML)

| Element | Style | Color | Font | Size | Weight |
|---|---|---|---|---|---|
| Title | "Mentee Consent Form" | **#59B6BE** (PP mint-deep teal) | HK Grotesk | 30pt | Bold |
| Heading 1 | scope line | navy variant | HK Grotesk | (default H1) | Bold |
| Heading 2 | section heads | **#1C4160** (PP navy) | HK Grotesk | (default H2) | Bold |
| Body | normal text | default ink | HK Grotesk | 11pt | Regular (with selective bold/italic) |
| Links | inline URLs | **#1C4160** (PP navy) | HK Grotesk | inherit | Regular |

### Header asset (fixed across all clients · all regions · all regulatory classes)

Every PatientPartner consent form embeds the **same banner PNG** at the top of every page via `word/header1.xml`. Verified byte-identical (10068 bytes) across all 3 canonical examples (CT20, BI-USA, BI-CAN).

- **Asset path:** `pp-skills/consent-form/header-assets/patientpartner-header.png`
- **Visual:** Light teal full-width band · PatientPartner wordmark in #59B6BE (mint-deep teal) top-left · stethoscope-in-speech-bubble icon · ™ symbol after wordmark · decorative curved teal swoosh on right side · white cutout below creating page-start boundary
- **Embed mechanism:** Word `<w:header>` references `media/image1.png` via `rId1`; `pic:pic` element wraps a `blip` with the embed reference
- **Single-document branding:** Header is **PP-only** (no client logo) in all 3 canonical examples — even though BI = Boehringer Ingelheim. Co-branded variant (PP + client logo side-by-side) has not been observed yet — see "Co-branded variation" below.

**Co-branded variation [TBD — no canonical example yet]:**
For pharma clients on cobranded programs (e.g., Sanofi-Dupixent), the header would likely add the client logo on the right side, replacing or pairing with the existing teal swoosh. **Do not generate co-branded headers until a verified example is added to this skill.** Default to PP-only header until then.

### Footer behavior

Verified across all 3 canonical examples:

- **CT (trial), OTC, device:** Footer is **empty** in all 3 examples. No page numbers, no copyright, no PV reporting — it's all in the body if needed.
- **Rx (inferred — no canonical):** Footer must include `{compliance.job_code}` left-aligned + `© {year} {client.legal_name}. All rights reserved.` right-aligned. Per the variation matrix already in this spec.
- **Trial sponsors with IRB requirements:** Some sponsors require an IRB approval stamp/version reference in the footer (e.g., "Protocol v3.2 · IRB approved 2026-01-15"). Flag this for first generation of any IRB-regulated study and ask the operations team to confirm before locking.

### Canonical section order

```
1.  Title:              "Mentee Consent Form"
2.  Heading 1:          "Peer Mentorship Program for {scope} Support"
3.  Heading 2:          Peer Mentorship Program
                          - Purpose paragraph
                          - "What a mentor is not." paragraph
4.  Heading 2:          Communication Platform
                          - Monitored platform paragraph (with "not 24/7" warnings)
5.  Heading 2:          Confidentiality
                          - HIPAA paragraph
6.  Heading 2:          Conduct and boundaries
                          - 3 bullet expectations
7.  Heading 2:          Voluntary Participation
                          - 1 paragraph
8.  Heading 2:          Text/phone consent (OPTIONAL — only if SMS/voice opt-in)
                          - 1 paragraph re: TCPA-style consent
9.  Heading 2:          Acknowledgements
                          - Privacy policy link line
10. Heading 2:          Statement of Consent
                          - Terms link paragraph
11. Heading 2:          Participant Information (OPTIONAL — CT only)
                          - 5 fill-in fields (Name, Patient ID, Trial Name, Site, PI)
12. Heading 2:          Consent Confirmation (OPTIONAL — when sec 11 present)
                          - Sign-below confirmation
13. Signature block:    Mentee Name / Signature / Date (bold labels, blank lines)
```

### Bold/italic emphasis pattern (consistent across all 3 examples)

Every output must apply these inline marks **exactly**:

| Phrase | Treatment |
|---|---|
| `Purpose:` (paragraph opener) | **bold** |
| `peer mentor` (first mention) | **bold** |
| `What a mentor is not.` | **bold**, with `not` also ***italic+bold*** |
| `not` (when emphasizing what mentors aren't or won't do) | **bold** |
| `not 24/7` | **bold** |
| `not for emergencies` | **bold** |
| `911` (US) or `local emergency number` (intl) | **bold** |
| `HIPAA` (when referenced as definitional term) | **bold** |
| `not your health-care providers` | **bold** |
| `not` (in `may not be "medical records"`) | **bold** |
| `Mentee Name:` / `Signature:` / `Date:` (signature labels) | **bold** |

### Standard text blocks (re-use verbatim)

These passages appear nearly identically across all 3 examples — treat as locked:

**Confidentiality (block):**
> Your communications may be reviewed by study staff for monitoring purposes.
>
> However, private health information as defined by HIPAA will **not** be shared outside the study team without your permission, except as required by law. Mentors will not have access to your medical records or study data. You are free to share your own experiences, but you should not feel obligated to disclose personal health information. Messages and information shared on the platform may **not** be "medical records," but we still protect your information.

**Conduct and boundaries (3 bullets, fixed):**
> - Please treat mentors with respect; no abusive, discriminatory, or threatening content.
> - Mentors are asked to share personal experience only and to avoid giving medical advice or discussing off-protocol treatment changes.
> - You may block or report any interaction that makes you uncomfortable.

**Voluntary Participation (1 paragraph, fixed):**
> Participation in the mentorship program is completely voluntary. You may choose not to participate or to stop at any time without affecting your involvement in the {study | treatment | procedure} or your medical care.

**Acknowledgements (1 line, link injected) — locked:**
> I have read and hereby agree to the **PatientPartner** Privacy Policy at **https://patient.patientpartner.com/privacy**.

Note: this is **PatientPartner's** privacy policy, not the client's. PatientPartner runs the mentor program and handles all mentee data; the client (sponsor / pharma / device co.) is downstream. The 3 canonical examples have a leftover `RightDevice Privacy Policy at .` from an earlier client template — **replace this verbatim text in every generation** with the locked line above.

**Statement of Consent (1 paragraph, link injected):**
> I have read and understood the information above. I understand my participation as a Mentee in this program, the voluntary nature of participation, and the confidentiality requirements. By signing below, I agree to participate based on the terms of this consent form and the Mentee Terms and Conditions at {pp_terms_url}.

---

## Variation matrix — by `regulatory_class`

The skill switches behavior based on `intake.yaml → product.regulatory_class`.

### `regulatory_class: trial` (Clinical Trial)

What we have canonical examples for. Use as default.

- **H1 scope:** "Peer Mentorship Program for Clinical Trial Support"
- **Purpose framing:** "As part of **this study**, you may choose to participate…"
- **Voluntary closing:** "…without affecting your involvement in **the clinical trial** or your medical care."
- **Sections include:** Communication Platform · Confidentiality (HIPAA) · Conduct · Voluntary · Text/phone (optional) · Acknowledgements · Statement of Consent · Participant Information (5 fields) · Consent Confirmation
- **Signature labels:** Participant / Patient Name · Participant / Patient ID (+ "or Study ID" for CA) · Clinical Trial Name · Site / Study Location · Principal Investigator
- **Light variant** (e.g., CT20): drop Text/phone, drop Participant Information, drop Consent Confirmation — use simple `Mentee Name / Signature / Date` block. Trigger via `intake.yaml → consent_form.variant: light`.

### `regulatory_class: Rx` (Pharma — drug-based mentorship outside a CT)

Inferred. **No verified example yet** — first generated draft must be reviewed extra-carefully.

- **H1 scope:** "Peer Mentorship Program for {therapy_area} Support" (e.g., "Atopic Dermatitis Support") OR "Peer Mentorship Program for {brand_name} Patients"
- **Purpose framing:** "As part of **your treatment journey** with {brand_name}, you may choose to participate…"
- **Voluntary closing:** "…without affecting **your treatment** or your medical care."
- **Sections include:** Communication Platform · Confidentiality (HIPAA) · Conduct · Voluntary · Text/phone (optional) · Acknowledgements · Statement of Consent
- **Add (Rx-specific):** ISI block (Important Safety Information from `intake.yaml → compliance.isi_text`, verbatim) + PV reporting line ("Report adverse events to {pv_email} or 1-800-FDA-1088") + MLR job code in footer (`{compliance.job_code}`).
- **Drop:** Participant Information block (no clinical trial fields) · Principal Investigator field
- **Signature labels:** Mentee Name · Signature · Date (basic block — no patient ID/site/PI)

### `regulatory_class: device` (Med Device)

Inferred. **No verified example yet** — flag for first-generation review.

- **H1 scope:** "Peer Mentorship Program for {procedure_or_device_name} Support" (e.g., "Bear Implant Support" or "ReActiv8 Implant Support")
- **Purpose framing:** "As you consider or recover from **{procedure_name}**, you may choose to participate…"
- **Voluntary closing:** "…without affecting **your procedure** or your medical care."
- **Sections include:** Communication Platform · Confidentiality (HIPAA) · Conduct · Voluntary · Text/phone (optional) · Acknowledgements · Statement of Consent
- **Add (device-specific):** Device safety disclosure (if `intake.yaml → compliance.device_disclosure` is set) — e.g., "This program does not provide instructions on the use of {device_name}. Always follow your physician's guidance."
- **Drop:** Participant Information block (no clinical trial fields)
- **Signature labels:** Mentee Name · Signature · Date

### `regulatory_class: OTC`

Lighter variant — drop HIPAA-specific framing where it doesn't apply. (Most PP clients are Rx/CT/device — OTC is rare.)

---

## Region matrix — by `intake.yaml → client.region`

Applied as a small overlay on top of the regulatory variant.

| Region | Substitutions |
|---|---|
| `US` (default) | "911" for emergency line · "PatientPartner may contact you" (Text/phone block) · HIPAA reference standard |
| `CA` | "your local emergency number 911" · "the PatientPartner Site may contact you" · "Patient ID (or Study ID)" · drop "(if enrolled in study)" qualifiers · note: PIPEDA may apply but HIPAA still referenced for cross-border data sharing |
| `UK / EU` | "your local emergency number" · GDPR reference instead of HIPAA · "Mentors are not data controllers" · drop "911" entirely |
| `AU / NZ` | "000" for emergency · drop HIPAA, reference Privacy Act 1988 |

---

## Inputs (from `intake.yaml`)

**Required:**
- `client.name` (e.g., "Boehringer Ingelheim", "OSSIO")
- `client.legal_name` (for footer/copyright)
- `client.region` (US | CA | UK | EU | AU | NZ)

**Not required (locked, used regardless of client):**
- Privacy policy URL → always `https://patient.patientpartner.com/privacy`
- Mentee terms URL → always `https://patient.patientpartner.com/terms`
- `product.brand_name` (e.g., "Dupixent", "ReActiv8")
- `product.regulatory_class` (Rx | OTC | device | trial)
- `product.therapy_area` or `product.condition`

**Required for trial:**
- `program.clinical_trial_name`
- `program.has_principal_investigator: true|false`

**Required for Rx:**
- `compliance.isi_text` (verbatim)
- `compliance.pv_email` and/or `compliance.pv_phone`
- `compliance.job_code` (e.g., "MAT-US-2401234")

**Optional flags:**
- `consent_form.variant: light | full` (default: full)
- `consent_form.sms_voice_consent: true|false` (default: false — drops Text/phone section)
- `consent_form.include_participant_info: true|false` (default: true for trial, false otherwise)

---

## Process

1. **Load intake.yaml** for the target client.
2. **Validate required fields** (per regulatory_class). Prompt user for any missing.
3. **Pick the canonical example** matching `regulatory_class + region + variant`:
   - `trial / US / full` → `BI-USA-extracted.md`
   - `trial / CA / full` → `BI-CAN-extracted.md`
   - `trial / US / light` → `CT20-extracted.md`
   - `Rx`, `device`, other regions → no canonical, generate fresh from spec + extra review flag
4. **Apply substitutions** per the variation matrix above. Lock standard text blocks verbatim — never paraphrase the Confidentiality / Conduct / Voluntary paragraphs.
5. **Apply bolding** per the emphasis pattern table — every listed phrase gets exactly the marked treatment.
6. **Inject Rx compliance** if applicable: ISI text block at end of body before signature, PV reporting line below ISI, MLR job code in document footer.
7. **Output two files** to `client-onboarding/{client-slug}/consent-form/`:
   - `mentee-consent-{client-slug}.md` — agent-generated source (Markdown)
   - `mentee-consent-{client-slug}.docx` — rendered Word doc with PP styling tokens applied (uses `python-docx` + style template at `pp-skills/consent-form/template.docx`)
8. **Generate a review checklist** (`review-checklist.md`) that diffs against the matching canonical example.

---

## Output structure

```
client-onboarding/{client-slug}/consent-form/
├── mentee-consent-{client-slug}.md       # canonical source, with bold/italic markers
├── mentee-consent-{client-slug}.docx     # styled Word doc — Title teal, H2 navy, HK Grotesk
├── review-checklist.md                   # what to verify before MLR submission
└── README.md                              # handoff notes for the operations team
```

---

## Quality bar

Before declaring done, verify each:

- [ ] Title styled #59B6BE (PP teal-deep), 30pt, bold, centered
- [ ] All H2 sections styled #1C4160 (PP navy), bold
- [ ] Body in HK Grotesk
- [ ] Section ordering matches canonical (no rearranging)
- [ ] All emphasis-pattern phrases have correct bold/italic treatment (table above)
- [ ] Standard locked text blocks (Confidentiality, Conduct, Voluntary) appear verbatim — no paraphrasing
- [ ] Region-specific substitutions applied correctly (911 vs local · "may contact" vs "Site may contact")
- [ ] Acknowledgements line reads exactly: "I have read and hereby agree to the **PatientPartner** Privacy Policy at **https://patient.patientpartner.com/privacy**." (no client brand substituted, no leftover "RightDevice" from old template)
- [ ] Statement of Consent terms link resolves to `https://patient.patientpartner.com/terms`
- [ ] If `regulatory_class: Rx` — ISI block + PV reporting + MLR job code present
- [ ] If `regulatory_class: trial` — Participant Info section appears (unless light variant)
- [ ] Signature labels bolded
- [ ] No personally-identifying default values (no "Lidia", "Ann", "Lidia Chesnokova" — only role labels and `{{placeholders}}`)

---

## Phase 2 — Figma mockup deliverable [TO BE ADDED]

Per the user's flow: **after the .docx is approved**, the agent produces a Figma file with annotations showing how the consent form will appear in-app or in the patient-facing flow.

Stub for the future:
- Input: approved `.docx` from Phase 1
- Process: generate Figma frames showing the consent flow (mobile + desktop), annotate which fields auto-populate vs. require user input
- Output: `mentee-consent-{client-slug}.fig` (or Figma URL via Figma MCP)
- Annotations: highlight any new fields beyond canonical, flag any client-specific copy

This is tracked but not implemented yet. Build only after Phase 1 ships and is stable.

---

## Files in this skill folder

- `SKILL.md` — this file (the contract)
- `canonical-examples/CT20-extracted.md` — light CT variant, US
- `canonical-examples/BI-USA-extracted.md` — full CT variant, US
- `canonical-examples/BI-CAN-extracted.md` — full CT variant, Canada
- `canonical-template.md` — canonical structure with `{{placeholders}}` ready for substitution
- `header-assets/patientpartner-header.png` — **canonical PP-branded banner**, embed at top of every page via `word/header1.xml`
- `template.docx` — Word file with PP brand styles applied (Title teal #59B6BE, H2 navy #1C4160, HK Grotesk) + header pre-embedded — to be created
- `examples/` — past per-client outputs (added as we run it)
