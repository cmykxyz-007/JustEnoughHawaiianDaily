"""Send today's lesson once.

Run this every few minutes from any scheduler. It decides by itself whether something is due,
so a restart, a slow network or a double start cannot send two lessons on one day.

    python3 send_today.py /path/to/config.json            normal run
    python3 send_today.py /path/to/config.json --preview  show what would go out today, send nothing
"""
import fcntl
import json
import os
import subprocess
import sys
from datetime import datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from schedule import next_lesson

HERE = Path(__file__).resolve().parent
LESSONS = HERE.parent / "lessons" / "lessons.json"

# If a day's newest state is one of these, the lesson went out or may have. Never send it again.
GONE = {"sending", "delivered", "accepted", "unconfirmed", "rejected", "checked", "late"}
SAFE_TO_RETRY = {"failed", "unlinked"}
RETRY_ALERT_AFTER = 3
CHECK_EVERY = timedelta(minutes=30)
CHECK_FOR = timedelta(hours=24)


class Ledger:
    """One JSON line per event. The newest line for a day is that day's state."""

    def __init__(self, path):
        self.path = path
        self.rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []

    def add(self, **row):
        with open(self.path, "a", opener=lambda p, flags: os.open(p, flags, 0o600)) as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
        self.rows.append(row)

    def today(self, day):
        return [r for r in self.rows if r["day"] == day]

    def sent(self):
        """Lessons that went out, oldest first, one entry per day."""
        newest = {}
        for r in self.rows:
            newest[r["day"]] = r
        return [(r["lesson"], r["cycle"]) for r in newest.values() if r["state"] in GONE]


def caption(lesson, first_message=""):
    text = "*{place}*\n{place_meaning}\n\n*{phrase}*\n{phrase_meaning}".format(**lesson)
    return (first_message.strip() + "\n\n" + text) if first_message.strip() else text


def prepare(config, day, ledger):
    number, cycle = next_lesson(day, ledger.sent())
    lesson = json.loads(LESSONS.read_text(encoding="utf-8"))[number - 1]
    if lesson["lesson"] != number:
        raise ValueError("The lesson list is out of order.")
    videos = Path(config["videos_dir"])
    item = json.loads((videos / "manifest.json").read_text())[str(number)]
    opening = config.get("first_message", "") if not ledger.sent() else ""
    return number, cycle, {
        "action": "send",
        "video": str(videos / "lesson-{:03d}.mp4".format(number)),
        "thumb": str(videos / "lesson-{:03d}.jpg".format(number)),
        "sha256": item["sha256"],
        "seconds": item["seconds"],
        "caption": caption(lesson, opening),
    }


def transport(config, job):
    state_dir = Path(config["state_dir"])
    job = dict(job, auth_dir=config["auth_dir"], own_number=config["own_number"], send_to=config["send_to"],
               keep=str(state_dir / "last-message.json"))
    try:
        done = subprocess.run(config["transport"], input=json.dumps(job), capture_output=True, text=True, timeout=240)
        return json.loads(done.stdout.strip().splitlines()[-1])
    except (subprocess.TimeoutExpired, ValueError, IndexError):
        # We can't tell how far it got. Assume it went out rather than risk a second copy.
        return {"state": "unconfirmed", "why": "The sender stopped without an answer."}
    except OSError as error:
        return {"state": "failed", "why": str(error)[:160]}


def alert(config, text):
    if config.get("alert"):
        subprocess.run([*config["alert"], "Hawaiian lesson: " + text], capture_output=True, timeout=90, check=False)


def run(config, now):
    ledger = Ledger(Path(config["state_dir"]) / "ledger.jsonl")
    stamp, day = now.isoformat(timespec="seconds"), now.date()
    rows = ledger.today(day.isoformat())
    opens, closes = time.fromisoformat(config["send_at"]), time.fromisoformat(config["give_up_at"])

    if rows and rows[-1]["state"] in GONE:
        return follow_up(config, now, ledger)
    if not opens <= now.time() < closes:
        return follow_up(config, now, ledger)

    number, cycle, job = prepare(config, day, ledger)
    base = dict(day=day.isoformat(), lesson=number, cycle=cycle)
    ledger.add(state="sending", at=stamp, **base)  # written first, so a crash can't cause a repeat
    result = transport(config, job)
    ledger.add(state=result["state"], at=stamp, id=result.get("id"), why=result.get("why"), **base)

    if result["state"] in SAFE_TO_RETRY:
        tries = 1 + sum(r["state"] in SAFE_TO_RETRY for r in rows)
        if tries == RETRY_ALERT_AFTER:
            fix = " Link WhatsApp again to resume." if result["state"] == "unlinked" else " Still trying today."
            alert(config, "lesson {} hasn't gone out. {}{}".format(number, result.get("why", ""), fix))
    elif result["state"] in {"unconfirmed", "rejected"}:
        alert(config, "lesson {} may not have arrived. {} I won't send it twice.".format(number, result.get("why", "")))
    return result["state"]


def follow_up(config, now, ledger):
    """Ask again for a delivery receipt when the phone was off. This also lets WhatsApp finish delivering."""
    waiting = [r for r in ledger.rows if r["state"] in {"accepted", "unconfirmed"} and r.get("id")]
    if not waiting:
        return "nothing due"
    last = waiting[-1]
    mine = [r for r in ledger.rows if r.get("id") == last["id"]]
    if any(r["state"] in {"delivered", "late"} for r in mine):
        return "nothing due"
    sent_at = datetime.fromisoformat(mine[0]["at"])
    base = dict(day=last["day"], lesson=last["lesson"], cycle=last["cycle"], id=last["id"], at=now.isoformat(timespec="seconds"))
    if now - sent_at > CHECK_FOR:
        ledger.add(state="late", **base)
        alert(config, "lesson {} was sent but hasn't reached the phone after a day. The phone may be off.".format(last["lesson"]))
        return "late"
    if now - datetime.fromisoformat(mine[-1]["at"]) < CHECK_EVERY:
        return "nothing due"
    result = transport(config, {"action": "check", "id": last["id"]})
    ledger.add(state="delivered" if result["state"] == "delivered" else "checked", **base)
    return result["state"]


def main(argv):
    config = json.loads(Path(argv[1]).read_text())
    now = datetime.now(ZoneInfo(config["timezone"]))
    if "--preview" in argv:
        number, cycle, job = prepare(config, now.date(), Ledger(Path(config["state_dir"]) / "ledger.jsonl"))
        print("Lesson {} of cycle {}\n{}\n\n{}".format(number, cycle, Path(job["video"]).name, job["caption"]))
        return 0
    with open(Path(config["state_dir"]) / "lock", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 0
        outcome = run(config, now)
        if outcome != "nothing due":
            print(now.isoformat(timespec="seconds"), outcome, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
