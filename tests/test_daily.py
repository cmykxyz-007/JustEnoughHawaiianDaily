import json
import sys
import tempfile
import unittest
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "daily"))
import schedule  # noqa: E402
import send_today  # noqa: E402

HST = ZoneInfo("Pacific/Honolulu")
FAKE = '''import json,sys,pathlib
job=json.load(sys.stdin);home=pathlib.Path(sys.argv[1]);log=home/"calls.jsonl"
with log.open("a") as f:f.write(json.dumps(job)+"\\n")
plan=json.loads((home/"plan.json").read_text());step=plan.pop(0) if plan else {"state":"delivered"}
(home/"plan.json").write_text(json.dumps(plan))
if step.get("crash"):sys.exit(3)
if job["action"]=="send" and step["state"] not in ("failed","unlinked"):step.setdefault("id","ID%04d"%len(log.read_text().splitlines()))
print("noise the parser must ignore");print(json.dumps(step))
'''


def simulate(start, days, skip=()):
    sent, out = [], []
    for i in range(days):
        day = start + timedelta(days=i)
        if day in skip:
            continue
        lesson, cycle = schedule.next_lesson(day, sent)
        sent.append((lesson, cycle))
        out.append((day, lesson, cycle))
    return out


class Schedule(unittest.TestCase):
    def test_first_cycle_is_lessons_1_to_374_in_order(self):
        run = simulate(date(2026, 12, 23), 374)
        self.assertEqual([n for _, n, _ in run], list(range(1, 375)))
        self.assertEqual(run[-1][0], date(2027, 12, 31))
        self.assertEqual({c for _, _, c in run}, {1})

    def test_cycle_restarts_without_a_gap(self):
        run = simulate(date(2026, 12, 23), 374 + 3)[374:]
        self.assertEqual(run, [(date(2028, 1, 1), 10, 1), (date(2028, 1, 2), 1, 2), (date(2028, 1, 3), 2, 2)])

    def test_every_ordinary_lesson_goes_out_once_per_cycle_for_ten_years(self):
        run = simulate(date(2026, 12, 23), 3653)
        for cycle in range(1, run[-1][2]):
            counts = Counter(n for _, n, c in run if c == cycle and n not in schedule.HOLIDAY_LESSONS)
            self.assertEqual(counts, Counter(schedule.ORDINARY), cycle)

    def test_holiday_lessons_only_on_their_day(self):
        days = {}
        for day, n, _ in simulate(date(2026, 12, 23), 3653):
            if n in schedule.HOLIDAY_LESSONS:
                days.setdefault(n, []).append(day)
        self.assertEqual(set(days), set(schedule.HOLIDAY_LESSONS))
        for n in (3, 368):
            self.assertTrue(all((d.month, d.day) == (12, 25) for d in days[n]))
        self.assertTrue(all((d.month, d.day) == (1, 1) for d in days[10]))
        self.assertTrue(all(d.month == 5 and d.weekday() == 6 and 8 <= d.day <= 14 for d in days[138]))
        self.assertTrue(all(d.month == 11 and d.weekday() == 3 and 22 <= d.day <= 28 for d in days[338]))

    def test_late_start_and_missed_days_drop_nothing(self):
        missed = {date(2027, 1, 5), date(2027, 1, 6), date(2027, 8, 20)}
        run = simulate(date(2026, 12, 26), 420, missed)
        first = [n for _, n, c in run if c == 1 and n not in schedule.HOLIDAY_LESSONS]
        self.assertEqual(first, list(schedule.ORDINARY))


class Sender(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        (self.home / "fake.py").write_text(FAKE)
        (self.home / "alerts.py").write_text('import sys,pathlib\nwith (pathlib.Path(sys.argv[1])/"alerts.txt").open("a") as f:f.write(sys.argv[2]+"\\n")\n')
        (self.home / "manifest.json").write_text(json.dumps({str(n): {"sha256": "%064x" % n, "seconds": 14.0} for n in range(1, 375)}))
        self.plan()
        self.config = dict(timezone="Pacific/Honolulu", send_at="08:00", give_up_at="20:00", own_number="15550001111",
                           send_to="15550002222@s.whatsapp.net", auth_dir=str(self.home / "login"), videos_dir=str(self.home),
                           state_dir=str(self.home), first_message="Aloha! An introduction.",
                           transport=[sys.executable, str(self.home / "fake.py"), str(self.home)],
                           alert=[sys.executable, str(self.home / "alerts.py"), str(self.home)])

    def plan(self, *steps):
        (self.home / "plan.json").write_text(json.dumps(list(steps)))

    def at(self, hour, minute=0, day=23, month=12, year=2026):
        return send_today.run(self.config, datetime(year, month, day, hour, minute, tzinfo=HST))

    def lines(self, name):
        path = self.home / name
        return path.read_text().splitlines() if path.exists() else []

    def sends(self):
        return [j for j in map(json.loads, self.lines("calls.jsonl")) if j["action"] == "send"]

    def test_waits_for_the_time_then_sends_once(self):
        self.assertEqual(self.at(7, 59), "nothing due")
        self.assertEqual(self.at(8), "delivered")
        for hour in (8, 9, 12, 19, 23):
            self.assertEqual(self.at(hour, 10), "nothing due")
        self.assertEqual(len(self.sends()), 1)
        job = self.sends()[0]
        self.assertTrue(job["video"].endswith("/lesson-001.mp4"))
        self.assertEqual(job["send_to"], "15550002222@s.whatsapp.net")
        self.assertEqual(self.lines("alerts.txt"), [])

    def test_introduction_is_sent_once(self):
        self.at(8)
        self.at(8, day=24)
        first, second = (j["caption"] for j in self.sends())
        self.assertTrue(first.startswith("Aloha! An introduction.\n\n*Keoneʻula Boulevard*"))
        self.assertTrue(second.startswith("*Oneʻula Beach Park*"))

    def test_nothing_goes_out_late_at_night(self):
        self.assertEqual(self.at(20), "nothing due")
        self.assertEqual(self.sends(), [])
        self.at(8, day=24)
        self.assertTrue(self.sends()[0]["video"].endswith("/lesson-001.mp4"))

    def test_network_failure_retries_the_same_lesson_and_alerts_once(self):
        self.plan(*[{"state": "failed", "why": "Could not connect."}] * 5)
        for minute in (0, 10, 20, 30, 40):
            self.assertEqual(self.at(8, minute), "failed")
        self.assertEqual(self.at(8, 50), "delivered")
        self.assertEqual({j["video"][-14:] for j in self.sends()}, {"lesson-001.mp4"})
        self.assertEqual(len(self.lines("alerts.txt")), 1)
        self.at(8, day=24)
        self.assertTrue(self.sends()[-1]["video"].endswith("/lesson-002.mp4"))

    def test_introduction_survives_a_failed_first_try(self):
        self.plan({"state": "failed", "why": "Could not connect."})
        self.at(8)
        self.at(8, 10)
        self.assertEqual(len(self.sends()), 2)
        self.assertTrue(all(j["caption"].startswith("Aloha! An introduction.") for j in self.sends()))

    def test_a_whole_day_offline_moves_the_lesson_to_the_next_day(self):
        self.plan(*[{"state": "failed", "why": "Could not connect."}] * 12)
        for hour in range(8, 20):
            self.assertEqual(self.at(hour), "failed")
        self.assertEqual(self.at(8, day=24), "delivered")
        self.assertTrue(self.sends()[-1]["video"].endswith("/lesson-001.mp4"))
        self.assertTrue(self.sends()[-1]["caption"].startswith("Aloha! An introduction."))
        self.assertEqual(len(self.lines("alerts.txt")), 1)

    def test_a_delivery_check_never_causes_a_second_send(self):
        self.plan({"state": "accepted"}, *[{"state": "waiting"}] * 30)
        for hour in range(8, 24):
            self.at(hour)
        self.assertEqual(len(self.sends()), 1)

    def test_crash_or_uncertain_send_is_never_repeated(self):
        self.plan({"crash": True})
        self.assertEqual(self.at(8), "unconfirmed")
        self.at(8, 10)
        self.assertEqual(len(self.sends()), 1)
        self.assertIn("won't send it twice", self.lines("alerts.txt")[0])
        self.at(8, day=24)
        self.assertTrue(self.sends()[-1]["video"].endswith("/lesson-002.mp4"))

    def test_power_cut_between_note_and_send_is_never_repeated(self):
        send_today.Ledger(self.home / "ledger.jsonl").add(state="sending", at="2026-12-23T08:00:00-10:00", day="2026-12-23", lesson=1, cycle=1)
        self.assertEqual(self.at(8, 10), "nothing due")
        self.assertEqual(self.sends(), [])

    def test_unlinked_says_how_to_fix_it(self):
        self.plan(*[{"state": "unlinked", "why": "WhatsApp unlinked this device."}] * 3)
        for minute in (0, 10, 20):
            self.at(8, minute)
        self.assertIn("Link WhatsApp again", self.lines("alerts.txt")[0])

    def test_phone_that_was_off_is_checked_until_delivered(self):
        self.plan({"state": "accepted"}, {"state": "waiting"}, {"state": "delivered"})
        self.assertEqual(self.at(8), "accepted")
        self.assertEqual(self.at(8, 10), "nothing due")
        self.assertEqual(self.at(8, 40), "waiting")
        self.assertEqual(self.at(9, 10), "delivered")
        self.assertEqual(self.at(9, 50), "nothing due")
        self.assertEqual(len(self.sends()), 1)

    def test_phone_off_for_a_day_alerts_once_and_lessons_continue(self):
        self.plan({"state": "accepted"}, *[{"state": "waiting"}] * 3)
        self.at(8)
        for hour in (10, 14, 18):
            self.at(hour)
        self.plan({"state": "accepted"})
        self.assertEqual(self.at(8, day=24), "accepted")
        self.assertEqual(len(self.sends()), 2)

    def test_a_simulated_year_and_restart(self):
        moment = datetime(2026, 12, 23, 8, tzinfo=HST)
        for _ in range(376):
            send_today.run(self.config, moment)
            moment += timedelta(days=1)
        order = [int(j["video"][-7:-4]) for j in self.sends()]
        self.assertEqual(order, [*range(1, 375), 10, 1])
        self.assertEqual(sum(j["caption"].startswith("Aloha! An introduction.") for j in self.sends()), 1)


class Lessons(unittest.TestCase):
    def test_every_caption_is_complete_and_short_enough(self):
        lessons = json.loads((ROOT / "lessons" / "lessons.json").read_text(encoding="utf-8"))
        self.assertEqual([row["lesson"] for row in lessons], list(range(1, 375)))
        for row in lessons:
            text = send_today.caption(row, "x" * 600)
            self.assertLess(len(text), 1000)
            self.assertEqual(text.count("*"), 4, row["lesson"])


if __name__ == "__main__":
    unittest.main()
