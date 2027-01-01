import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
APP = ROOT / "app"
HTML = (APP / "index.html").read_text(encoding="utf-8")
EXTRA = (APP / "dictionary-extra.js").read_text(encoding="utf-8")
SW = (APP / "sw.js").read_text(encoding="utf-8")


class Batch2631RegressionTests(unittest.TestCase):
    def test_rating_buttons_have_explicit_two_column_layout(self):
        # The regression was caused by competing .actions display rules.
        self.assertRegex(
            HTML,
            r"#cardRatings\.actions\s*\{[^}]*display\s*:\s*grid[^}]*grid-template-columns\s*:\s*repeat\(2,\s*minmax\(0,\s*1fr\)\)",
        )

    def test_rating_buttons_are_not_forced_to_overflow(self):
        matches = re.findall(r"#cardRatings \.btn\s*\{([^}]*)\}", HTML)
        self.assertTrue(matches)
        rules = next(rule for rule in matches if "width:100%" in rule)
        self.assertIn("min-width:0", rules)
        self.assertIn("width:100%", rules)
        self.assertIn("overflow-wrap:anywhere", rules)

    def test_card_text_can_wrap_long_words_and_translations(self):
        self.assertRegex(HTML, r"#flash \.word,[\s\S]*?overflow-wrap\s*:\s*anywhere")

    def test_service_worker_cache_was_bumped(self):
        self.assertIn("wordup-pwa-batch26-31-", SW)

    def test_active_dictionary_has_required_fields_and_no_exact_duplicates(self):
        core_start = HTML.index("const CORE_WORDS = [") + len("const CORE_WORDS = ")
        core, _ = json.JSONDecoder().raw_decode(HTML[core_start:])
        extra_start = EXTRA.index("=") + 1
        extra, _ = json.JSONDecoder().raw_decode(EXTRA[extra_start:].strip().rstrip(";"))
        seen = set()
        for item in core + extra:
            for field in ("word", "translation", "example", "exampleRu", "pos", "level"):
                self.assertTrue(item.get(field), (field, item.get("word")))
            key = (re.sub(r"\s+", " ", item["word"].strip().casefold().replace("’", "'")),
                   re.sub(r"\s+", " ", item["pos"].strip().casefold()))
            self.assertNotIn(key, seen, key)
            seen.add(key)


if __name__ == "__main__":
    unittest.main()
