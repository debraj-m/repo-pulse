import argparse, json, subprocess
from pathlib import Path

def run_git(path, *args):
    try:
        return subprocess.check_output(['git','-C',str(path),*args], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return ''

def analyze(path):
    path = Path(path).resolve()
    status = run_git(path, 'status', '--short')
    commits = run_git(path, 'log', '--since=30 days ago', '--oneline')
    branch = run_git(path, 'branch', '--show-current') or 'unknown'
    changed = [line for line in status.splitlines() if line.strip()]
    recent = [line for line in commits.splitlines() if line.strip()]
    score = 100 - min(len(changed) * 5, 30) + min(len(recent) * 2, 20)
    score = max(0, min(score, 100))
    action = 'Ship it' if score >= 85 else 'Review working tree and recent activity'
    return {'path': str(path), 'branch': branch, 'dirty_files': len(changed), 'commits_30d': len(recent), 'score': score, 'next_action': action}

def main():
    parser = argparse.ArgumentParser(description='Generate a quick repository health report.')
    parser.add_argument('path', nargs='?', default='.')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    report = analyze(args.path)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for key, value in report.items():
            print(f'{key}: {value}')

if __name__ == '__main__':
    main()
