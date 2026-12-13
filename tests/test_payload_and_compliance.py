import copy
import sqlite3

import jsonschema
import pytest
from pydantic import ValidationError

from models.payload import ScribePayloadV1


class TestPayloadContract:
    def test_schema_is_valid_draft_2020_12(self, loaded_schema: dict) -> None:
        jsonschema.Draft202012Validator.check_schema(loaded_schema)

    def test_pydantic_and_json_schema_stay_in_sync(self, loaded_schema: dict) -> None:
        generated = ScribePayloadV1.model_json_schema(mode="serialization")
        assert loaded_schema["required"] == generated["required"]
        assert set(loaded_schema["properties"].keys()) == set(generated["properties"].keys())
        assert set(loaded_schema["$defs"].keys()) == set(generated["$defs"].keys())

    def test_valid_payload_passes_schema_and_model(
        self, loaded_schema: dict, valid_payload_dict: dict
    ) -> None:
        jsonschema.validate(instance=valid_payload_dict, schema=loaded_schema)
        model = ScribePayloadV1.model_validate(valid_payload_dict)
        assert model.status == "DRAFT"
        assert model.clinical_draft.order == "LIFO"

    @pytest.mark.parametrize(
        "forbidden_field,value",
        [
            ("clinical_risk_score", 0.87),
            ("red_flag_alert", True),
            ("suggested_icd10", "M54.5"),
            ("alliance_notes_plaintext", "Hat nächste Woche Urlaub in Italien"),
        ],
    )
    def test_non_samd_and_privacy_boundaries_reject_extra_fields(
        self, valid_payload_dict: dict, forbidden_field: str, value: object
    ) -> None:
        """Stellt sicher, dass weder SaMD-Scores noch Klartext-Smalltalk ins Payload rutschen."""
        mutated = copy.deepcopy(valid_payload_dict)
        mutated[forbidden_field] = value

        with pytest.raises(ValidationError):
            ScribePayloadV1.model_validate(mutated)

    @pytest.mark.parametrize("invalid_speaker", ["UNKNOWN", "HEALTHYPI", "AIR", ""])
    def test_speaker_role_only_allows_binary_diarization(
        self, valid_payload_dict: dict, invalid_speaker: str
    ) -> None:
        mutated = copy.deepcopy(valid_payload_dict)
        mutated["lexical_highlights"][0]["speaker"] = invalid_speaker

        with pytest.raises(ValidationError):
            ScribePayloadV1.model_validate(mutated)

    def test_timestamp_end_before_start_raises(self, valid_payload_dict: dict) -> None:
        mutated = copy.deepcopy(valid_payload_dict)
        mutated["clinical_draft"]["sections"][0]["source_timestamps"][0]["start_sec"] = 500.0
        mutated["clinical_draft"]["sections"][0]["source_timestamps"][0]["end_sec"] = 100.0

        with pytest.raises(ValidationError, match="end_sec must be greater than or equal"):
            ScribePayloadV1.model_validate(mutated)

    def test_plugin_annotation_allows_point_events_without_end_sec(
        self, loaded_schema: dict, valid_payload_dict: dict
    ) -> None:
        mutated = copy.deepcopy(valid_payload_dict)
        mutated["plugin_annotations"] = [
            {
                "plugin_id": "healthypi-vitals",
                "label": "HR Spike",
                "start_sec": 312.5,
                "end_sec": None,
                "data": {"hr_bpm": 112},
            }
        ]
        jsonschema.validate(instance=mutated, schema=loaded_schema)
        model = ScribePayloadV1.model_validate(mutated)
        assert model.plugin_annotations[0].end_sec is None


class TestAllianceMemoryIsolation:
    def test_alliance_notes_stay_in_sqlite_and_never_leak_to_payload(
        self, alliance_db: sqlite3.Connection, valid_payload_dict: dict
    ) -> None:
        session_id = valid_payload_dict["session"]["session_id"]
        secret_rapport = "Tochter hat nächste Woche Einschulung"

        alliance_db.execute(
            "INSERT INTO alliance_notes (session_id, category, note_text, created_at) VALUES (?, ?, ?, ?)",
            (session_id, "family", secret_rapport, "2026-12-13T15:20:00Z"),
        )
        alliance_db.commit()

        model = ScribePayloadV1.model_validate(valid_payload_dict)
        serialized = model.model_dump_json()

        assert secret_rapport not in serialized
        assert model.alliance_memory_ref.stored_in_sqlite is True
