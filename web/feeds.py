"""Read-only iCalendar feeds. No addresses, accounts, alarms or send jobs."""
from datetime import date, timedelta
from itertools import groupby

BASE = 'https://cmykxyz-007.github.io/JustEnoughHawaiianDaily/'
# Edition stamp, not the build clock. Keep UIDs stable; bump on content revisions.
STAMP = '20261230T042144Z'
SEQUENCE = 0
WEEKDAYS = ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')


def escape(text):
    return (text.replace('\\', '\\\\').replace('\r\n', '\n').replace('\r', '\n')
            .replace('\n', '\\n').replace(';', '\\;').replace(',', '\\,'))


def fold(line):
    """Wrap after at most 75 UTF-8 octets, including the continuation space."""
    parts, buf, used = [], [], 0
    for ch in line:
        size = len(ch.encode('utf-8'))
        if used + size > 75:
            parts.append(''.join(buf))
            buf, used = [' '], 1
        buf.append(ch)
        used += size
    return '\r\n'.join([*parts, ''.join(buf)])


def monday(row):
    day = row[0]
    return day - timedelta(days=day.weekday())


def entries(kind, plan, lessons):
    rows = ((date.fromisoformat(iso), lessons[i]) for iso, i in plan)
    if kind == 'weekly':
        for start, days in groupby(rows, key=monday):
            week = list(days)
            first = week[0][0].isoformat()
            notes = [f"{WEEKDAYS[d.weekday()]} · {card['name']}\n{card['haw']} — {card['en']}\n{BASE}#{d.isoformat()}"
                     for d, card in week]
            yield start, 'Hawaiian · A week on Oʻahu', '\n\n'.join(notes), BASE + '#' + first
    elif kind == 'daily':
        for day, card in rows:
            link = BASE + '#' + day.isoformat()
            notes = [f"{card['name']} · {card['key']}\n{card['line']}",
                     f"{card['haw']} — {card['en']}",
                     f"{card['bridge']}\n{card['next_haw']} — {card['next_en']}",
                     'Illustration and sources:\n' + link]
            yield day, 'Hawaiian · ' + card['haw'], '\n\n'.join(notes), link
    else:
        raise ValueError('Unknown pace')


def calendar_bytes(kind, plan, lessons, license_text):
    title = 'Just Enough Hawaiian · ' + kind.capitalize()
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//cmykxyz-007//Just Enough Hawaiian//EN',
             'CALSCALE:GREGORIAN', 'NAME:' + title, 'X-WR-CALNAME:' + title,
             'X-LESSON-LICENSE:' + escape(license_text.strip())]
    for day, summary, body, url in entries(kind, plan, lessons):
        iso = day.strftime('%Y%m%d')
        lines.extend(['BEGIN:VEVENT', 'UID:aloha-' + kind + '-' + iso + '@cmykxyz-007.github.io',
                      'DTSTAMP:' + STAMP, 'SEQUENCE:' + str(SEQUENCE),
                      'DTSTART;VALUE=DATE:' + iso,
                      'DTEND;VALUE=DATE:' + (day + timedelta(days=1)).strftime('%Y%m%d'),
                      'TRANSP:TRANSPARENT', 'SUMMARY:' + escape(summary),
                      'DESCRIPTION:' + escape(body), 'URL:' + url, 'END:VEVENT'])
    lines.append('END:VCALENDAR')
    return (''.join(fold(line) + '\r\n' for line in lines)).encode('utf-8')
