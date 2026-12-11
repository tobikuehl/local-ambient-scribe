# Project Scope & Architecture Boundaries (`local-ambient-scribe`)

## Design Philosophy
This project follows the **Unix philosophy**: modular, single-purpose local components communicating via clean, documented local interfaces (JSON / Webhooks / SQLite) rather than a tightly coupled monolith.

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
