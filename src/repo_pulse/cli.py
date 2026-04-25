from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path
from typing import Any


IGNORE_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", "dist", "build"}


def run_git(path: Path, *args: str) -> str:
    try:
        return subprocess.check_output(
            ["git", "-C", str(path), *args],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        return ""


def tracked_files(path: Path) -> list[str]:
    output = run_git(path, "ls-files")
    if output:
        return output.splitlines()
    files = []
    for file in path.rglob("*"):
        if file.is_file() and not any(part in IGNORE_DIRS for part in file.parts):
            files.append(str(file.relative_to(path)))
    return files


def days_since_last_commit(path: Path) -> int | None:
    timestamp = run_git(path, "log", "-1", "--format=%ct")
    if not timestamp:
        return None
    return int((time.time() - int(timestamp)) // 86400)


def stale_files(path: Path, days: int, limit: int = 10) -> list[dict[str, Any]]:
    now = time.time()
    stale = []
    for rel in tracked_files(path):
        file = path / rel
        if not file.exists() or not file.is_file():
            continue
        age = int((now - file.stat().st_mtime) // 86400)
        if age >= days:
            stale.append({"path": rel, "age_days": age})
    return sorted(stale, key=lambda item: item["age_days"], reverse=True)[:limit]


def score_report(report: dict[str, Any]) -> int:
    score = 100
    score -= min(report["dirty_files"] * 5, 25)
    score -= min(report["stale_files_count"] * 3, 15)
    if report["days_since_last_commit"] is None:
        score -= 20
    elif report["days_since_last_commit"] > 30:
        score -= 15
    elif report["days_since_last_commit"] > 14:
        score -= 8
    if not report["has_ci"]:
        score -= 10
    if not report["has_readme"]:
        score -= 10
    if not report["has_license"]:
        score -= 10
    return max(0, min(score, 100))


def recommendations(report: dict[str, Any]) -> list[str]:
    items = []
    if report["dirty_files"]:
        items.append("Review or commit the dirty working tree.")
    if not report["has_ci"]:
        items.append("Add CI so contributors can trust changes.")
    if not report["has_readme"]:
        items.append("Add a README with install and usage instructions.")
    if not report["has_license"]:
        items.append("Add a license before inviting reuse.")
    if report["stale_files_count"]:
        items.append("Review stale files for cleanup or ownership.")
    if not items:
        items.append("Repo looks healthy. Keep shipping.")
    return items


def analyze(path: str | Path, stale_days: int = 180) -> dict[str, Any]:
    root = Path(path).resolve()
    status = run_git(root, "status", "--short")
    commits = run_git(root, "log", "--since=30 days ago", "--oneline")
    branch = run_git(root, "branch", "--show-current") or "unknown"
    changed = [line for line in status.splitlines() if line.strip()]
    recent = [line for line in commits.splitlines() if line.strip()]
    stale = stale_files(root, stale_days)
    report = {
        "path": str(root),
        "branch": branch,
        "dirty_files": len(changed),
        "dirty_entries": changed[:20],
        "commits_30d": len(recent),
        "days_since_last_commit": days_since_last_commit(root),
        "has_readme": any((root / name).exists() for name in ["README.md", "readme.md"]),
        "has_license": any((root / name).exists() for name in ["LICENSE", "LICENSE.md"]),
        "has_ci": (root / ".github/workflows").exists(),
        "stale_files_count": len(stale),
        "stale_files": stale,
    }
    report["score"] = score_report(report)
    report["recommendations"] = recommendations(report)
    return report


def print_report(report: dict[str, Any]) -> None:
    print(f"RepoPulse: {report['path']}")
    print(f"score: {report['score']}/100")
    print(f"branch: {report['branch']}")
    print(f"dirty files: {report['dirty_files']}")
    print(f"commits in 30d: {report['commits_30d']}")
    print(f"days since last commit: {report['days_since_last_commit']}")
    print(f"readme/license/ci: {report['has_readme']}/{report['has_license']}/{report['has_ci']}")
    if report["stale_files"]:
        print("stale files:")
        for item in report["stale_files"]:
            print(f"  - {item['path']} ({item['age_days']}d)")
    print("recommendations:")
    for item in report["recommendations"]:
        print(f"  - {item}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a repository health report.")
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--stale-days", type=int, default=180)
    args = parser.parse_args()
    report = analyze(args.path, stale_days=args.stale_days)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_report(report)


if __name__ == "__main__":
    main()
