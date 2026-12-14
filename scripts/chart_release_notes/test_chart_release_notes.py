"""Run: python3 -m unittest discover scripts/chart_release_notes"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import chart_release_notes as crn  # noqa: E402


class ChartFieldTest(unittest.TestCase):
    def test_reads_top_level_fields_only(self):
        text = 'name: agent\ndescription: Chart to install Observe Agent\nversion: 0.98.0\n' \
               'appVersion: "2.20.0"\ndependencies:\n  - name: endpoint\n    version: 0.1.0\n'
        self.assertEqual(crn.chart_field(text, "version"), "0.98.0")
        self.assertEqual(crn.chart_field(text, "appVersion"), "2.20.0")
        self.assertEqual(crn.chart_field(text, "description"), "Chart to install Observe Agent")


class PreviousTagTest(unittest.TestCase):
    TAGS = ["agent-0.97.2", "agent-0.97.10", "agent-0.98.0", "agent-0.97.9", "stack-1.5.3", "agent-0.97.10-rc1"]

    def test_picks_the_highest_lower_version_of_the_same_chart(self):
        self.assertEqual(crn.previous_tag("agent", "agent-0.98.0", self.TAGS), "agent-0.97.10")

    def test_an_untagged_version_compares_with_the_latest_release(self):
        self.assertEqual(crn.previous_tag("agent", "agent-0.99.0", self.TAGS), "agent-0.98.0")

    def test_first_release_has_none(self):
        self.assertIsNone(crn.previous_tag("stack", "stack-1.5.3", self.TAGS))


class RenderTest(unittest.TestCase):
    def test_groups_commits_by_type(self):
        out = crn.render("Desc", "agent-0.97.4", "agent-0.97.5", [
            ("feat(agent)!: drop x (#1)", "a"),
            ("fix(deps): bump y (#2)", None),
            ("feat: add z (#3)", "b"),
            ("docs: note w (#4)", "c"),
        ])
        self.assertEqual(out, "Desc\n\n## What's Changed\n\n"
                              "### Breaking Changes\n\n* feat(agent)!: drop x (#1) by @a\n\n"
                              "### Features\n\n* feat: add z (#3) by @b\n\n"
                              "### Bug Fixes\n\n* fix(deps): bump y (#2)\n\n"
                              "### Other\n\n* docs: note w (#4) by @c\n\n"
                              "**Full Changelog**: https://github.com/observeinc/helm-charts/compare/"
                              "agent-0.97.4...agent-0.97.5\n")

    def test_a_release_without_chart_commits_says_so(self):
        self.assertIn("## What's Changed\n\nNo changes to the chart files.\n", crn.render("Desc", "a-0.1.0", "a-0.1.1", []))

    def test_first_release(self):
        self.assertEqual(crn.render("Desc", None, "endpoint-0.1.0", []), "Desc\n\nInitial release.\n")


if __name__ == "__main__":
    unittest.main()
