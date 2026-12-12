"""Generate the demo's instrumental bed with Eleven Music.

Usage: python scripts/music.py <file holding an ElevenLabs API key>

Writes public/audio/music.mp3 (git-ignored). The key is read from a file outside the
repository and never printed. This is the request the published video's music came from.
"""
import json
import sys
import urllib.request
from pathlib import Path

PROMPT = (
    "Instrumental bed for a confident esports analytics product demo. Modern minimal electronic: "
    "warm analog synth pads, a soft pulsing sub bass, crisp light hi-hats and a restrained kick, "
    "around 100 BPM, in D minor moving to a hopeful major lift. Calm, focused, premium, slightly "
    "cinematic. Starts sparse with a short atmospheric intro, builds gently and stays steady and "
    "unobtrusive under a voice-over, with a warm uplifting resolution and a clean ending. "
    "No vocals, no risers that overwhelm speech."
)


def main() -> None:
    key = Path(sys.argv[1]).read_text(encoding="utf-8").strip()
    body = {"prompt": PROMPT, "music_length_ms": 168_000, "model_id": "music_v1", "force_instrumental": True}
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192",
        data=json.dumps(body).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json"},
        method="POST",
    )
    out = Path(__file__).resolve().parent.parent / "public" / "audio" / "music.mp3"
    out.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(req, timeout=600) as r:
        out.write_bytes(r.read())
    print("wrote", out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
