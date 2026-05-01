# Mentee Consent Form

[STYLE: Title · #59B6BE · 30pt · Bold · Centered]

## Peer Mentorship Program for {{scope}} Support

[STYLE: Heading 1 · navy · Bold]
[VARIATION: scope =
  trial    → "Clinical Trial"
  Rx       → "{{therapy_area}}" or "{{brand_name}} Patients"
  device   → "{{device_name}} Patients"
  OTC      → "{{therapy_area}}"]

### Peer Mentorship Program

[STYLE: Heading 2 · #1C4160 · Bold]

**Purpose: **As part of {{study_or_treatment}}, you may choose to participate in a peer mentorship program by talking with a **peer mentor**. The mentor's role is to support you by sharing personal experience and encouragement as an individual who has experience living with your condition{{may_have_done}}.

[VARIATION:
  study_or_treatment =
    trial   → "this study"
    Rx      → "your treatment journey with {{brand_name}}"
    device  → "your decision around {{device_name}}"

  may_have_done =
    trial   → " and may have previously participated in a clinical trial"
    Rx      → " and has experience using {{brand_name}}"
    device  → " and has personal experience with {{device_name}}"]

**What a mentor is *not*.** Mentors are **not** part of your {{team_label}} or medical care. They do **not** give medical advice, make treatment decisions, {{collect_data_clause}}, or speak for the {{authority_label}}.

[VARIATION:
  team_label =
    trial   → "study team"
    Rx      → "care team"
    device  → "surgical team"

  collect_data_clause =
    trial   → "collect study data"
    Rx      → "report adverse events on your behalf"
    device  → "advise on procedure timing or technique"

  authority_label =
    trial   → "sponsor, site, or regulators"
    Rx      → "manufacturer, prescriber, or regulators"
    device  → "manufacturer, surgeon, or regulators"]

### Communication Platform

If you choose to participate, you may communicate with your mentor through a secure, monitored platform (such as chat or text messaging). These conversations are monitored to ensure respectful and safe communication. Monitoring is not intended to evaluate your health or treatment, but to maintain program quality and participant safety. The program is **not 24/7** and is **not for emergencies**. For urgent medical issues{{emergency_line}}.

[VARIATION:
  emergency_line =
    US      → " call **911** (or your local emergency number) or contact your {{team_label}}."
    CA      → ", call your local emergency number **911** or contact your {{team_label}}."
    UK/EU   → ", call your local emergency number or contact your {{team_label}}."
    AU/NZ   → ", call **000** or contact your {{team_label}}."]

{{hipaa_inline}}

[VARIATION:
  hipaa_inline =
    US/CA   → "**HIPAA.** Mentors are **not your health-care providers**."
    UK/EU   → "**Data protection.** Mentors are **not your health-care providers**. Data handling follows GDPR; PatientPartner acts as a data processor on behalf of {{client.legal_name}}."
    AU/NZ   → "**Privacy.** Mentors are **not your health-care providers**. Data handling follows the Privacy Act 1988."]

### Confidentiality

Your communications may be reviewed by {{review_label}} for monitoring purposes.

However, private health information as defined by {{privacy_law}} will **not** be shared outside the {{team_label}} without your permission, except as required by law. Mentors will not have access to your medical records or {{records_label}}. You are free to share your own experiences, but you should not feel obligated to disclose personal health information. Messages and information shared on the platform may **not** be "medical records," but we still protect your information.

[VARIATION:
  review_label =
    trial   → "study staff"
    Rx/dev  → "PatientPartner staff"

  privacy_law =
    US/CA   → "HIPAA"
    UK/EU   → "GDPR"
    AU/NZ   → "the Privacy Act 1988"

  records_label =
    trial   → "study data"
    Rx      → "prescription history"
    device  → "procedural records"]

### Conduct and boundaries

[Bullet list — fixed text · do not paraphrase]

- Please treat mentors with respect; no abusive, discriminatory, or threatening content.
- Mentors are asked to share personal experience only and to avoid giving medical advice or discussing off-protocol treatment changes.
- You may block or report any interaction that makes you uncomfortable.

### Voluntary Participation

Participation in the mentorship program is completely voluntary. You may choose not to participate or to stop at any time without affecting your involvement in the {{participation_scope}} or your medical care.

[VARIATION:
  participation_scope =
    trial   → "clinical trial"
    Rx      → "treatment program"
    device  → "procedure or recovery"
    OTC     → "program"]

### Text/phone consent (complete only if using SMS/voice)

[OPTIONAL: include only if `consent_form.sms_voice_consent: true`]

By providing a phone number, you agree that {{contact_subject}} may contact you about the mentorship program by text message or automated/prerecorded voice. Message and data rates may apply. You can reply STOP to opt out at any time.

[VARIATION:
  contact_subject =
    US      → "PatientPartner"
    CA      → "the PatientPartner Site"
    UK/EU   → "PatientPartner (acting on behalf of {{client.legal_name}})"
    AU/NZ   → "PatientPartner"]

### Acknowledgements

I have read and hereby agree to the **PatientPartner** Privacy Policy at **https://patient.patientpartner.com/privacy**.

[LOCKED · do not substitute. PatientPartner runs the mentor program; this is PP's policy, not the client's. Same URL for both general and mentee-facing privacy.]

### Statement of Consent

I have read and understood the information above. I understand my participation as a Mentee in this program, the voluntary nature of participation, and the confidentiality requirements. By signing below, I agree to participate based on the terms of this consent form and the Mentee Terms and Conditions at https://patient.patientpartner.com/terms.

### Important Safety Information

[OPTIONAL · Rx ONLY · `regulatory_class: Rx`]
[INSERT VERBATIM: `compliance.isi_text` from intake.yaml]

[Add below ISI block:]
> Report adverse events to {{compliance.pv_email}} or 1-800-FDA-1088.
> {{compliance.job_code}}

### Participant Information

[OPTIONAL · trial ONLY · `consent_form.include_participant_info: true`]

Participant / Patient Name: __________________________

Participant / Patient ID{{study_id_qualifier}}: __________________________

Clinical Trial Name: __________________________

Site / Study Location{{site_qualifier}}: __________________________

Principal Investigator{{pi_qualifier}}: __________________________

[VARIATION:
  study_id_qualifier =
    US      → ""
    CA      → " (or Study ID)"

  site_qualifier =
    US      → " (if enrolled in the study)"
    CA      → ""

  pi_qualifier =
    US      → " (if enrolled in the study)"
    CA      → ""]

### Consent Confirmation

[OPTIONAL · only when Participant Information is present]

By signing below, I confirm that I have read and understood the information provided and agree to participate as described.

Participant Signature: __________________________

Date: __________________________

---

[Signature block · ALWAYS — bold field labels]

**Mentee Name:** ___________________________

**Signature:** ______________________________

**Date:** _________________________________

---

[Footer · Rx ONLY]

{{compliance.job_code}} · © {{compliance.copyright_year}} {{client.legal_name}}. All rights reserved.
