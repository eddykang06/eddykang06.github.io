"""Check the rendered page with `python build.py && python -m unittest discover -s tests`."""

import re
import unittest
from pathlib import Path


class ProjectsPageTest(unittest.TestCase):
    def test_self_distillation_project_has_one_card(self):
        """The requested /eddy listing gives Projects visitors a description and a code link."""
        page = (Path(__file__).resolve().parents[1] / "_site/projects.html").read_text(encoding="utf-8")
        cards = re.findall(r"<article\b[^>]*>(.*?)</article>", page, re.DOTALL)
        eddy_cards = [card for card in cards if '<span class="papertitle">/eddy</span>' in card]
        self.assertEqual(len(eddy_cards), 1)
        self.assertRegex(eddy_cards[0], r'<p class="paper-desc">\s*[^<\s][^<]*</p>')
        self.assertEqual(
            re.findall(r'<a href="([^"]+)">([^<]*)</a>', eddy_cards[0]),
            [("https://github.com/eddykang06/eddy", "code")],
        )
