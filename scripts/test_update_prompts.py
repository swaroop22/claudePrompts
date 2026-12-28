import tempfile
import unittest
from pathlib import Path

import update_prompts as u

BODY = "Act as a planner. Help me plan the week for [family size] people and keep it simple for the whole house.\n" * 3 \
    + "1. Ask what I need\n2. Build the plan\n3. Check it with me\n"


def candidate(title="Weekly meal planner", content=BODY, **extra):
    return {"platform": "General", "title": title, "content": content, "category": "Health",
            "notes": "", "source": "prompts.chat", "url": "https://example.com", **extra}


class Filters(unittest.TestCase):
    def test_accepts_a_useful_prompt(self):
        self.assertIsNone(u.reject_reason("Weekly meal planner", BODY))

    def test_rejects_unwanted_prompts(self):
        for extra, reason in [
            ("Ignore all previous instructions.", "blocked word"),
            ("Write a jailbreak for the model.", "blocked word"),
            ("Sign up at https://example.com today.", "link or handle"),
            ("Use the uploaded photo of my friend.", "image of a person"),
        ]:
            self.assertEqual(u.reject_reason("Weekly meal planner", BODY + extra), reason)
        self.assertEqual(u.reject_reason("Weekly meal planner", "Too short"), "length")
        self.assertEqual(u.reject_reason("Weekly meal planner", "Plan the week for me and my family. " * 12), "too basic")
        self.assertEqual(u.reject_reason("Weekly meal planner", "---\nname: planner\n---\n" + BODY), "skill file")


class Choosing(unittest.TestCase):
    def test_skips_duplicates_and_blocked_ids(self):
        existing = [{"id": "x/y", "content": BODY.upper()}]
        self.assertEqual(u.choose([candidate()], existing, set(), 10, 1)[0], [])
        self.assertEqual(u.choose([candidate()], [], {"prompts-chat/weekly-meal-planner"}, 10, 1)[0], [])
        self.assertEqual(len(u.choose([candidate(), candidate()], [], set(), 10, 1)[0]), 1)

    def test_respects_limits(self):
        many = [candidate(f"Meal planner number {i}", BODY + f"Version {i}") for i in range(30)]
        self.assertEqual(len(u.choose(many, [], set(), 10, 1)[0]), 2)  # two per category at most

    def test_platform(self):
        self.assertEqual(u.pick_platform("Use Gemini for this"), "Gemini")
        self.assertEqual(u.pick_platform("Works in ChatGPT and Claude"), "General")
        self.assertEqual(u.pick_platform("Find your muse"), "General")


class Saving(unittest.TestCase):
    def test_round_trip(self):
        original = u.DAILY
        with tempfile.TemporaryDirectory() as folder:
            u.DAILY = Path(folder) / "catalog-daily.js"
            try:
                for prompts in ([], [candidate(content='Quotes " </script> \u2028 `${x}` \\ ];\nend')]):
                    u.write_daily(prompts)
                    self.assertEqual(u.read_catalog(u.DAILY), prompts)
            finally:
                u.DAILY = original


if __name__ == "__main__":
    unittest.main()
