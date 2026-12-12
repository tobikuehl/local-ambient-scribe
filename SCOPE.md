# Project Scope & Architecture Boundaries (`local-ambient-scribe`)

## Design Philosophy
This project follows the **Unix philosophy**: modular, single-purpose local components communicating via clean, documented local interfaces (JSON / Webhooks / SQLite) rather than a tightly coupled monolith (see section *Key Architectural Trade-offs & Rationale*).

## In Scope (Core Prototype)
1. **Local Audio & Speaker Diarization:** Offline transcription (`whisper.cpp` / `faster-whisper`) combined with a local therapist voice-print to separate practitioner and client speech.
2. **Dual-Stream Extraction (LIFO & Configurable Templates):**
  - **Clinical/Session Documentation:** Structured output (e.g., SOAP) processed in reverse-chronological/LIFO order for quick review.
  - **Therapeutic Alliance Memory:** Extraction of non-clinical rapport/smalltalk notes into a separate local SQLite database for session preparation.
3. **Community-Curated Hotword Lists (uBlock-Origin Style):** Subscribable, plain-text/YAML keyword lists for deterministic terminology highlighting only (strictly non-diagnostic; no clinical risk scoring or automated red-flag calculation to remain outside EU MDR SaMD scope).
4. **Decoupled Output Interface:** Clean local JSON webhook feeding downstream consumers such as [`ambient-bridge`](https://github.com/tobikuehl/ambient-bridge) (for closed EHRs) or future native EHR APIs.

## Out of Scope (Stretch Goals / Future Plugins)
To ensure a robust, production-ready core within the initial prototype timeline, the following features are deliberately deferred to future plugin modules:

+ **Paralinguistic Audio Information Retrieval (AIR):** Detection of non-verbal cues (sighs, vocal stress shifts, prosody changes).
+ **Biometric Hardware Integration:** External sensor streams (e.g., *HealthyPi* vitals).
+ **Direct Vendor API Adapters:** Native write-connectors once closed EHR vendors open official REST APIs. Ideas to explore:
  - Contacting [Lemniscus](https://lemniscus.de) directly,
  - [OpenReception](https://open-reception.org),
  - [Thera-Pi](https://thera-pi.org),
  - [Med-Plum](https://www.medplum.com/docs) etc.
+ **Web App (PWA)** for integration of e. g. between-session Patient Reported Outcomes (PROMs).
+ **Extraction of ToDo items:** Extraction and poossibly tracking of tasks related to the management of the patient (or the clinic).

## Key Architectural Trade-offs & Rationale
To keep the prototype auditable, legally compliant, and maintainable on local hardware, several deliberate constraints were established:

+ **Deterministic Keyword Lists vs. Clinical Flagging (EU MDR Rule 11):** While an automated clinical flag system (e.g., Red/Yellow Flags per *AG Direktzugang*) was initially considered, any automated risk scoring or diagnostic alerting triggers Software as a Medical Device (SaMD, Class IIa) classification under EU MDR 2017/745. Reducing this feature to user-curated, deterministic text highlighting (uBlock-style lists) keeps clinical judgment strictly with the practitioner (*Human-in-the-Loop*) and maintains Non-SaMD status.
+ **Dual-Stream Separation (Clinical Notes vs. Therapeutic Alliance SQLite):** Clinical records are subject to strict legal documentation and patient access rights (§ 630g BGB) and require high scannability. Separating non-clinical rapport details (personal milestones, hobbies) into a dedicated local SQLite database keeps the medical record clean while preserving therapeutic continuity across sessions.
+ **Practitioner Voice-Print vs. Unguided Multi-Speaker Diarization:** In single-practitioner settings, matching against a known local practitioner voice-print (1-vs-rest) is computationally lighter and far less prone to speaker-flipping during longer sessions than unguided clustering, while avoiding permanent storage of patient biometric voice profiles.
+ **Local PWA (mDNS + TLS) vs. Browser Extensions or Native Daemons:** Browser extensions break easily on EHR DOM updates and lack full mobile support; cloud clipboards violate § 203 StGB. A locally hosted PWA (`ambient-bridge.local`) with local Caddy TLS unlocks the standard Web Clipboard API across tablets and desktops without vendor lock-in.
+ **Unix-Style Modularity vs. Monolithic Pipelines:** Decoupling ASR, LLM JSON structuring, deterministic formatting (`PART`/`STAR`/`SOAP` line-1 previews), and EHR transfer prevents context collapse during development, simplifies unit testing, and allows individual components to be swapped independently.
