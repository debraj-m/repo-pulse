import subprocess
import tempfile
import unittest
from pathlib import Path

from repo_pulse.cli import analyze, recommendations, score_report


class RepoPulseTests(unittest.TestCase):
    def test_analyze_scores_git_repo(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True)
            subprocess.run(
                ["git", "config", "user.email", "test@example.com"],
                cwd=root,
                check=True,
            )
            subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
            (root / "README.md").write_text("# Demo\n", encoding="utf-8")
            (root / "LICENSE").write_text("MIT\n", encoding="utf-8")
            (root / ".github/workflows").mkdir(parents=True)
            (root / ".github/workflows/ci.yml").write_text("name: CI\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=root, check=True, capture_output=True)

            report = analyze(root)

            self.assertEqual(report["score"], 100)
            self.assertTrue(report["has_readme"])

    def test_recommendations_include_missing_ci(self):
        report = {
            "dirty_files": 0,
            "has_ci": False,
            "has_readme": True,
            "has_license": True,
            "stale_files_count": 0,
        }

        self.assertIn("Add CI so contributors can trust changes.", recommendations(report))

    def test_score_penalizes_missing_basics(self):
        report = {
            "dirty_files": 2,
            "stale_files_count": 1,
            "days_since_last_commit": None,
            "has_ci": False,
            "has_readme": False,
            "has_license": False,
        }

        self.assertLess(score_report(report), 100)


if __name__ == "__main__":
    unittest.main()
