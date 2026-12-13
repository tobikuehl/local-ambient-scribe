# Project Scope & Architecture Boundaries (`local-ambient-scribe`)

## Design Philosophy
This project follows the **Unix philosophy**: modular, single-purpose local components communicating via clean, documented local interfaces (JSON / Webhooks / SQLite) rather than a tightly coupled monolith (see section *Key Architectural Trade-offs & Rationale*).

## In Scope (Core Prototype)
1. **Local Audio & Speaker Diarization:** Offline transcription (`whisper.cpp` / `faster-whisper`) combined with a local therapist voice-print to separate practitioner and client speech.
2. **Dual-Stream Extraction (LIFO & Configurable Templates):**
  - **Clinical/Session Documentation:** Structured output (e.g., SOAP) processed in reverse-chronological/LIFO order for quick review.
  - **Therapeutic Alliance Memory:** Extraction of non-clinical rapport/smalltalk notes into a separate local SQLite database for session preparation.
3. **Community-Curated Hotword Lists (uBlock-Origin Style):** Subscribable, plain-text/YAML keyword lists for deterministic terminology highlighting only (strictly non-diagnostic; no clinical risk scoring or automated red-flag calculation to remain outside EU MDR SaMD scope).
4. **Decoupled Output Interface (Non-SaMD):** Clean local JSON webhook / REST interface (`/api/v1/scribe`) strictly scoped to unvalidated session drafts, audio timestamps, and uBlock-style keyword highlights feeding downstream consumers (such as [`ambient-bridge`](https://github.com/tobikuehl/ambient-bridge) or FHIR adapters). Diagnostic risk scores and clinical alerts are explicitly excluded from this output schema.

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
- **Clinical Flagging & Sensor Fusion (SaMD):** A separate, isolated daemon running alongside the core scribe on the local appliance, correlating raw audio streams, paralinguistic cues (AIR), and biometric hardware streams (e.g., *HealthyPi*) to emit validated Red/Yellow flags under EU MDR Rule 11 via its own dedicated local endpoint/socket.

## Key Architectural Trade-offs & Rationale
To keep the prototype auditable, legally compliant, and maintainable on local hardware, several deliberate constraints were established:

+ **Deterministic Keyword Lists vs. Clinical Flagging (EU MDR Rule 11):** While an automated clinical flag system (e.g., Red/Yellow Flags per *AG Direktzugang*) was initially considered, any automated risk scoring or diagnostic alerting triggers Software as a Medical Device (SaMD, Class IIa) classification under EU MDR 2017/745. Reducing this feature to user-curated, deterministic text highlighting (uBlock-style lists) keeps clinical judgment strictly with the practitioner (*Human-in-the-Loop*) and maintains Non-SaMD status.
+ **Dual-Stream Separation (Clinical Notes vs. Therapeutic Alliance SQLite):** Clinical records are subject to strict legal documentation and patient access rights (§ 630g BGB) and require high scannability. Separating non-clinical rapport details (personal milestones, hobbies) into a dedicated local SQLite database keeps the medical record clean while preserving therapeutic continuity across sessions.
+ **Practitioner Voice-Print vs. Unguided Multi-Speaker Diarization:** In single-practitioner settings, matching against a known local practitioner voice-print (1-vs-rest) is computationally lighter and far less prone to speaker-flipping during longer sessions than unguided clustering, while avoiding permanent storage of patient biometric voice profiles.
+ **Local PWA (mDNS + TLS) vs. Browser Extensions or Native Daemons:** Browser extensions break easily on EHR DOM updates and lack full mobile support; cloud clipboards violate § 203 StGB. A locally hosted PWA (`ambient-bridge.local`) with local Caddy TLS unlocks the standard Web Clipboard API across tablets and desktops without vendor lock-in.
+ **Unix-Style Modularity vs. Monolithic Pipelines:** Decoupling ASR, LLM JSON structuring, deterministic formatting (`PART`/`STAR`/`SOAP` line-1 previews), and EHR transfer prevents context collapse during development, simplifies unit testing, and allows individual components to be swapped independently.
- **Process-Level Isolation for Future SaMD Extensions:** To keep the core prototype open-source (FOSS) today without blocking future EU MDR / IEC 62304 certification of clinical alerting features, the local appliance enforces strict process and interface boundaries rather than mixing regulated and unregulated logic in one service. Input streams (microphone, future *HealthyPi* feeds) are designed to be fanned out at the source via read-only buffers so a future SaMD daemon never depends on non-deterministic LLM transcripts or unvalidated keyword lists. Exposing the FOSS scribe and any future SaMD alerting engine on separate local processes and sockets/ports prevents accidental off-label diagnostic use in FOSS clients and establishes a clean audit boundary for Notified Bodies.
