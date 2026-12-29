import tempfile
import unittest
from pathlib import Path

import index

FILES = {
    "README.md": "See [core](rules/core.md), [site](https://example.com) and [top](#top). CWE-79 is not a rule.\n",
    "SKILL.md": "Read [core](rules/core.md) first.\n",
    "METHOD.md": "Apply OP-1.\n\n```\nAUTH-99 and [x](nowhere.md) in a code block\n```\n",
    "rules/core.md": "# Core: principles (OP)\n\nApplies when: always.\nSkip when: never.\n\n- OP-1 Be careful.\n",
    "rules/auth.md": (
        "# Authentication (AUTH) [C]\n\nApplies when: there is login.\n"
        "Look for: `a|b`.\nSkip when: no login.\n\n- AUTH-1 Hash passwords (see OP-1).\n"
    ),
    "rules/api.md": (
        "# API (API) [H]\n\nApplies when: there is an API.\nLook for: routes.\n"
        "Skip when: no network.\n\n- API-1 Limit size. See [auth](auth.md#top).\n"
    ),
    "checks/tests.md": "Test AUTH-1.\n",
}

TABLE_ROWS = """\
|---|---|---|---|---|---|---|
| [`core.md`](rules/core.md) | Core: principles | OP | - | always. | - | never. |
| [`auth.md`](rules/auth.md) | Authentication | AUTH | C | there is login. | `a\\|b`. | no login. |
| [`api.md`](rules/api.md) | API | API | H | there is an API. | routes. | no network. |
"""


class IndexTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name, text in FILES.items():
            path = self.root / name
            path.parent.mkdir(exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.assertEqual(index.write(self.root), [])

    def edit(self, name, old, new):
        path = self.root / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def assert_reported(self, *parts):
        problems = index.check(self.root)
        self.assertTrue(
            any(all(part in problem for part in parts) for problem in problems),
            f"no problem with {parts} in {problems}",
        )

    def test_sound_folder_has_no_problems(self):
        self.assertEqual(index.check(self.root), [])

    def test_write_produces_table_sorted_by_severity_with_escaped_pipes(self):
        text = (self.root / "INDEX.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# Index of rule files\n"))
        self.assertEqual(text[text.index("|---") :], TABLE_ROWS)

    def test_stale_index_is_reported(self):
        self.edit("rules/api.md", "there is an API.", "there is HTTP.")
        self.assert_reported("INDEX.md", "there is an API.")

    def test_malformed_title_and_missing_header_line_are_reported(self):
        self.edit("rules/api.md", "# API (API) [H]", "# API [H]")
        self.edit("rules/auth.md", "Look for: `a|b`.\n", "")
        self.assert_reported("rules/api.md", "# API [H]")
        self.assert_reported("rules/auth.md", "Look for")

    def test_duplicate_id_and_prefix_missing_from_title_are_reported(self):
        self.edit("rules/api.md", "- API-1", "- AUTH-1 Again.\n- API-1")
        self.assert_reported("rules/auth.md", "AUTH-1", "rules/api.md")
        self.assert_reported("rules/api.md", "prefix AUTH")

    def test_cited_id_that_does_not_exist_is_reported(self):
        self.edit("checks/tests.md", "AUTH-1", "AUTH-1 to AUTH-7")
        self.assert_reported("checks/tests.md", "AUTH-7")

    def test_broken_relative_link_is_reported(self):
        self.edit("rules/api.md", "auth.md#top", "gone.md#top")
        self.assert_reported("rules/api.md", "gone.md")

    def test_broken_link_in_skill_entry_point_is_reported(self):
        self.edit("SKILL.md", "rules/core.md", "rules/gone.md")
        self.assert_reported("SKILL.md", "rules/gone.md")


if __name__ == "__main__":
    unittest.main()
