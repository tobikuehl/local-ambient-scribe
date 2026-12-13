import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

try:
    import faster_whisper  # noqa: F401
except ImportError:
    sys.modules["faster_whisper"] = MagicMock()

from poc import poc_pipeline  # noqa: E402
from poc.rules_loader import TranscriptSegment  # noqa: E402


class TestPocPipeline:
    def test_transcribe_audio_returns_segments_and_duration(self) -> None:
        mock_segments = [
            SimpleNamespace(start=0.0, end=4.25, text="  Guten Tag, was führt Sie her? "),
            SimpleNamespace(start=4.3, end=9.8, text=" Ich habe seit Montag ISG-Schmerzen. "),
        ]
        mock_info = SimpleNamespace(duration=9.8)
        mock_model_instance = MagicMock()
        mock_model_instance.transcribe.return_value = (iter(mock_segments), mock_info)

        patcher = patch.object(poc_pipeline, "WhisperModel", return_value=mock_model_instance)
        with patcher as mock_cls:
            segments, duration = poc_pipeline.transcribe_audio("dummy.wav")

        mock_cls.assert_called_once_with("small", device="cpu", compute_type="int8")
        assert duration == 9.8
        assert len(segments) == 2
        assert segments[0].text == "Guten Tag, was führt Sie her?"
        assert segments[1].start_sec == 4.3

    def test_build_validated_payload_isolates_notes_and_applies_rules(
        self, tmp_path: Path
    ) -> None:
        segments = [
            TranscriptSegment(
                start_sec=10.0,
                end_sec=15.0,
                speaker="CLIENT",
                text="Aufklärung erfolgt, habe ziehende Schmerzen am ISG.",
            )
        ]
        llm_data = {
            "sections": [
                {
                    "key": "S",
                    "label": "Subjective",
                    "content": "Ziehende Schmerzen am ISG.",
                    "start_sec": 10.0,
                    "end_sec": 15.0,
                }
            ],
            "persoenliche_notizen": ["Tochter heiratet im Sommer"],
        }
        db_file = tmp_path / "test_alliance.sqlite"

        payload = poc_pipeline.build_validated_payload(
            audio_path="session.wav",
            segments=segments,
            duration_sec=15.0,
            llm_data=llm_data,
            alliance_db_path=db_file,
        )

        serialized = payload.model_dump_json()
        assert "Tochter heiratet im Sommer" not in serialized
        assert payload.alliance_memory_ref.stored_in_sqlite is True
        assert payload.alliance_memory_ref.entry_count == 1
        assert len(payload.lexical_highlights) >= 1

    def test_forward_to_ambient_bridge_sends_validated_json(self, tmp_path: Path) -> None:
        segments = [
            TranscriptSegment(start_sec=0.0, end_sec=5.0, speaker="CLIENT", text="Test")
        ]
        payload = poc_pipeline.build_validated_payload(
            audio_path="session.wav",
            segments=segments,
            duration_sec=5.0,
            llm_data={"sections": [], "persoenliche_notizen": []},
            alliance_db_path=tmp_path / "empty.sqlite",
        )

        mock_resp = MagicMock()
        mock_resp.status = 200
        mock_resp.__enter__.return_value = mock_resp

        with patch("urllib.request.urlopen", return_value=mock_resp) as mock_urlopen:
            status = poc_pipeline.forward_to_ambient_bridge(payload)

        assert status == 200
        req_arg = mock_urlopen.call_args[0][0]
        sent = json.loads(req_arg.data.decode("utf-8"))
        assert sent["schema_version"] == "1.0.0"
        assert sent["status"] == "DRAFT"
