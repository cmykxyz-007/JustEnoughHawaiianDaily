"""Number the finished videos for the daily sender.

    python3 cards/cards.py full && python3 cards/movies.py full && python3 cards/pack.py

Writes build/lessons/lesson-001.mp4 and so on, a small preview for each, and manifest.json.
Use that folder as "videos_dir" in your config.
"""
import json
import sys
from hashlib import sha256
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from edition import days  # noqa: E402

BUILD, OUT = ROOT / "build", ROOT / "build" / "lessons"


def main():
    timeline = {m["date"]: m for m in json.loads((BUILD / "video-timeline.json").read_text())}
    OUT.mkdir(exist_ok=True)
    manifest = {}
    for card in days():
        name, made = "lesson-{:03d}".format(card["n"]), timeline[card["date"]]
        video = (BUILD / "videos" / (card["date"] + ".mp4")).read_bytes()
        digest = sha256(video).hexdigest()
        assert digest == made["sha"], card["date"]
        (OUT / (name + ".mp4")).write_bytes(video)
        with Image.open(BUILD / "cards" / (card["date"] + ".png")) as picture:
            picture.convert("RGB").resize((240, 320), Image.Resampling.LANCZOS).save(OUT / (name + ".jpg"), quality=72, optimize=True)
        manifest[card["n"]] = {"sha256": digest, "seconds": round(made["frames"] / 12, 3)}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print(len(manifest), "lessons ready in", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
