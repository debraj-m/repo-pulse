# RepoPulse

**A health check for repos you are too busy to babysit.**

RepoPulse gives maintainers a quick local report: score, dirty working tree,
recent activity, stale files, README/license/CI presence, and recommended next
actions.

## Why

Maintainers do not need another dashboard. They need one honest snapshot:

> Is this repo healthy enough for people to trust and contribute to?

## Install

```bash
git clone https://github.com/debraj-m/repo-pulse.git
cd repo-pulse
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

Analyze the current repo:

```bash
repo-pulse .
```

JSON output:

```bash
repo-pulse . --json
```

Change stale-file threshold:

```bash
repo-pulse . --stale-days 90
```

## Example

```text
RepoPulse: /path/to/project
score: 82/100
branch: main
dirty files: 2
commits in 30d: 4
days since last commit: 3
readme/license/ci: True/True/False
recommendations:
  - Review or commit the dirty working tree.
  - Add CI so contributors can trust changes.
```

## What It Checks

- Git branch
- Dirty working tree
- Commits in the last 30 days
- Days since last commit
- README presence
- License presence
- GitHub Actions workflow presence
- Stale tracked files

## Local Checks

```bash
pip install -e .
python -m unittest discover -s tests
repo-pulse .
```

## Roadmap

- HTML reports
- GitHub API mode for issues and PRs
- Multi-repo workspace scans
- Weekly report GitHub Action
- Maintainer checklist export

## License

MIT. See [LICENSE](LICENSE).
