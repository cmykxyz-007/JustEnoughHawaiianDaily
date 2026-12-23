import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
import build  # noqa: E402
import edition  # noqa: E402


class App(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lessons, cls.clips = build.build()
        cls.page = (ROOT / "app" / "index.html").read_text(encoding="utf-8")

    def value(self, name):
        return json.loads(re.search(r"^const " + name + r"=(.*);$", self.page, re.M)[1])

    def test_every_lesson_is_in_the_page(self):
        cards = self.value("cards")
        self.assertEqual((self.lessons, len(cards), len(self.value("pictures"))), (374, 374, 374))
        self.assertEqual((cards[0]["name"], cards[0]["haw"]), ("Keoneʻula Boulevard", "Aloha kāua"))

    def test_lesson_text_matches_the_app(self):
        published = json.loads((ROOT / "lessons" / "lessons.json").read_text(encoding="utf-8"))
        for row, card in zip(published, edition.days()):
            self.assertEqual((row["place"], row["place_note"], row["phrase"], row["phrase_meaning"], row["follow_up"], row["follow_up_meaning"]),
                             (card["name"], card["line"], card["haw"], card["en"], card["next_haw"], card["next_en"]))

    def test_every_source_has_a_link(self):
        sources = self.value("sources")
        for card in self.value("cards"):
            for ref in [*card["refs"], *card["lang_refs"]]:
                self.assertTrue(sources[str(ref)]["url"].startswith("http"), ref)
                self.assertTrue(sources[str(ref)]["label"], ref)

    def test_no_empty_slots(self):
        self.assertNotIn("@@", self.page)


if __name__ == "__main__":
    unittest.main()
