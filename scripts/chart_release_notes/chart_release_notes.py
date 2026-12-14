#!/usr/bin/env python3
"""Write the release notes for a chart: the commits to the chart since its previous release.

GitHub's generated release notes compare against the latest release of any chart in this repo and list
every pull request merged since, including ones that never touched the chart. These notes compare
against the chart's own previous release and list only the commits under charts/<chart>.

Usage:
    chart_release_notes.py CHART [--tag CHART-X.Y.Z]

Without --tag, the notes are for the chart version at HEAD, which may not be tagged yet.
"""
import argparse
import os
import re
import subprocess
import sys

REPO = "observeinc/helm-charts"
GROUPS = [
    ("Breaking Changes", re.compile(r"^\w+(\([^)]*\))?!:")),
    ("Features", re.compile(r"^feat[(:]")),
    ("Bug Fixes", re.compile(r"^fix[(:]")),
]
OTHER = "Other"


def vkey(version):
    return tuple(int(p) for p in version.split("."))


def chart_field(text, field):
    m = re.search(rf'^{field}:\s*"?(.*?)"?\s*$', text, re.M)
    return m.group(1) if m else None


def previous_tag(chart, tag, tags):
    """Return the highest release tag of the chart below tag, or None for a first release."""
    pattern = re.escape(chart) + r"-(\d+\.\d+\.\d+)"
    versions = {t: vkey(m.group(1)) for t in tags if (m := re.fullmatch(pattern, t))}
    current = vkey(tag[len(chart) + 1:])
    lower = [t for t, v in versions.items() if v < current]
    return max(lower, key=versions.get) if lower else None


def render_changes(commits):
    """Group (subject, author) pairs by their conventional commit type."""
    groups = {name: [] for name, _ in GROUPS}
    groups[OTHER] = []
    for subject, author in commits:
        name = next((n for n, p in GROUPS if p.match(subject)), OTHER)
        groups[name].append(f"* {subject}" + (f" by @{author}" if author else ""))
    sections = [f"### {name}\n\n" + "\n".join(lines) + "\n" for name, lines in groups.items() if lines]
    return "\n".join(sections) if sections else "No changes to the chart files.\n"


def render(description, prev, tag, commits):
    if prev is None:
        return f"{description}\n\nInitial release.\n"
    return (f"{description}\n\n## What's Changed\n\n{render_changes(commits)}\n"
            f"**Full Changelog**: https://github.com/{REPO}/compare/{prev}...{tag}\n")


def pr_author(sha):
    """Return the GitHub login of the author of the pull request that merged sha, if any."""
    try:
        out = subprocess.run(["gh", "api", f"repos/{REPO}/commits/{sha}/pulls", "--jq", ".[0].user.login // empty"],
                             check=True, capture_output=True, text=True).stdout.strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None
    return out or None


def run(*args):
    try:
        return subprocess.run(args, check=True, capture_output=True, text=True).stdout
    except FileNotFoundError:
        sys.exit(f"error: {args[0]} not found")
    except subprocess.CalledProcessError as err:
        sys.exit(f"error: {' '.join(args)} failed with exit status {err.returncode}:\n{err.stderr.strip()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("chart", help="chart directory name under charts/, such as agent")
    parser.add_argument("--tag", help="release tag (default: <chart>-<version in Chart.yaml at HEAD>)")
    args = parser.parse_args()

    os.chdir(run("git", "rev-parse", "--show-toplevel").strip())
    chart_yaml = f"charts/{args.chart}/Chart.yaml"
    head = run("git", "show", f"HEAD:{chart_yaml}")
    tag = args.tag or f"{args.chart}-{chart_field(head, 'version')}"
    tags = run("git", "tag", "--list", f"{args.chart}-*").split()
    if args.tag and tag not in tags:
        sys.exit(f"error: no tag {tag}; run `git fetch --tags` first")
    ref = tag if tag in tags else "HEAD"
    prev = previous_tag(args.chart, tag, tags)

    commits = []
    if prev:
        log = run("git", "log", "--no-merges", "--reverse", "--format=%H %s", f"{prev}..{ref}", "--", f"charts/{args.chart}")
        commits = [(subject, pr_author(sha)) for sha, subject in (line.split(" ", 1) for line in log.splitlines())]
    description = chart_field(run("git", "show", f"{ref}:{chart_yaml}"), "description")
    print(f"{prev or '(none)'} -> {tag}{' (unreleased, read from HEAD)' if ref == 'HEAD' else ''}: "
          f"{len(commits)} commits", file=sys.stderr)
    print(render(description, prev, tag, commits), end="")


if __name__ == "__main__":
    main()
