import json
import os
import sqlite3
import ssl
import sys
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID, uuid4

from faster_whisper import WhisperModel

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from models.payload import (  # noqa: E402
    AllianceMemoryRef,
    ClinicalDraft,
    DraftSection,
    ScribePayloadV1,
    SessionMetadata,
    TimestampSpan,
)
from poc.rules_loader import (  # noqa: E402
    TranscriptSegment,
    load_all_rules,
    match_segments,
)

AUDIO_FILE = os.getenv("SCRIBE_AUDIO_FILE", "test_gespraech.wav")
LLM_API_URL = os.getenv(
    "SCRIBE_LLM_URL", "http://localhost:13305/api/v1/chat/completions"
)
LLM_API_KEY = os.getenv("SCRIBE_LLM_API_KEY", "no-key")
LLM_MODEL = os.getenv("SCRIBE_LLM_MODEL", "Qwen2.5-7B-Instruct-GGUF")
AMBIENT_BRIDGE_URL = os.getenv("AMBIENT_BRIDGE_URL", "https://localhost/api/drafts")
ALLIANCE_DB_PATH = Path(os.getenv("SCRIBE_ALLIANCE_DB", "alliance.sqlite"))
RULES_DIR = REPO_ROOT / "rules"


def transcribe_audio(audio_path: str) -> tuple[list[TranscriptSegment], float]:
    """Transkribiert offline und liefert Segmente + Gesamtdauer zurück."""
    print("[1/4] Starting local transcription (Faster-Whisper INT8)...")
    model = WhisperModel("small", device="cpu", compute_type="int8")
    raw_segments, info = model.transcribe(audio_path, language="de")

    segments: list[TranscriptSegment] = []
    for seg in raw_segments:
        text = seg.text.strip()
        if not text:
            continue
        # Platzhalter bis zur Anbindung des 1-vs-Rest Voice-Print-Matchers:
        segments.append(
            TranscriptSegment(
                start_sec=round(float(seg.start), 2),
                end_sec=round(float(seg.end), 2),
                speaker="CLIENT",
                text=text,
            )
        )

    duration = round(float(getattr(info, "duration", 0.0)), 2)
    if duration == 0.0 and segments:
        duration = segments[-1].end_sec
    return segments, duration


def format_transcript_for_llm(segments: list[TranscriptSegment]) -> str:
    return "\n".join(
        f"[{seg.start_sec:.1f}s - {seg.end_sec:.1f}s] ({seg.speaker}): {seg.text}"
        for seg in segments
    )


def _strip_markdown_fences(raw_text: str) -> str:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return cleaned


def structure_lifo_json(transcript_text: str) -> dict:
    """Fragt einen OpenAI-kompatiblen Endpunkt (z. B. Lemonade Server) für LIFO-SOAP-JSON an."""
    print(f"[2/4] Structuring transcript via OpenAI-compatible API ({LLM_API_URL})...")
    system_prompt = (
        "Du bist ein rein deskriptives Dokumentations-System (Non-SaMD). "
        "Strukturiere das Transkript im SOAP-Format in umgekehrt chronologischer "
        "Reihenfolge (LIFO: P, A, O, S – spätere Aussagen aktualisieren frühere). "
        "Erfinde keine Diagnosen und bewerte keine Risiken; halte nur explizit Gesagtes fest. "
        "Trenne persönliche Beziehungsnotizen (Smalltalk/Alltag) strikt ab. "
        "Antworte ausschließlich mit einem validen JSON-Objekt mit genau zwei Schlüsseln:\n"
        "- 'sections': Liste von Objekten mit {'key', 'label', 'content', 'start_sec', 'end_sec'}\n"
        "- 'persoenliche_notizen': Liste von Strings"
    )

    payload = json.dumps(
        {
            "model": LLM_MODEL,
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Transkript:\n{transcript_text}"},
            ],
        }
    ).encode("utf-8")

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LLM_API_KEY}",
    }
    req = urllib.request.Request(LLM_API_URL, data=payload, headers=headers)

    with urllib.request.urlopen(req, timeout=60) as resp:
        result = json.loads(resp.read().decode("utf-8"))
        content = result["choices"][0]["message"]["content"]
        return json.loads(_strip_markdown_fences(content))


def store_alliance_notes(db_path: Path, session_id: UUID, notes: list[str]) -> int:
    """Speichert persönliche Beziehungsnotizen isoliert in lokaler SQLite-DB."""
    if not notes:
        return 0

    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS alliance_notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                note_text TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        now_iso = datetime.now(UTC).isoformat()
        conn.executemany(
            "INSERT INTO alliance_notes (session_id, note_text, created_at) VALUES (?, ?, ?)",
            [(str(session_id), note.strip(), now_iso) for note in notes if note.strip()],
        )
        conn.commit()
    return len([n for n in notes if n.strip()])


def build_validated_payload(
    audio_path: str,
    segments: list[TranscriptSegment],
    duration_sec: float,
    llm_data: dict,
    alliance_db_path: Path = ALLIANCE_DB_PATH,
    rules_dir: Path = RULES_DIR,
) -> ScribePayloadV1:
    """Führt LIFO-Sections, SQLite-Isolation und uBlock-Highlights zu ScribePayloadV1 zusammen."""
    print("[3/4] Applying lexical rules & validating ScribePayloadV1 contract...")
    session_id = uuid4()

    # 1. Persönliche Notizen isolieren (verlassen niemals die lokale SQLite-DB)
    raw_notes = llm_data.get("persoenliche_notizen", [])
    stored_count = store_alliance_notes(alliance_db_path, session_id, raw_notes)

    # 2. Klinische Abschnitte aufbauen (Fallback falls LLM leere Liste liefert)
    raw_sections = llm_data.get("sections", [])
    sections: list[DraftSection] = []
    for item in raw_sections:
        timestamps = []
        if "start_sec" in item and "end_sec" in item:
            timestamps.append(
                TimestampSpan(
                    start_sec=float(item["start_sec"]),
                    end_sec=float(item["end_sec"]),
                    speaker="CLIENT",
                )
            )
        sections.append(
            DraftSection(
                key=str(item.get("key", "NOTE")),
                label=str(item.get("label", "Clinical Note")),
                content=str(item.get("content", "")),
                source_timestamps=timestamps,
            )
        )

    if not sections:
        sections.append(
            DraftSection(
                key="RAW",
                label="Unstructured Transcript",
                content="\n".join(s.text for s in segments),
                source_timestamps=[],
            )
        )

    # 3. Deterministisches Lexical Highlighting über alle geladenen Regeln
    compiled_rules = load_all_rules(rules_dir)
    highlights = match_segments(segments, compiled_rules)

    # 4. Harte Schema-Validierung (extra="forbid" blockiert halluzinierte Felder)
    return ScribePayloadV1(
        status="DRAFT",
        session=SessionMetadata(
            session_id=session_id,
            recorded_at=datetime.now(UTC),
            duration_sec=duration_sec,
            audio_source_ref=f"local://{Path(audio_path).name}",
        ),
        clinical_draft=ClinicalDraft(
            template="SOAP",
            order="LIFO",
            sections=sections,
        ),
        lexical_highlights=highlights,
        alliance_memory_ref=AllianceMemoryRef(
            stored_in_sqlite=stored_count > 0,
            entry_count=stored_count,
        ),
    )


def forward_to_ambient_bridge(payload: ScribePayloadV1) -> int:
    """Sendet ausschließlich das validierte ScribePayloadV1 JSON an ambient-bridge."""
    print(f"[4/4] Forwarding validated ScribePayloadV1 to {AMBIENT_BRIDGE_URL}...")
    body = payload.model_dump_json().encode("utf-8")

    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    req = urllib.request.Request(
        AMBIENT_BRIDGE_URL,
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, context=ctx) as resp:
        return int(resp.status)


if __name__ == "__main__":
    segments, duration = transcribe_audio(AUDIO_FILE)
    transcript_str = format_transcript_for_llm(segments)
    llm_output = structure_lifo_json(transcript_str)

    validated_payload = build_validated_payload(
        audio_path=AUDIO_FILE,
        segments=segments,
        duration_sec=duration,
        llm_data=llm_output,
    )
    print("\n--- Validated ScribePayloadV1 ---")
    print(validated_payload.model_dump_json(indent=2))
