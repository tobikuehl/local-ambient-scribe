def render_vas_bar(score: int) -> str:
    score = max(0, min(10, score))
    filled = "■" * score
    empty = "□" * (10 - score)
    return f"[{filled}{empty}] ({score}/10)"


def format_part_preview(
    vas: int,
    location: str,
    alleviating: str,
    aggravating: str,
    radiation: str,
    timing: str,
) -> str:
    return (
        f"▶ PART: ⚡{vas}/10 ({location}) | ⬇{alleviating} | "
        f"↗{aggravating} | ⭆ {radiation} | ☼{timing}"
    )


def format_star_preview(
    sensitivity_level: int,
    tissue_note: str,
    asymmetry: str,
    restriction: str,
) -> str:
    level = max(0, min(5, sensitivity_level))
    markers = "▲" * level + "▼" * (5 - level)
    return f"⌖ STAR: [{markers}] {tissue_note} | {asymmetry} | ROM: {restriction}"


if __name__ == "__main__":
    print(render_vas_bar(8))
    print(format_part_preview(7, "ISG-L", "Gehen", "Sitzen", "re. Oberschenkel", "Morgens"))
    print(format_star_preview(4, "Hyperton ISG-L", "Becken-Asym. re+", "Flex-Restr."))
