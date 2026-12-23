"""Choose the lesson for a day.

Lessons go out one per day, in order. After lesson 374 the cycle starts again at lesson 1.
Holiday lessons wait for their own day, so nobody gets "Merry Christmas" in January.
"""
from datetime import date, timedelta

LAST = 374


def nth_weekday(year, month, weekday, n):
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


# Two Christmas lessons take turns by year. All the others have one lesson.
HOLIDAYS = (
    ("New Year's Day", lambda y: date(y, 1, 1), (10,)),
    ("Valentine's Day", lambda y: date(y, 2, 14), (54,)),
    ("Prince Kūhiō Day", lambda y: date(y, 3, 26), (94,)),
    ("Lei Day", lambda y: date(y, 5, 1), (130,)),
    ("Mother's Day", lambda y: nth_weekday(y, 5, 6, 2), (138,)),
    ("King Kamehameha I Day", lambda y: date(y, 6, 11), (171,)),
    ("Thanksgiving", lambda y: nth_weekday(y, 11, 3, 4), (338,)),
    ("Christmas", lambda y: date(y, 12, 25), (3, 368)),
)
HOLIDAY_LESSONS = frozenset(n for _, _, lessons in HOLIDAYS for n in lessons)
ORDINARY = tuple(n for n in range(1, LAST + 1) if n not in HOLIDAY_LESSONS)


def holiday_lesson(day):
    for _, on, lessons in HOLIDAYS:
        if on(day.year) == day:
            return lessons[day.year % len(lessons)]
    return None


def next_lesson(day, sent):
    """Return (lesson, cycle) for `day`.

    `sent` is the history, oldest first, as (lesson, cycle) pairs. Only ordinary lessons move the
    cycle forward, so a holiday, a late start or a missed day never drops a lesson.
    """
    last, cycle = 0, 1
    for lesson, in_cycle in sent:
        if lesson not in HOLIDAY_LESSONS:
            last, cycle = lesson, in_cycle
    special = holiday_lesson(day)
    if special:
        return special, cycle
    for lesson in ORDINARY:
        if lesson > last:
            return lesson, cycle
    return ORDINARY[0], cycle + 1
