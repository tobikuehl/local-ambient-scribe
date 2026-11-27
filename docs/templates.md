# Doku-Standards
Die Limitierung von Praxisverwaltungssystemen wie Lemniscus – wo in den tabellarischen Verlaufslisten oft nur die allererste Zeile einer Notiz als Vorschau eingeblendet wird – durch ASCII-Art oder visuelle Text-Metriken zu sprengen, ist UX-Design für den Alltag. Wenn du die erste Zeile deiner Zwischenablage mit Informationen verdichtest (z. B. [████░░░░░G] 7/10 - ISG links), sieht der Osteopath beim Scrollen durch die Patientenakte sofort den Verlauf, ohne jeden Eintrag einzeln anklicken zu müssen.

Neben dem SOAP-Standard gibt es in der Medizin, Psychotherapie und Manuellen Medizin noch andere strukturierte Dokumentations-Standards, die sich hervorragend für dein System eignen und sich via Python in dichte Textmuster übersetzen lassen:

## 1. Das PART-Schema (Perfekt für Akutschmerz & Verlauf)
Das PART-Modell wird häufig in der Notfallmedizin und Schmerztherapie genutzt. Es zwingt zu einer extrem chronologischen Erfassung, was perfekt zu deinem LIFO-Stapel passt:

+ P – Pain (Schmerz): Intensität, Qualität (stechend, dumpf), Lokalisation.
+ A – Aggravating/Alleviating factors: Was macht es schlimmer (z. B. Sitzen), was besser (z. B. Gehen)?
+ R – Radiation: Strahlt der Schmerz aus (z. B. ins Bein – wichtig für die ISG-Differenzialdiagnose)?
+ T – Timing: Wann tritt es auf (Morgenschmerz, Anlaufschmerz, Dauerschmerz)?

Für deine Lemniscus-Vorschauzeile:
▶ PART: ⚡7/10 (ISG-L) | ⬇Gehen | ↗Sitzen | ⭆ re. Oberschenkel | ☼Morgens

## 2. Das Chiro- / Osteo-spezifische STAR-Prinzip
In der osteopathischen und chiropraktischen Diagnostik ist das STAR-Prinzip der absolute Goldstandard zur Dokumentation von somatischen Dysfunktionen.

+ S – Sensitivity / Tenderness: Druckschmerzhaftigkeit der Struktur.
+ T – Tissue Texture Changes: Gewebeveränderungen (hyperton, faszial verklebt, ödematös).
+ A – Asymmetry: Symmetrieabweichungen (z. B. Beckenschiefstand, Beinlängendifferenz).
+ R – Restriction of Motion: Bewegungseinschränkung (z. B. Blockade der Iliosakralgelenke).

Für deine Lemniscus-Vorschauzeile mit ASCII-Verlauf:
⌖ STAR: [▲▲▲▲▼] Hyperton ISG-L | Becken-Asym. re+ | ROM: Flex-Restr.

## 3. FIT (Frequenz, Intensität, Zeit) – Für chronische Verläufe
Ein sehr minimalistischer Standard aus der Verhaltens- und Schmerztherapie, der sich extrem gut für visuelle Diagramme in Textform eignet.

+ F – Frequency: Wie oft tritt das Symptom auf (z. B. 3x täglich, permanent)?
+ I – Intensity: Schmerzniveau (VAS 0–10).
+ T – Time / Duration: Wie lange hält eine Episode an?

## Inspirationen für deine "Informationsdichte Vorschauzeile" (ASCII-Tricks)
### A. Der visuelle Schmerz-Fortschrittsbalken (VAS)
Statt nur 7/10 zu schreiben, nutzt Python Block-Elemente. Das springt dem Auge beim Scrollen sofort entgegen:

+ VAS 3: [■■■□□□□□□□] (3/10) -> Schmerz wird chronisch/erträglich
+ VAS 8: [■■■■■■■■□□] (8/10) -> Akuter Schub

### B. Die Richtungs- und Gewebe-Indikatoren (Kompakt-Symbole)
+ ⇅ LLD: -1.5cm (Beinlängendifferenz / Leg Length Discrepancy)
+ ⟳ Sacrum: R-on-R (Osteopathische Sakrum-Torsion)
+ ⇎ SIJ: Blocked L (ILiosakralgelenk links blockiert)

### C. Der "Koregulations-Index"
+ ☯ Allianz: [++++·] (Stabil / Gute Resonanz)
+ ☯ Allianz: [++···] (Divergenz / Hoher Therapeuten-Stress)


Wenn du dieses „ASCII-Dashboarding“ in deinem UI-Kapitel beschreibst, zeigst du der Jury, dass du die technologischen Beschränkungen/Fragmentierung des Marktes nicht nur akzeptierst, sondern sie durch kreatives, minimalistisches Software-Design austrickst.

