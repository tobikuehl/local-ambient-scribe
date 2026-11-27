# local-ambient-scribe
**A local-first, modular ambient documentation tool for therapeutic and clinical conversations — built on the Unix philosophy with strict separation of clinical notes, therapeutic alliance context, and regulatory safety boundaries.**

---

## 1. Core Idea & Problem Statement
Practitioners in osteopathy, physiotherapy, speech therapy, psychotherapy, and counseling face heavy administrative documentation loads while being bound by strict medical confidentiality (GDPR / § 203 StGB). Commercial cloud-based "ambient scribes" create unacceptable privacy risks and vendor lock-in.

`local-ambient-scribe` runs **100% locally on practice hardware** (e.g., a dedicated mini-PC) and splits conversation processing into clean, independent, auditable steps:

1. **Offline Transcription & Voice-Print Diarization:** Uses local speech-to-text (`faster-whisper` / `whisper.cpp`) paired with a local practitioner voice print to separate practitioner and client turns without cloud connectivity.
2. **Dual-Stream Separation (Clinical Documentation vs. Therapeutic Alliance):**
   - **Clinical Documentation (FILO & Custom Templates):** Structures relevant clinical facts into configurable formats (e.g., **SOAP**, BIRP, or plain markdown), ordered reverse-chronologically (FILO) for rapid review.
   - **Therapeutic Alliance Memory (Local SQLite):** Extracts non-clinical rapport and smalltalk details (e.g., personal milestones, hobbies, family context) into a separate local SQLite database to help practitioners prepare for future sessions without cluttering the medical record.
3. **Community-Curated Lexical Highlighting (uBlock-Origin Style):** Supports subscribable, plain-text/YAML keyword lists for domain-specific terminology highlighting across disciplines (e.g., physiotherapy, psychotherapy, speech therapy).
4. **Decoupled Output Architecture (Unix Philosophy):** Outputs structured JSON payloads over a local interface so downstream tools—such as [`ambient-bridge`](https://github.com/tobikuehl/ambient-bridge) for closed web-based EHRs (e.g., Lemniscus) or future native REST APIs—can consume drafts independently.

---

## 2. Regulatory Design Boundary (Non-SaMD / MDR Compliance)
To ensure the software remains a **pure documentation and text-structuring utility** rather than Software as a Medical Device (SaMD under EU MDR 2017/745 Rule 11):

+ **No Diagnostic Scoring or Risk Calculation:** The system never calculates clinical scores, probabilities, or diagnostic alerts.
+ **Strictly Lexical Highlighting:** Community keyword lists perform deterministic text matching/highlighting only, leaving all clinical interpretation and decision-making exclusively to the human practitioner (*Human-in-the-Loop*).

---

## 3. Architecture Overview

```text
[ Microphone Audio ]
        │
        ▼
[ Local STT + Voice-Print Diarization ]  (100% offline)
        │
        │
        ▼
[ Local LLM Structuring Engine ]  (Configurable templates: SOAP, etc.)
        │
        ├──────────────────────────────┐
        ▼                              ▼
[ Clinical Draft (FILO) ]      [ Alliance Notes (SQLite) ]
        │
        ├──► [ Lexical Keyword Highlighter ]  (Community YAML/txt lists)
        │
        ├──► [ Human in the Loop ]  (Checks for ambiguous tokens)
        │
        ▼  Local JSON Webhook
[ ambient-bridge ] ──► Closed Web EHR (e.g., Lemniscus) / Future APIs
```

---

## 4. Scope & Stretch Goals
See [`SCOPE.md`](./SCOPE.md) for strict prototype boundaries. Future plugin interfaces are designed to support optional post-MVP extensions without bloating the core:

+ Paralinguistic audio feature extraction (e.g., vocal stress shifts, sighs)
+ External biometric sensor streams (e.g., *HealthyPi*)
+ Direct EHR API connectors

---

## License
Open Source (AGPL-3.0 — [Maximaler Schutz gegen geschlossene kommerzielle Vereinnahmung („Cloud-Schlupfloch“), während ich als alleiniger Urheber für späteres Dual Licensing völlig flexibel bleibe]).
