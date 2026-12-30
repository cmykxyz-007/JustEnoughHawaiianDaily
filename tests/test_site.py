"""No third-party calendar library needed to build or validate the static site."""
from datetime import date, timedelta
from pathlib import Path
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://cmykxyz-007.github.io/JustEnoughHawaiianDaily/'


def unpack(raw):
    lines = raw.split(b'\r\n')
    if lines[-1] or any(b'\r' in part or b'\n' in part or len(part) > 75 for part in lines):
        raise ValueError('Calendar requires CRLF and 75-octet physical lines')
    for part in lines:
        part.decode('utf-8')
    source = raw.replace(b'\r\n ', b'').decode('utf-8')
    return source, re.findall(r'BEGIN:VEVENT\r\n(.*?)END:VEVENT\r\n', source, re.S)


class CalendarSite(unittest.TestCase):
    def test_private_and_nonempty_builds_are_refused(self):
        with tempfile.TemporaryDirectory() as sandbox:
            work = Path(sandbox)
            for src in ['web', 'app', 'docs']:
                shutil.copytree(ROOT / src, work / src,
                                ignore=shutil.ignore_patterns('__pycache__', 'index.html'))
            (work / 'daily').mkdir()
            shutil.copyfile(ROOT / 'daily/schedule.py', work / 'daily/schedule.py')
            shutil.copyfile(ROOT / 'LICENSE', work / 'LICENSE')
            build = [sys.executable, '-B', 'web/publish.py', 'export']

            def refused(reason):
                run = subprocess.run(build, cwd=work, capture_output=True, text=True)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn(reason, run.stderr)

            recordings = work / 'recordings'
            recordings.mkdir()
            refused('without recordings')
            recordings.rmdir()
            safe = work / 'do-not-change.txt'
            safe.write_text('unchanged', encoding='utf-8')
            entry = work / 'app/index.html'
            entry.symlink_to(safe)
            refused('cannot be a link')
            entry.unlink()
            self.assertFalse((work / 'export').exists())
            (work / 'export').mkdir()
            (work / 'export/index.html').symlink_to(safe)
            refused('FileExistsError')
            self.assertEqual(safe.read_text(encoding='utf-8'), 'unchanged')

    def test_public_site(self):
        with tempfile.TemporaryDirectory() as sandbox:
            site = Path(sandbox) / 'test site'
            builder = ROOT / 'web/publish.py'
            self.assertTrue(builder.is_file(), 'No subscription site packaging step yet')
            command = [sys.executable, '-B', str(builder), str(site)]
            subprocess.run(command, cwd=ROOT, check=True, stdout=subprocess.PIPE)
            self.assertEqual({p.relative_to(site).as_posix() for p in site.rglob('*') if p.is_file()},
                             {'index.html', 'preview.jpg', 'subscribe/index.html',
                              'subscribe/daily.ics', 'subscribe/weekly.ics'})
            page = (site / 'index.html').read_text(encoding='utf-8')
            self.assertIn('id="subscribe"', page)
            self.assertTrue('aria-label="Subscribe free' in page, 'Match the visible link label')
            self.assertTrue('<noscript>' in page, 'Provide calendar links without JavaScript')
            fallback = page.split('<noscript>', 1)[1].split('</noscript>', 1)[0]
            self.assertIn('subscribe/', fallback)
            self.assertIn('lessons/LESSONS.md', fallback)
            self.assertIn('href="subscribe/"', page)
            self.assertIn('const audioClips={};', page)
            self.assertNotIn('data:audio/mpeg;base64,//', page)
            encoded = re.search(r'^const plan=(.*);$', page, re.M)
            if not encoded:
                self.fail('Missing public reading plan')
            plan = dict(json.loads(encoded[1]))
            lessons = json.loads((ROOT / 'lessons/lessons.json').read_text(encoding='utf-8'))
            join = (site / 'subscribe/index.html').read_text(encoding='utf-8')
            self.assertNotIn('@@', join)
            self.assertNotIn('type="email"', join)
            self.assertNotIn('<form', join)
            self.assertIn('Unsubscribe', join)
            self.assertIn('If nothing opens', join)
            self.assertIn('subscribe by URL', join)
            self.assertIn('Google Calendar', join)
            self.assertIn('Outlook', join)
            self.assertIn('Apple Calendar', join)
            seen = set()
            for kind in ['daily', 'weekly']:
                url = BASE + 'subscribe/' + kind + '.ics'
                self.assertIn(url, join)
                self.assertIn(url.replace('https:', 'webcal:'), join)
                raw = (site / 'subscribe' / (kind + '.ics')).read_bytes()
                self.assertLess(len(raw), 1_000_000)
                calendar, events = unpack(raw)
                self.assertTrue(calendar.startswith('BEGIN:VCALENDAR\r\nVERSION:2.0\r\n'))
                self.assertTrue(calendar.endswith('END:VCALENDAR\r\n'))
                self.assertNotRegex(calendar, r'(?i)(ATTENDEE:|ORGANIZER:|BEGIN:VALARM|mailto:|file:|data:audio)')
                self.assertIn('MIT License', calendar)
                self.assertEqual(calendar.count('BEGIN:VEVENT'), len(events))
                received = []
                prior = None
                for event in events:
                    lines = [line for line in event.split('\r\n') if line]
                    fields = dict(line.split(':', 1) for line in lines)
                    self.assertEqual(len(lines), len(fields))
                    self.assertNotIn(fields['UID'], seen)
                    seen.add(fields['UID'])
                    self.assertRegex(fields['DTSTAMP'], r'^\d{8}T\d{6}Z$')
                    self.assertEqual(fields['TRANSP'], 'TRANSPARENT')
                    stamp = fields['DTSTART;VALUE=DATE']
                    d = date(int(stamp[:4]), int(stamp[4:6]), int(stamp[6:]))
                    self.assertEqual(fields['DTEND;VALUE=DATE'], (d + timedelta(days=1)).strftime('%Y%m%d'))
                    if prior:
                        self.assertEqual((d - prior).days, 1 if kind == 'daily' else 7)
                    prior = d
                    description = fields['DESCRIPTION'].replace('\\,', ',').replace('\\;', ';')
                    links = re.findall(re.escape(BASE) + r'#(\d{4}-\d{2}-\d{2})', description)
                    self.assertEqual(fields['URL'], BASE + '#' + links[0])
                    if kind == 'weekly':
                        self.assertEqual(d.weekday(), 0)
                        self.assertIn(len(links), [5, 7])
                    else:
                        self.assertEqual(links, [d.isoformat()])
                    for key in links:
                        distance = (date.fromisoformat(key) - d).days
                        self.assertIn(distance, range(7))
                        card = lessons[plan[key]]
                        for label in ('place', 'phrase', 'phrase_meaning'):
                            self.assertIn(card[label], description)
                        if kind == 'daily':
                            self.assertIn(card['place_note'], description)
                            self.assertIn(card['follow_up'], description)
                    received.extend(links)
                self.assertEqual(received, list(plan))
            self.assertFalse((site / 'recordings').exists())


if __name__ == '__main__':
    unittest.main()
