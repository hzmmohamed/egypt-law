#!/usr/bin/env python3
"""Print an article as it stood on a date.

Usage: python3 tools/on.py YYYY-MM-DD <article>
  <article>: 140, 150-bis, art-140, or preamble

Example: python3 tools/on.py 2016-01-01 140
         python3 tools/on.py 1925-01-01 1      (Constitution of 1923)

The version in force is found by each commit's In-force: trailer, not its
commit date: git cannot store dates before 1970, so the 1923-1969 commits
carry placeholder dates.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*args):
    return subprocess.run(
        ["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True
    ).stdout


def path_for(arg):
    if arg == "preamble":
        return "constitution/preamble.md"
    m = re.fullmatch(r"(?:art-)?0*([0-9]+)(-bis)?", arg)
    if not m:
        sys.exit(f"not an article: {arg}")
    return f"constitution/art-{int(m.group(1)):03d}{m.group(2) or ''}.md"


def versions():
    """(in_force, constitution, sha, subject) for every change in force, oldest first."""
    out = git(
        "log",
        "--reverse",
        "--format=%H%x00%s%x00"
        "%(trailers:key=In-force,valueonly,separator=)%x00"
        "%(trailers:key=Constitution,valueonly,separator=)%x1e",
        "--",
        "constitution/",
    )
    for rec in out.split("\x1e"):
        rec = rec.strip("\n")
        if rec:
            sha, subject, day, const = rec.split("\x00")
            if day.strip():
                yield day.strip(), const.strip(), sha, subject


def main():
    if len(sys.argv) != 3 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", sys.argv[1]):
        sys.exit(__doc__)
    date, path = sys.argv[1], path_for(sys.argv[2])
    vs = [v for v in versions() if v[0] <= date]
    if not vs:
        first = next(versions())[0]
        sys.exit(f"{date}: before the earliest version in this repository ({first})")
    day, const, sha, subject = vs[-1]
    if const == "none":
        sys.exit(f"no constitution in force on {date} (since {day}: {subject})")
    try:
        text = git("show", f"{sha}:{path}")
    except subprocess.CalledProcessError:
        sys.exit(
            f"{path} was not in force on {date} (Constitution of {const}, "
            f"version of {day}: {subject})"
        )
    print(
        f"<!-- in force on {date}: Constitution of {const}, version of {day}, {subject} -->"
    )
    print(text, end="")


if __name__ == "__main__":
    main()
