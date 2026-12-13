from pathlib import Path
import sys

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "poc"))

from preview_formatter import (  # noqa: E402
    format_part_preview,
    format_star_preview,
    render_vas_bar,
)


class TestPreviewFormatter:
    @pytest.mark.parametrize(
        "raw_score,expected",
        [
            (-5, "[□□□□□□□□□□] (0/10)"),  # Clamping unter 0
            (0, "[□□□□□□□□□□] (0/10)"),
            (3, "[■■■□□□□□□□] (3/10)"),
            (8, "[■■■■■■■■□□] (8/10)"),
            (10, "[■■■■■■■■■■] (10/10)"),
            (99, "[■■■■■■■■■■] (10/10)"),  # Clamping über 10
        ],
    )
    def test_render_vas_bar_clamps_and_renders_correctly(
        self, raw_score: int, expected: str
    ) -> None:
        assert render_vas_bar(raw_score) == expected

    def test_format_part_preview_matches_lemniscus_single_line_spec(self) -> None:
        line = format_part_preview(
            vas=7,
            location="ISG-L",
            alleviating="Gehen",
            aggravating="Sitzen",
            radiation="re. Oberschenkel",
            timing="Morgens",
        )
        assert "\n" not in line  # Darf niemals mehrzeilig werden (Line-1 EHR Preview)
        assert line == "▶ PART: ⚡7/10 (ISG-L) | ⬇Gehen | ↗Sitzen | ⭆ re. Oberschenkel | ☼Morgens"

    @pytest.mark.parametrize(
        "sensitivity,expected_markers",
        [
            (-1, "▼▼▼▼▼"),
            (0, "▼▼▼▼▼"),
            (4, "▲▲▲▲▼"),
            (5, "▲▲▲▲▲"),
            (12, "▲▲▲▲▲"),
        ],
    )
    def test_format_star_preview_clamps_sensitivity_and_is_single_line(
        self, sensitivity: int, expected_markers: str
    ) -> None:
        line = format_star_preview(
            sensitivity_level=sensitivity,
            tissue_note="Hyperton ISG-L",
            asymmetry="Becken-Asym. re+",
            restriction="Flex-Restr.",
        )
        assert "\n" not in line
        assert f"[{expected_markers}]" in line
        assert line.startswith("⌖ STAR:")
