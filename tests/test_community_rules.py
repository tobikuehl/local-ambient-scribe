import re
from pathlib import Path

import yaml

from poc.rules_loader import TranscriptSegment, load_all_rules, match_segments

REPO_ROOT = Path(__file__).resolve().parents[1]
RULES_DIR = REPO_ROOT / "rules"


def _parse_ublock_txt_rules(content: str) -> tuple[dict[str, str], list[str]]:
    headers: dict[str, str] = {}
    terms: list[str] = []
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("!"):
            if ":" in line[1:]:
                k, v = line[1:].split(":", 1)
                headers[k.strip().lower()] = v.strip()
            continue
        if line.startswith("#"):
            continue
        terms.append(line)
    return headers, terms


class TestCommunityRuleLists:
    def test_txt_rule_lists_have_metadata_and_no_duplicates(self) -> None:
        txt_files = list(RULES_DIR.glob("*.txt"))
        assert len(txt_files) >= 1, "Expected at least one uBlock-style .txt rule list"

        for txt_file in txt_files:
            headers, terms = _parse_ublock_txt_rules(txt_file.read_text(encoding="utf-8"))
            assert "title" in headers, f"{txt_file.name}: missing '! Title:' header"
            assert "license" in headers, f"{txt_file.name}: missing '! License:' header"
            assert len(terms) > 0, f"{txt_file.name}: contains no terms"

            lowered = [t.lower() for t in terms]
            assert len(lowered) == len(set(lowered)), f"{txt_file.name}: duplicate terms found"

    def test_yaml_rule_lists_are_valid_and_regexes_compile(self) -> None:
        yaml_files = list(RULES_DIR.glob("*.yaml")) + list(RULES_DIR.glob("*.yml"))
        assert len(yaml_files) >= 1, "Expected at least one .yaml rule list"

        for yaml_file in yaml_files:
            data = yaml.safe_load(yaml_file.read_text(encoding="utf-8"))
            assert "meta" in data and "id" in data["meta"]
            assert data["meta"].get("license") in {"CC0-1.0", "CC-BY-4.0", "MIT"}
            assert "rules" in data and len(data["rules"]) >= 1

            for rule_block in data["rules"]:
                assert "category" in rule_block
                terms = rule_block.get("terms", [])
                patterns = rule_block.get("patterns", [])
                assert len(terms) + len(patterns) >= 1

                for pat in patterns:
                    compiled = re.compile(pat, flags=re.IGNORECASE)
                    assert compiled is not None

    def test_osteo_txt_markers_match_expected_documentation_phrases(self) -> None:
        txt_files = list(RULES_DIR.glob("*.txt"))
        _, terms = _parse_ublock_txt_rules(txt_files[0].read_text(encoding="utf-8"))
        sample_transcript = "Aufklärung erfolgt, Einwilligung erteilt. Befund: HVLA am ISG links."
        matched = [t for t in terms if re.search(rf"\b{re.escape(t)}\b", sample_transcript, re.I)]
        assert set(matched) == {"Aufklärung erfolgt", "Einwilligung erteilt", "HVLA", "ISG"}


class TestNegationDetection:
    def test_detects_negation_within_same_clause_and_respects_sentence_boundaries(self) -> None:
        rules = load_all_rules(RULES_DIR)
        segments = [
            TranscriptSegment(
                start_sec=10.0,
                end_sec=18.0,
                speaker="CLIENT",
                text=(
                    "Es besteht aktuell keine Ausstrahlung ins Bein. "
                    "Gestern kein Problem. Heute aber Kribbeln."
                ),
            )
        ]

        highlights = match_segments(segments, rules)
        by_term = {h.matched_term.lower(): h for h in highlights}

        assert "ausstrahlung" in by_term
        assert by_term["ausstrahlung"].negated is True
        assert by_term["ausstrahlung"].negation_cue == "keine"

        assert "kribbeln" in by_term
        assert by_term["kribbeln"].negated is False
        assert by_term["kribbeln"].negation_cue is None
