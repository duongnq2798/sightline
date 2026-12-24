"""Two edits to the generated audio, made without generating anything new. Needs ffmpeg.

1. vo_jetbrains: the clip ended "..., and every commit was checked against the real data", which said more than the
   log in docs/JETBRAINS.md does (a few of the commits change only tests or texts). It now ends at "fifty-five
   commits.", followed by silence so the scene keeps its length.
2. music.mp3: its own ending came about 15 s before the picture's. Six bars (14.396 s, the lag at which the piece
   matches itself best) are repeated from 116.35 s, so the ending lands on the closing card.

Reads the clips as generated from public/audio/original/ (copied there on the first run); public/audio/ is git-ignored.
"""
import json
import shutil
import subprocess
from pathlib import Path

AUDIO = Path(__file__).resolve().parent.parent / "public" / "audio"
ORIGINAL = AUDIO / "original"
VOICE_END = 9.44  # s: in the pause after "commits"
CLIP = 12.72  # s: the clip's length as generated
SPLICE, BARS, FADE = 130.75, 14.396, 0.06


def ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def main() -> None:
    ORIGINAL.mkdir(exist_ok=True)
    for name in ("vo_jetbrains.mp3", "vo_jetbrains.json", "music.mp3"):
        if not (ORIGINAL / name).exists():
            shutil.copy2(AUDIO / name, ORIGINAL / name)

    ffmpeg("-i", str(ORIGINAL / "vo_jetbrains.mp3"), "-af",
           f"atrim=0:{VOICE_END},afade=t=out:st={VOICE_END - 0.05}:d=0.05,apad=whole_dur={CLIP}",
           "-b:a", "192k", str(AUDIO / "vo_jetbrains.mp3"))
    data = json.loads((ORIGINAL / "vo_jetbrains.json").read_text(encoding="utf-8"))
    al = data["alignment"]
    n = "".join(al["characters"]).index("commits,") + len("commits,")
    data["alignment"] = {k: v[:n] for k, v in al.items()}
    data["alignment"]["characters"][-1] = "."
    data["alignment"]["character_end_times_seconds"][-1] = VOICE_END
    (AUDIO / "vo_jetbrains.json").write_text(json.dumps(data), encoding="utf-8")

    half = FADE / 2
    ffmpeg("-i", str(ORIGINAL / "music.mp3"), "-filter_complex",
           f"[0]asplit[a][b];[a]atrim=0:{SPLICE + half}[x];"
           f"[b]atrim=start={SPLICE - BARS - half},asetpts=PTS-STARTPTS[y];[x][y]acrossfade=d={FADE}:c1=qsin:c2=qsin",
           "-b:a", "192k", str(AUDIO / "music.mp3"))
    print("wrote vo_jetbrains.mp3, vo_jetbrains.json and music.mp3")


if __name__ == "__main__":
    main()
