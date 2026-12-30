"""Contract for the no-account public calendar and the dated reader."""
import importlib
import json
import re
import sys
import unittest
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'app'))
sys.path.insert(0, str(ROOT))
build = importlib.import_module('build')
edition = importlib.import_module('edition')
from daily.schedule import HOLIDAY_LESSONS, holiday_lesson


class PublicReader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build()
        cls.page = (ROOT / 'app/index.html').read_text(encoding='utf-8')
        cls.cards = edition.days()

    def test_dates_exist_for_every_subscribed_lesson(self):
        plan = re.search(r'^const plan=(.*);$', self.page, re.M)
        if not plan:
            self.fail('The reader needs the complete public delivery calendar')
        rows = json.loads(plan[1])
        start, last = date(2026, 12, 23), date(2028, 12, 31)
        self.assertEqual(len(rows), (last - start).days + 1)
        self.assertEqual(rows[:374], [[c['date'], c['n'] - 1] for c in self.cards])
        self.assertIn('max="2028-12-31"', self.page)
        for offset, (iso, index) in enumerate(rows):
            d = start + timedelta(days=offset)
            self.assertEqual(iso, d.isoformat())
            self.assertIn(index, range(len(self.cards)))
            if holiday_lesson(d):
                self.assertEqual(index + 1, holiday_lesson(d))
            else:
                self.assertNotIn(index + 1, HOLIDAY_LESSONS)
        self.assertEqual(dict(rows)['2028-01-02'], 0)
        self.assertIn('2028-02-29', dict(rows))
        self.assertEqual(set(Counter(i for _, i in rows)), set(range(374)))

    def test_no_assumed_address_in_public_lessons(self):
        archive = json.loads((ROOT / 'lessons/lessons.json').read_text(encoding='utf-8'))
        for group in (archive, self.cards):
            hits = [row.get('n', row.get('lesson')) for row in group
                    if re.search(r'near home|closer to home|back home|way home|Home on Oʻahu', str(row), re.I)]
            self.assertEqual(hits, [], 'The public reader cannot assume where its readers live')


if __name__ == '__main__':
    unittest.main()
