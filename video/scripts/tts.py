"""Generate the voice-over, one file per scene, with ElevenLabs (voice Eric, model eleven_v3).

Usage: python tts.py <file holding the API key> [scene ids...]
Writes public/audio/vo_<id>.mp3 and public/audio/vo_<id>.json (character timings, for captions).
The key is read from a file outside the repository and never written anywhere else."""
import base64
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOICE = "cjVigY5qzO86Huf0OWal"  # Eric - Smooth, Trustworthy (premade)
URL = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_192"


def main() -> None:
    key = Path(sys.argv[1]).read_text().strip()
    only = set(sys.argv[2:])
    scenes = json.loads((ROOT / "narration.json").read_text(encoding="utf-8"))["scenes"]
    out = ROOT / "public" / "audio"
    out.mkdir(parents=True, exist_ok=True)
    for s in scenes:
        if only and s["id"] not in only:
            continue
        body = {"text": s.get("say", s["text"]), "model_id": "eleven_v3", "seed": 7,
                "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}
        req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST",
                                     headers={"xi-api-key": key, "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=180) as r:
            d = json.loads(r.read())
        (out / f"vo_{s['id']}.mp3").write_bytes(base64.b64decode(d["audio_base64"]))
        al = d.get("alignment") or d.get("normalized_alignment")
        (out / f"vo_{s['id']}.json").write_text(json.dumps({"text": s["text"], "alignment": al}), encoding="utf-8")
        end = al["character_end_times_seconds"][-1] if al else None
        print(s["id"], "ok", f"{end:.2f}s" if end else "no alignment")


if __name__ == "__main__":
    main()
