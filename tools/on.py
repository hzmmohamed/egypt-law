#!/usr/bin/env python3
"""Print an article as it stood on a date.

Usage: python3 tools/on.py YYYY-MM-DD <article>
  <article>: 140, 150-bis, art-140, or preamble

Example: python3 tools/on.py 2016-01-01 140
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True,
                          capture_output=True, text=True).stdout


def path_for(arg):
    if arg == "preamble":
        return "constitution/preamble.md"
    m = re.fullmatch(r"(?:art-)?0*([0-9]+)(-bis)?", arg)
    if not m:
        sys.exit(f"not an article: {arg}")
    return f"constitution/art-{int(m.group(1)):03d}{m.group(2) or ''}.md"


def main():
    if len(sys.argv) != 3 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", sys.argv[1]):
        sys.exit(__doc__)
    date, path = sys.argv[1], path_for(sys.argv[2])
    rev = git("log", "-1", "--format=%H %ad %s", "--date=short",
              f"--until={date}T23:59:59+0200", "--", "constitution/").strip()
    if not rev:
        sys.exit(f"{date}: before the earliest version in this repository (2014-01-18)")
    sha, day, subject = rev.split(" ", 2)
    try:
        text = git("show", f"{sha}:{path}")
    except subprocess.CalledProcessError:
        sys.exit(f"{path} was not in force on {date} (version of {day}: {subject})")
    print(f"<!-- in force on {date}: version of {day}, {subject} -->")
    print(text, end="")


if __name__ == "__main__":
    main()
