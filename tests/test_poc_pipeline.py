from types import SimpleNamespace
from unittest.mock import MagicMock, patch
import json
from pathlib import Path
import sys

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "poc"))

import poc_pipeline  # noqa: E402


class TestPocPipeline:
    def test_transcribe_audio_formats_timestamps_offline(self) -> None:
        mock_segments = [
            SimpleNamespace(start=0.0, end=4.25, text="  Guten Tag, was führt Sie her? "),
            SimpleNamespace(start=4.3, end=9.8, text=" Ich habe seit Montag ISG-Schmerzen. "),
        ]
        mock_model_instance = MagicMock()
        mock_model_instance.transcribe.return_value = (iter(mock_segments), None)

        with patch.object(poc_pipeline, "WhisperModel", return_value=mock_model_instance) as mock_cls:
            transcript = poc_pipeline.transcribe_audio("dummy.wav")

        mock_cls.assert_called_once_with("small", device="cpu", compute_type="int8")
        lines = transcript.splitlines()
        assert len(lines) == 2
        assert lines[0] == "[0.0s - 4.2s] Guten Tag, was führt Sie her?"
        assert lines[1] == "[4.3s - 9.8s] Ich habe seit Montag ISG-Schmerzen."

    def test_structure_lifo_json_parses_local_llm_response(self) -> None:
        fake_llm_inner = {
            "fachthemen_lifo": ["Plan: Kontrolltermin in 2 Wochen", "Befund: ISG links blockiert"],
            "persoenliche_notizen": ["Fährt nächste Woche in den Wanderurlaub"],
        }
        fake_ollama_envelope = json.dumps({"response": json.dumps(fake_llm_inner)}).encode("utf-8")

        mock_resp = MagicMock()
        mock_resp.read.return_value = fake_ollama_envelope
        mock_resp.__enter__.return_value = mock_resp

        with patch("urllib.request.urlopen", return_value=mock_resp) as mock_urlopen:
            result = poc_pipeline.structure_lifo_json("[0.0s - 5.0s] Test")

        req_arg = mock_urlopen.call_args[0][0]
        sent_body = json.loads(req_arg.data.decode("utf-8"))
        assert sent_body["format"] == "json"
        assert sent_body["stream"] is False
        assert "LIFO" in sent_body["prompt"]
        assert result == fake_llm_inner

    def test_forward_to_ambient_bridge_omits_persoenliche_notizen(self) -> None:
        """Kritischer Privacy-Test: Persönliche Notizen dürfen niemals an ambient-bridge gehen."""
        secret_rapport = "Tochter heiratet im Sommer"
        structured_data = {
            "fachthemen_lifo": ["VAS 7/10 LWS"],
            "persoenliche_notizen": [secret_rapport],
        }

        mock_resp = MagicMock()
        mock_resp.status = 200
        mock_resp.__enter__.return_value = mock_resp

        with patch("urllib.request.urlopen", return_value=mock_resp) as mock_urlopen:
            poc_pipeline.forward_to_ambient_bridge(structured_data)

        req_arg = mock_urlopen.call_args[0][0]
        raw_sent = req_arg.data.decode("utf-8")
        parsed_sent = json.loads(raw_sent)

        assert secret_rapport not in raw_sent
        assert "VAS 7/10 LWS" in parsed_sent["content"]
