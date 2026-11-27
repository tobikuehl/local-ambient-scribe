# Regulatory Boundaries, Privacy & Clinical Standards

## 1. Non-SaMD Design Boundary (EU MDR & EU AI Act)
`local-ambient-scribe` is strictly architected as a **descriptive documentation and text-structuring utility**, ensuring it does not fall under Software as a Medical Device (SaMD, EU MDR 2017/745 Rule 11) or High-Risk AI classifications (EU AI Act):

+ **No Diagnostic Inference or Risk Scoring:** The system never calculates clinical scores, probabilities, or automated "Red Flag" alerts. Community keyword lists perform purely deterministic lexical highlighting.
+ **Strict Extraction Constraint:** The local LLM is constrained via JSON schema / GBNF grammar to populate the `stated_diagnosis` field **only** if the practitioner explicitly spoke a working diagnosis aloud. If none was stated, the field remains `null`.
+ **Deterministic Catalog Lookup (Non-AI):** Only after a practitioner explicitly states a diagnosis or intervention does a classic, deterministic SQLite full-text lookup match official reference codes (e.g., BfArM ICD-10 / GebüH) without extrapolation (aligned with MDCG 2019-11 guidance).
+ **Mandatory Human-in-the-Loop & AI Transparency (Art. 50 EU AI Act):** All outputs are clearly labeled as AI-assisted drafts and require explicit practitioner review and approval before transfer to the patient record.

---

## 2. Alignment with Clinical Documentation Standards (EN 16686 & § 630f BGB)
The data model maps directly to European clinical documentation requirements (such as DIN EN 16686 for osteopathic healthcare provision and German Patients' Rights Act §§ 630a–630h BGB):

1. **Case History & Contraindication Screening:** Captures reported symptoms, medication, and explicitly stated red-flag checks.
2. **Examination & Findings:** Structures inspection, palpation, and functional testing results.
3. **Working Diagnosis & Clinical Reasoning:** Documents the practitioner's stated rationale and differential considerations.
4. **Treatment Plan & Informed Consent:** Records patient consent regarding treatment risks, alternatives, and self-payer costs (§§ 630d, 630e BGB).
5. **Audit Trail & Immutability (§ 630f BGB):** Approved records are timestamped and versioned so subsequent edits append new revisions without silently overwriting prior entries.

---

## 3. Privacy by Design & Combined Consent/Enrollment Workflow (§ 201 StGB, § 203 StGB, GDPR Art. 9)
+ **100% Local Edge Processing:** No audio, transcripts, or patient identifiers ever leave the local practice machine (no cloud APIs, no third-party data processors).
+ **Zero-Retention Audio Lifecycle:** Audio streams are processed in RAM / temporary encrypted buffers and cryptographically purged immediately after the practitioner approves the draft.
+ **Session Consent Flag:** Recording cannot start unless the practitioner confirms verbal patient consent (`consent_verified: true` with timestamp).

### Dual-Purpose Verbal Consent & Voice-Print Calibration Script
To comply with § 201 StGB (confidentiality of the spoken word) and GDPR while simultaneously calibrating the practitioner's acoustic voice print (`SPEAKER_HOST`) at the beginning of a session, practitioners can read a standardized 30-second notice:

> *"Before we begin our examination and treatment, I would like to inform you about a tool I use in this practice. So that I can focus fully on our conversation, I use a local documentation assistant. The system runs exclusively on our protected practice computer—no data is ever transmitted to the internet or external servers. It helps me structure our medical history and examination findings, and the audio recording is deleted immediately after the text draft is created. Do you consent to this assistant transcribing our session for documentation purposes?"*

> *"Bevor wir mit unserer osteopathischen Untersuchung und Behandlung beginnen, möchte ich Sie kurz auf eine Besonderheit in unserer Praxis hinweisen. Um mich voll und ganz auf unser Gespräch und die Behandlung konzentrieren zu können, nutze ich eine lokale Dokumentationsassistenz. Das System läuft ausschließlich hier auf unserem geschützten Praxisrechner, es werden keinerlei Daten ins Internet oder an externe Server übertragen. Das Programm hilft mir dabei, unsere Anamnese und die Untersuchungsbefunde strukturiert zusammenzufassen. Die Audiodatei wird direkt nach der Texterstellung wieder gelöscht. Sind Sie damit einverstanden, dass die Assistenz unser Gespräch zur Dokumentation mitverfolgt?"*

This texts are aimed at producing different linguistic vectors like vocals, hissing sounds and plosives.
