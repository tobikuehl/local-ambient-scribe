import json
import os
import ssl
import urllib.request

from faster_whisper import WhisperModel

AUDIO_FILE = os.getenv("SCRIBE_AUDIO_FILE", "test_gespraech.wav")
LLM_API_URL = os.getenv("SCRIBE_LLM_URL", "http://localhost:11434/api/generate")
LLM_MODEL = os.getenv("SCRIBE_LLM_MODEL", "qwen2.5:7b")
AMBIENT_BRIDGE_URL = os.getenv("AMBIENT_BRIDGE_URL", "https://localhost/api/drafts")


def transcribe_audio(audio_path: str) -> str:
    print("[1/3] Starting local transcription (Faster-Whisper INT8)...")
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_path, language="de")

    transcript_lines = []
    for seg in segments:
        line = f"[{seg.start:.1f}s - {seg.end:.1f}s] {seg.text.strip()}"
        transcript_lines.append(line)
    return "\n".join(transcript_lines)


def structure_lifo_json(transcript: str) -> dict:
    print("[2/3] Structuring transcript using LIFO logic (Strict JSON)...")
    prompt = (
        "Du bist ein rein deskriptives Dokumentations-System. Fasse das folgende "
        "Transkript nach dem LIFO-Prinzip zusammen (spätere Aussagen aktualisieren "
        "frühere zum selben Thema) und trenne persönliche Beziehungsnotizen vom "
        "Fachthema. Keine Diagnosen oder Bewertungen. Antworte ausschließlich als JSON "
        "mit den Schlüsseln: 'fachthemen_lifo' (Liste) und 'persoenliche_notizen' (Liste).\n\n"
        f"Transkript:\n{transcript}"
    )

    payload = json.dumps(
        {
            "model": LLM_MODEL,
            "prompt": prompt,
            "format": "json",
            "stream": False,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        LLM_API_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read().decode("utf-8"))
        return json.loads(result["response"])


def forward_to_ambient_bridge(structured_data: dict) -> None:
    print(f"[3/3] Forwarding clinical draft to ambient-bridge ({AMBIENT_BRIDGE_URL})...")
    clinical_items = structured_data.get("fachthemen_lifo", [])
    markdown_body = "\n".join(f"- {item}" for item in clinical_items)

    bridge_payload = json.dumps(
        {
            "source": f"local-ambient-scribe ({LLM_MODEL})",
            "title": "LIFO Session Draft",
            "content": f"### Clinical Summary (LIFO)\n{markdown_body}",
        }
    ).encode("utf-8")

    # Local self-signed TLS context for Caddy in ambient-bridge
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    req = urllib.request.Request(
        AMBIENT_BRIDGE_URL,
        data=bridge_payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, context=ctx) as resp:
        print("Bridge response:", resp.status)


if __name__ == "__main__":
    raw_transcript = transcribe_audio(AUDIO_FILE)
    print("\n--- Raw Transcript ---\n", raw_transcript)

    structured_output = structure_lifo_json(raw_transcript)
    print("\n--- Structured JSON (LIFO) ---")
    print(json.dumps(structured_output, indent=2, ensure_ascii=False))

    # Uncomment when ambient-bridge is running locally:
    # (it should be OpenAI / Ollama / Lemonade-server compatible)
    # forward_to_ambient_bridge(structured_output)
