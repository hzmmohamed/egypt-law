"""The storyboard's shot list: one entry per still in frames/.

Run `python3 storyboard/shots.py` from film/ to write storyboard/storyboard.md and
out/storyboard.html (the review page, images inlined by path).
"""

import html
import pathlib

# (time, picture, English narration (the voice), Arabic caption, transition into the next shot, facts)
SHOTS = [
    (
        "0:00",
        "Belgium, 1831. A printed page; one line, art. 25, lifts off it like a paper strip. A red '1831' stamp.",
        "This sentence wasn't born in Egypt.",
        "هذه الجملة ليست مصريةَ المولد.",
        "push in on the strip",
        "G1, H0",
    ),
    (
        "0:07",
        "The strip turns to camera: our hero, close.",
        'It was born in Belgium, in 1831: "All powers emanate from the nation."',
        "وُلدت في بلجيكا، سنة ١٨٣١: «كل السلطات مصدرها الأمة».",
        "the strip slides off frame, across the table",
        "G1, H0",
    ),
    (
        "0:14",
        "Cairo, 1923. The strip lands on a Gazette page and its French words re-set as Arabic, one by one, right to left.",
        "In 1923 it reached Cairo, and was translated sentence for sentence: Article 23.",
        "سنة ١٩٢٣ وصلت إلى القاهرة، وتُرجمت جملةً بجملة: المادة ٢٣.",
        "cut",
        "A1, G1, H1",
    ),
    (
        "0:24",
        "Art. 23 set; its second half follows like a tail (highlighted). A drawer slides open: the 1875 codes.",
        'Even its tail came along: "in the manner this constitution sets out." In the drawer: codes a French lawyer wrote back in 1875. The constitution, though, leaned Belgian.',
        "حتى ذيلُها جاء معها: «على الوجه المبين بهذا الدستور». في الدُّرج، قوانين كتبها محامٍ فرنسي منذ ١٨٧٥. أما الدستور… فبلجيكيّ الهوى.",
        "pull out to the whole desk",
        "H1, G5",
    ),
    (
        "0:34",
        "The whole 1923 text as a desk; 49 brass name plates read «الملك». Counter: ٤٩.",
        'Its colleagues: the word "King", forty-nine times.',
        "زملاؤها في المكتب: كلمة «الملك»، ٤٩ مرة.",
        "a second sheet slides in from the right",
        "C1",
    ),
    (
        "0:41",
        "1930: a new sheet over the old; a copier light sweeps it. Counter: 118 / 156.",
        "In 1930 a new constitution came, and took 118 articles from the old one almost word for word.",
        "سنة ١٩٣٠ جاء دستور جديد، ونقل عن القديم ١١٨ مادة تكاد تكون حرفية.",
        "the lamp clicks off",
        "A2, F1",
    ),
    (
        "0:46",
        "1934: dark. A day counter runs to 377.",
        "Then it was ended. 377 days with no constitution.",
        "ثم أُلغي. ٣٧٧ يومًا بلا دستور.",
        "a drawer scrapes open, the lamp comes on",
        "A3, B2",
    ),
    (
        "0:50",
        "1935: the 1923 sheet comes back out of the drawer.",
        "Then the old one came back out of the drawer.",
        "ثم أُخرج القديم من الدُّرج.",
        "the lamp clicks off",
        "A4",
    ),
    (
        "0:52",
        "1952: the long dark; dust in a window's light. Counter: 1,291.",
        "1952: the constitution fell. Three and a half years in the dark.",
        "١٩٥٢: سقط الدستور. ثلاث سنوات ونصف في الظلام.",
        "the lamp comes on; a typewriter",
        "A6, B2",
    ),
    (
        "1:00",
        "1956: the hero re-typed as «السيادة للأمة», its tail highlighted. The plates go in a box; one is left (counter ١).",
        'When the light came back in \'56, "King" had shrunk from forty-nine to one. Our sentence was reworded: "Sovereignty belongs to the nation." And the tail? Still there.',
        "وحين عاد الضوء سنة ١٩٥٦، كانت «الملك» قد تقلّصت من ٤٩ إلى واحدة. وأُعيدت صياغة جملتنا: «السيادة للأمة». والذيل؟ باقٍ.",
        "cut, closer",
        "A7, C1, H2",
    ),
    (
        "1:10",
        "1964: the red pencil strikes «للأمة» and writes «للشعب» above it.",
        '1964: "the nation" was struck out, "the people" written in.',
        "١٩٦٤: شُطبت «الأمة»، وكُتب «الشعب».",
        "match cut: same sheet, new year",
        "H3",
    ),
    (
        "1:17",
        "1971: the pencil comes back and adds one word: «وحده».",
        '1971: one word was added. "Sovereignty belongs to the people… alone."',
        "١٩٧١: أُضيفت كلمة واحدة. «السيادة للشعب… وحده».",
        "the camera slides two desks to the left",
        "H4",
    ),
    (
        "1:24",
        "Two desks over: the real 1971 Gazette page; art. 77's last phrase on a strip, a brass '×1' badge.",
        'Two desks over, Article 77: the presidential term is six years, and re-election is allowed "for one further, consecutive term." Once.',
        "وعلى بُعد مكتبين، المادة ٧٧: مدة الرئاسة ست سنوات، ويجوز إعادة الانتخاب «لمدة تالية ومتصلة». مرة واحدة.",
        "push in on the phrase",
        "D2",
    ),
    (
        "1:36",
        "1980: the pencil strikes «تالية ومتصلة», turns «لمدة» into «لمدد», writes «أخرى». The ×1 badge falls off the table.",
        'In 1980, three words became two: "for further terms"… and the limit was gone.',
        "سنة ١٩٨٠، صارت ثلاث كلمات كلمتين: «لمدد أخرى»… واختفى الحد.",
        "slide to the next sheet",
        "D3, A11",
    ),
    (
        "1:45",
        "Same referendum, art. 2: two red letters «ال» join «مصدر» and «رئيسي».",
        'In the same referendum, Article 2 gained two letters, "al-": the principles of sharia were no longer "a principal source" but "the principal source".',
        "وفي الاستفتاء نفسه، أُضيف إلى المادة الثانية حرفان: «ال». لم تعد مبادئ الشريعة «مصدرًا رئيسيًا»، بل «المصدر الرئيسي».",
        "pull out",
        "E3, E4",
    ),
    (
        "1:52",
        "Nothing moves except a wall calendar: 1980 → 2005.",
        "Then nothing changed… for twenty-five years.",
        "ثم لم يتغير شيء… خمسًا وعشرين سنة.",
        "the lamp goes off",
        "B4",
    ),
    (
        "1:56",
        "2011-13: dark (681), a brief flicker of light (190 days in force), dark again (199).",
        "2011: dark again. The 2012 constitution lived 190 days. Then dark.",
        "٢٠١١: الظلام مرة أخرى. دستور ٢٠١٢ عاش ١٩٠ يومًا. ثم الظلام.",
        "the lamp comes on; a sheet slides in",
        "A12, A13, B3, A14",
    ),
    (
        "2:06",
        "2014: a new sheet over the 2012 one; the copier light picks up slips. Counter: 58.",
        "The 2014 constitution took 58 articles from its short-lived predecessor",
        "دستور ٢٠١٤ نقل ٥٨ مادة عن سلفه قصير العمر،",
        "push in on art. 140",
        "A15, F3",
    ),
    (
        "2:10",
        "Art. 140: «أربع سنوات… لمرة واحدة» (2014), struck in 2019 for «ست سنوات… مدتين متتاليتين».",
        "and brought the limit back: four years, renewable once. 2019: six years, and two consecutive terms.",
        "وأعاد الحد: أربع سنوات، تتجدد مرة واحدة. ٢٠١٩: ست سنوات، ومدتان متتاليتان.",
        "the lamp dims; a ledger slides in",
        "D6, D8",
    ),
    (
        "2:18",
        "A ledger page totals the dark days: 377 + 1,291 + 681 + 199 = 2,548.",
        "Days with no constitution in force, in all: 2,548.",
        "مجموع الأيام بلا دستور: ٢٥٤٨ يومًا.",
        "pan back to the hero's desk",
        "B1, B2",
    ),
    (
        "2:26",
        "The hero, 2014 art. 4. The lamp goes down; the tail «على الوجه المبين…» is the last thing lit.",
        'As for our sentence, it\'s still at its desk, saying where power comes from… "in the manner the constitution sets out."',
        "أما جملتنا، فما زالت في مكتبها، تقول من أين تأتي السلطات… «على الوجه المبين في الدستور».",
        "the lamp goes out (the only fade)",
        "H5",
    ),
    (
        "2:35",
        "End card: sources, transcription note, machine voice, made with corte.",
        "(silent)",
        "",
        "end",
        "",
    ),
]

ROOT = pathlib.Path(__file__).resolve().parent


def markdown() -> str:
    out = [
        "# Stage 5: storyboard",
        "",
        "**What this stage is for.** One rough still per shot, so the order, the framing and what each",
        "shot shows can be judged before anything moves. The look is a placeholder until stage 4's",
        "style frames; here only *what* and *where* matter. Stills: `frames/S01.jpg`… (made by",
        "`Board.ts`). Narration is English, captions Arabic (see `../decisions.md`).",
        "",
        "| Shot | Time | Picture | Narration (voice) | Caption (Arabic) | Into the next shot | Facts |",
        "|---|---|---|---|---|---|---|",
    ]
    for i, (t, pic, en, ar, tr, facts) in enumerate(SHOTS, 1):
        cells = [f"S{i:02d}", t, pic, en, ar, tr, facts]
        out.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    return "\n".join(out) + "\n"


def review_html() -> str:
    rows = []
    for i, (t, pic, en, ar, tr, facts) in enumerate(SHOTS, 1):
        img = ROOT / "frames" / f"S{i:02d}.jpg"
        rows.append(
            f'<section><img src="{img}" alt="S{i:02d}"><div class="txt">'
            f'<div class="head"><b>S{i:02d}</b> · {t} <span class="facts">{html.escape(facts)}</span></div>'
            f'<p class="pic">{html.escape(pic)}</p>'
            f'<p class="en">{html.escape(en)}</p>'
            f'<p class="ar" dir="rtl">{html.escape(ar)}</p>'
            f'<p class="tr">→ {html.escape(tr)}</p></div></section>'
        )
    style = """
    section{display:grid;grid-template-columns:minmax(0,300px) 1fr;gap:14px;padding:12px 0;border-bottom:1px solid var(--border)}
    img{width:100%;border-radius:var(--radius)}
    .txt p{margin:4px 0}.head{font-family:var(--font-mono);font-size:13px}
    .facts{color:var(--muted-foreground);margin-left:8px}
    .pic{color:var(--muted-foreground);font-size:13px}.en{font-size:15px}
    .ar{font-size:16px}.tr{font-size:12px;color:var(--muted-foreground);font-family:var(--font-mono)}
    @media (max-width:560px){section{grid-template-columns:1fr}}
    """
    return f'<!doctype html><meta charset="utf-8"><style>{style}</style>' + "".join(
        rows
    )


if __name__ == "__main__":
    (ROOT / "storyboard.md").write_text(markdown(), encoding="utf-8")
    out = ROOT.parent / "out"
    out.mkdir(exist_ok=True)
    (out / "storyboard.html").write_text(review_html(), encoding="utf-8")
    print("wrote", ROOT / "storyboard.md", "and", out / "storyboard.html")
