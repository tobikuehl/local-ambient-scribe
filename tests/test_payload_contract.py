import json
from pathlib import Path

import jsonschema
import pytest
from pydantic import ValidationError

from local_ambient_scribe.models.payload import ScribePayloadV1

REPO_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = REPO_ROOT / "docs" / "schemas" / "scribe-payload.v1.schema.json"
EXAMPLE_PATH = REPO_ROOT / "docs" / "examples" / "scribe-payload.v1.example.json"


def test_schema_file_exists_and_is_valid_json() -> None:
    assert SCHEMA_PATH.is_file(), f"Missing schema file at {SCHEMA_PATH}"
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)


def test_pydantic_schema_matches_committed_schema() -> None:
    committed_schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    generated_schema = ScribePayloadV1.model_json_schema(mode="serialization")

    assert committed_schema["required"] == generated_schema["required"]
    assert set(committed_schema["properties"].keys()) == set(
        generated_schema["properties"].keys()
    )
    assert set(committed_schema.get("$defs", {}).keys()) == set(
        generated_schema.get("$defs", {}).keys()
    )


def test_example_payload_validates_against_schema_and_pydantic() -> None:
    assert EXAMPLE_PATH.is_file(), f"Missing example file at {EXAMPLE_PATH}"
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    example_data = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))

    # 1. Validierung gegen das formale JSON-Schema
    jsonschema.validate(instance=example_data, schema=schema)

    # 2. Validierung gegen das Python-Modell
    payload = ScribePayloadV1.model_validate(example_data)
    assert payload.schema_version == "1.0.0"


def test_extra_fields_are_forbidden_to_prevent_hallucinated_scores() -> None:
    example_data = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    example_data["clinical_risk_score"] = 0.95

    with pytest.raises(ValidationError):
        ScribePayloadV1.model_validate(example_data)
