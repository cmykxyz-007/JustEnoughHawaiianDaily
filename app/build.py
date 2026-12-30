"""Build the reading app as one self-contained page: app/index.html

    python3 app/build.py

Without a recordings/ folder it makes a reading edition that links to the original recordings.
"""
import json
import re
from base64 import b64encode
from hashlib import sha256
from pathlib import Path

import art
import credits
import edition
import lesson_calendar

HERE = Path(__file__).resolve().parent
RECORDINGS = HERE.parent / "recordings"
LICENSE = HERE.parent / "LICENSE"
MARK='''<svg viewBox="0 0 56 54" aria-hidden="true"><path d="M6 29A22 22 0 0 1 50 29Z" fill="#f3a04d"/><path d="M3 29q6 -4 15 0t14 0t18 0M6 37q6 -4 13 0t14 0t14 0M13 45q4 -3 10 0t16 -1" fill="none" stroke="#075c4d" stroke-width="3.5" stroke-linecap="round"/><path d="M15 8l-2 -4M28 5V1M40 8l3 -4" stroke="#a84b29" stroke-width="2.5" stroke-linecap="round"/></svg>'''
SHARED_WORDS = [('kai','sea',[43,44,45,*range(61,80),105,114,3]),('wai','water',[54,58,59,101,108,115,5]),('ʻula','red',[111,2]),('puʻu','hill',[60,11]),('loa','long',[109,31]),('moana','ocean',[38,45]),('moku','island',[88,106,116])]


def icon(path):
    return '<svg viewBox="0 0 24 24" aria-hidden="true" stroke="currentColor" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="' + path + '"/></svg>'


def dump(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False).replace("<", "\\u003c")


def related():
    """Pair signs that share a word, such as kai (sea)."""
    pairs = {k: list(v) for k, v in edition.load("vocabulary")["connections"].items()}
    places = {p["id"]: p for p in edition.load("places")}
    for piece, word, numbers in SHARED_WORDS:
        group = [n for n in numbers if piece in places[n]["name"].lower()]
        for j, n in enumerate(group):
            pairs.setdefault(places[n]["slug"], [piece, word, places[group[(j + 1) % len(group)]]["slug"]])
    return pairs


def policy(script):
    digest = b64encode(sha256(script.encode()).digest()).decode()
    return "default-src 'none'; script-src 'sha256-" + digest + "'; style-src 'unsafe-inline'; img-src 'self' data:; media-src data:; base-uri 'none'; form-action 'none'"


def read(names):
    return "\n".join((HERE / name).read_text(encoding="utf-8") for name in names.split())


def build():
    lessons, words = edition.days(), edition.load("vocabulary")["words"]
    urls = {s["id"]: s["url"] for s in edition.load("citations")["sources"]}
    rows = [*lessons, *words, *edition.load("language").values()]
    ids = sorted({s for r in rows for s in [*r["refs"], *r.get("lang_refs", [])]} | {17, 172} | {r["voice"]["page"] for r in lessons if r.get("voice")})
    clips = {p.stem: b64encode(p.read_bytes()).decode() for p in sorted(RECORDINGS.glob("*.mp3"))} if RECORDINGS.is_dir() else {}
    plan = lesson_calendar.delivery_plan(lessons)
    data = dict(plan=plan, cards=[{k: v for k, v in r.items() if k != "scene"} for r in lessons], phrases=edition.recorded(), inPrint=edition.in_print(),
                words=words, sources={i: dict(url=urls[i], label=credits.title(i, urls[i])) for i in ids}, connections=related(),
                pictures=[art.draw(r) for r in lessons], audioClips=clips)
    script = '"use strict";\nconst allowed=top===self;\n' + "".join("const " + k + "=" + dump(v) + ";\n" for k, v in data.items())
    script += read("reader-core.js finder.js listen.js reader.js")
    slots = dict(LICENSE=LICENSE.read_text(encoding="utf-8").strip(), CSP=policy(script), NOTICE="Open this page in a full browser to start.", KICKER="Just enough Hawaiian",
                 CSS=read("reader.css finder.css listen.css calendar.css"), MARK=MARK, LAST=plan[-1][0],
                 LEFT=icon("M20 12H4m7 -7l-7 7 7 7"), RIGHT=icon("M4 12h16m-7 -7l7 7 -7 7"), JS=script)
    page = re.sub(r"@@([A-Z_]+)@@", lambda m: slots[m[1]], (HERE / "frame.html").read_text(encoding="utf-8"))
    (HERE / "index.html").write_text(page, encoding="utf-8")
    return len(lessons), len(clips)


if __name__ == "__main__":
    print("app/index.html: {} lessons, {} recordings".format(*build()))
