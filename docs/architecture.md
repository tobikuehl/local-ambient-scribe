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

```mermaid
flowchart TD
    subgraph ZONE1 ["ZONE 1: 100% Local independence (Air-Gap / Clinic LAN, § 203 StGB & DSGVO)"]
        direction TB
        
        MIC["Microphone Audio<br/>(Temporary RAM-/Disk Buffer)"] --> STT["⚙Offline ASR & Diarization<br/>(faster-whisper + Voice-Print)"]
        STT --> LLM["Local LLM<br/>(Ollama / qwen2.5 - straight JSON)"]
        
        LLM --> SPLIT{"Dual Stream<br/> Separation"}
        
        SPLIT -->|"Documentation (LIFO)"| FMT["Deterministic Formatter<br/>(PART / STAR / SOAP + Line-1 Header)"]
        SPLIT -->|"Rapport / Smalltalk"| SQL[("Local SQLite<br/>(Therapeutic Alliance Memory)")]
        
        FMT --> LEX["Lexical Keyword Highlighter<br/>(uBlock-Style YAML/TXT - Non-SaMD)"]
        LEX --> HOOK["Local JSON Webhook<br/>(HTTPS + Bearer-Token)"]
        
        subgraph BRIDGE ["ambient-bridge (Docker Host / Mini PC)"]
            API["FastAPI Backend"]
            MDNS["Zeroconf / mDNS<br/>(ambient-bridge.local)"]
            CADDY["Caddy Reverse Proxy<br/>(Local TLS for Web Clipboard API)"]
            
            HOOK --> API
            MDNS -.->|"Zero-Config Discovery"| CADDY
            API <--> CADDY
        end
        
        CADDY -->|"HTTPS in Clinic WIFI"| PWA["PWA Review-Interface<br/>(Tablet Split-Screen / Desktop)"]
        
        PWA -->|"1-Click Verification (#t=start,end)"| PURGE_AUDIO["Purge Audio Buffer<br/>(Following human verification)"]
    end

    PWA ==>|"ACTIVE HUMAN VERIFICATION<br/>(TRUST BOUNDARY / HANDOVER POINT)"| CLIP

    subgraph ZONE2 ["ZONE 2: Outside the boundaries of the system (Client-OS etc.)"]
        CLIP["OS-Clipboard<br/>(Clipboard)"]
        CLIP -.->|"Timer"| WIPE["Clipboard Auto-Wipe<br/>(Automatic Wiping after Inserting)"]
        CLIP --> EHR["Closed Web EHR<br/>(e. g. Lemniscus - no open Writing-API)"]
    end

    style ZONE1 fill:#f0f7ff,stroke:#1a4f7c,stroke-width:2px
    style BRIDGE fill:#e3effd,stroke:#1a4f7c,stroke-dasharray: 5 5
    style ZONE2 fill:#fff5f5,stroke:#b02a37,stroke-width:2px
    style PURGE_AUDIO fill:#d4edda,stroke:#155724
    style WIPE fill:#d4edda,stroke:#155724
```

### 5. Decoupled Output & Future Plugin Bus
+ Finalized drafts are emitted as structured JSON payloads to downstream consumers such as [`ambient-bridge`](https://github.com/tobikuehl/ambient-bridge) (for closed web-based EHRs) or future native REST APIs.
+ **Prepared Extension Hooks (Post-MVP):** An asynchronous local event bus (MQTT / local sockets) allows optional future plugins—such as paralinguistic context tags (`[hesitation]`, `[strained_voice]`, `[laughter]` injected temporarily before LLM summarization and wiped immediately after approval) or external biometric sensors (*HealthyPi*)—without bloating the core pipeline.
