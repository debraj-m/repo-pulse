import unittest
from repo_pulse.cli import analyze

class Tests(unittest.TestCase):
    def test_analyze_returns_score(self):
        report = analyze('.')
        self.assertIn('score', report)
