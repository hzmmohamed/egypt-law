#!/usr/bin/env python3
"""Generate the reader website from the git history.

Usage: python3 tools/site.py [--offline] [out=site/index.html]

--offline leaves out the web-font link (for tests in sandboxes without network).

Reads every commit that touched constitution/, builds each article's
versions (with word diffs against the previous version), and writes one
self-contained HTML file: data, styles (design/_kit/kit.css) and script inline.

Dates come from each commit's In-force: trailer (git cannot hold the pre-1970
dates), the constitution from its Constitution: trailer. Articles are keyed
per constitution ("1971.140"); the current constitution keeps bare keys
("140") so existing links keep working.
Design: design/reader/reader.html, decisions in design/reader/decision.md.
"""
import difflib
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "design" / "_kit" / "kit.css"


def git(*args, inp=None):
    return subprocess.run(
        ["git", "-C", str(ROOT), *args],
        check=True,
        capture_output=True,
        input=inp,
        text=inp is not None or None,
    ).stdout


def commits():
    out = git(
        "log",
        "--reverse",
        "--format=%H%x00%ad%x00%an%x00%s%x00%b%x1e",
        "--date=short",
        "--",
        "constitution/",
    ).decode()
    for rec in out.split("\x1e"):
        rec = rec.strip("\n")
        if rec:
            sha, date, author, subject, body = rec.split("\x00")
            trailer = lambda k: (re.search(rf"^{k}: (.+)$", body, re.M) or [None, ""])[
                1
            ].strip()
            yield {
                "sha": sha,
                "date": trailer("In-force") or date,
                "author": author,
                "title": subject,
                "source": trailer("Source"),
                "constitution": trailer("Constitution") or "2014",
            }


def tree(sha):
    """{key: (label, crumb, text)} for constitution/ at a commit (one git call)."""
    names = git("ls-tree", "--name-only", sha, "constitution/").decode().split()
    batch = "".join(f"{sha}:{n}\n" for n in names).encode()
    raw = subprocess.run(
        ["git", "-C", str(ROOT), "cat-file", "--batch"],
        input=batch,
        capture_output=True,
        check=True,
    ).stdout
    files, pos = {}, 0
    for n in names:
        nl = raw.index(b"\n", pos)
        size = int(raw[pos:nl].split()[2])
        body = raw[nl + 1 : nl + 1 + size].decode()
        pos = nl + 1 + size + 1
        stem = Path(n).stem
        key = (
            "preamble" if stem == "preamble" else stem.removeprefix("art-").lstrip("0")
        )
        lines = body.split("\n")
        label = lines[0].removeprefix("# ").strip()
        rest = lines[1:]
        crumb = ""
        while rest and not rest[0].strip():
            rest.pop(0)
        if rest and rest[0].startswith("> "):
            crumb = rest.pop(0)[2:].strip()
        text = "\n".join(l for l in rest if l.strip()).strip()
        files[key] = (label, crumb, text)
    return files


def sort_key(k):
    const, _, k = k.rpartition(".")
    if k == "preamble":
        return (const, -1, 0)
    num, _, bis = k.partition("-")
    return (const, int(num), 1 if bis else 0)


def diff_paras(old, new):
    """Word diff as a list of paragraph HTML strings with <del>/<ins>."""
    tok = lambda s: re.findall(r"\n|[^\s]+", s)
    a, b = tok(old), tok(new)
    paras, cur = [], []

    def emit(words, tag):
        run = []
        for w in words:
            if w == "\n":
                if run:
                    cur.append(
                        f"<{tag}>{' '.join(run)}</{tag}>" if tag else " ".join(run)
                    )
                    run = []
                paras.append(" ".join(cur))
                cur.clear()
            else:
                run.append(html.escape(w))
        if run:
            cur.append(f"<{tag}>{' '.join(run)}</{tag}>" if tag else " ".join(run))

    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(
        None, a, b, autojunk=False
    ).get_opcodes():
        if op == "equal":
            emit(a[i1:i2], "")
        else:
            if i2 > i1:
                emit(
                    [w for w in a[i1:i2] if w != "\n"] if op == "replace" else a[i1:i2],
                    "del",
                )
            if j2 > j1:
                emit(b[j1:j2], "ins")
    if cur:
        paras.append(" ".join(cur))
    return [p for p in paras if p.strip()]


def build_data():
    cs = list(commits())
    latest = cs[-1]["constitution"]
    events, arts = [], {}
    prev, prev_const = {}, None
    for i, c in enumerate(cs):
        const = c["constitution"]
        prefix = "" if const == latest else f"{const}."
        files = (
            {}
            if const == "none"
            else {prefix + k: v for k, v in tree(c["sha"]).items()}
        )
        changed = {"amended": [], "added": [], "removed": []}
        for key, (label, crumb, text) in files.items():
            old = prev.get(key)
            if old == (label, crumb, text):
                continue
            entry = arts.setdefault(key, {"label": label, "versions": []})
            entry["label"] = label
            v = {"e": i, "crumb": crumb, "text": text}
            if old and old[2] != text:
                v["diff"] = diff_paras(old[2], text)
                changed["amended"].append(key)
            elif old:
                v["moved"] = True  # only its place in the structure changed
            elif i > 0 and const == prev_const:
                changed["added"].append(key)
            entry["versions"].append(v)
        for key in prev.keys() - files.keys():
            arts[key]["versions"].append({"e": i, "removed": True})
            if const == prev_const:
                changed["removed"].append(key)
        for k in changed:
            changed[k].sort(key=sort_key)
        kind = "none" if const == "none" else "new" if const != prev_const else "amend"
        events.append(
            {
                "date": c["date"],
                "author": c["author"],
                "title": c["title"],
                "source": c["source"],
                "constitution": const,
                "kind": kind,
                "count": len([k for k in files if not k.endswith("preamble")]),
                **changed,
            }
        )
        prev, prev_const = files, const
    order = sorted(arts, key=sort_key)
    return {"events": events, "order": order, "arts": arts}


def main():
    args = sys.argv[1:]
    offline = "--offline" in args
    args = [a for a in args if a != "--offline"]
    out = Path(args[0]) if args else ROOT / "site" / "index.html"
    data = build_data()
    tpl = (
        re.sub(
            r'<link rel="(preconnect|stylesheet)"[^>]*fonts\.g[^>]*>\n', "", TEMPLATE
        )
        if offline
        else TEMPLATE
    )
    page = tpl.replace("/*KIT*/", KIT.read_text(encoding="utf-8")).replace(
        "/*DATA*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(
        f"{out}: {len(data['events'])} events, {len(data['order'])} articles, {len(page) // 1024} KB"
    )


TEMPLATE = r"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>دستور مصر · النص وتاريخه</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" media="print" onload="this.media='all'" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600&family=Noto+Naskh+Arabic:wght@400;600&display=swap">
<style>
/*KIT*/
html, body { margin: 0; }
body { background: #FBFAF7; }
.app { min-height: 100vh; overflow-x: clip; }
.app a { color: inherit; text-decoration: none; }
.app button { font: inherit; cursor: pointer; }
.app .topbar .input { width: 420px; max-width: 40vw; }
.app .topbar .input { min-width: 0; }
.app .track { height: 40px; }
.app .topbar .input input { flex: 1; border: 0; background: transparent; font: inherit; color: var(--ink); outline: none; min-width: 0; }
.app .timebar.past { background: var(--amend-bg); }
.app .timebar input[type=date] { font: inherit; font-size: 13px; height: 30px; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface); color: var(--ink); padding: 0 8px; }
.app .track .mark { cursor: pointer; }
.app .track .now { position: absolute; top: 4px; width: 4px; height: 20px; margin-inline-start: -2px; border-radius: 2px; background: var(--amend); }
.app .head { position: sticky; top: 0; z-index: 5; }
.app .layout { display: grid; grid-template-columns: 290px minmax(0, 1fr) 320px; min-height: calc(100vh - 110px); }
.app .toc { border-inline-end: 1px solid var(--line); position: sticky; top: var(--head-h, 110px); align-self: start; max-height: calc(100vh - var(--head-h, 110px)); overflow-y: auto; }
.app .toc .item { cursor: pointer; }
.app .toc .item small { white-space: nowrap; }
.app main.read { padding: 8px 48px 64px; max-width: 860px; }
.app .art { scroll-margin-top: calc(var(--head-h, 110px) + 12px); }
.app .art.sel .art-num { color: var(--accent); }
.app .art-num { cursor: pointer; }
.app .art-head .btn[aria-pressed=true] { background: var(--accent-soft); color: var(--accent); }
.app .sub { font-size: 15px; color: var(--ink-2); margin: 28px 0 0; font-weight: 600; }
.app aside.hist { border-inline-start: 1px solid var(--line); padding: 24px 20px; background: var(--surface); position: sticky; top: var(--head-h, 110px); align-self: start; min-height: 60vh; }
.app .event.later { opacity: .5; }
.app .event.cur h4::after { content: " · الساري"; color: var(--accent); font-size: 13px; font-weight: 500; }
.app .notice { margin: 16px 0; padding: 12px 14px; border-radius: var(--radius); background: var(--amend-bg); color: var(--amend); font-size: 14px; }
.app .page { max-width: 1040px; margin: 0 auto; padding: 40px 24px 64px; }
.app .chips { display: flex; gap: 6px; flex-wrap: wrap; margin: 8px 0 12px; }
.app details.change { border-top: 1px solid var(--line); padding: 8px 0; }
.app details.change summary { cursor: pointer; font-weight: 500; }
.app .results .card { margin-bottom: 10px; display: block; }
.app mark { background: var(--amend-bg); color: inherit; border-radius: 3px; padding: 0 2px; }
.app .grid4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
.app .tocbtn { display: none; }
.app .changes-grid { display: grid; grid-template-columns: minmax(0, 1fr) 280px; gap: 40px; }
@media (max-width: 1100px) {
  .app .layout { grid-template-columns: 260px minmax(0, 1fr); }
  .app aside.hist { grid-column: 2; position: static; border-inline-start: 0; border-top: 1px solid var(--line); min-height: 0; }
}
@media (max-width: 760px) {
  .app .topbar { padding: 0 8px; gap: 4px; }
  .app .topbar .btn-ghost { padding: 0 8px; }
  .app .brand { font-size: 15px; }
  .app .brand small, .app .hide-sm { display: none; }
  .app .topbar .input { flex: 1; max-width: none; width: auto; }
  .app .timebar { padding: 8px 12px; flex-wrap: wrap; gap: 8px; }
  .app .timebar .track { order: 9; flex-basis: 100%; }
  .app .layout { grid-template-columns: 1fr; }
  .app .toc { display: none; position: static; max-height: none; border: 0; border-bottom: 1px solid var(--line); }
  .app .toc.open { display: block; }
  .app .tocbtn { display: inline-flex; }
  .app main.read { padding: 4px 16px 32px; }
  .app aside.hist { grid-column: 1; }
  .app .lawtext { font-size: 17px; line-height: 1.9; }
  .app .grid4 { grid-template-columns: 1fr 1fr; }
  .app .changes-grid { grid-template-columns: 1fr; gap: 20px; }
  .app .changes-grid > aside { order: -1; }
  .app .event { grid-template-columns: 64px 14px minmax(0, 1fr); gap: 8px; }
  .app .page { padding: 24px 16px 48px; }
}
</style>
</head>
<body>
<div class="app" id="app"></div>
<script type="application/json" id="data">/*DATA*/</script>
<script>
(() => {
const D = JSON.parse(document.getElementById("data").textContent);
const E = D.events, A = D.arts, ORDER = D.order;
const FIRST = E[0].date, TODAY = (t => `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, "0")}-${String(t.getDate()).padStart(2, "0")}`)(new Date());
const MONTHS = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"];
const fmt = d => { const [y, m, dd] = d.split("-"); return `${+dd} ${MONTHS[m - 1]} ${y}`; };
const esc = s => s.replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const app = document.getElementById("app");
const diffOn = new Set();

// ---- theme
const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } },
                set(k, v) { try { localStorage.setItem(k, v); } catch {} } };
const dark = () => (store.get("theme") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")) === "dark";
const applyTheme = () => { app.classList.toggle("dark", dark()); document.body.style.background = dark() ? "#151513" : "#FBFAF7"; };

// ---- routing: #/ , #/a/140 , #/changes , #/search?q=… ; ?d=YYYY-MM-DD keeps the date
const route = () => {
  const h = decodeURIComponent(location.hash.slice(1) || "/");
  const [path, qs] = h.split("?");
  const p = new URLSearchParams(qs || "");
  const d = /^\d{4}-\d{2}-\d{2}$/.test(p.get("d") || "") ? p.get("d") : null;
  return { parts: path.split("/").filter(Boolean), q: p.get("q") || "", d };
};
const href = (path, extra = {}) => {
  const { d } = route(); const p = new URLSearchParams(extra);
  if (d && !("d" in extra)) p.set("d", d);
  if (p.get("d") === "") p.delete("d");
  const s = p.toString(); return "#" + path + (s ? "?" + s : "");
};

// ---- the law on a date
const eventAt = d => { let i = -1; E.forEach((e, k) => { if (e.date <= d) i = k; }); return i; };
const verIdx = (key, ei) => { const vs = A[key].versions; let j = -1; vs.forEach((v, k) => { if (v.e <= ei) j = k; }); return j; };
const current = (key, ei) => { const j = verIdx(key, ei); const v = j >= 0 ? A[key].versions[j] : null; return v && !v.removed ? { v, j } : null; };
const isNew = e => E[e].kind === "new";  // the event that put a whole constitution in force
const isPre = k => k.endsWith("preamble");
const textChanges = (key, ei) => A[key].versions.filter(v => v.e <= ei && (v.diff || (!isNew(v.e) && !v.moved && !v.removed))).length;
const crumbParts = c => (c || "").split(" › ");

function groups(ei) {
  const gs = [];
  for (const key of ORDER) {
    const c = current(key, ei); if (!c) continue;
    const [part, chapter, section] = isPre(key) ? ["الديباجة"] : crumbParts(c.v.crumb);
    const id = part + "|" + (chapter || "");
    let g = gs[gs.length - 1];
    if (!g || g.id !== id) gs.push(g = { id, part, chapter, keys: [] });
    g.keys.push({ key, section, c });
  }
  return gs;
}
const short = s => s ? s.replace(/^(الباب|الفصل|الفرع)\s+\S+\s+/, "") : s;
const partName = s => { const m = s.match(/^(الباب\s+\S+)\s+(.*)$/); return m ? `${m[1]} · ${m[2]}` : s; };
const num = k => isPre(k) ? "" : k.replace(/^\d{4}\./, "").replace("-bis", " مكرر");
const range = g => { const ks = g.keys.map(x => x.key).filter(k => !isPre(k)); return ks.length ? (ks.length > 1 ? `${num(ks[0])}–${num(ks[ks.length - 1])}` : num(ks[0])) : ""; };

// ---- normalized search
const NORM = { "أ":"ا","إ":"ا","آ":"ا","ٱ":"ا","ى":"ي","ة":"ه","ؤ":"و","ئ":"ي" };
function norm(s) {
  let out = "", map = [];
  for (let i = 0; i < s.length; i++) {
    let ch = s[i];
    if (/[ً-ٰٟـ]/.test(ch)) continue;
    const code = ch.charCodeAt(0);
    if (code >= 0x660 && code <= 0x669) ch = String(code - 0x660);
    else if (code >= 0x6F0 && code <= 0x6F9) ch = String(code - 0x6F0);
    ch = NORM[ch] || ch;
    if (/\s/.test(ch)) { if (out.endsWith(" ")) continue; ch = " "; }
    out += ch; map.push(i);
  }
  return { out, map };
}

// ---- pieces
function topbar(q = "") {
  return `<div class="topbar">
    <button class="btn btn-icon tocbtn" id="tocbtn" aria-label="المحتويات">☰</button>
    <a class="brand" href="${href("/")}">دستور مصر <small>النص وتاريخه</small></a>
    <form class="input" id="search"><span>⌕</span><input name="q" value="${esc(q)}" placeholder="ابحث في المواد… مثلاً: مدة الرئاسة" aria-label="بحث"></form>
    <div class="spacer"></div>
    <a class="btn btn-ghost hide-sm" href="${href("/")}">النص</a>
    <a class="btn btn-ghost" href="${href("/changes")}">التعديلات</a>
    <a class="btn btn-ghost hide-sm" href="stories.html" title="مسودة مولّدة بالذكاء الاصطناعي، لم تُراجَع بعد">قصص · مسودة</a>
    <button class="btn btn-icon" id="theme" aria-label="الوضع الداكن">◐</button>
  </div>`;
}

function timebar(d) {
  const t0 = Date.parse(FIRST), t1 = Date.parse(TODAY), pos = x => Math.max(0, Math.min(100, (Date.parse(x) - t0) / (t1 - t0) * 100));
  const sel = d || TODAY;
  // Every event gets a mark; labels only where they don't crowd (years, new constitutions first).
  let lastTick = -99;
  const marks = E.map((e, i) => {
    const p = pos(e.date), label = E.length > 6 ? e.date.slice(0, 4) : fmt(e.date);
    const tick = (e.kind !== "amend" || E.length <= 6) && p - lastTick >= 6;
    if (tick) lastTick = p;
    return `<span class="mark ${e.date <= sel ? "on" : ""}" data-date="${e.date}" title="${esc(fmt(e.date) + " · " + e.title)}" style="inset-inline-start:${p}%"></span>` +
      (tick ? `<span class="tick" style="inset-inline-start:${p}%;transform:translateX(${p < 8 ? 0 : p > 92 ? 100 : 50}%)">${label}</span>` : "");
  }).join("");
  return `<div class="timebar ${d ? "past" : ""}">
    <span class="label">النص الساري في</span><span class="date">${d ? fmt(d) : "اليوم · " + fmt(TODAY)}</span>
    <div class="track"><div class="fill" style="inset-inline-start:0;width:${pos(sel)}%"></div>${marks}${d ? `<span class="now" style="inset-inline-start:${pos(d)}%"></span>` : ""}</div>
    <input type="date" id="date" min="${FIRST}" max="${TODAY}" value="${sel}" aria-label="اختر تاريخًا">
    ${d ? `<a class="btn btn-sm btn-primary" href="${href(route().parts.length ? "/" + route().parts.join("/") : "/", { d: "" })}">العودة إلى اليوم</a>` : ""}
  </div>`;
}

function badge(key, c) {
  if (isPre(key)) return "";
  const v = c.v, e = E[v.e];
  if (c.j > 0 && v.diff) return `<span class="badge badge-amended">عُدّلت في ${e.date.slice(0, 4)}</span>`;
  if (!isNew(v.e) && c.j === 0) return `<span class="badge badge-new">أُضيفت في ${e.date.slice(0, 4)}</span>`;
  const amended = A[key].versions.slice(0, c.j + 1).some(x => x.diff);
  return amended ? `<span class="badge badge-amended">عُدّلت</span>` : "";
}

function article(key, c, selected) {
  const v = c.v, showDiff = v.diff && diffOn.has(key);
  const paras = showDiff ? v.diff : v.text.split("\n").map(esc);
  return `<div class="art ${selected ? "sel" : ""}" id="art-${key}">
    <div class="art-head" ${isPre(key) ? 'style="display:none"' : ""}><a class="art-num" href="${href("/a/" + key)}">${esc(A[key].label)}</a>${badge(key, c)}<span class="spacer"></span>
      ${v.diff ? `<button class="btn btn-sm btn-ghost" data-diff="${key}" aria-pressed="${!!showDiff}">التغييرات</button>` : ""}</div>
    ${paras.map(p => `<p class="lawtext">${p}</p>`).join("")}
    ${showDiff ? `<p class="faint" style="font-size:13px;margin:4px 0 0">مقارنةً بالنص السابق · عدّلها: ${esc(E[v.e].author)} · سارية منذ ${fmt(E[v.e].date)}</p>` : ""}
  </div>`;
}

function history(key, ei) {
  const vs = A[key].versions, cj = verIdx(key, ei);
  const rows = vs.map((v, j) => {
    const e = E[v.e];
    const what = v.removed ? (E[v.e].kind === "amend" ? "أُلغيت" : "انتهى العمل بالدستور") : j === 0 ? (isNew(v.e) ? "النص الأصلي" : "أُضيفت") : v.diff ? "تعديل" : "تغيّر موضعها";
    const cls = j === cj ? "cur" : j > cj ? "later" : "";
    return { j, html: `<div class="event ${cls}"><span class="when">${fmt(e.date)}</span><span class="rail"><i ${j === cj ? "" : 'style="background:var(--ink-3)"'}></i></span><div><h4>${what}</h4><p>${esc(e.author)}</p></div></div>` };
  }).reverse().map(r => r.html).join("");
  return `<div class="muted" style="font-size:13px;margin-bottom:12px">تاريخ ${esc(A[key].label)}</div>${rows}
    <div class="card" style="margin-top:16px;font-size:13px"><div class="muted">المصدر</div>ويكي مصدر، ومسح ضوئي لمكتبة حقوق الإنسان بجامعة مينيسوتا · لم يُطابَق بعد مع الجريدة الرسمية</div>`;
}

// ---- views
function noConstitution(d, ei) {
  const e = E[ei];
  const msg = ei < 0 ? `لا نصوص في هذا الموقع قبل ${fmt(FIRST)}.`
    : `لم يكن هناك دستور ساري في هذا التاريخ. منذ ${fmt(e.date)}: ${esc(e.title)} (${esc(e.author)}).`;
  return `<div class="head">${topbar()}${timebar(d)}</div><div class="page"><div class="notice">${msg}</div>
    <p><a class="btn btn-sm" href="${href("/changes")}">كل التغييرات</a></p></div>`;
}

function reader(r) {
  const d = r.d, ei = eventAt(d || TODAY), gs = groups(ei);
  if (!gs.length) return noConstitution(d, ei);
  let key = r.parts[0] === "a" ? r.parts[1] : null;
  let notice = "";
  if (key && !A[key]) { notice = `لا توجد مادة بهذا الرقم.`; key = null; }
  if (key && !current(key, ei)) {
    const first = A[key].versions[0];
    notice = first.e > ei ? `${esc(A[key].label)} لم تكن موجودة في هذا التاريخ؛ أُضيفت في ${fmt(E[first.e].date)}.` : `${esc(A[key].label)} لم تعد سارية في هذا التاريخ.`;
    key = null;
  }
  const g = (key && gs.find(g => g.keys.some(x => x.key === key))) || gs[0];
  const sel = key || g.keys[0].key;
  let lastPart = null;
  const toc = gs.map(x => {
    const dot = x.keys.some(k => textChanges(k.key, ei) > 0 && (k.c.j > 0 || k.c.v.e > 0)) ? '<i class="dot"></i> ' : "";
    let head = "";
    if (x.chapter && x.part !== lastPart) head = `<div class="part">${esc(partName(x.part))}</div>`;
    lastPart = x.part;
    const name = x.chapter ? short(x.chapter) : partName(x.part);
    return head + `<a class="item ${x === g ? "on" : ""}" href="${href("/a/" + x.keys[0].key)}"><span>${dot}${esc(name)}</span><small>${range(x)}</small></a>`;
  }).join("") + `<div class="part faint" style="font-weight:400"><i class="dot"></i> فيه مواد عُدّلت حتى هذا التاريخ</div>`;
  let lastSection = null;
  const body = g.keys.map(({ key: k, section, c }) => {
    let sub = "";
    if (section && section !== lastSection) sub = `<p class="sub">${esc(section)}</p>`;
    lastSection = section;
    return sub + article(k, c, k === sel);
  }).join("");
  const title = g.chapter ? short(g.chapter) : (g.part === "الديباجة" ? "الديباجة" : short(g.part));
  const cname = `دستور ${E[ei].constitution}`;
  const crumb = esc(cname) + (g.chapter ? " · " + esc(partName(g.part)) : "");
  return `<div class="head">${topbar()}${timebar(d)}</div><div class="layout">
    <nav class="toc" id="toc">${toc}</nav>
    <main class="read">${notice ? `<div class="notice">${notice}</div>` : ""}
      ${crumb ? `<p class="crumb" style="margin:16px 0 0">${crumb}</p>` : ""}<h2 style="font-size:24px;margin:${crumb ? 4 : 16}px 0 4px">${esc(title)}</h2>${body}</main>
    <aside class="hist">${history(sel, ei)}</aside></div>`;
}

function changes(r) {
  const list = E.map((e, i) => ({ e, i })).reverse().map(({ e, i }) => {
    if (e.kind === "none") return `<div class="event"><span class="when">${fmt(e.date)}</span><span class="rail"><i style="background:var(--ink-3)"></i></span><div class="card" style="margin-bottom:20px">
      <h4>${esc(e.title)} <span class="badge">${esc(e.author)}</span></h4><p class="muted">لا دستور ساري بعد هذا التاريخ حتى التغيير التالي.</p></div></div>`;
    if (e.kind === "new") return `<div class="event"><span class="when">${fmt(e.date)}</span><span class="rail"><i style="background:var(--ink-3)"></i></span><div class="card" style="margin-bottom:20px">
      <h4>${esc(e.title)} <span class="badge">${esc(e.author)}</span></h4><p>${e.count} مادة</p><a class="btn btn-sm" href="${href("/", { d: e.date })}">قراءة النص الأصلي</a></div></div>`;
    const chip = (k, cls) => `<a class="badge ${cls}" href="${href("/a/" + k, { d: e.date })}">${num(k)}</a>`;
    const det = [...e.amended.map(k => {
        const v = A[k].versions.find(v => v.e === i);
        return `<details class="change"><summary>${esc(A[k].label)} <span class="badge badge-amended">تعديل</span></summary>${v.diff.map(p => `<p class="lawtext lawtext-sm">${p}</p>`).join("")}</details>`; }),
      ...e.added.map(k => {
        const v = A[k].versions.find(v => v.e === i);
        return `<details class="change"><summary>${esc(A[k].label)} <span class="badge badge-new">جديدة</span></summary>${v.text.split("\n").map(p => `<p class="lawtext lawtext-sm"><ins>${esc(p)}</ins></p>`).join("")}</details>`; })].join("");
    const counts = [e.amended.length && `${e.amended.length} مادة عُدّلت`, e.added.length && `${e.added.length} مواد جديدة`, e.removed.length && `${e.removed.length} أُلغيت`].filter(Boolean).join(" · ");
    return `<div class="event"><span class="when">${fmt(e.date)}</span><span class="rail"><i></i></span><div class="card" style="margin-bottom:20px">
      <h4>${esc(e.title)} <span class="badge badge-accent">${esc(e.author)}</span></h4><p>${counts}</p>
      <div class="chips">${e.amended.map(k => chip(k, "badge-amended")).join("")}${e.added.map(k => chip(k, "badge-new")).join("")}</div>
      ${det}</div></div>`;
  }).join("");
  const n = ORDER.filter(k => !isPre(k) && current(k, E.length - 1)).length;
  return `<div class="head">${topbar()}</div><div class="page changes-grid">
    <div><h1 style="font-size:28px;margin:0 0 4px">كيف تغيّر الدستور</h1><p class="muted" style="margin:0 0 28px">كل دستور وكل تعديل منذ دستور 1923، بتاريخ سريانه.</p>${list}</div>
    <aside><div class="card"><div class="muted" style="font-size:13px">اليوم</div><div style="font-size:28px;font-weight:600">${n} مادة سارية</div>
      <p class="muted" style="margin:4px 0 0;font-size:14px">آخر تغيير: ${fmt(E[E.length - 1].date)}</p></div>
      <div class="card" style="margin-top:12px;font-size:13px"><div class="muted">المصدر</div>ويكي مصدر، ومسح ضوئي لمكتبة حقوق الإنسان بجامعة مينيسوتا · لم يُطابَق بعد مع الجريدة الرسمية</div></aside></div>`;
}

function search(r) {
  const d = r.d, ei = eventAt(d || TODAY), q = r.q.trim();
  let body;
  if (!q) {
    const gs = groups(ei); const parts = []; gs.forEach(g => { const p = parts[parts.length - 1]; if (!p || p.part !== g.part) parts.push({ part: g.part, first: g.keys[0].key, keys: [...g.keys] }); else p.keys.push(...g.keys); });
    const sugg = ["مدة رئاسة الجمهورية", "المرأة", "مجلس الشيوخ", "حرية التعبير", "القضاء العسكري"];
    body = `<div style="text-align:center;padding-top:32px"><h1 style="font-size:30px;margin:0 0 20px">ابحث في دستور مصر</h1>
      <form class="input input-lg" id="search2"><span>⌕</span><input name="q" placeholder="كلمة أو عبارة…" style="flex:1;border:0;background:transparent;font:inherit;color:var(--ink);outline:none" autofocus></form>
      <div class="chips" style="justify-content:center;margin:14px 0 48px">${sugg.map(s => `<a class="badge" href="${href("/search", { q: s })}">${s}</a>`).join("")}</div></div>
      <div class="muted" style="font-size:13px;margin-bottom:10px">تصفح حسب الباب</div>
      <div class="grid4">${parts.map(p => `<a class="card" href="${href("/a/" + p.first)}"><b>${esc(p.part.split(" ").slice(0, 2).join(" "))}</b><div class="muted">${esc(p.part.split(" ").slice(2).join(" "))}</div></a>`).join("")}</div>`;
  } else {
    const nq = norm(q).out.trim(); const res = [];
    for (const key of ORDER) {
      const c = current(key, ei); if (!c) continue;
      const t = c.v.text, n = norm(t), at = n.out.indexOf(nq);
      const numHit = key.replace("-bis", "") === nq.replace(/^(الماده|ماده)\s*/, "");
      if (at < 0 && !numHit) continue;
      let snip = esc(t.slice(0, 160)) + (t.length > 160 ? "…" : "");
      if (at >= 0) {
        const s = n.map[at], e = n.map[at + nq.length - 1] + 1, a = Math.max(0, s - 70), b = Math.min(t.length, e + 90);
        snip = (a > 0 ? "…" : "") + esc(t.slice(a, s)) + "<mark>" + esc(t.slice(s, e)) + "</mark>" + esc(t.slice(e, b)) + (b < t.length ? "…" : "");
      }
      res.push({ key, c, snip, numHit });
    }
    res.sort((x, y) => y.numHit - x.numHit);
    body = `<h1 style="font-size:22px;margin:0 0 4px">نتائج «${esc(q)}»</h1><p class="muted" style="margin:0 0 20px">${res.length} مادة · في النص الساري ${d ? "في " + fmt(d) : "اليوم"}</p>
      <div class="results">${res.map(x => `<a class="card" href="${href("/a/" + x.key)}"><div class="art-head"><span class="art-num">${esc(A[x.key].label)}</span>${badge(x.key, x.c)}<span class="crumb">${esc(crumbParts(x.c.v.crumb).map(short).join(" › "))}</span></div><p class="lawtext lawtext-sm" style="margin:0">${x.snip}</p></a>`).join("") || `<p>لا نتائج. جرّب كلمة أقصر.</p>`}</div>`;
  }
  return `<div class="head">${topbar(q)}${timebar(d)}</div><div class="page" style="max-width:860px">${body}</div>`;
}

// ---- render + events
function render() {
  const r = route();
  app.innerHTML = r.parts[0] === "changes" ? changes(r) : r.parts[0] === "search" ? search(r) : reader(r);
  document.title = "دستور مصر · النص وتاريخه";
  const head = app.querySelector(".head"); if (head) app.style.setProperty("--head-h", head.offsetHeight + "px");
  const sel = r.parts[0] === "a" && document.getElementById("art-" + r.parts[1]);
  if (sel) sel.scrollIntoView({ block: "start" }); else scrollTo(0, 0);
}
app.addEventListener("click", ev => {
  const t = ev.target.closest("[data-diff],[data-date],#theme,#tocbtn"); if (!t) return;
  if (t.dataset.diff) { const k = t.dataset.diff; diffOn.has(k) ? diffOn.delete(k) : diffOn.add(k); const y = scrollY; render(); scrollTo(0, y); }
  else if (t.dataset.date) location.hash = href("/" + route().parts.join("/"), { d: t.dataset.date }).slice(1);
  else if (t.id === "theme") { store.set("theme", dark() ? "light" : "dark"); applyTheme(); }
  else if (t.id === "tocbtn") document.getElementById("toc")?.classList.toggle("open");
});
app.addEventListener("change", ev => {
  if (ev.target.id === "date" && ev.target.value) {
    const v = ev.target.value < FIRST ? FIRST : ev.target.value;
    location.hash = href("/" + route().parts.join("/"), { d: v >= TODAY ? "" : v }).slice(1);
  }
});
app.addEventListener("submit", ev => {
  ev.preventDefault(); const q = new FormData(ev.target).get("q").trim();
  if (q) location.hash = href("/search", { q }).slice(1);
});
addEventListener("hashchange", render);
applyTheme(); render();
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
