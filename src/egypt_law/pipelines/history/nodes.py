"""Write the version history: one commit per change in force.

Each commit is authored by the act that made the change and carries trailers:
  In-force: YYYY-MM-DD      the day the text took effect (authoritative)
  Constitution: 1971        which constitution the text belongs to ("none" if none)
  Source: <url>             one per source

Git cannot store dates before 1970-01-01 (commit refuses them and fsck
rejects hand-made objects), so commits for 1923-1969 get placeholder dates:
1970-01-01 plus N seconds, in order. Tools read In-force, not the commit date.
"""

import hashlib
import os
import re
import shutil
import subprocess
import textwrap
from datetime import date, datetime, timezone
from pathlib import Path

TRAILER = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
EPOCH = date(1970, 1, 1)


def _git(repo: Path, *args, env=None) -> str:
    e = {**os.environ, **(env or {})}
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
        env=e,
    ).stdout


def fname(key: str) -> str:
    num, _, rest = key.partition("-")
    return f"art-{int(num):03d}{'-' + rest if rest else ''}.md"


def label(key: str) -> str:
    num, _, rest = key.partition("-")
    return f"المادة {num}{' مكرر' if rest == 'bis' else ''}"


def render(key: str, crumb: str, text: str) -> str:
    head = f"# {label(key)}\n\n"
    if crumb:
        head += f"> {crumb}\n\n"
    return head + text.strip() + "\n"


def write_state(repo: Path, doc: dict | None, target: str = "constitution") -> None:
    d = repo / target
    if d.exists():
        shutil.rmtree(d)
    if doc is None:
        return
    d.mkdir(parents=True)
    if doc["preamble"]:
        (d / "preamble.md").write_text(
            "# الديباجة\n\n" + doc["preamble"] + "\n", encoding="utf-8"
        )
    for key in doc["order"]:
        a = doc["articles"][key]
        (d / fname(key)).write_text(
            render(key, a["crumb"], a["text"]), encoding="utf-8"
        )


def expand(keys) -> set[str]:
    out = set()
    for k in keys or ():
        m = re.fullmatch(r"(\d+)\.\.(\d+)", str(k))
        if m:
            out |= {str(n) for n in range(int(m.group(1)), int(m.group(2)) + 1)}
        else:
            out.add(str(k))
    return out


def git_date(day: str, index: int) -> str:
    d = date.fromisoformat(day)
    if d >= EPOCH:
        return f"{day}T12:00:00+0200"
    # Placeholder: git cannot hold pre-1970 dates. Keep order, one second apart.
    ts = datetime(1970, 1, 1, tzinfo=timezone.utc).timestamp() + index + 1
    return f"@{int(ts)} +0000"


LOCAL = re.compile(r"(?:sources|data)/[^\s()]+\.(?:wiki|yml|txt|pdf)")


def _sha(path: str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _wrap(s: str) -> str:
    return "\n".join(textwrap.wrap(s, 72))


def _message(ev: dict, diff: dict, prov: dict) -> str:
    lines = [ev["title"], "", _wrap(ev["summary"])]
    if diff["amended"] or diff["added"] or diff["removed"]:
        parts = []
        for k in ("amended", "added", "removed"):
            if diff[k]:
                parts.append(f"{k}: {', '.join(diff[k])}")
        lines += ["", _wrap("Computed from the texts: " + "; ".join(parts) + ".")]
    if prov:
        lines += ["", "Text of this version:"]
        lines += [f"  {n:>3} articles: {src}" for src, n in prov.items()]
    if ev.get("date_note"):
        lines += ["", _wrap("Date: " + ev["date_note"])]
    lines += ["", f"In-force: {ev['date']}"]
    if ev.get("law"):
        lines.append(f"Law: {ev['law']}")
    else:
        lines.append(f"Constitution: {ev.get('constitution') or 'none'}")
    lines += [f"Source: {s}" for s in ev.get("sources", [])]
    files = sorted({m for src in prov for m in LOCAL.findall(src)})
    lines += [f"Source-sha256: {_sha(f)} {f}" for f in files if Path(f).exists()]
    lines.append(TRAILER)
    return "\n".join(lines) + "\n"


def _sort(keys):
    def k(x):
        n, _, r = x.partition("-")
        return (int(n), r)

    return sorted(keys, key=k)


def merge_timelines(*timelines: list) -> list:
    """One timeline in date order; on the same day, constitutional events first."""
    events = [ev for t in timelines for ev in (t or [])]
    return sorted(events, key=lambda ev: (ev["date"], 1 if ev.get("law") else 0))


def build_history(
    documents: dict, timeline: list, laws_timeline: list, params: dict
) -> dict:
    timeline = merge_timelines(timeline, laws_timeline)
    repo = Path(params["path"])
    if repo.exists():
        shutil.rmtree(repo)
    repo.mkdir(parents=True)
    _git(repo, "init", "-q", "-b", "main")

    prev: dict[str, tuple] = {}  # target -> (doc, series) of its last event
    report = []
    for i, ev in enumerate(timeline):
        doc = documents[ev["document"]] if ev.get("document") else None
        target = ev.get("target", "constitution")
        # A series is one text and its amendments: a constitution, or a law.
        const = ev.get("law") or ev.get("constitution")
        prev_doc, prev_const = prev.get(target, (None, None))
        before = prev_doc["articles"] if prev_doc and prev_const == const else {}
        now = doc["articles"] if doc else {}
        diff = {
            "amended": _sort(
                k for k in now if k in before and now[k]["text"] != before[k]["text"]
            ),
            "added": _sort(k for k in now if k not in before) if before else [],
            "removed": _sort(k for k in before if k not in now),
        }
        problems = []
        if "changes" in ev:
            want = expand(ev["changes"])
            got = set(diff["amended"]) | set(diff["added"]) | set(diff["removed"])
            if got != want:
                problems.append(
                    {
                        "changed_but_not_listed": _sort(got - want),
                        "listed_but_unchanged": _sort(want - got),
                    }
                )
        prov = {}
        if doc:
            for k in doc["order"]:
                prov[doc["provenance"][k]] = prov.get(doc["provenance"][k], 0) + 1
        write_state(repo, doc, target)
        when = git_date(ev["date"], i)
        env = {
            "GIT_AUTHOR_NAME": ev["act"],
            "GIT_AUTHOR_EMAIL": f"act-{ev['date']}@egypt-law.invalid",
            "GIT_AUTHOR_DATE": when,
            "GIT_COMMITTER_NAME": "egypt-law build",
            "GIT_COMMITTER_EMAIL": "build@egypt-law.invalid",
            "GIT_COMMITTER_DATE": when,
        }
        _git(repo, "add", "-A")
        _git(
            repo,
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            _message(ev, diff, prov),
            env=env,
        )
        report.append(
            {
                "date": ev["date"],
                "title": ev["title"],
                "target": target,
                "constitution": const,
                "articles": len(now),
                **diff,
                "problems": problems,
            }
        )
        prev[target] = (doc, const)
    bad = [r for r in report if r["problems"]]
    if bad and params.get("strict", True):
        raise ValueError(f"amendment checks failed: {bad}")
    return {"commits": report, "problems": bad}
