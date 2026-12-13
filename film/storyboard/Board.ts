// Stage 5 storyboard: one rough still per shot, one second each, on the drafting table.
//   bunx corte strip storyboard/Board.ts --frames 15,45,75,… --output out/board.png
//   bunx corte frame storyboard/Board.ts --at 4.5s --output out/board-05.png
// Rough on purpose: framing, order and what's in the shot, not the final look (stage 4).
import { Assets, Composition, Film, GoogleFonts, Video } from "corte-video"

const Naskh = GoogleFonts.Amiri({ weight: 400 })
const NaskhBold = GoogleFonts.Amiri({ weight: 700 })
const Serif = GoogleFonts.Libre_Baskerville({ weight: 400 })
const Mono = GoogleFonts.IBM_Plex_Mono({ weight: 500 })
const Gazette1971 = Assets.image("Gazette1971", new URL("./assets/gazette-1971-p7.png", import.meta.url))

const c = {
  table: "#4A3426",
  tableDark: "#2E2019",
  paper: "#F1E6CF",
  paperShade: "#DCCDAE",
  ink: "#1E1A16",
  faint: "#9C8F78",
  red: "#B3261E",
  brass: "#B08D57",
  lamp: "#FFE7A8",
  note: "#F7F2E6",
} as const

// corte 0.1.2 lays paragraphs out LTR: a right-to-left isolate keeps mixed lines in Arabic order.
const rtl = (text: string) => "⁧" + text + "⁩"

type H = Video.H

/** Something placed at a point of the 1920×1080 frame, its children centred in its box. */
const At = (h: H, x: number, y: number, w: number, hh: number) =>
  h.group.geometry({ at: { x, y }, width: w, height: hh }).overlap({ align: "center" })

const Ar = (h: H, text: string, size: number, fill: string = c.ink, bold = false) =>
  h.label.style({ font: bold ? NaskhBold : Naskh, fontSize: size, fill, lineHeight: 1.15 }).children(/[A-Za-z0-9\u0660-\u0669]/.test(text) ? rtl(text) : text)

const Fr = (h: H, text: string, size: number, fill: string = c.ink) =>
  h.label.style({ font: Serif, fontSize: size, fill }).children(text.replaceAll(" ", "\u00A0"))

const Tag = (h: H, text: string, size = 30, fill: string = c.note) =>
  h.label.style({ font: Mono, fontSize: size, fill }).children(text)

/** A sheet of paper with faint text lines, turned a little. */
const Sheet = (h: H, x: number, y: number, w: number, hh: number, rotation = 0, lines = 14, fill: string = c.paper) =>
  h.group
    .geometry({ at: { x, y }, width: w, height: hh })
    .style({ transform: { rotation }, shadow: { x: 8, y: 12, blur: 24, color: "#000000", opacity: 0.35 } })
    .children(
      h.rect.geometry({ width: w, height: hh }).style({ fill }),
      ...Array.from({ length: lines }, (_, i) =>
        h.rect
          .geometry({ at: { x: w * 0.1 + (i % 3) * 14, y: hh * 0.12 + i * ((hh * 0.78) / lines) }, width: w * 0.8 - (i % 3) * 14, height: 6 })
          .style({ fill: c.paperShade }),
      ),
    )

/** A counter in a small dark box: days, articles. */
const Counter = (h: H, x: number, y: number, value: string, label: string) =>
  h.group
    .geometry({ at: { x, y } })
    .column({ gap: 4, padding: { x: 22, y: 14 }, align: "center" })
    .style({ fill: "#161210", radius: 6 })
    .children(Tag(h, value, 56, c.lamp), Tag(h, label, 24, c.faint))

/** The red pencil, lying at an angle, its tip at (x, y). */
const Pencil = (h: H, x: number, y: number, rotation = -35) =>
  h.group
    .geometry({ at: { x: x - 20, y: y - 20 }, width: 460, height: 40 })
    .style({ transform: { rotation, origin: { x: 0, y: 20 } } })
    .children(
      h.rect.geometry({ at: { x: 40, y: 6 }, width: 400, height: 28 }).style({ fill: c.red, radius: 4 }),
      h.path.d("M 0 20 L 40 6 L 40 34 Z").style({ fill: "#E8C9A0" }),
    )

/** A strike-through drawn over a phrase. */
const Strike = (h: H, x: number, y: number, w: number) =>
  h.rect.geometry({ at: { x, y }, width: w, height: 7 }).style({ fill: c.red, transform: { rotation: -2 } })

/** The table, lit by the lamp; `dark` turns the lamp off. */
const Table = (h: H, dark: number, ...children: ReadonlyArray<Video.Content>) =>
  h.group.geometry({ width: "fill", height: "fill" }).style({ fill: c.table }).children(
    h.ellipse
      .geometry({ at: { x: 960, y: 520 }, anchor: { x: "center", y: "center" }, width: 2200, height: 1500 })
      .style({ fill: c.lamp, opacity: 0.18 * (1 - dark) }),
    ...children,
    h.rect.geometry({ width: "fill", height: "fill" }).style({ fill: "#000000", opacity: 0.82 * dark }),
  )

/** The shot's number and time, top left: what we'll refer to in notes. */
export const Slate = (h: H, n: number, time: string) =>
  h.group.geometry({ at: { x: 40, y: 32 } }).row({ gap: 14, padding: { x: 14, y: 6 } }).style({ fill: "#000000", radius: 4 }).children(
    Tag(h, `S${String(n).padStart(2, "0")}`, 30, c.lamp),
    Tag(h, time, 30, c.note),
  )

/** The King's brass name plates: `n` of them on the desk. */
const Plates = (h: H, n: number) =>
  Array.from({ length: n }, (_, i) =>
    h.group
      .geometry({ at: { x: 160 + (i % 10) * 165, y: 610 + Math.floor(i / 10) * 72 }, width: 140, height: 52 })
      .overlap({ align: "center" })
      .style({ fill: c.brass, radius: 4, transform: { rotation: ((i * 37) % 9) - 4 } })
      .children(Ar(h, "الملك", 30, c.tableDark, true)),
  )

export const shots: ReadonlyArray<(h: H) => Video.Content> = [
  // S01 Belgium, 1831: the line lifts off the page.
  (h) =>
    Table(h, 0,
      Sheet(h, 560, 90, 800, 900, -2, 16),
      At(h, 560, 130, 800, 60).children(Fr(h, "CONSTITUTION DE LA BELGIQUE", 34)),
      At(h, 560, 180, 800, 40).children(Fr(h, "7 février 1831", 26, c.faint)),
      h.group
        .geometry({ at: { x: 470, y: 470 }, width: 980, height: 110 })
        .overlap({ align: "center" })
        .style({ fill: c.paper, transform: { rotation: -6 }, shadow: { x: 20, y: 30, blur: 30, color: "#000000", opacity: 0.5 } })
        .children(Fr(h, "Art. 25. Tous les pouvoirs émanent de la Nation.", 40)),
      At(h, 1430, 820, 220, 120).children(h.ellipse.geometry({ width: 200, height: 110 }).style({ stroke: { color: c.red, width: 5 } }), Tag(h, "1831", 40, c.red)),
    ),
  // S02 The strip turns to camera: the hero, close.
  (h) =>
    Table(h, 0,
      h.group
        .geometry({ at: { x: 160, y: 400 }, width: 1600, height: 220 })
        .overlap({ align: "center" })
        .style({ fill: c.paper, shadow: { x: 20, y: 30, blur: 40, color: "#000000", opacity: 0.5 } })
        .children(Fr(h, "Tous les pouvoirs émanent de la Nation.", 76)),
      At(h, 160, 700, 1600, 80).children(Tag(h, "our hero: one sentence", 34, c.lamp)),
    ),
  // S03 Cairo, 1923: the strip lands and re-sets as Arabic, right to left.
  (h) =>
    Table(h, 0,
      Sheet(h, 460, 70, 1000, 940, 1, 18),
      At(h, 460, 110, 1000, 60).children(Ar(h, "الوقائع المصرية — ١٩٢٣", 40, c.faint)),
      h.group
        .geometry({ at: { x: 360, y: 430 }, width: 1200, height: 150 })
        .overlap({ align: "center" })
        .style({ fill: c.paper, shadow: { x: 12, y: 18, blur: 24, color: "#000000", opacity: 0.4 } })
        .children(
          h.group.row({ gap: 26, align: "center" }).children(
            Fr(h, "Tous les pouvoirs", 40, c.faint),
            Ar(h, "مصدرها الأمة", 64, c.faint),
            Ar(h, "جميع السلطات", 64),
          ),
        ),
      At(h, 360, 600, 1200, 60).children(Tag(h, "French letters re-set as Arabic, word by word, right to left", 28, c.lamp)),
    ),
  // S04 The tail follows; French codes in the drawer.
  (h) =>
    Table(h, 0,
      Sheet(h, 300, 60, 1000, 700, 1, 12),
      At(h, 300, 150, 1000, 100).children(Ar(h, "المادة ٢٣ — جميع السلطات مصدرها الأمة", 48, c.ink, true)),
      h.group.geometry({ at: { x: 330, y: 280 }, width: 940, height: 90 }).overlap({ align: "center" }).style({ fill: "#F3D98B", radius: 6 }).children(
        Ar(h, "واستعمالها يكون على الوجه المبين بهذا الدستور", 42),
      ),
      At(h, 330, 380, 940, 50).children(Tag(h, "← the Belgian tail, kept", 28, c.red)),
      h.group.geometry({ at: { x: 1340, y: 640 }, width: 520, height: 400 }).style({ fill: c.tableDark, radius: 8 }).children(
        ...[0, 1, 2].map((i) =>
          h.group.geometry({ at: { x: 30 + i * 160, y: 60 }, width: 140, height: 300 }).overlap({ align: "center" }).style({ fill: ["#5B2C2C", "#2C3B5B", "#3B4A2C"][i] ?? c.red, radius: 4 }).children(
            h.label.style({ font: Serif, fontSize: 22, fill: c.brass, transform: { rotation: -90 } }).children(["Code civil mixte", "Code de commerce", "Code pénal"][i] ?? ""),
          ),
        ),
      ),
      At(h, 1340, 590, 520, 40).children(Tag(h, "the drawer: codes, 1875", 26, c.lamp)),
    ),
  // S05 The office: 49 plates.
  (h) =>
    Table(h, 0,
      Sheet(h, 120, 60, 1680, 500, 0, 9),
      At(h, 120, 120, 1680, 90).children(Ar(h, "دستور ١٩٢٣ — ١٧٠ مادة", 54, c.ink, true)),
      ...Plates(h, 49),
      Counter(h, 1580, 90, "٤٩", "الملك"),
    ),
  // S06 1930: a new sheet copies most of the old one.
  (h) =>
    Table(h, 0,
      Sheet(h, 220, 120, 760, 860, -3, 16),
      Sheet(h, 880, 90, 760, 860, 3, 16, "#EFE9DA"),
      h.rect.geometry({ at: { x: 860, y: 420 }, width: 820, height: 60 }).style({ fill: "#BDE7FF", opacity: 0.6 }),
      At(h, 220, 60, 760, 60).children(Tag(h, "1923", 40, c.lamp)),
      At(h, 880, 30, 760, 60).children(Tag(h, "1930", 40, c.lamp)),
      Counter(h, 1500, 860, "118 / 156", "near-verbatim"),
    ),
  // S07 1934: lamp off.
  (h) => h.group.geometry({ width: "fill", height: "fill" }).children(Table(h, 1, Sheet(h, 560, 120, 800, 860, 2, 16)), Counter(h, 800, 460, "377", "يومًا بلا دستور · days")),
  // S08 1935: the drawer opens, 1923 comes back.
  (h) =>
    Table(h, 0,
      h.group.geometry({ at: { x: 200, y: 560 }, width: 1520, height: 460 }).style({ fill: c.tableDark, radius: 8 }),
      Sheet(h, 560, 300, 800, 700, -4, 14),
      At(h, 560, 340, 800, 60).children(Tag(h, "1923 — back from the drawer", 34, c.ink)),
    ),
  // S09 1952: the long dark, dust in a window's light.
  (h) =>
    h.group.geometry({ width: "fill", height: "fill" }).children(Counter(h, 760, 460, "1,291", "يومًا · days"), Table(h, 0.92,
      Sheet(h, 560, 120, 800, 860, 2, 16),
      h.rect.geometry({ at: { x: 1100, y: 0 }, width: 380, height: 1080 }).style({ fill: c.lamp, opacity: 0.12, transform: { skewX: -18 } }),
      ...Array.from({ length: 40 }, (_, i) => h.ellipse.geometry({ at: { x: 1120 + ((i * 97) % 340), y: (i * 173) % 1040 }, width: 6, height: 6 }).style({ fill: c.lamp, opacity: 0.6 })),
    ), Counter(h, 760, 460, "1,291", "يومًا · days")),
  // S10 1956: re-typed hero, plates boxed, one left.
  (h) =>
    Table(h, 0,
      Sheet(h, 200, 60, 1100, 560, 0, 9, "#F6F1E4"),
      At(h, 200, 160, 1100, 100).children(Ar(h, "السيادة للأمة ، وتكون ممارستها", 60, c.ink, true)),
      h.group.geometry({ at: { x: 330, y: 290 }, width: 840, height: 90 }).overlap({ align: "center" }).style({ fill: "#F3D98B", radius: 6 }).children(Ar(h, "على الوجه المبين فى هذا الدستور", 48)),
      At(h, 200, 400, 1100, 50).children(Tag(h, "1956 · re-typed · the tail survives", 28, c.red)),
      h.group.geometry({ at: { x: 1380, y: 560 }, width: 420, height: 320 }).overlap({ align: "center" }).style({ fill: c.tableDark, radius: 6 }).children(Tag(h, "49 → box", 30, c.faint)),
      ...Plates(h, 1).map((p) => h.group.geometry({ at: { x: 900, y: 120 } }).children(p)),
      Counter(h, 1560, 80, "١", "الملك"),
    ),
  // S11 1964: the nation struck, the people written in.
  (h) =>
    Table(h, 0,
      Sheet(h, 260, 200, 1400, 560, 0, 8),
      At(h, 260, 420, 1400, 120).children(
        h.group.row({ gap: 30, align: "center" }).children(
          Ar(h, "، وتكون ممارستها …", 64, c.faint),
          h.group.overlap({ align: "center" }).children(Ar(h, "للأمة", 72), h.rect.geometry({ width: 190, height: 8 }).style({ fill: c.red })),
          Ar(h, "السيادة", 72),
        ),
      ),
      At(h, 760, 300, 300, 100).children(Ar(h, "للشعب", 76, c.red, true)),
      Pencil(h, 1040, 380, -25),
      At(h, 260, 220, 300, 60).children(Tag(h, "1964", 44, c.ink)),
    ),
  // S12 1971: one word added.
  (h) =>
    Table(h, 0,
      Sheet(h, 260, 200, 1400, 560, 0, 8),
      At(h, 260, 300, 1400, 60).children(Tag(h, "1971 · art. 3", 36, c.faint)),
      At(h, 260, 420, 1400, 120).children(
        h.group.row({ gap: 24, align: "center" }).children(Ar(h, "وهو مصدر السلطات …", 60, c.faint), Ar(h, "وحده", 76, c.red, true), Ar(h, "السيادة للشعب", 72)),
      ),
      Pencil(h, 1300, 520, 30),
    ),
  // S13 Two desks over: art. 77 on the real Gazette page.
  (h) =>
    Table(h, 0,
      h.image.source(Gazette1971).geometry({ at: { x: 120, y: 40 }, width: 740, height: 1018 }).style({ fit: "contain" }),
      At(h, 900, 300, 920, 120).children(Ar(h, "المادة ٧٧ — ١٩٧١", 64, c.note, true)),
      h.group.geometry({ at: { x: 900, y: 460 }, width: 920, height: 140 }).overlap({ align: "center" }).style({ fill: c.paper, radius: 6 }).children(
        Ar(h, "ويجوز إعادة انتخاب رئيس الجمهورية لمدة تالية ومتصلة", 36),
      ),
      h.group.geometry({ at: { x: 1700, y: 410 }, width: 90, height: 90 }).overlap({ align: "center" }).style({ fill: c.brass, radius: 45 }).children(Tag(h, "×1", 36, c.tableDark)),
      At(h, 900, 640, 920, 60).children(Tag(h, "real scan: Gazette 12 Sept 1971, p. 7", 26, c.faint)),
    ),
  // S14 1980: three words become two; the ×1 falls off.
  (h) =>
    Table(h, 0,
      Sheet(h, 160, 260, 1600, 420, 0, 6),
      At(h, 160, 360, 1600, 140).children(
        h.group.row({ gap: 26, align: "center" }).children(
          h.group.overlap({ align: "center" }).children(Ar(h, "تالية ومتصلة", 66), h.rect.geometry({ width: 330, height: 8 }).style({ fill: c.red })),
          Ar(h, "لمدة", 66),
          Ar(h, "… إعادة انتخاب رئيس الجمهورية", 56, c.faint),
        ),
      ),
      At(h, 520, 230, 600, 110).children(Ar(h, "لمدد أخرى", 80, c.red, true)),
      Pencil(h, 1190, 290, -20),
      h.group.geometry({ at: { x: 1640, y: 820 }, width: 90, height: 90 }).overlap({ align: "center" }).style({ fill: c.brass, radius: 45, transform: { rotation: 35 } }).children(Tag(h, "×1", 36, c.tableDark)),
      At(h, 1300, 930, 500, 60).children(Tag(h, "1980 · 3 words → 2", 32, c.lamp)),
    ),
  // S15 Same referendum: art. 2 gains two letters.
  (h) =>
    Table(h, 0,
      Sheet(h, 260, 240, 1400, 480, 0, 7),
      At(h, 260, 340, 1400, 60).children(Tag(h, "art. 2 · 1971 → 1980", 34, c.faint)),
      At(h, 260, 440, 1400, 130).children(
        h.group.row({ gap: 22, align: "center" }).children(
          Ar(h, "للتشريع", 70),
          // One label with spans: «ال» keeps joining its word, in red.
          h.label.style({ font: Naskh, fontSize: 70, fill: c.ink }).children(
            h.span.style({ fill: c.red, font: NaskhBold }).children("ال"),
            "مصدر ",
            h.span.style({ fill: c.red, font: NaskhBold }).children("ال"),
            "رئيسي",
          ),
          Ar(h, "ومبادئ الشريعة الإسلامية", 56, c.faint),
        ),
      ),
      At(h, 260, 600, 1400, 60).children(Tag(h, "a principal source → the principal source", 32, c.red)),
    ),
  // S16 Twenty-five still years: a wall calendar flips.
  (h) =>
    Table(h, 0,
      Sheet(h, 300, 280, 900, 640, -1, 12),
      h.group.geometry({ at: { x: 1320, y: 220 }, width: 420, height: 520 }).column({ align: "center", gap: 10, padding: 30 }).style({ fill: c.note, radius: 6 }).children(
        Tag(h, "1980", 90, c.ink),
        Tag(h, "↓", 60, c.faint),
        Tag(h, "2005", 90, c.ink),
      ),
      At(h, 1320, 760, 420, 60).children(Tag(h, "9,135 days, unchanged", 30, c.lamp)),
    ),
  // S17 2011-2013: dark, flicker, dark.
  (h) =>
    h.group.geometry({ width: "fill", height: "fill" }).children(
      Table(h, 0.75, Sheet(h, 660, 160, 600, 760, 1, 14)),
      Counter(h, 180, 420, "681", "2011 · dark"),
      Counter(h, 790, 420, "190", "2012 · in force"),
      Counter(h, 1440, 420, "199", "2013 · dark"),
    ),
  // S18 2014 copies 58 articles from 2012.
  (h) =>
    Table(h, 0,
      Sheet(h, 220, 120, 760, 860, -3, 16, "#F7F3EA"),
      Sheet(h, 900, 90, 760, 860, 3, 16),
      h.rect.geometry({ at: { x: 880, y: 520 }, width: 820, height: 60 }).style({ fill: "#BDE7FF", opacity: 0.6 }),
      At(h, 220, 60, 760, 60).children(Tag(h, "2012 (190 days)", 36, c.lamp)),
      At(h, 900, 30, 760, 60).children(Tag(h, "2014", 40, c.lamp)),
      Counter(h, 1660, 760, "58", "near-verbatim"),
    ),
  // S19 Art. 140: four years, once → six years, two terms.
  (h) =>
    Table(h, 0,
      Sheet(h, 160, 200, 1600, 600, 0, 8),
      At(h, 160, 300, 1600, 110).children(
        h.group.row({ gap: 24, align: "center" }).children(
          h.group.overlap({ align: "center" }).children(Ar(h, "لمرة واحدة", 60), h.rect.geometry({ width: 290, height: 8 }).style({ fill: c.red })),
          Ar(h, "…", 60, c.faint),
          h.group.overlap({ align: "center" }).children(Ar(h, "أربع سنوات", 60), h.rect.geometry({ width: 290, height: 8 }).style({ fill: c.red })),
          Tag(h, "2014", 40, c.faint),
        ),
      ),
      At(h, 160, 470, 1600, 110).children(
        h.group.row({ gap: 24, align: "center" }).children(Ar(h, "مدتين متتاليتين", 64, c.red, true), Ar(h, "…", 60, c.faint), Ar(h, "ست سنوات", 64, c.red, true), Tag(h, "2019", 40, c.red)),
      ),
      Pencil(h, 1420, 600, 28),
    ),
  // S20 The ledger: 2,548 days.
  (h) =>
    h.group.geometry({ width: "fill", height: "fill" }).children(Table(h, 0.35),
      h.group.geometry({ at: { x: 560, y: 160 }, width: 800, height: 760 }).column({ align: "end", gap: 18, padding: 60 }).style({ fill: c.note, radius: 4 }).children(
        Tag(h, "1934–35      377", 44, c.ink),
        Tag(h, "1952–56    1,291", 44, c.ink),
        Tag(h, "2011–12      681", 44, c.ink),
        Tag(h, "2013–14      199", 44, c.ink),
        h.rect.geometry({ width: 600, height: 4 }).style({ fill: c.ink }),
        Tag(h, "2,548", 96, c.red),
        Ar(h, "يومًا بلا دستور", 44, c.ink),
      ),
    ),
  // S21 Still at its desk: the tail lit last.
  (h) =>
    h.group.geometry({ width: "fill", height: "fill" }).children(Table(h, 0.7,
      Sheet(h, 160, 260, 1600, 480, 0, 7),
      At(h, 160, 360, 1600, 120).children(Ar(h, "السيادة للشعب وحده ، يمارسها ويحميها ، وهو مصدر السلطات …", 50, c.faint)),
    ),
    h.group.geometry({ at: { x: 560, y: 500 }, width: 800, height: 100 }).overlap({ align: "center" }).style({ fill: c.lamp, radius: 6 }).children(Ar(h, "على الوجه المبين فى الدستور", 54, c.ink, true)),
    At(h, 160, 800, 1600, 60).children(Tag(h, "2014 / 2019 · art. 4 · the lamp goes down, the tail last", 30, c.lamp)),
    ),
  // S22 End card.
  (h) =>
    h.group.geometry({ width: "fill", height: "fill" }).style({ fill: c.tableDark }).children(
      h.group.geometry({ width: "fill", height: "fill" }).column({ align: "center", justify: "center", gap: 22 }).children(
        Tag(h, "egypt-law · hzmmohamed.github.io/egypt-law", 34, c.note),
        Tag(h, "Texts: Wikisource · UMN Human Rights Library · Manshurat scans", 26, c.faint),
        Tag(h, "Some texts are AI transcriptions not yet checked by a person.", 26, c.faint),
        Tag(h, "Belgian text: Digithèque MJP · Voice: machine-generated · Made with corte", 26, c.faint),
      ),
    ),
]

export const times = [
  "0:00", "0:07", "0:14", "0:24", "0:34", "0:41", "0:46", "0:50", "0:52", "1:00", "1:10",
  "1:17", "1:24", "1:36", "1:45", "1:52", "1:56", "2:06", "2:10", "2:18", "2:26", "2:35",
] as const

const Board = Video.view({
  name: "Board",
  reads: { time: Video.Time },
  view: (h) => {
    const i = Math.min(shots.length - 1, Math.floor(h.reads.time.frame / h.reads.time.fps))
    const shot = shots[i] ?? shots[0]!
    return h.group.children(shot(h), Slate(h, i + 1, times[i] ?? ""))
  },
})

/** What the board draws with, for any film that shows its stills (the animatic). */
export const boardFonts = [Naskh, NaskhBold, Serif, Mono]
export const boardImages = [Gazette1971]

export default Film.composition({
  video: { width: 1920, height: 1080, fps: 2 },
  assets: { fonts: [Naskh, NaskhBold, Serif, Mono], images: [Gazette1971] },
  timeline: () => Film.shot(Board, { length: "22 seconds" }),
}).pipe(Composition.entry)
