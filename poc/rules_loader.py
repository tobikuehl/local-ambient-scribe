import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from models.payload import LexicalHighlight, SpeakerRole


@dataclass(frozen=True)
class TranscriptSegment:
    start_sec: float
    end_sec: float
    speaker: SpeakerRole
    text: str


@dataclass(frozen=True)
class CompiledRule:
    list_source: str
    category: str | None
    pattern: re.Pattern[str]
    allowed_speakers: frozenset[SpeakerRole]


def _slugify_category(raw: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "_", raw.strip().lower()).strip("_")
    return cleaned or "general"


def parse_txt_rule_file(path: Path) -> list[CompiledRule]:
    """Liest uBlock-Origin-Style .txt-Dateien (! Header, # Kategorie, Begriffe)."""
    rules: list[CompiledRule] = []
    current_category: str | None = None
    default_speakers: frozenset[SpeakerRole] = frozenset({"CLIENT", "PRACTITIONER"})

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("!"):
            continue
        if line.startswith("#"):
            current_category = _slugify_category(line[1:])
            continue

        regex = re.compile(rf"\b{re.escape(line)}\b", flags=re.IGNORECASE)
        rules.append(
            CompiledRule(
                list_source=path.name,
                category=current_category,
                pattern=regex,
                allowed_speakers=default_speakers,
            )
        )
    return rules


def parse_yaml_rule_file(path: Path) -> list[CompiledRule]:
    """Liest strukturierte .yaml/.yml-Regellisten mit optionalen Regex-Patterns."""
    data: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    defaults = data.get("defaults", {})
    default_case = bool(defaults.get("case_sensitive", False))
    default_whole = bool(defaults.get("whole_word", True))
    default_speakers: frozenset[SpeakerRole] = frozenset(
        defaults.get("speaker_filter", ["CLIENT", "PRACTITIONER"])
    )

    rules: list[CompiledRule] = []
    for block in data.get("rules", []):
        category = block.get("category")
        block_speakers: frozenset[SpeakerRole] = frozenset(
            block.get("speaker_filter", default_speakers)
        )
        flags = 0 if default_case else re.IGNORECASE

        for term in block.get("terms", []):
            escaped = re.escape(str(term))
            expr = rf"\b{escaped}\b" if default_whole else escaped
            rules.append(
                CompiledRule(
                    list_source=path.name,
                    category=category,
                    pattern=re.compile(expr, flags=flags),
                    allowed_speakers=block_speakers,
                )
            )

        for raw_pattern in block.get("patterns", []):
            rules.append(
                CompiledRule(
                    list_source=path.name,
                    category=category,
                    pattern=re.compile(str(raw_pattern), flags=flags),
                    allowed_speakers=block_speakers,
                )
            )
    return rules


def load_all_rules(rules_dir: Path) -> list[CompiledRule]:
    """Lädt alle .txt- und .yaml/.yml-Dateien deterministisch sortiert."""
    if not rules_dir.is_dir():
        return []

    compiled: list[CompiledRule] = []
    for file_path in sorted(rules_dir.iterdir()):
        if file_path.suffix == ".txt":
            compiled.extend(parse_txt_rule_file(file_path))
        elif file_path.suffix in {".yaml", ".yml"}:
            compiled.extend(parse_yaml_rule_file(file_path))
    return compiled


def _extract_snippet(text: str, start: int, end: int, radius: int = 35) -> str:
    left = max(0, start - radius)
    right = min(len(text), end + radius)
    prefix = "..." if left > 0 else ""
    suffix = "..." if right < len(text) else ""
    return f"{prefix}{text[left:right].strip()}{suffix}"


NEGATION_CUES = frozenset(
    {
        "kein",
        "keine",
        "keinem",
        "keinen",
        "keiner",
        "keines",
        "nicht",
        "nie",
        "niemals",
        "ohne",
        "verneint",
        "ausgeschlossen",
        "unauffällig",
    }
)
_CLAUSE_SPLIT_RE = re.compile(r"[.;!?]")
_WORD_RE = re.compile(r"\b\w+\b", flags=re.UNICODE)


def _detect_negation(
    text: str, match_start: int, lookback_words: int = 4
) -> tuple[bool, str | None]:
    """Prüft die letzten N Wörter vor dem Treffer (innerhalb desselben Satzes) auf Negation."""
    prefix = text[:match_start]
    # Satzgrenzen respektieren: nur Text nach dem letzten Satzzeichen betrachten
    last_clause = _CLAUSE_SPLIT_RE.split(prefix)[-1]
    words = _WORD_RE.findall(last_clause)
    window = words[-lookback_words:]

    # Von rechts nach links suchen, um das nächstgelegene Negationswort zu finden
    for word in reversed(window):
        if word.lower() in NEGATION_CUES:
            return True, word
    return False, None


def match_segments(
    segments: list[TranscriptSegment],
    rules: list[CompiledRule],
) -> list[LexicalHighlight]:
    """Scannt Segmente deterministisch und erzeugt validierte LexicalHighlight-Objekte."""
    highlights: list[LexicalHighlight] = []

    for seg in segments:
        for rule in rules:
            if seg.speaker not in rule.allowed_speakers:
                continue
            for match in rule.pattern.finditer(seg.text):
                is_negated, cue = _detect_negation(seg.text, match.start())
                highlights.append(
                    LexicalHighlight(
                        matched_term=match.group(0),
                        list_source=rule.list_source,
                        category=rule.category,
                        negated=is_negated,
                        negation_cue=cue,
                        start_sec=seg.start_sec,
                        end_sec=seg.end_sec,
                        speaker=seg.speaker,
                        context_snippet=_extract_snippet(seg.text, match.start(), match.end()),
                    )
                )
    return highlights
