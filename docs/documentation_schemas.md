# Documentation Schemas & High-Density Preview UX

## Solving the "Single-Line Preview" Limitation in Web EHRs
Many browser-based practice management systems (e.g., Lemniscus) display only the **very first line** of a progress note in their chronological patient overview. Practitioners often have to click through dozens of entries just to track pain progression or key findings.

`local-ambient-scribe` uses deterministic Python formatters to generate **high-density ASCII/Unicode preview headers** on line 1, turning plain-text EHR tables into scannable clinical dashboards without requiring vendor API access.

---

## Supported Clinical Templates

### 1. PART Schema (Acute Pain & Progression)
Ideal for pain therapy, manual medicine, and emergency triage, aligning naturally with LIFO updates:

+ **P – Pain:** Intensity (VAS 0–10), quality (sharp, dull), localization.
+ **A – Aggravating / Alleviating Factors:** Triggers vs. relieving movements/positions.
+ **R – Radiation:** Referral patterns (e.g., radiating into lower extremity).
+ **T – Timing:** Temporal pattern (morning stiffness, onset, constant).

**Line-1 EHR Preview Example:**
```text
▶ PART: ⚡7/10 (SIJ-L) | ⬇Walking | ↗Sitting | ⭆ R. Thigh | ☼Morning
```

### 2. STAR Principle (Osteopathic & Chiropractic Somatic Dysfunction)
Standardized documentation for manual medicine findings:

+ **S – Sensitivity / Tenderness:** Palpatory pain response.
+ **T – Tissue Texture Changes:** Hypertonicity, fascial restriction, edema.
+ **A – Asymmetry:** Structural or positional asymmetry.
+ **R – Restriction of Motion:** Joint or segmental mobility loss.

**Line-1 EHR Preview Example:**
```text
⌖ STAR: [▲▲▲▲▼] Hypertonic SIJ-L | Pelvic Asym. R+ | ROM: Flex-Restr.
```

### 3. FIT Schema (Frequency, Intensity, Time)
Minimalist tracking format for chronic conditions and behavioral therapy:

+ **F – Frequency:** Occurrence rate (e.g., 3x/day, continuous).
+ **I – Intensity:** Subjective scale (VAS 0–10).
+ **T – Time / Duration:** Episode duration.

### 4. Standard SOAP Format
+ **S – Subjective:** Client-reported symptoms and history.
+ **O – Objective:** Examination findings, active/passive ROM, tests.
+ **A – Assessment:** Working hypothesis stated by the practitioner.
+ **P – Plan:** Interventions applied, home exercises, follow-up interval.

---

## Visual Micro-Metrics Library (Deterministic Formatting)
+ **Visual Pain Bar (VAS 0–10):**
  - `VAS 3: [■■■□□□□□□□] (3/10)`
  - `VAS 8: [■■■■■■■■□□] (8/10)`
+ **Structural & Directional Indicators:**
  - `⇅ LLD: -1.5cm` (Leg Length Discrepancy)
  - `⟳ Sacrum: R-on-R` (Sacral torsion)
  - `⇎ SIJ: Blocked L` (Sacroiliac joint restriction)
+ **Audio Deep-Links:** Every structured bullet point retains a local media-fragment URI (`#t=start,end`) during review so practitioners can verify ambiguous statements against the original audio with one click before purging the audio buffer.
