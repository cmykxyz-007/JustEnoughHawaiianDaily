"""Public delivery dates. Reuse the sender's holiday rules, never its contacts or history."""
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from daily.schedule import next_lesson

# Extend at publication time. A subscription is a static document, not a background job.
UNTIL = date(2028, 12, 31)


def delivery_plan(lessons):
    """Map ISO date to zero-based source card. Repeats never duplicate artwork."""
    start = date.fromisoformat(lessons[0]['date'])
    history = []
    rows = []
    for offset in range((UNTIL - start).days + 1):
        day = start + timedelta(days=offset)
        number, cycle = next_lesson(day, history)
        history.append((number, cycle))
        rows.append([day.isoformat(), number - 1])
    original = [[card['date'], card['n'] - 1] for card in lessons]
    if rows[:len(original)] != original:
        raise ValueError('The delivery calendar disagrees with the published lesson dates')
    return rows
