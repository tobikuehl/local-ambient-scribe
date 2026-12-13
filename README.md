# local-ambient-scribe
**A local-first, modular ambient documentation tool for therapeutic and clinical conversations — built on the Unix philosophy with strict separation of clinical notes, therapeutic alliance context, and regulatory safety boundaries.**

---

## 1. Core Idea & Problem Statement
Therapists and clinical practitioners face heavy administrative loads while bound by strict medical confidentiality (§ 203 StGB / GDPR). Commercial cloud-based "ambient scribes" create unacceptable privacy risks and vendor lock-in. Ambient scribe projects in the FOSS realm usually focus the US-american or the indian market, or they concentrate on MDs with a typical session duration of a few minutes, compared to the longer sessions in many other therapy styles.

`local-ambient-scribe` runs **100% locally on practice hardware** (e.g., a dedicated mini-PC) and splits conversation processing into clean, independent, auditable steps:

1. **Offline Transcription & Voice-Print Diarization:** Uses local speech-to-text (`faster-whisper` / `whisper.cpp`) paired with a local practitioner voice print to separate practitioner and client turns without cloud connectivity.
2. **Dual-Stream Separation (Clinical Documentation vs. Therapeutic Alliance):**
   - **Clinical Documentation (LIFO & Custom Templates):** Structures relevant clinical facts into configurable formats (e.g., **SOAP**/Subjectiv+Objectiv+Assessment+Plan, BIRP/Behaviour+Intervention+Response+Plan, or plain markdown), ordered reverse-chronologically (LIFO) for rapid review.
   - **Therapeutic Alliance context (local SQLite):** Extracts non-clinical rapport and smalltalk details (e.g., personal milestones, hobbies, family context) into a separate local SQLite database to help practitioners prepare for future sessions without cluttering the medical record.
3. **Community-Curated Lexical Highlighting (uBlock-Origin Style):** Supports subscribable, plain-text/YAML keyword lists for domain-specific terminology highlighting across disciplines (e.g., physiotherapy, psychotherapy, speech therapy).
4. **Decoupled Output Architecture (Unix Philosophy):** Outputs structured JSON payloads over a local interface so downstream tools—such as [`ambient-bridge`](https://github.com/tobikuehl/ambient-bridge) (a planned PWA bridge to closed EHRs, e.g., Lemniscus) or future native REST APIs—can consume drafts independently.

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
[ Clinical Draft (LIFO) ]      [ Alliance Notes (SQLite) ]
        │
        ├──► [ Lexical Keyword Highlighter ]  (Community YAML/txt lists)
        │
        ├──► [ Human in the Loop ]  (Checks for ambiguous tokens)
        │
        ▼  Local JSON Webhook
[ ambient-bridge ] ──► Closed Web EHR (e.g., Lemniscus) / Future APIs
```

---

### 4. Output Payload Contract (`v1`)
The pipeline emits a deterministic JSON payload to local consumers (e.g., [`ambient-bridge`](https://github.com/tobikuehl/ambient-bridge)). Sensitive therapeutic alliance notes remain isolated in local SQLite and are omitted from the clinical webhook payload:

- **JSON Schema:** [`docs/schemas/scribe-payload.v1.schema.json`](docs/schemas/scribe-payload.v1.schema.json)
- **Full Example:** [`docs/examples/scribe-payload.v1.example.json`](docs/examples/scribe-payload.v1.example.json)

```json
{
  "schema_version": "1.0.0",
  "regulatory_status": "DRAFT",
  "clinical_draft": { "template": "SOAP", "order": "LIFO", "sections": [...] },
  "lexical_highlights": [
    { "matched_term": "...", "list_source": "osteo-general-de.yaml", "start_sec": 145.2, "end_sec": 146.8 }
  ],
  "alliance_memory_ref": { "stored_in_sqlite": true, "entry_count": 2 }
}
```

---

## 5. Scope & Stretch Goals
See [`SCOPE.md`](./SCOPE.md) for strict prototype boundaries. Future plugin interfaces are designed to support optional post-MVP extensions without bloating the core:

+ Paralinguistic audio feature extraction (e.g., vocal stress shifts, sighs)
+ External biometric sensor streams (e.g., *HealthyPi*)
+ Direct EHR API connectors

---

## License
Licensed under the GNU Affero General Public License v3.0 (AGPL-3.0).
