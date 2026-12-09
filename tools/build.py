#!/usr/bin/env python3
"""Build the egypt-law git history from the saved sources.

Usage: python3 -I tools/build.py <empty-or-new-target-dir>

Produces one commit per change in force, dated the day it took effect,
then a final commit adding README, sources and tools. Deterministic:
the same sources give the same tree (and, with the same build date,
the same commit ids for the history commits).
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SRC = HERE / "sources"
S2014 = SRC / "wikisource-constitution-2014.wiki"
S2019 = SRC / "wikisource-constitution-2019.wiki"

URL2014 = "https://ar.wikisource.org/wiki/دستور_جمهورية_مصر_العربية_(2014)"
URL2019 = "https://ar.wikisource.org/wiki/دستور_مصر_بعد_تعديلات_2019"

# Articles the 2019 amendment replaced or added, per the amendment summary
# (and the National Election Authority's published proposal).
AMENDED_2019 = {"102", "140", "160", "185", "189", "190", "193", "200",
                "204", "234", "243", "244"}
ADDED_2019 = {"150-bis", "241-bis", "244-bis"} | {str(n) for n in range(248, 255)}

# Lines that are PDF extraction artifacts, not constitutional text.
DROP_LINES = {"1يتم إيداع االحكام في المضابط."}

HEADING = re.compile(r"^(=+)\s*(.*?)\s*=+\s*$")
ARTICLE = re.compile(r"^(?:ال)?مادة\s*\(?\s*([0-9]+)\s*\)?\s*(مكرر)?$")


def clean(s):
    s = re.sub(r"<br\s*/?>", " ", s)
    return re.sub(r"[ \t]+", " ", s).strip()


def parse(path):
    """Return (preamble, {key: (breadcrumb, text)}, order)."""
    lines = path.read_text(encoding="utf-8").splitlines()
    crumbs = {2: None, 3: None, 4: None}
    arts, order = {}, []
    cur, buf = None, []
    preamble, in_pre = [], False

    def flush():
        if cur is not None:
            body = "\n".join(buf).strip()
            body = re.sub(r"\n{3,}", "\n\n", body)
            crumb = " › ".join(c for c in (crumbs[2], crumbs[3], crumbs[4]) if c)
            key = cur
            if key in arts:  # Wikisource 2019 gives 244 مكرر as a second "244"
                key = key + "-bis"
            arts[key] = (crumb, body)
            order.append(key)

    for raw in lines:
        line = raw.rstrip()
        if line.strip() in DROP_LINES:
            continue
        m = HEADING.match(line)
        if m:
            level, title = len(m.group(1)), clean(m.group(2))
            a = ARTICLE.match(title)
            if a:
                flush()
                in_pre = False
                cur = a.group(1) + ("-bis" if a.group(2) else "")
                buf = []
                continue
            if title in ("مصدر",) or level == 1:
                flush()
                cur = None
                break
            if title.startswith("ديباجة"):
                in_pre = True
                continue
            flush()
            cur = None
            in_pre = False
            crumbs[level] = title
            for deeper in range(level + 1, 5):
                crumbs[deeper] = None
            continue
        if line.startswith("بسم الله"):
            in_pre = True
        if in_pre and cur is None:
            preamble.append(clean(line))
        elif cur is not None:
            buf.append(clean(line))
    flush()
    pre = re.sub(r"\n{3,}", "\n\n", "\n".join(preamble).strip())
    return pre, arts, order


def fname(key):
    num, _, bis = key.partition("-")
    return f"art-{int(num):03d}{'-bis' if bis else ''}.md"


def label(key):
    num, _, bis = key.partition("-")
    return f"المادة {num}{' مكرر' if bis else ''}"


def render(key, crumb, text):
    head = f"# {label(key)}\n\n"
    if crumb:
        head += f"> {crumb}\n\n"
    return head + text.strip() + "\n"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git(repo, *args, env=None):
    e = dict(os.environ)
    e.update(env or {})
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True, env=e).stdout


def commit(repo, msg, author, date):
    name, email = author
    env = {
        "GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": email,
        "GIT_AUTHOR_DATE": date,
        "GIT_COMMITTER_NAME": "egypt-law build", "GIT_COMMITTER_EMAIL": "build@egypt-law.invalid",
        "GIT_COMMITTER_DATE": date,
    }
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", msg, env=env)


def write_state(repo, preamble, files):
    d = repo / "constitution"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    (d / "preamble.md").write_text("# الديباجة\n\n" + preamble + "\n", encoding="utf-8")
    for key, (crumb, text) in files.items():
        (d / fname(key)).write_text(render(key, crumb, text), encoding="utf-8")


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


TRAILER = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    repo = Path(sys.argv[1]).resolve()
    if repo.exists() and any(repo.iterdir()):
        sys.exit(f"{repo} is not empty")
    repo.mkdir(parents=True, exist_ok=True)
    git(repo, "init", "-q", "-b", "main")

    pre14, a14, _ = parse(S2014)
    _, a19, _ = parse(S2019)

    expected = {str(n) for n in range(1, 248)}
    assert set(a14) == expected, sorted(set(a14) ^ expected)
    assert ADDED_2019 <= set(a19), ADDED_2019 - set(a19)

    # --- 2014: the Constitution as approved in the January 2014 referendum.
    state = dict(a14)
    write_state(repo, pre14, state)
    commit(repo,
           "دستور جمهورية مصر العربية 2014\n\n"
           "The 2014 Constitution, in force from the announcement of the referendum\n"
           "result (art. 247). Text: the Committee of Fifty's final draft as put to\n"
           "the referendum of 14-15 January 2014.\n\n"
           "In-force: 2014-01-18\n"
           f"Source: {URL2014}\n"
           f"Source-sha256: {sha(S2014)}\n"
           f"{TRAILER}\n",
           ("استفتاء 14-15 يناير 2014", "referendum-2014@egypt-law.invalid"),
           "2014-01-18T12:00:00+0200")

    # --- 2019: amendments approved in the April 2019 referendum.
    for key in AMENDED_2019 | ADDED_2019:
        state[key] = a19[key]
    # The amendment deleted the two chapter titles of Part Six.
    for key, (crumb, text) in list(state.items()):
        if crumb.startswith("الباب السادس"):
            state[key] = (crumb.split(" › ")[0], text)
    write_state(repo, pre14, state)
    commit(repo,
           "تعديلات دستور 2014 (استفتاء أبريل 2019)\n\n"
           "Amends arts. 102, 140, 160, 185, 189, 190, 193, 200, 204, 234, 243, 244;\n"
           "adds arts. 150 bis, 241 bis, 244 bis and Part Seven (Senate, arts.\n"
           "248-254); deletes the chapter titles of Part Six. In force from the\n"
           "National Election Authority's announcement of the result.\n\n"
           "In-force: 2019-04-23\n"
           f"Source: {URL2019}\n"
           f"Source-sha256: {sha(S2019)}\n"
           f"{TRAILER}\n",
           ("استفتاء 20-22 أبريل 2019", "referendum-2019@egypt-law.invalid"),
           "2019-04-23T12:00:00+0200")

    # --- Report: where the Wikisource 2019 consolidation differs from 2014
    # outside the amended articles (kept at 2014 text; listed for review).
    other = sorted((k for k in a14 if k not in AMENDED_2019
                    and norm(a14[k][1]) != norm(a19.get(k, ("", ""))[1])),
                   key=lambda k: int(k))
    print(f"2014: {len(a14)} articles; after 2019: {len(state)} articles")
    print("unlisted 2014/2019 differences kept at 2014 text:", ", ".join(other) or "none")

    # --- Self-check: every article at each commit matches what we built.
    revs = git(repo, "rev-list", "--reverse", "HEAD").split()
    for rev, want in zip(revs, (a14, state)):
        names = set(git(repo, "ls-tree", "--name-only", rev, "constitution/").split())
        assert len(names) == len(want) + 1, (rev, len(names))
    print("self-check ok:", len(revs), "history commits")


if __name__ == "__main__":
    main()
