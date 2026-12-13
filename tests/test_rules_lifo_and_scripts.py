import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestLexicalRulesFormat:
    def test_rules_directory_contains_valid_rule_files(self) -> None:
        rules_dir = REPO_ROOT / "rules"
        assert rules_dir.is_dir(), "rules/ directory must exist"
        rule_files = (
            list(rules_dir.glob("*.yaml"))
            + list(rules_dir.glob("*.yml"))
            + list(rules_dir.glob("*.txt"))
        )
        assert len(rule_files) >= 1, "At least one community rule list should exist in rules/"

    @pytest.mark.parametrize(
        "pattern,transcript,expected_matches",
        [
            (
                r"\b(schwindel|übelkeit|sehstörung(en)?)\b",
                "Patient berichtet über Schwindel und leichte Sehstörungen beim Aufstehen.",
                ["Schwindel", "Sehstörungen"],
            ),
            (
                r"\bziehende Schmerzen\b",
                "Keine ziehenden Schmerzen, aber ziehende Schmerzen im LWS-Bereich.",
                ["ziehende Schmerzen"],
            ),
        ],
    )
    def test_deterministic_regex_matching_is_case_insensitive(
        self, pattern: str, transcript: str, expected_matches: list[str]
    ) -> None:
        matches = [m.group(0) for m in re.finditer(pattern, transcript, flags=re.IGNORECASE)]
        assert matches == expected_matches


class TestLifoOrderingAndPreview:
    def test_lifo_keeps_latest_section_first(self) -> None:
        chronological_sections = [
            {"key": "S", "label": "Subjective", "order_idx": 1},
            {"key": "O", "label": "Objective", "order_idx": 2},
            {"key": "A", "label": "Assessment", "order_idx": 3},
            {"key": "P", "label": "Plan", "order_idx": 4},
        ]
        lifo_sections = list(reversed(chronological_sections))
        assert [s["key"] for s in lifo_sections] == ["P", "A", "O", "S"]

    @pytest.mark.parametrize(
        "vas_score,expected_bar",
        [
            (0, "[□□□□□□□□□□] (0/10)"),
            (3, "[■■■□□□□□□□] (3/10)"),
            (8, "[■■■■■■■■□□] (8/10)"),
            (10, "[■■■■■■■■■■] (10/10)"),
        ],
    )
    def test_visual_vas_bar_rendering(self, vas_score: int, expected_bar: str) -> None:
        filled = "■" * vas_score
        empty = "□" * (10 - vas_score)
        rendered = f"[{filled}{empty}] ({vas_score}/10)"
        assert rendered == expected_bar


class TestPrivacyAuditScript:
    def test_privacy_audit_script_succeeds_on_repo(self) -> None:
        script = REPO_ROOT / "scripts" / "privacy_audit.sh"
        if not script.is_file():
            pytest.skip("scripts/privacy_audit.sh not found")

        result = subprocess.run(
            ["bash", str(script)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, f"privacy_audit.sh failed:\n{result.stderr}\n{result.stdout}"
