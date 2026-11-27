# System Architecture (`local-ambient-scribe`)

## Core Design Principle: "Code Computes, AI Explains" (Unix Philosophy)
Instead of a monolithic black box, `local-ambient-scribe` is structured as a modular, event-driven local pipeline running on consumer Linux hardware (e.g., AMD Ryzen AI / Unified Memory mini-PCs). Each component performs a single, auditable task and communicates via clean JSON schemas and local interfaces.

```text
[ Local Audio Input (PipeWire / Silero VAD) ]
       │
       ├──► [ Fast-Track Worker (5–10s Latency) ]
       │        ├─ Voice-Print Matching (SpeechBrain / Wespeaker)
       │        ├─ Local ASR (Faster-Whisper INT8)
       │        └─ Deterministic Keyword Highlighter (uBlock-style lists)
       │
       └──► [ Deep-Track Post-Session Orchestrator ]
                ├─ Timestamp Alignment (WhisperX / #t=start,end)
                ├─ Structured Extraction (llama.cpp / GBNF JSON Schema)
                ├─ LIFO State Merger (Latest clinical statement updates prior ones)
                └─ Dual-Stream Splitter
                      ├──► Clinical Record Draft ──► [ ambient-bridge ]
                      └──► Therapeutic Alliance Memory (Local SQLite)
```

## Key Architectural Components

### 1. Voice-Print Speaker Diarization (Zero-Retention for Clients)
+ **One-Time Practitioner Enrollment:** During initial setup (room/microphone calibration), a 30–60 second speaker embedding (`SPEAKER_HOST`) is generated locally.
+ **Privacy-Preserving Runtime:** Incoming audio is matched against the practitioner's voice print via cosine similarity (`SPEAKER_HOST` vs. `SPEAKER_GUEST`). No biometric voice embeddings are ever stored for clients/patients.

### 2. LIFO Documentation State Logic (Last-In, First-Out)
During clinical or therapeutic consultations, assessments evolve dynamically (e.g., an initial hypothesis is refined after physical palpation or movement testing).

+ The structuring engine processes statements in **LIFO order** so that later clarifications update earlier statements on the same anatomical region or topic, while keeping the chronological audit trail intact.

### 3. Dual-Stream Separation (Clinical Record vs. Therapeutic Alliance)
+ **Clinical Documentation Stream:** Extracts objective findings, history, and agreed interventions into configurable templates (SOAP, PART, STAR, FIT).
+ **Therapeutic Alliance Memory (`alliance.sqlite`):** Non-clinical rapport and smalltalk details (e.g., personal milestones, hobbies, family context) are isolated into a separate local SQLite database. This keeps the medical record concise while helping practitioners prepare for future sessions and maintain continuity of care.

### 4. Community-Curated Lexical Highlighting (uBlock-Origin Style)
+ Practitioners can subscribe to open, plain-text/YAML keyword lists maintained by domain communities (e.g., physiotherapy, psychotherapy, speech therapy).
+ Matching is strictly deterministic (string/regex matching) with zero cloud telemetry.

### 5. Decoupled Output & Future Plugin Bus
+ Finalized drafts are emitted as structured JSON payloads to downstream consumers such as [`ambient-bridge`](https://github.com/tobikuehl/ambient-bridge) (for closed web-based EHRs) or future native REST APIs.
+ **Prepared Extension Hooks (Post-MVP):** An asynchronous local event bus (MQTT / local sockets) allows optional future plugins—such as paralinguistic context tags (`[hesitation]`, `[strained_voice]`, `[laughter]` injected temporarily before LLM summarization and wiped immediately after approval) or external biometric sensors (*HealthyPi*)—without bloating the core pipeline.
