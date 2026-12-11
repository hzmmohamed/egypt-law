#!/usr/bin/env python3
"""Generate the story views (draft) from data/stories.json.

Usage: python3 tools/stories.py [--offline] [out=site/stories.html]

--offline leaves out the web-font link (for tests in sandboxes without network).

Writes one self-contained HTML file: data (data/stories.json, computed by the
Kedro pipeline `stories`), styles (design/_kit/kit.css) and script inline.
Arabic, RTL, light and dark, phone and desktop. Same approach as tools/site.py.

These views are AI-generated drafts, not reviewed narratives: every view says so.
Design: design/stories/stories.html, decisions in design/stories/decision.md.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "design" / "_kit" / "kit.css"
DATA = ROOT / "data" / "stories.json"


def main():
    args = sys.argv[1:]
    offline = "--offline" in args
    args = [a for a in args if a != "--offline"]
    out = Path(args[0]) if args else ROOT / "site" / "stories.html"
    data = json.loads(DATA.read_text(encoding="utf-8"))
    tpl = (
        re.sub(
            r'<link rel="(preconnect|stylesheet)"[^>]*fonts\.g[^>]*>\n', "", TEMPLATE
        )
        if offline
        else TEMPLATE
    )
    page = tpl.replace("/*KIT*/", KIT.read_text(encoding="utf-8")).replace(
        "/*DATA*/",
        json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
            "</", "<\\/"
        ),
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"{out}: {len(page) // 1024} KB")


TEMPLATE = r"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>قصص الدساتير · مسودة</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" media="print" onload="this.media='all'" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600&family=Noto+Naskh+Arabic:wght@400;600&display=swap">
<style>
/*KIT*/
html, body { margin: 0; }
body { background: #FBFAF7; }
.app { min-height: 100vh; overflow-x: clip; }
.app a { color: inherit; text-decoration: none; }
.app button { font: inherit; cursor: pointer; }
.app .btn-on { background: var(--accent-soft); color: var(--accent); border-color: transparent; }
.app .story { max-width: 1240px; margin: 0 auto; padding: 24px 48px 64px; }
.app .kicker { color: var(--accent); font-weight: 600; font-size: 13px; }
.app h1.st { font-size: 30px; line-height: 1.3; margin: 2px 0 6px; }
.app .lede { color: var(--ink-2); font-size: 16px; margin: 0 0 18px; max-width: 70ch; }
.app .src { font-size: 12px; color: var(--ink-3); margin: 14px 0 0; }
.app .card.pad0 { padding: 14px 24px 10px; }
.app .cardhead { display: flex; gap: 10px; align-items: baseline; margin-bottom: 6px; font-size: 14px; }
.app .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 16px; font-size: 14px; }
.app .grid-r { display: grid; grid-template-columns: minmax(0, 1fr) 420px; gap: 20px; align-items: start; }
.app .center { max-width: 640px; margin: 0 auto; }
.app .explain { display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 13px; color: var(--ink-2); margin: 12px 0; }
.app .explain span { display: inline-flex; align-items: center; gap: 6px; }
.app .toolrow { display: flex; gap: 12px; align-items: center; margin-bottom: 12px; flex-wrap: wrap; }
.app .strip-head { padding: 10px 24px; margin-bottom: 10px; }
.app .strip-head .faint { font-size: 12px; }

/* Draft label (every view) */
.app .draft { display: flex; gap: 10px; align-items: flex-start; margin: 0 0 18px; padding: 10px 14px; border-radius: var(--radius); background: var(--amend-bg); color: var(--ink); border: 1px solid color-mix(in srgb, var(--amend) 35%, transparent); font-size: 14px; }
.app .draft b { color: var(--amend); }
.app .draft .muted { font-size: 13px; }
.app .caveat { font-size: 12px; color: var(--ink-3); margin: 6px 0 0; }
.app .caveat::before { content: "⚠ "; color: var(--amend); }

/* Century strip (2A) */
.app .tl { position: relative; }
.app .tl .ctr { transform: translateX(50%); }
.app .cs-seg, .app .cs-gap, .app .cs-unsure, .app .cs-tick, .app .cs-lab, .app .cs-tl, .app .cs-yr, .app .cs-mark { position: absolute; }
.app .cs-seg { display: flex; align-items: center; justify-content: center; overflow: hidden; white-space: nowrap; font-size: 13px; font-weight: 600; box-shadow: inset -1px 0 0 var(--surface), inset 1px 0 0 var(--surface); }
.app .cs-seg.nolab { font-size: 0; }
.app .cs-seg small { font-weight: 400; margin-inline-start: 4px; opacity: .8; }
.app .cs-click .cs-seg, .app .cs-click .cs-gap { cursor: pointer; }
.app .cs-seg.on { outline: 2px solid var(--ink); outline-offset: -2px; z-index: 1; }
.app .s1 { background: var(--accent); color: var(--accent-ink); }
.app .s2 { background: color-mix(in srgb, var(--accent) 40%, var(--surface)); color: var(--ink); }
.app .prov { background: color-mix(in srgb, var(--accent) 12%, var(--surface)); color: var(--ink); box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--accent) 60%, transparent); }
.app .gap, .app .cs-gap { background: repeating-linear-gradient(45deg, color-mix(in srgb, var(--ink-3) 55%, transparent) 0 1px, transparent 1px 5px) var(--surface-2); }
.app .cs-unsure, .app .unsure { background: repeating-linear-gradient(90deg, var(--surface) 0 2px, transparent 2px 5px); opacity: .75; pointer-events: none; }
.app .unsure { background-color: var(--accent); }
.app .cs-tick { width: 3px; margin-inline-start: -1.5px; background: var(--amend); border-radius: 0 0 2px 2px; }
.app .cs-tl { font-size: 11px; color: var(--amend); white-space: nowrap; font-weight: 500; }
.app .cs-lab { font-size: 11px; font-weight: 600; color: var(--ink-2); white-space: nowrap; }
.app .cs-yr { font-size: 11px; color: var(--ink-3); white-space: nowrap; }
.app .tl .edge-e { transform: translateX(100%); }
.app .cs-mark { width: 4px; margin-inline-start: -2px; border-radius: 2px; background: var(--ink); box-shadow: 0 0 0 2px var(--surface); }
.app .lg { display: grid; gap: 0; font-size: 14px; margin-top: 4px; }
.app .lg-row { display: grid; grid-template-columns: 14px minmax(0, 1fr) auto; gap: 10px; align-items: center; padding: 6px 0; border-bottom: 1px solid var(--line); }
.app .lg-row button { all: unset; cursor: pointer; }
.app .lg-n { font-size: 12px; white-space: nowrap; }
.app .lg-sw { display: inline-block; width: 14px; height: 14px; border-radius: 3px; }
.app .sw-tick { display: inline-block; width: 3px; height: 14px; background: var(--amend); }

/* Words (4A) */
.app .wd-row { display: grid; grid-template-columns: var(--labw) minmax(0, 1fr) 44px; align-items: end; gap: 0 12px; border-bottom: 1px solid var(--line); padding: 4px 0; height: 46px; }
.app .wd-lab { display: flex; flex-direction: column; font-size: 14px; line-height: 1.25; align-self: center; min-width: 0; }
.app .wd-lab .faint { font-size: 11px; }
.app .wd-track { position: relative; height: 100%; }
.app .wd-track .cs-gap { top: 0; bottom: 0; opacity: .5; }
.app .wd-bar { position: absolute; bottom: 0; min-height: 1px; background: color-mix(in srgb, var(--accent) 70%, var(--surface)); }
.app .wd-bar.zero { min-height: 0; }
.app .wd-max { font-size: 11px; align-self: center; }
.app .wd-axis { height: auto; align-items: start; padding: 8px 0; }
.app .wd-search { background: var(--amend-bg); }
.app .wd-search .wd-bar { background: var(--amend); }
.app .search-in { width: 360px; max-width: 100%; }
.app .search-in input { flex: 1; border: 0; background: transparent; font: inherit; color: var(--ink); outline: none; min-width: 0; }
.app .tabs button { all: unset; padding: 5px 12px; border-radius: var(--radius-sm); font-size: 13px; color: var(--ink-2); cursor: pointer; }
.app .tabs button.on { background: var(--surface); color: var(--ink); box-shadow: var(--shadow); font-weight: 500; }
.app .patterns { font-size: 13px; }
.app .patterns code { direction: ltr; unicode-bidi: isolate; font-size: 12px; background: var(--surface-2); padding: 0 4px; border-radius: 3px; }
.app details { margin-top: 12px; }
.app summary { cursor: pointer; color: var(--ink-2); font-size: 14px; }

/* Presidency (3B) */
.app .tbl { display: grid; border-top: 1px solid var(--line); }
.app .tb-row { display: grid; grid-template-columns: 170px 60px 210px minmax(0, 1fr); gap: 16px; align-items: start; padding: 12px 0; border-bottom: 1px solid var(--line); font-size: 14px; }
.app .tb-q { margin: 0; font-size: 16px; line-height: 1.8; }
.app .tb-g { font-size: 12px; margin-top: 4px; }
.app .tbs { display: inline-flex; gap: 3px; align-items: center; }
.app .tb { display: inline-flex; align-items: center; justify-content: center; height: 20px; border-radius: 3px; background: var(--accent); color: var(--accent-ink); font-size: 11px; font-style: normal; font-weight: 600; }
.app .tb-open { width: 22px; background: color-mix(in srgb, var(--accent) 22%, transparent); border: 1px dashed var(--accent); }
.app .tb-more { color: var(--accent); font-weight: 700; }
.app .tb-na { width: 66px; background: none; border: 1px dashed var(--ink-3); }
.app .hl { background: var(--accent-soft); color: var(--accent); font-weight: 600; border-radius: 3px; padding: 0 2px; }
.app .trans { margin-top: 8px; padding: 8px 10px; border-radius: var(--radius-sm); background: var(--amend-bg); color: var(--ink); font-size: 14px; }
.app .trans b { color: var(--amend); }

/* Borrowing (5B) */
.app .b-near { background: var(--accent); color: var(--accent-ink); }
.app .b-ad { background: color-mix(in srgb, var(--accent) 40%, var(--surface)); color: var(--ink); }
.app .b-new { background: var(--surface-2); color: var(--ink-2); box-shadow: inset 0 0 0 1px var(--line); }
.app .br { display: grid; gap: 6px; }
.app .br-row { all: unset; display: grid; grid-template-columns: 230px minmax(0, 1fr) 70px; gap: 12px; align-items: center; font-size: 13px; cursor: pointer; padding: 3px 4px; border-radius: var(--radius-sm); }
.app .br-row:hover, .app .br-row.on { background: var(--accent-soft); }
.app .br-bar { display: flex; height: 26px; border-radius: 3px; overflow: hidden; }
.app .br-bar i { display: flex; align-items: center; justify-content: center; font-style: normal; font-size: 12px; font-weight: 600; overflow: hidden; }
.app .br-cmp { margin-top: 8px; padding-top: 10px; border-top: 1px dashed var(--line); border-radius: 0; }
.app .pairs { font-size: 14px; }
.app .pair { padding: 8px 0; border-bottom: 1px solid var(--line); }
.app .pair .lawtext { margin: 2px 0 0; }

/* Date card (6A) */
.app .dc6 { padding: 20px; }
.app .dc6 label { display: block; font-size: 13px; margin-bottom: 6px; }
.app .dc6 .input-lg { color: var(--ink); }
.app .dc6 input[type=date] { flex: 1; border: 0; background: transparent; font: inherit; color: var(--ink); outline: none; min-width: 0; }
.app .dc6-res { margin: 16px 0 10px; }
.app .dc6-big { font-size: 26px; font-weight: 600; line-height: 1.3; }
.app .row-btns { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px; }

/* Index */
.app .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
.app .cards a.card { display: block; }
.app .cards a.card:hover { border-color: var(--accent); }
.app .cards h3 { margin: 2px 0 4px; font-size: 18px; }
.app .cards p { margin: 0; color: var(--ink-2); font-size: 14px; }

@media (max-width: 760px) {
  .app .topbar { padding: 0 8px; gap: 4px; height: 56px; }
  .app .topbar .btn-ghost { padding: 0 8px; }
  .app .brand { font-size: 15px; }
  .app .brand small, .app .hide-sm { display: none; }
  .app .story { padding: 16px 16px 48px; }
  .app h1.st { font-size: 22px; line-height: 1.35; }
  .app .lede { font-size: 14px; margin-bottom: 12px; }
  .app .card.pad0, .app .strip-head { padding: 10px 12px; }
  .app .grid2, .app .grid-r { grid-template-columns: minmax(0, 1fr); }
  .app .cs-yr.odd, .app .cs-tl.minor { display: none; }
  .app .wd-row { grid-template-columns: minmax(0, 1fr) 30px; grid-template-rows: 18px 1fr; height: 58px; }
  .app .wd-lab { grid-column: 1 / -1; flex-direction: row; gap: 8px; align-items: baseline; white-space: nowrap; overflow: hidden; }
  .app .wd-track, .app .wd-axis > :nth-child(2) { grid-column: 1; }
  .app .wd-axis { grid-template-rows: auto; height: auto; }
  .app .wd-axis .wd-lab { display: none; }
  .app .tb-row { grid-template-columns: minmax(0, 1fr) auto; gap: 6px 10px; }
  .app .tb-row > :nth-child(3), .app .tb-row > :nth-child(4) { grid-column: 1 / -1; }
  .app .tb-q { font-size: 15px; line-height: 1.75; }
  .app .br-row { grid-template-columns: minmax(0, 1fr) 64px; grid-template-rows: auto 22px; gap: 2px 8px; }
  .app .br-lab { grid-column: 1 / -1; }
  .app .br-bar { height: 22px; }
  .app .br-bar i { font-size: 11px; }
  .app .br-n { white-space: nowrap; font-size: 11px; }
  .app .dc6 { padding: 14px; }
  .app .dc6-big { font-size: 22px; }
  .app .lawtext { font-size: 17px; line-height: 1.9; }
}
</style>
</head>
<body>
<div class="app" id="app"></div>
<script type="application/json" id="data">/*DATA*/</script>
<script>
(() => {
const D = JSON.parse(document.getElementById("data").textContent);
window.STORIES = D;  // read by site/stories-test.html
const ST = D.states, PER = D.strip.periods, TICKS = D.strip.ticks, F = D.strip.facts;
const iso = t => `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, "0")}-${String(t.getDate()).padStart(2, "0")}`;
const TODAY = iso(new Date()), FIRST = F.first;
const MONTHS = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"];
const fmt = d => { const [y, m, dd] = d.split("-"); return `${+dd} ${MONTHS[m - 1]} ${y}`; };
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const n = x => Number(x).toLocaleString("en-US");
const days = (a, b) => Math.round((Date.parse(b) - Date.parse(a)) / 864e5);
const yr = d => +d.slice(0, 4);
const app = document.getElementById("app");
// Arabic count words: 3-10 plural, 11-99 accusative singular, else singular.
const cnt = (x, one, few, many) => { const r = x % 100; return `${n(x)} ${r >= 3 && r <= 10 ? few : r >= 11 ? many : one}`; };
const dayW = x => cnt(x, "يوم", "أيام", "يومًا");
const DRAFT = "مسودة مولّدة بالذكاء الاصطناعي، لم تُراجَع بعد";

// ---- theme (same key as the reader, so the choice is shared)
const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } },
                set(k, v) { try { localStorage.setItem(k, v); } catch {} } };
const dark = () => (store.get("theme") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")) === "dark";
const applyTheme = () => { app.classList.toggle("dark", dark()); document.body.style.background = dark() ? "#151513" : "#FBFAF7"; };

// ---- normalisation (same rules as the pipeline's norm())
const NORM = { "أ":"ا","إ":"ا","آ":"ا","ٱ":"ا","ى":"ي","ة":"ه","ؤ":"و","ئ":"ي" };
function norm(s) {
  let out = "";
  for (let ch of s) {
    if (/[ً-ٰٟـ]/.test(ch)) continue;
    const c = ch.charCodeAt(0);
    if (c >= 0x660 && c <= 0x669) ch = String(c - 0x660);
    else if (c >= 0x6F0 && c <= 0x6F9) ch = String(c - 0x6F0);
    ch = NORM[ch] || ch;
    if (/\s/.test(ch)) { if (out.endsWith(" ")) continue; ch = " "; }
    out += ch;
  }
  return out.trim();
}

// ---- texts and states
const stateOf = doc => ST.find(s => s.document === doc);
function docName(doc) {
  const s = stateOf(doc);
  if (!s) return doc;
  const base = `دستور ${s.constitution}${s.provisional ? " المؤقت" : ""}`;
  return s.kind === "amend" ? `دستور ${s.constitution} بعد تعديل ${yr(s.date)}` : base;
}
const stateAt = d => { let k = -1; ST.forEach((s, i) => { if (s.date <= d) k = i; }); return k; };
const periodOf = s => PER.find(p => p.start <= s.date && (!p.end || s.date < p.end));
const endOrToday = x => x || TODAY;

// AI-transcription caveat for a set of texts in force.
function aiNote(docs) {
  const hit = [...new Set(docs)].filter(d => D.provenance[d] && D.provenance[d].ai_words);
  if (!hit.length) return "";
  const P = D.provenance, full = hit.filter(d => P[d].ai_words === P[d].words);
  const bits = hit.map(d => full.includes(d) ? `${docName(d)} كله` : `${docName(d)} (${P[d].ai_articles} مادة)`);
  return `<p class="caveat" data-ai="${hit.join(" ")}">بعض النصوص هنا نسخها نموذج ذكاء اصطناعي من صور الوثائق ولم يراجعها إنسان بعد، فقد تختلف كلمات عن الأصل: ${bits.join("، ")}.</p>`;
}
const AI_ART = `<p class="caveat">نُقل نص هذه المادة آليًا من صورة الوثيقة، ولم يراجعه إنسان بعد.</p>`;

// ---- the century strip: 1923 at the right (decision 1A), dir=rtl
const span = () => days(FIRST, TODAY);
const pos = d => Math.max(0, Math.min(100, days(FIRST, d) / span() * 100));
const pct = x => x.toFixed(3) + "%";
function strip(o = {}) {
  const h = o.h ?? 40, top = o.top ?? 0, full = !!o.full;
  let out = "", shade = {};
  PER.forEach((p, i) => {
    const a = pos(p.start), w = pos(endOrToday(p.end)) - a;
    const style = `inset-inline-start:${pct(a)};width:${pct(w)};top:${top}px;height:${h}px`;
    if (p.kind === "gap") {
      out += `<div class="cs-gap" data-p="${i}" style="${style}" title="لا دستور ساري · ${dayW(p.days)}"></div>`;
    } else {
      const lab = full ? `${p.constitution}${p.provisional ? " <small>مؤقت</small>" : ""}` : "";
      const tip = `دستور ${p.constitution} · ${fmt(p.start)} – ${p.end ? fmt(p.end) : "اليوم"}`;
      out += `<div class="cs-seg ${p.shade}${o.sel === i ? " on" : ""}" data-p="${i}" data-c="${p.constitution}" style="${style}" title="${tip}">${lab}</div>`;
      if (full && w < 2.4) out += `<span class="cs-lab ctr" style="inset-inline-start:${pct(a + w / 2)};top:${top - 19}px">${p.constitution}</span>`;
    }
  });
  for (const u of D.strip.uncertain) {
    const a = pos(u.date), b = pos(new Date(Date.parse(u.date) + u.span_days * 864e5).toISOString().slice(0, 10));
    out += `<div class="cs-unsure" style="inset-inline-start:${pct(a)};width:${pct(b - a)};top:${top}px;height:${h}px" title="${esc(u.note)}"></div>`;
  }
  if (o.ticks !== false) {
    const max = Math.max(...TICKS.map(t => t.words));
    const labs = [];
    for (const t of TICKS) {
      const th = full ? Math.round(8 + 32 * Math.sqrt(t.words / max)) : 6;
      out += `<i class="cs-tick" data-tick="${t.date}" style="inset-inline-start:${pct(pos(t.date))};top:${top + h}px;height:${th}px" title="تعديل ${yr(t.date)} · ${dayW(t.words)} (كلمات مضافة ومحذوفة)"></i>`;
      if (full) {
        const last = labs[labs.length - 1], x = pos(t.date);
        if (last && x - last.x1 < 3) { last.x1 = x; last.txt += " · " + yr(t.date); last.y = Math.max(last.y, th); }
        else labs.push({ x0: x, x1: x, txt: String(yr(t.date)), y: th });
      }
    }
    for (const l of labs) out += `<span class="cs-tl ctr" style="inset-inline-start:${pct((l.x0 + l.x1) / 2)};top:${top + h + l.y + 1}px">${l.txt}</span>`;
  }
  if (o.mark) out += `<i class="cs-mark" style="inset-inline-start:${pct(pos(o.mark))};top:${top - 4}px;height:${h + 8}px"></i>`;
  let H = top + h + (o.ticks === false ? 0 : full ? 62 : 8);
  if (o.years) {
    out += `<span class="cs-yr" style="inset-inline-start:0;top:${H}px">${yr(FIRST)}</span>`;
    for (let y = Math.ceil((yr(FIRST) + 1) / 10) * 10; y <= yr(TODAY); y += 10) {
      const x = pos(`${y}-01-01`);
      if (x > 4 && x < 90) out += `<span class="cs-yr ctr${(y / 10) % 2 ? " odd" : ""}" style="inset-inline-start:${pct(x)};top:${H}px">${y}</span>`;
    }
    out += `<span class="cs-yr edge-e" style="inset-inline-start:100%;top:${H}px">اليوم</span>`;
    H += 18;
  }
  return `<div class="tl cs${o.full ? "" : " cs-sm"}${o.click ? " cs-click" : ""}" dir="rtl" style="height:${H}px">${out}</div>`;
}
// Hide labels that don't fit their segment (phone widths).
const fitLabels = () => document.querySelectorAll(".cs-seg").forEach(el => {
  el.classList.remove("nolab");
  if (el.textContent && el.scrollWidth > el.clientWidth + 1) el.classList.add("nolab");
});

// ---- shell
const topbar = view => `<div class="topbar">
  <a class="brand" href="index.html">دستور مصر <small>النص وتاريخه</small></a>
  <div class="spacer"></div>
  <a class="btn btn-ghost" href="index.html">القارئ</a>
  <a class="btn ${view === "home" ? "btn-on" : "btn-ghost"}" href="#/">قصص · مسودة</a>
  <button class="btn btn-icon" id="theme" aria-label="الوضع الداكن">◐</button>
</div>`;
const draft = () => `<div class="draft" role="note" data-draft><span>⚠</span><div><b>${DRAFT}</b><div class="muted">كتب نموذج ذكاء اصطناعي نصوص هذه القصة من بيانات المشروع، والأرقام محسوبة آليًا. لم يراجع إنسان صياغتها ولا إطارها بعد.</div></div></div>`;
const page = (view, body) => `${topbar(view)}<main class="story" data-view="${view}">${draft()}${body}</main>`;

// ---- views
const STORIES = [
  { id: "strip", kicker: "شريط القرن", title: "الدساتير على خط واحد", text: `كل دستور وكل فترة بلا دستور وكل تعديل منذ ${yr(FIRST)}، بطول مدته.` },
  { id: "presidency", kicker: "مدة الرئاسة", title: "مدة الرئاسة في نصوص الدساتير", text: "كم سنة مدة الرئاسة وكم مرة يجوز تجديدها، كما وردت في كل نص." },
  { id: "words", kicker: "كلمات تأتي وتذهب", title: "كلمات في النصوص عبر القرن", text: "كم مرة ترد كلمات مختارة في النص الساري، وابحث عن أي كلمة." },
  { id: "lineage", kicker: "النقل بين الدساتير", title: "ما أخذه كل دستور من سلفه", text: "لكل دستور جديد: كم مادة جاءت شبه حرفية من الدستور السابق، وكم مادة جديدة." },
  { id: "date", kicker: "الدستور في يومك", title: "أي دستور كان ساريًا في يوم ما؟", text: "اكتب تاريخًا، يوم ميلادك مثلًا، واقرأ إحدى مواد الدستور الساري يومها." },
];

function home() {
  return page("home", `<div class="kicker">قصص · مسودة</div><h1 class="st">قصص من تاريخ الدساتير المصرية</h1>
    <p class="lede">${F.constitutions} دساتير و${F.gaps} فترات بلا دستور منذ ${yr(FIRST)}. كل قصة تقرأ من نصوص المشروع نفسها.</p>
    <div class="card pad0" style="margin-bottom:16px">${strip({ h: 16, ticks: true })}</div>
    <div class="cards">${STORIES.map(s => `<a class="card" href="#/${s.id}" data-story="${s.id}"><div class="kicker">${s.kicker}</div><h3>${s.title}</h3><p>${s.text}</p></a>`).join("")}</div>`);
}

function legend() {
  return `<div class="explain"><span><i class="lg-sw s1"></i> دستور ساري</span><span><i class="lg-sw prov"></i> دستور مؤقت</span><span><i class="lg-sw gap"></i> لا دستور ساري (حكمت إعلانات دستورية أو أوامر لم تُضَف بعد)</span><span><i class="sw-tick"></i> تعديل · الطول = الكلمات المضافة والمحذوفة (جذر تربيعي)</span><span><i class="lg-sw unsure"></i> تاريخ نفاذ غير مؤكد</span></div>`;
}

function periodCard(i) {
  const p = PER[i];
  const d = p.end ? p.days : days(p.start, TODAY);
  if (p.kind === "gap") return `<div class="card" id="pcard"><div class="faint">فترة بلا دستور</div><b>من ${fmt(p.start)} إلى ${fmt(p.end)}</b> · ${dayW(d)}<br><span class="muted">${esc(p.act)}</span></div>`;
  const am = TICKS.filter(t => t.date >= p.start && (!p.end || t.date < p.end));
  const notes = ST.filter(s => s.date >= p.start && (!p.end || s.date < p.end) && s.date_note).map(s => `<li>${fmt(s.date)}: ${esc(s.date_note)}</li>`).join("");
  return `<div class="card" id="pcard" data-c="${p.constitution}"><div class="faint">${p.provisional ? "دستور مؤقت" : "دستور"}</div><b>دستور ${p.constitution}</b> · من ${fmt(p.start)} إلى ${p.end ? fmt(p.end) : "اليوم"} · ${dayW(d)}${p.end ? "" : " حتى اليوم"}
    <br><span class="muted">${am.length ? `عُدّل ${am.length === 1 ? "مرة واحدة" : `${am.length} مرات`}: ${am.map(t => `${yr(t.date)} (${n(t.words)} كلمة في ${n(t.articles)} مادة)`).join("، ")}` : "لم يُعدَّل في هذه الفترة"}</span>
    ${notes ? `<details><summary>عن التواريخ</summary><ul class="muted" style="font-size:13px;margin:6px 0 0;padding-inline-start:18px">${notes}</ul></details>` : ""}
    <div class="row-btns"><a class="btn btn-sm btn-primary" href="index.html#/?d=${p.start}">افتح في القارئ</a></div></div>`;
}

let selPeriod = null;
function stripView() {
  if (selPeriod === null) selPeriod = PER.reduce((b, p, i) => p.kind === "text" && (p.days || 0) > (PER[b].days || 0) ? i : b, 0);
  const lt = F.longest_text, sc = F.shortest_constitution;
  const share = (F.gap_days / span() * 100).toFixed(1);
  const rows = PER.map((p, i) => {
    const d = p.end ? p.days : days(p.start, TODAY);
    const name = p.kind === "gap" ? "لا دستور" : `دستور ${p.constitution}${p.provisional ? " (مؤقت)" : ""}`;
    return `<div class="lg-row" data-row="${i}"><i class="lg-sw ${p.kind === "gap" ? "gap" : p.shade}"></i><button data-p="${i}"><b>${name}</b> <span class="faint">${yr(p.start)}–${p.end ? yr(p.end) : "اليوم"}</span></button><span class="lg-n faint">${dayW(d)}</span></div>`;
  }).join("");
  return page("strip", `<div class="kicker">شريط القرن</div>
    <h1 class="st">${F.constitutions} دساتير، و${F.gaps} فترات بلا دستور</h1>
    <p class="lede">منذ ${fmt(FIRST)} عرفت مصر ${F.constitutions} دساتير، ${F.provisional} منها مؤقتة، وتخللتها ${F.gaps} فترات لم يكن فيها دستور ساري. الزمن يجري من اليمين (${yr(FIRST)}) إلى اليسار (اليوم).</p>
    <div class="card pad0"><div class="cardhead"><b>شريط القرن</b><span class="faint">من ${yr(FIRST)} إلى اليوم · اضغط على جزء لتفاصيله</span></div>${strip({ full: true, h: 40, top: 20, years: true, click: true, sel: selPeriod })}</div>
    ${legend()}
    <div class="grid2">${periodCard(selPeriod)}
      <div class="card"><div class="faint">أطول وأقصر</div>أطول نص بقي دون تعديل ثم انتهى: ${docName(lt.document)}، <b>${dayW(lt.days)}</b> (${fmt(lt.start)} – ${fmt(lt.end)}).<br>أقصر دستور: ${sc.constitution}، <b>${dayW(sc.days)}</b>.<br><span class="muted">بلا دستور: ${dayW(F.gap_days)}، أي ${share}% من المدة منذ ${yr(FIRST)}.</span></div></div>
    <div class="card" style="margin-top:16px"><div class="lg">${rows}</div></div>
    ${aiNote(TICKS.flatMap(t => [t.document]))}
    <p class="src">المصدر: تواريخ النفاذ في سجل المشروع (conf/base/parameters_timeline.yml). بعض التواريخ تاريخ الإصدار لا النفاذ، وتظهر ملاحظاتها في بطاقة كل دستور. عدد كلمات كل تعديل: الكلمات المضافة والمحذوفة مادة بمادة.</p>`);
}

// ---- presidency (3B)
function blocks(r) {
  if (!r.key) return `<span class="tbs"><i class="tb tb-na"></i></span>`;
  const w = r.term_years * 11;
  const solid = r.terms || 1;
  let b = Array.from({ length: solid }, () => `<i class="tb" style="width:${w}px">${r.term_years}</i>`).join("");
  if (r.terms === null) b += `<i class="tb tb-open"></i><i class="tb tb-open"></i><span class="tb-more">…</span>`;
  return `<span class="tbs" data-solid="${solid}">${b}</span>`;
}
function highlighted(text, spans) {
  let out = "", at = 0;
  for (const [a, b] of spans) {
    if (a < at || b > text.length) continue;
    out += esc(text.slice(at, a)) + `<b class="hl">${esc(text.slice(a, b))}</b>`; at = b;
  }
  return (out + esc(text.slice(at))).replace(/\n/g, "<br>");
}
const diffHtml = ops => ops.map(([op, t]) => op === 0 ? esc(t) : op < 0 ? `<del>${esc(t)}</del>` : `<ins>${esc(t)}</ins>`).join(" ");
function presidencyView() {
  const P = D.presidency;
  const rows = P.rows.map(r => {
    const when = `${yr(r.start)}–${r.end ? yr(r.end) : "اليوم"}`;
    const quote = !r.key ? `<span class="faint">لم نجد في هذا النص مادة تحدد مدة الرئاسة.</span>`
      : (r.diff ? diffHtml(r.diff) : highlighted(r.quote, r.highlights));
    const trans = r.transitional.map(t => `<div class="trans"><b>المادة ${t.key.replace("-bis", " مكرر")} · حكم انتقالي</b> ${esc(t.text)}</div>`).join("");
    return `<div class="tb-row" data-doc="${r.document}" data-key="${r.key || ""}" data-years="${r.term_years || ""}" data-terms="${r.terms ?? ""}">
      <div><b>${when}</b><div class="faint">${docName(r.document)}</div></div>
      <div class="art-num">${r.key ? "م " + r.key.replace("-bis", " مكرر") : "—"}</div>
      <div>${blocks(r)}<div class="muted tb-g">${esc(r.gloss)}</div></div>
      <div><p class="lawtext lawtext-sm tb-q">${quote}</p>${r.cut ? `<p class="faint" style="font-size:12px;margin:2px 0 0">الفقرة الأولى من المادة.</p>` : ""}${r.diff ? `<p class="faint" style="font-size:12px;margin:2px 0 0">معلَّم ما تغيّر عن النص السابق.</p>` : ""}${r.ai ? AI_ART : ""}${trans}</div></div>`;
  }).join("");
  return page("presidency", `<div class="kicker">مدة الرئاسة</div><h1 class="st">مدة الرئاسة في نصوص الدساتير</h1>
    <p class="lede">كم سنة مدة الرئاسة، وكم مرة يجوز تجديدها؟ النصوص كما وردت في كل دستور، دون تفسير.</p>
    <div class="card pad0 strip-head">${strip({ h: 16 })}<span class="faint">${esc(P.monarchy_note)} · الصفوف من الأقدم إلى الأحدث</span></div>
    <div class="tbl">${rows}</div>
    <p class="src">كل مربع مدة ولاية واحدة بعدد سنواتها. المربعات الباهتة: النص لا يذكر حدًا لعدد المرات. المدة وعدد المرات مقروءان من نص المادة بقواعد منشورة في conf/base/parameters_stories.yml، والنصوص منقولة كما هي.</p>`);
}

// ---- words (4A)
let measure = "per10k", query = "";
const textDocs = ST.filter(s => s.document);
const FIRSTDOC = textDocs[0].document, LASTDOC = textDocs[textDocs.length - 1].document;
function wordRow(label, sub, vals, cls = "", tip = "") {
  const max = Math.max(...Object.values(vals));
  const gaps = PER.filter(p => p.kind === "gap").map(p => `<div class="cs-gap" style="inset-inline-start:${pct(pos(p.start))};width:${pct(pos(p.end) - pos(p.start))}"></div>`).join("");
  const bars = textDocs.map(s => {
    const v = vals[s.document], a = pos(s.date), w = pos(endOrToday(s.end)) - a;
    const h = max ? Math.round(v / max * 100) : 0;
    return `<div class="wd-bar${v ? "" : " zero"}" data-doc="${s.document}" data-v="${v}" style="inset-inline-start:${pct(a)};width:${pct(w)};height:${h}%" title="${docName(s.document)}: ${v}"></div>`;
  }).join("");
  return `<div class="wd-row ${cls}" title="${esc(tip)}"><div class="wd-lab"><b>${esc(label)}</b><span class="faint">${sub}</span></div><div class="wd-track">${gaps}${bars}</div><div class="wd-max faint">${n(max)}</div></div>`;
}
function subFor(vals) {
  const present = textDocs.filter(s => vals[s.document] > 0);
  if (!present.length) return "لا ترد في أي نص";
  const last = present[present.length - 1];
  return last === textDocs[textDocs.length - 1] ? `منذ ${yr(present[0].date)}` : `آخر ظهور في نص ${yr(last.date)}`;
}
function searchCounts(q) {
  const t = norm(q), C = D.words.corpus, out = {};
  if (!t) return null;
  const per = C.texts.map(x => x.split(t).length - 1);
  for (const d of Object.keys(C.docs)) {
    const c = C.docs[d].reduce((a, i) => a + per[i], 0);
    out[d] = measure === "count" ? c : Math.round(c * 1e5 / D.words.words[d]) / 10;
  }
  return out;
}
function wordRows() {
  const W = D.words;
  let rows = "";
  const sc = searchCounts(query);
  if (sc) rows += wordRow(`«${query}»`, `بحثك · ${subFor(sc)}`, sc, "wd-search");
  for (const t of W.terms) {
    const vals = Object.fromEntries(Object.entries(t.counts).map(([d, [c, p]]) => [d, measure === "count" ? c : p]));
    rows += wordRow(t.label, subFor(vals), vals, "", t.pattern);
  }
  return rows;
}
function wordsView() {
  const W = D.words;
  const pats = W.terms.map(t => `<li><b>${esc(t.label)}</b>: <code>${esc(t.pattern)}</code>${t.note ? ` <span class="faint">${esc(t.note)}</span>` : ""}</li>`).join("");
  return page("words", `<div class="kicker">كلمات تأتي وتذهب</div><h1 class="st">كلمات في نصوص الدساتير عبر القرن</h1>
    <p class="lede">كم مرة ترد كل كلمة في النص الساري${measure === "per10k" ? "، لكل 10 آلاف كلمة من النص" : ""}. لكل سطر مقياسه، والرقم في آخره أعلى قيمة فيه.</p>
    <div class="toolrow"><form class="input search-in" id="wsearch"><span>⌕</span><input name="q" value="${esc(query)}" placeholder="اكتب أي كلمة لترسم سطرها" aria-label="ابحث عن كلمة"></form>
      <div class="tabs" role="tablist"><button data-m="per10k" class="${measure === "per10k" ? "on" : ""}">لكل 10 آلاف كلمة</button><button data-m="count" class="${measure === "count" ? "on" : ""}">العدد</button></div></div>
    <div class="tl wd" dir="rtl" style="--labw:170px"><div class="wd-row wd-axis"><div class="wd-lab"><span class="faint">شريط القرن</span></div><div>${strip({ h: 14, ticks: false, years: true })}</div><div></div></div><div id="wrows">${wordRows()}</div></div>
    ${aiNote(textDocs.map(s => s.document))}
    <p class="caveat">العدد يتبع طول النص: في ${docName(LASTDOC)} ${n(W.words[LASTDOC])} كلمة، وفي ${docName(FIRSTDOC)} ${n(W.words[FIRSTDOC])}، لذلك القيمة الافتراضية لكل 10 آلاف كلمة. وعدد مرات ورود كلمة لا يقيس أهميتها ولا تطبيقها.</p>
    <details><summary>كيف عددنا</summary><div class="patterns"><p class="muted">${esc("قبل العد يُطبَّع النص تطبيعًا خفيفًا: تُحذف الحركات والتطويل، وتصير أ إ آ ٱ ألفًا، وى ياءً، وة هاءً، وؤ واوًا، وئ ياءً، والأرقام الهندية أرقامًا عربية. العد مطابقات للنمط في النص كله مع الديباجة، لا جذور كلمات. بحثك يعدّ كل ظهور للكلمة، ولو جزءًا من كلمة أطول.")}</p><ul>${pats}</ul></div></details>`);
}

// ---- borrowing (5B)
let selPair = null;
function lineageView() {
  const L = D.lineage, rows = L.rows;
  if (selPair === null) selPair = Math.max(0, rows.findIndex(r => r.new_constitution === "2014" && !r.extra));
  const maxN = Math.max(...rows.map(r => r.n));
  const seg = (cls, v, r) => { const w = v / r.n * 100; return `<i class="${cls}" style="width:${w.toFixed(2)}%">${w >= 7 ? v : ""}</i>`; };
  const bar = rows.map((r, i) => `<button class="br-row${r.extra ? " br-cmp" : ""}${i === selPair ? " on" : ""}" data-pair="${i}">
      <div class="br-lab"><b>${r.new_year}</b> <span class="faint">${r.extra ? "مقارنةً بـ" : "سلفه"} ${docName(r.old_doc).replace("دستور ", "")}</span></div>
      <div class="br-bar" style="width:${(r.n / maxN * 100).toFixed(1)}%">${seg("b-near", r.near, r)}${seg("b-ad", r.adapted, r)}${seg("b-new", r.new, r)}</div>
      <div class="br-n faint">${r.near} من ${r.n}</div></button>`).join("");
  return page("lineage", `<div class="kicker">النقل بين الدساتير</div><h1 class="st">ما أخذه كل دستور من سلفه، وما بدأه من جديد</h1>
    <p class="lede">لكل مادة في الدستور الجديد: أقرب مادة لها في النص الذي كان ساريًا قبله. اضغط على صف لترى أزواج المواد.</p>
    <div class="explain"><span><i class="lg-sw b-near"></i> شبه حرفية (تشابه ≥ ${L.near})</span><span><i class="lg-sw b-ad"></i> معدّلة (${L.adapted}–${L.near})</span><span><i class="lg-sw b-new"></i> جديدة (أقل من ${L.adapted})</span></div>
    <div class="grid-r"><div class="card"><div class="br" dir="rtl">${bar}</div></div><div class="card pairs" id="pairs">${pairsCard(selPair, 30)}</div></div>
    ${aiNote(rows.flatMap(r => [r.old_doc, r.new_doc]))}
    <p class="src">طول الشريط = عدد مواد الدستور. التشابه نسبة تطابق الكلمات بعد التطبيع (difflib)، بعد انتقاء ${L.candidates} مرشحًا بتداخل المفردات. العتبتان ${L.near} و${L.adapted} اختيار منّا. الصف الأخير مقارنة إضافية بنص أقدم.</p>`);
}
function pairsCard(i, limit) {
  const r = D.lineage.rows[i];
  const prs = r.pairs;  // in the order of the new text
  const short = docName(r.old_doc).replace("دستور ", "");
  const list = prs.slice(0, limit).map(([nk, ok, s, ops]) => `<div class="pair"><div class="crumb">${short} م ${ok.replace("-bis", " مكرر")} ← ${r.new_year} م ${nk.replace("-bis", " مكرر")} · تشابه ${s.toFixed(2)}</div><p class="lawtext lawtext-sm">${diffHtml(ops)}</p></div>`).join("");
  return `<div class="art-head"><b>دستور ${r.new_constitution} · المواد المأخوذة من ${short}</b><span class="spacer"></span><span class="badge">${r.near} شبه حرفية · ${r.adapted} معدّلة</span></div>
    ${list}${prs.length > limit ? `<div class="row-btns"><button class="btn btn-sm" id="more" data-pair="${i}">عرض الكل (${prs.length})</button></div>` : ""}
    <p class="faint" style="font-size:12px;margin:8px 0 0">التشابه نصي فقط (تطابق الكلمات)، ولا يعني استمرارًا قانونيًا. المحذوف من النص الأقدم أحمر، والمضاف أخضر.</p>`;
}

// ---- the constitution on a date (6A)
let topic = "article1";
const readerKey = (s, key) => (s.constitution === ST[ST.length - 1].constitution ? key : `${s.constitution}.${key}`);
function age(a, b) {
  let m = (yr(b) - yr(a)) * 12 + (+b.slice(5, 7) - +a.slice(5, 7));
  if (+b.slice(8) < +a.slice(8)) m--;
  const y = Math.floor(m / 12), mm = m % 12;
  const ys = y === 0 ? "" : y === 1 ? "سنة" : y === 2 ? "سنتان" : cnt(y, "سنة", "سنوات", "سنة");
  const ms = mm === 0 ? "" : mm === 1 ? "شهر" : mm === 2 ? "شهران" : cnt(mm, "شهر", "أشهر", "شهرًا");
  return [ys, ms].filter(Boolean).join(" و") || "أقل من شهر";
}
function dateResult(d) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(d)) return `<div class="dc6-res" id="dc-res"><div class="muted">اكتب تاريخًا كاملًا.</div></div>`;
  if (d < FIRST) return `<div class="dc6-res" id="dc-res" data-const="before"><div class="kicker">في ${fmt(d)}</div><div class="dc6-big" id="dc-big">قبل أول دستور في هذا الموقع</div><div class="muted">أول نص هنا ${docName(ST[0].document)}، الساري من ${fmt(FIRST)}.</div></div>`;
  const i = stateAt(d), s = ST[i];
  const marker = `<div style="margin:10px 0 4px">${strip({ h: 14, mark: d })}</div>`;
  if (!s.document) {
    const prev = ST.slice(0, i).reverse().find(x => x.document), next = ST.slice(i + 1).find(x => x.document);
    const gp = PER.find(p => p.kind === "gap" && p.start === s.date);
    return `<div class="dc6-res" id="dc-res" data-const="none"><div class="kicker" style="color:var(--amend)">في ${fmt(d)}</div><div class="dc6-big" id="dc-big">لم يكن هناك دستور ساري</div>
      <div class="muted">${prev ? `انتهى العمل بدستور ${prev.constitution} في ${fmt(s.date)} (${esc(s.act)})` : ""}${next ? `، وبدأ دستور ${next.constitution} في ${fmt(next.date)}` : ""}. حكمت هذه الفترة نصوص (إعلانات دستورية أو أوامر) لم تُضَف إلى الموقع بعد.</div></div>${marker}
      <p class="muted" style="font-size:14px;margin:12px 0">هذه واحدة من ${F.gaps} فترات بلا دستور${gp ? `، طولها ${dayW(gp.days)}` : ""}، ومجموعها ${dayW(F.gap_days)}.</p>
      <div class="row-btns">${prev ? `<button class="btn" data-go="${shift(s.date, -1)}">آخر دستور قبلها: ${prev.constitution}</button>` : ""}${next ? `<button class="btn" data-go="${next.date}">أول دستور بعدها: ${next.constitution}</button>` : ""}</div>`;
  }
  const p = periodOf(s);
  const T = D.topics.by_document[s.document][topic];
  let art = `<p class="muted" style="font-size:14px;margin:10px 0">لا مادة لهذا الموضوع في ${docName(s.document)}.</p>`;
  if (T) {
    const later = ST.slice(i + 1).find(x => x.constitution === s.constitution && x.document && (D.topics.by_document[x.document][topic] || {}).text !== T.text);
    const sameConst = later && ST.slice(i + 1, ST.indexOf(later)).every(x => x.constitution === s.constitution);
    art = `<div class="art-head" style="margin-top:8px"><span class="art-num">المادة ${T.key.replace("-bis", " مكرر")}</span>${later && sameConst ? `<span class="badge badge-amended">عُدّلت لاحقًا في ${yr(later.date)}</span>` : ""}</div>
      <p class="lawtext lawtext-sm" id="dc-text">${esc(T.text).replace(/\n/g, "<br>")}</p>${T.ai ? AI_ART : ""}`;
  }
  const laws = D.laws.filter(l => l.date <= d && l.kind === "new");
  const lawLine = laws.length ? `<p class="faint" style="font-size:13px;margin:8px 0 0">ومن القوانين في هذا الموقع كان ساريًا يومها: ${laws.map(l => esc(l.title) + ` (${l.law})`).join("، ")}.</p>` : "";
  const tabs = D.topics.list.map(t => `<button data-topic="${t.id}" class="${t.id === topic ? "on" : ""}">${esc(t.label)}</button>`).join("");
  return `<div class="dc6-res" id="dc-res" data-const="${s.constitution}" data-doc="${s.document}"><div class="kicker">في ${fmt(d)} كان ساريًا</div><div class="dc6-big" id="dc-big">${docName(s.document)}</div>
    <div class="muted">ساري منذ ${fmt(p.start)}، أي منذ ${age(p.start, d)}${s.kind === "amend" ? ` · آخر تعديل ${fmt(s.date)}` : ""}</div></div>${marker}
    <div class="tabs" style="margin:12px 0 4px">${tabs}</div>${art}
    <div class="row-btns"><a class="btn btn-primary" href="index.html#/${T ? "a/" + readerKey(s, T.key) : ""}?d=${d}">افتح في القارئ</a></div>${lawLine}`;
}
const shift = (d, k) => new Date(Date.parse(d) + k * 864e5).toISOString().slice(0, 10);
function dateView(d) {
  return page("date", `<div class="center"><div class="kicker">الدستور في يومك</div><h1 class="st">أي دستور كان ساريًا في يوم ما؟</h1>
    <p class="lede">اختر يومًا، يوم ميلادك مثلًا، واعرف أي دستور كان ساريًا وماذا قالت إحدى مواده.</p>
    <div class="card dc6"><label class="faint" for="dc-date">اكتب تاريخًا، مثل يوم ميلادك</label><div class="input input-lg"><input type="date" id="dc-date" min="${FIRST}" max="${TODAY}" value="${d}"></div>
    <div id="dc-out">${dateResult(d)}</div></div>
    <p class="src">المواضيع لا أرقام المواد: رقم المادة نفسه يعني موضوعًا مختلفًا في كل دستور. التواريخ من سجل المشروع، وبعضها تاريخ الإصدار لا النفاذ.</p></div>`);
}

// ---- routing: #/ , #/strip , #/presidency , #/words , #/lineage , #/date?d=YYYY-MM-DD&t=topic
const route = () => {
  const h = decodeURIComponent(location.hash.slice(1) || "/");
  const [path, qs] = h.split("?");
  return { view: path.split("/").filter(Boolean)[0] || "home", p: new URLSearchParams(qs || "") };
};
function render() {
  const { view, p } = route();
  if (view === "date") {
    const d = p.get("d") || TODAY;
    if (p.get("t") && D.topics.list.some(t => t.id === p.get("t"))) topic = p.get("t");
    app.innerHTML = dateView(d);
  } else {
    app.innerHTML = ({ strip: stripView, presidency: presidencyView, words: wordsView, lineage: lineageView }[view] || home)();
  }
  document.title = (STORIES.find(s => s.id === view)?.kicker ? STORIES.find(s => s.id === view).kicker + " · " : "") + "قصص الدساتير · مسودة";
  applyTheme(); fitLabels();
}
const setDate = d => { location.hash = `#/date?d=${d}&t=${topic}`; };
app.addEventListener("click", e => {
  const t = e.target;
  if (t.closest("#theme")) { store.set("theme", dark() ? "light" : "dark"); applyTheme(); return; }
  const pe = t.closest("[data-p]");
  if (pe && route().view === "strip") { selPeriod = +pe.dataset.p; render(); return; }
  const m = t.closest("[data-m]");
  if (m) { measure = m.dataset.m; render(); return; }
  if (t.closest("#more")) { document.getElementById("pairs").innerHTML = pairsCard(selPair, 1e9); return; }
  const pr = t.closest("[data-pair]");
  if (pr) { selPair = +pr.dataset.pair; render(); document.getElementById("pairs").scrollIntoView({ block: "nearest" }); return; }
  const tp = t.closest("[data-topic]");
  if (tp) { topic = tp.dataset.topic; setDate(document.getElementById("dc-date").value); return; }
  const go = t.closest("[data-go]");
  if (go) { setDate(go.dataset.go); return; }
});
app.addEventListener("change", e => { if (e.target.id === "dc-date" && e.target.value) setDate(e.target.value); });
app.addEventListener("submit", e => {
  if (e.target.id !== "wsearch") return;
  e.preventDefault(); query = e.target.q.value.trim();
  document.getElementById("wrows").innerHTML = wordRows();
});
app.addEventListener("input", e => {
  if (e.target.closest("#wsearch")) { query = e.target.value.trim(); document.getElementById("wrows").innerHTML = wordRows(); }
});
addEventListener("hashchange", render);
addEventListener("resize", fitLabels);
render();
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
