from datetime import UTC, datetime
import json
from pathlib import Path
import sqlite3
import sys
from uuid import uuid4

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


@pytest.fixture
def schema_path() -> Path:
    return REPO_ROOT / "docs" / "schemas" / "scribe-payload.v1.schema.json"


@pytest.fixture
def loaded_schema(schema_path: Path) -> dict:
    return json.loads(schema_path.read_text(encoding="utf-8"))


@pytest.fixture
def valid_payload_dict() -> dict:
    return {
        "schema_version": "1.0.0",
        "status": "DRAFT",
        "session": {
            "session_id": str(uuid4()),
            "recorded_at": datetime(2026, 12, 13, 14, 30, tzinfo=UTC).isoformat(),
            "duration_sec": 2940.0,
            "audio_source_ref": "local://sessions/2026-12-13_1430.opus",
        },
        "clinical_draft": {
            "template": "SOAP",
            "order": "LIFO",
            "sections": [
                {
                    "key": "P",
                    "label": "Plan",
                    "content": "Kontrolltermin in 14 Tagen vereinbart.",
                    "source_timestamps": [
                        {"start_sec": 2610.4, "end_sec": 2685.0, "speaker": "PRACTITIONER"}
                    ],
                },
                {
                    "key": "S",
                    "label": "Subjective",
                    "content": "Ziehende Schmerzen im unteren Rücken seit drei Tagen.",
                    "source_timestamps": [
                        {"start_sec": 142.1, "end_sec": 198.6, "speaker": "CLIENT"}
                    ],
                },
            ],
        },
        "lexical_highlights": [
            {
                "matched_term": "ziehende Schmerzen",
                "list_source": "physio-general-de.yaml",
                "category": "symptom_descriptor",
                "start_sec": 145.2,
                "end_sec": 146.8,
                "speaker": "CLIENT",
                "context_snippet": "...seit drei Tagen ziehende Schmerzen im unteren Rücken...",
            }
        ],
        "alliance_memory_ref": {
            "stored_in_sqlite": True,
            "entry_count": 2,
        },
        "plugin_annotations": [
            {
                "plugin_id": "air-prosody",
                "label": "Seufzer / verlängerte Exspiration",
                "start_sec": 140.0,
                "end_sec": 141.5,
                "data": {"cue": "sigh", "confidence": 0.91},
            }
        ],
    }


@pytest.fixture
def alliance_db() -> sqlite3.Connection:
    """In-Memory-SQLite zur Prüfung der Dual-Stream-Isolation."""
    conn = sqlite3.connect(":memory:")
    conn.execute(
        """
        CREATE TABLE alliance_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            category TEXT NOT NULL,
            note_text TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    yield conn
    conn.close()
