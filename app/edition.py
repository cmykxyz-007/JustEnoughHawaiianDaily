"""Turn the data files into 374 dated lessons."""
import json
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
START, END = date(2026, 12, 23), date(2027, 12, 31)
HOLIDAY_SOURCE = 306
STATE_HOLIDAYS = ("2027-01-01", "2027-03-26", "2027-06-11", "2027-11-25")


@lru_cache(None)
def load(name):
    return json.loads((HERE / "data" / (name + ".json")).read_text(encoding="utf-8"))


def unique(items):
    return list(dict.fromkeys(items))


def days():
    places = {p["id"]: p for p in load("places")}
    language, bridges = load("language"), load("bridges")
    lessons = []
    for i, (stamp, place_id, visit, phrase, follow_up) in enumerate(load("spine")):
        assert (START + timedelta(days=i)).isoformat() == stamp
        place, lead, reply = places[place_id], language[phrase], language[follow_up]
        card = {k: v for k, v in place.items() if k != "lines"}
        card.update(
            date=stamp, n=i + 1, visit=visit, visits=len(place["lines"]),
            line=place["lines"][visit - 1], story=place["lines"][visit - 2 if visit > 1 else 1],
            p=lead["clip"], haw=lead["haw"], en=lead["en"],
            next_id=reply.get("clip", follow_up), next_haw=reply["haw"], next_en=reply["en"], next_clip=reply.get("clip"),
            bridge=bridges[phrase][follow_up], lang_refs=unique(lead["refs"] + reply["refs"]))
        if stamp in STATE_HOLIDAYS:
            card["refs"] = unique([*card["refs"], HOLIDAY_SOURCE])
        lessons.append(card)
    assert lessons[-1]["date"] == END.isoformat()
    return lessons


def recorded():
    return {r["clip"]: r for r in load("language").values() if "clip" in r}


def in_print():
    return [r for r in load("language").values() if "clip" not in r]
