"""Build only the five public GitHub Pages files. No network, accounts or credentials.

    python3 web/publish.py build/site   # use a new directory
"""
import argparse
from base64 import b64encode
from hashlib import sha256
from html import escape
from importlib import import_module
from pathlib import Path
import re
import shutil
import sys

WEB = Path(__file__).resolve().parent
ROOT = WEB.parent
sys.path.insert(0, str(ROOT / 'app'))
sys.path.insert(0, str(ROOT))
from web.feeds import BASE, calendar_bytes

reader = import_module('build')
calendar = import_module('lesson_calendar')
edition = import_module('edition')


def read(name):
    return (WEB / name).read_text(encoding='utf-8')


def slot(page, marker, replacement):
    if page.count(marker) != 1:
        raise ValueError('Expected exactly one insertion point: ' + marker)
    return page.replace(marker, replacement)


def landing(card, license_text):
    script = read('subscribe.js').replace('@@BASE@@', BASE)
    digest = b64encode(sha256(script.encode()).digest()).decode()
    policy = ("default-src 'none'; style-src 'unsafe-inline'; img-src data:; "
              f"script-src 'sha256-{digest}'; base-uri 'none'; form-action 'none'")
    fields = dict(STYLE=read('subscribe.css'), SCRIPT=script, MARK=reader.MARK,
                  POLICY=policy, BASE=BASE, CAL=BASE.replace('https:', 'webcal:') + 'subscribe/',
                  ART=reader.art.draw(card), PLACE=escape(card['name']), MEANING=escape(card['key']),
                  NOTE=escape(card['line']), HAW=escape(card['haw']), EN=escape(card['en']),
                  DATE=card['date'], END=calendar.UNTIL.strftime('%Y/%m/%d'), LICENSE=license_text.strip())
    return re.sub(r'@@([A-Z_]+)@@', lambda m: fields[m[1]], read('subscribe.html'))


def website(page):
    tags = f'''<meta property="og:type" content="website">
<meta property="og:title" content="Just Enough Hawaiian">
<meta property="og:description" content="Read a postcard from Oʻahu or get free lessons in your calendar, daily or weekly.">
<meta property="og:url" content="{BASE}">
<meta property="og:image" content="{BASE}preview.jpg">
<meta name="twitter:card" content="summary_large_image">
'''
    page = slot(page, '<title>', tags + '<title>')
    no_js = ('<noscript><main class="wrap"><h1>Just Enough Hawaiian</h1>'
             '<p>For the interactive reader, enable JavaScript. You can also '
             '<a href="subscribe/">subscribe free by calendar</a> or '
             '<a href="https://github.com/cmykxyz-007/JustEnoughHawaiianDaily/blob/main/lessons/LESSONS.md">'
             'read the lessons on GitHub</a>.</p></main></noscript>')
    page = slot(page, '<template id="reader">', no_js + '<template id="reader">')
    action = ('<a id="subscribe" href="subscribe/" '
              'aria-label="Subscribe free to daily or weekly calendar lessons">Subscribe free</a>')
    page = slot(page, '<div id="tools">', action + '<div id="tools">')
    page = slot(page, '</style>', '\n' + read('reader-web.css') + '</style>')
    return page


def publish(site):
    if reader.RECORDINGS.exists() or reader.RECORDINGS.is_symlink():
        raise ValueError('Build the public site from a checkout without recordings')
    entry = ROOT / 'app/index.html'
    if entry.is_symlink():
        raise ValueError('Reader output cannot be a link')
    lessons = edition.days()
    plan = calendar.delivery_plan(lessons)
    license_text = (ROOT / 'LICENSE').read_text(encoding='utf-8')
    if reader.build() != (len(lessons), 0):
        raise ValueError('Not the public reading edition')
    page = entry.read_text(encoding='utf-8')
    if 'const audioClips={};' not in page:
        raise ValueError('Unexpected audio payload')
    site.mkdir(parents=True, exist_ok=False)
    signup = site / 'subscribe'
    signup.mkdir()
    shutil.copyfile(ROOT / 'docs/preview.jpg', site / 'preview.jpg')
    (site / 'index.html').write_bytes(website(page).encode('utf-8'))
    (signup / 'index.html').write_bytes(landing(lessons[0], license_text).encode('utf-8'))
    for kind in ['daily', 'weekly']:
        data = calendar_bytes(kind, plan, lessons, license_text)
        (signup / f'{kind}.ics').write_bytes(data)
        print(kind, data.count(b'BEGIN:VEVENT'), 'entries')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, help='new, empty output path')
    publish(parser.parse_args().destination)
