# Just Enough Hawaiian, Daily

Learn a name from an Oʻahu sign, mostly around ʻEwa Beach, and a phrase you can use. There are 374 lessons. The cycle repeats, with holiday lessons on their own dates.

**[Read today’s lesson](https://cmykxyz-007.github.io/JustEnoughHawaiianDaily/)** · **[Subscribe free](https://cmykxyz-007.github.io/JustEnoughHawaiianDaily/subscribe/)** · [Browse all 374](lessons/LESSONS.md)

![The first lesson: a Keoneula Blvd street sign by the sea, what the name means, and how to say Aloha kāua](docs/preview.jpg)

## Get lessons in your calendar

Choose **Daily** for a place, a phrase and a follow-up each day, or **Weekly** for one Monday collection with links to the week’s postcards. Confirm the subscription in your calendar. Open a dated link to see that lesson, even if you’re in a different time zone. The reader’s Today button follows Hawaiʻi time.

Calendar apps that accept a public URL can use the [daily feed](https://cmykxyz-007.github.io/JustEnoughHawaiianDaily/subscribe/daily.ics) or [weekly feed](https://cmykxyz-007.github.io/JustEnoughHawaiianDaily/subscribe/weekly.ics). Subscribe by URL rather than importing individual events. The entries don’t block time, and alerts are up to you. Remove the subscribed calendar to stop. No email signup, tracking pixels, or public list of readers. GitHub Pages hosts the files; your calendar provider can see your subscription.

This edition is dated through 2028/12/31. See the instructions for [Apple Calendar](https://support.apple.com/guide/iphone/use-multiple-calendars-iph3d1110d4/ios), [Google Calendar](https://support.google.com/calendar/answer/37100?hl=en) and [Outlook](https://support.microsoft.com/en-us/office/import-or-subscribe-to-a-calendar-in-outlook-com-or-outlook-on-the-web-cff1429c-5af6-41ec-a5b4-74f2c278e98c).

## What's here

| Folder | What it does |
|---|---|
| `lessons/` | The lesson text, and the sources for each lesson |
| `daily/` | Sends one lesson a day over WhatsApp |
| `app/` | A one-page reading app with a sign finder |
| `web/` | Builds the public reader, subscription page and both read-only calendars |
| `cards/` | Draws the lesson cards and turns them into short videos |
| `tests/` | Checks for the schedule, the sender and the app |

## Build the public website

Use Python 3.9 or later in a clean checkout, with no `recordings/` directory. The published files contain only text, illustrations and links to the original recordings. No scheduler or database is needed.

```sh
python3 -B -m unittest discover -s tests
node --test tests/calendar.test.cjs
python3 -B web/publish.py build/site
```

Use a fresh output directory for each build. GitHub Pages publishes the same five files under `JustEnoughHawaiianDaily/`. The public hostname is set in `web/feeds.py`; change that address and the documentation if you fork. To extend the edition, advance `UNTIL` in `app/lesson_calendar.py`, extend the calendar tests and check the holiday dates. Keep the event IDs stable; update `STAMP` and `SEQUENCE` if an existing event changes.

## Optional: send a lesson every day over WhatsApp

You need a computer that stays on, Python 3.9 or later, Node 20 or later, and one video per lesson.

1. Install the WhatsApp library: `cd daily/whatsapp && npm ci --ignore-scripts`
2. Copy `daily/config.example.json` somewhere private, outside this repo, and fill it in.
3. Link your number: `node daily/whatsapp/link.mjs /private/config.json`, then open http://127.0.0.1:8799 and scan the code.
4. See what would go out today: `python3 daily/send_today.py /private/config.json --preview`
5. Run `python3 daily/send_today.py /private/config.json` every 10 minutes from launchd, cron or systemd.

The script decides for itself whether anything is due:

- It sends one lesson a day, after the time you set, in the time zone you set.
- If the internet is down it keeps trying that day. If the whole day is lost, the same lesson goes out the next day.
- If it can't tell whether a message went out, it doesn't send it again. It alerts you instead.
- Holiday lessons wait for their own day, so nobody gets "Merry Christmas" in January.

The videos folder needs `lesson-001.mp4` to `lesson-374.mp4`, a matching small `.jpg` for each, and a `manifest.json` with each video's `sha256` and `seconds`.

**Before you link a number:** WhatsApp has no official way to automate a personal account. This uses [Baileys](https://github.com/WhiskeySockets/Baileys), an unofficial library, and WhatsApp can restrict accounts that use one. Send only to people who want the lessons. Anyone who can read the login folder can use your WhatsApp, so keep it private. You can unlink it at any time from Linked Devices on your phone.

## Run the reading app yourself

```
python3 app/build.py
```

Then open `app/index.html`. It works offline and needs no account.

## What's not here

The recordings and finished videos aren't included. In the finished videos, the Hawaiian phrases are real speakers. A computer voice reads the English, and the place names nobody has recorded. The recordings come from Hawaiʻi Volcanoes National Park (NPS), Naea Stevens on [Omniglot](https://www.omniglot.com/language/phrases/hawaiian.php) (© Simon Ager), and the Honolulu Authority for Rapid Transportation, and they aren't cleared for republishing. The app links to the originals. To make your own videos, put recordings you have the right to use in a `recordings/` folder, then run:

```
python3 cards/cards.py full && python3 cards/movies.py full && python3 cards/pack.py
```

That needs Playwright, Pillow, NumPy and ffmpeg. The top of `cards/movies.py` explains how to name the recordings.

## How far to trust it

The notes keep documented meanings apart from traditional stories and word clues, and each lesson lists its sources. A fluent speaker hasn't reviewed them yet. Corrections are welcome.

## License

The code and the lesson text are under the [MIT License](LICENSE). You can use them, change them and share them, as long as you keep the license notice with your copy.

The license doesn't cover the recordings or the pages the lessons link to. Those belong to their owners. The WhatsApp sender also downloads Baileys and its other libraries, which have their own licenses.
