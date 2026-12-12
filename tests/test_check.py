"""`python -m sightline check` refuses tracked licensed data and output derived from it. Paths only, no data."""
from sightline.__main__ import licensed_paths


def test_data_files_and_derived_output_are_flagged():
    tracked = [
        "README.md",
        "api.http",
        "http-client.env.json",
        "sightline/analysis/maps.py",
        "docs/jetbrains/2026-12-12-pycharm-http-client-api.jpg",
        ".cache/sightline.sqlite",
        ".cache/results/findings.json",
        ".idea/httpRequests/2026-12-12T200704.200.json",
        ".idea/runConfigurations/serve.xml",
        "video/public/captures/haven.png",
        "video/public/audio/voice.mp3",
        "video/out/sightline-demo.mp4",
        "video/src/Demo.tsx",
        "val/events_1_grid.jsonl.zst",
        "export/rounds.parquet",
        "../stl-hackathon-2026-grid-starter/meta/games.csv",
    ]
    assert licensed_paths(tracked) == [
        ".cache/sightline.sqlite",
        ".cache/results/findings.json",
        ".idea/httpRequests/2026-12-12T200704.200.json",
        "video/public/captures/haven.png",
        "video/public/audio/voice.mp3",
        "video/out/sightline-demo.mp4",
        "val/events_1_grid.jsonl.zst",
        "export/rounds.parquet",
        "../stl-hackathon-2026-grid-starter/meta/games.csv",
    ]


def test_windows_separators_are_flagged_too():
    assert licensed_paths([".idea\\httpRequests\\a.json", "web\\src\\api.ts"]) == [".idea\\httpRequests\\a.json"]
