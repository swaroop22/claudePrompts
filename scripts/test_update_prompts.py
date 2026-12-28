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

    def test_every_platform_gets_a_place(self):
        general = [candidate(f"Meal planner number {i}", BODY + f"Version {i}", category=f"c{i}") for i in range(30)]
        others = [candidate(f"{name} planner number {i}", BODY + f"{name} {i}", platform=name)
                  for name in ("Muse", "Gemini", "Perplexity") for i in range(9)]
        platforms = [p["platform"] for p in u.choose(general + others, [], set(), 10, 1)[0]]
        self.assertEqual([platforms.count(name) for name in ("General", "Muse", "Gemini", "Perplexity")], [4, 2, 2, 2])

    def test_platform(self):
        self.assertEqual(u.pick_platform("Use Gemini for this"), "Gemini")
        self.assertEqual(u.pick_platform("Works in ChatGPT and Claude"), "General")
        self.assertEqual(u.pick_platform("Find your muse"), "General")


class Parsing(unittest.TestCase):
    def test_section_prompt_keeps_headings_inside_the_fence(self):
        text = "# Title\n\n## Prompt\n\n```text\n## Role\nHelp me\n```\n\n## Notes\nNo"
        self.assertEqual(list(u.section_prompt(text, "")), [("Title", "## Role\nHelp me\n")])
        self.assertEqual(list(u.section_prompt("# Title\n## Prompt\n> Help\n> me\n## Notes\nNo", "")), [("Title", "Help\nme\n")])

    def test_whole_file(self):
        self.assertEqual(list(u.whole_file("Help me.\n# Rules", "prompts/chief-of-staff.md")), [("Chief of staff", "Help me.\n# Rules")])
        self.assertEqual(list(u.whole_file("# Title\nHelp me", "a.md")), [("Title", "\nHelp me")])

    def test_labelled_prompts(self):
        text = "**C-D2. Statistics**\n\n```text\nOne\n```\n\n**Prompt: Second one**\n\n```\nTwo\n```\n"
        self.assertEqual(list(u.labelled_prompts(text, "")), [("Statistics", "One\n"), ("Second one", "Two\n")])

    def test_numbered_prompts(self):
        text = "# Prompts\n\n## 1. Hook writer (5 options)\n\n```\nOne\n```\n\n## 2. Shot to AI video prompt\n\n```\nTwo\n```\n"
        self.assertEqual(list(u.numbered_prompts(text, "")), [("YouTube hook writer", "One\n"), ("Shot to AI video prompt", "Two\n")])
        self.assertEqual(u.pick_category("Script engine", "You are a YouTube strategist"), "YouTube")

    def test_original_templates_only(self):
        body = "# Title\n## Prompt\n```\nHelp\n```\n"
        self.assertEqual(len(list(u.original_templates('---\nsource: "Custom - Original"\n---\n' + body, ""))), 1)
        self.assertEqual(list(u.original_templates('---\nsource: "Someone Else"\n---\n' + body, "")), [])

    def test_muse_starters_skips_ones_that_need_files(self):
        item = {"title": "Planner", "purpose": "Plan.", "first_task": "Plan today.", "output": "A plan.",
                "onboarding": ["Ask."], "acceptance": ["a", "Check."], "tone": "Calm."}
        broken = {**item, "onboarding": ["Fill in INPUTS.json"]}
        found = list(u.muse_starters(u.json.dumps([item, broken]), ""))
        self.assertEqual(len(found), 1)
        self.assertIn("- Ask.\n- Check.", found[0][1])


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
