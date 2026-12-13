// The film's shots, S01-S22 (storyboard/storyboard.md). Each is a view of `ShotProps`: the moment
// its shot starts and where its lines were said, so every move counts from the voice.
import { Animation, Scene, Video } from "corte-video"
import {
  after,
  Ar,
  At,
  color,
  Counter,
  Dust,
  easeInOut,
  font,
  Fr,
  Gazette1971,
  lineEnd,
  lineStart,
  Mono,
  Pencil,
  Plate,
  secs,
  Shaft,
  Sheet,
  ShotProps,
  Strike,
  Strip,
  Table,
  Written,
} from "./look.ts"

type H = Video.H
type Now = Video.Now

const shot = (name: string, draw: (h: H, now: Now, p: ShotProps) => Video.Content) =>
  Video.view({
    name,
    props: ShotProps,
    reads: { time: Video.Time },
    // Every shot through the same film grain. It holds still (one seed): grain that changes every
    // frame is noise the encoder cannot compress (2 GB for the film), and the push in moves the
    // picture under it anyway.
    view: (h, p) =>
      h.layer
        .geometry({ width: "fill", height: "fill" })
        .style({ filters: [Scene.Filter.Grain({ amount: 0.06, seed: 7 })] })
        .children(
          // A slow push in on every shot, the documentary camera's drift: 4% over 12 seconds,
          // so no hold reads as a frozen frame.
          h.group
            .geometry({ width: "fill", height: "fill" })
            .style({ transform: { scale: 1 + 0.04 * Math.min(1, Math.max(0, secs(h.reads.time, p.start)) / 12) } })
            .children(draw(h, h.reads.time, p)),
        ),
  })

/**
 * Where the pencil's tip is while it strikes a phrase (x, y, w), then writes in a box (x, y, w):
 * Arabic runs right to left, so both move leftward, and the pencil's body trails up and to the
 * left of its tip (rotation -150), off the ink it has just put down.
 */
const pen = (strike: { x: number; y: number; w: number; p: number }, write: { x: number; y: number; w: number; p: number }) =>
  write.p > 0
    ? { x: write.x + write.w * (1 - write.p), y: write.y }
    : { x: strike.x + strike.w * (1 - strike.p), y: strike.y }

const plateSpot = (i: number) => ({ x: 160 + (i % 10) * 165, y: 610 + Math.floor(i / 10) * 72, r: ((i * 37) % 9) - 4 })

/** S01 Belgium, 1831: one line lifts off the page; a stamp lands as the line ends. */
export const S01 = shot("S01", (h, now, p) => {
  const lift = after(now, p.start, 0.6, 1.4, easeInOut)
  const stamp = after(now, lineEnd(p, 0), -0.4, 0.25)
  return Table(h, 0, [
    Sheet(h, 560, 90, 800, 900, { rotation: -2, lines: 15 },
      At(h, 0, 30, 800, 60).children(Fr(h, "CONSTITUTION DE LA BELGIQUE", 34)),
      At(h, 0, 84, 800, 40).children(Fr(h, "7 février 1831", 26, color.faint)),
    ),
    Strip(h, 470, 470, 980, 110, { rotation: -6 * lift, translate: { x: -30 * lift, y: -40 * lift } },
      Fr(h, "Art. 25. Tous les pouvoirs émanent de la Nation.", 40),
    ),
    At(h, 1420, 800, 240, 140).children(
      h.group.overlap({ align: "center" }).style({ opacity: stamp, transform: { scale: 1.6 - 0.6 * stamp, rotation: -12 } }).children(
        h.ellipse.geometry({ width: 210, height: 116 }).style({ stroke: { color: color.red, width: 6 } }),
        Mono(h, "1831", 44, color.red),
      ),
    ),
  ])
})

/** S02 The hero, close: a slow push in. */
export const S02 = shot("S02", (h, now, p) => {
  const push = 1 + 0.06 * Math.min(1, secs(now, p.start) / 8)
  const quote = after(now, lineStart(p, 1), 0, 0.5)
  return Table(h, 0, [
    h.group.geometry({ width: "fill", height: "fill" }).style({ transform: { scale: push } }).children(
      Strip(h, 160, 400, 1600, 220, {}, Fr(h, "Tous les pouvoirs émanent de la Nation.", 76)),
      At(h, 160, 660, 1600, 70).children(Fr(h, "« All powers emanate from the nation »", 34, color.cream)).style({ opacity: quote }),
    ),
  ])
})

/** S03 Cairo, 1923: the strip lands, its words re-set as Arabic right to left. */
export const S03 = shot("S03", (h, now, p) => {
  const land = after(now, p.start, 0, 0.9)
  const reset = (i: number) => after(now, lineStart(p, 1), 0.3 + i * 0.45, 0.35)
  const words = ["جميع", "السلطات", "مصدرها", "الأمة"]
  return Table(h, 0, [
    Sheet(h, 460, 70, 1000, 940, { rotation: 1, lines: 16 },
      At(h, 0, 40, 1000, 80).children(Ar(h, "الوقائع المصرية — ١٩٢٣", 40, color.faint)),
    ),
    Strip(h, 360, 430, 1200, 160, { translate: { x: -900 * (1 - land), y: 0 }, rotation: 4 * (1 - land) },
      h.group.overlap({ align: "center" }).children(
        h.group.style({ opacity: 1 - reset(0) }).children(Fr(h, "Tous les pouvoirs émanent de la Nation.", 44)),
        // Right to left: the row is laid out LTR, so the first word sits last.
        h.group.row({ gap: 22, align: "center" }).children(
          ...[...words].reverse().map((w) => {
            const i = words.indexOf(w)
            return h.group.style({ opacity: reset(i), translate: { x: 0, y: 14 * (1 - reset(i)) } }).children(Ar(h, w, 68, color.ink, font.bold))
          }),
        ),
      ),
    ),
    At(h, 360, 620, 1200, 80).children(Ar(h, "المادة ٢٣", 40, color.red)).style({ opacity: reset(3) }),
  ])
})

/** S04 The tail follows; the drawer of French codes slides open. */
export const S04 = shot("S04", (h, now, p) => {
  const tail = after(now, lineStart(p, 0), 0.2, 1.4)
  const drawer = after(now, lineStart(p, 1), 0, 0.8)
  const books = ["Code civil mixte", "Code de commerce", "Code pénal"]
  return Table(h, 0, [
    Sheet(h, 300, 60, 1000, 700, { rotation: 1, lines: 11 },
      At(h, 0, 70, 1000, 100).children(Ar(h, "المادة ٢٣ — جميع السلطات مصدرها الأمة", 48, color.ink, font.bold)),
      h.rect.geometry({ at: { x: 30 + 940 * (1 - tail), y: 210 }, width: 940 * tail, height: 90 }).style({ fill: color.highlight, radius: 6 }),
      At(h, 30, 210, 940, 90).children(Ar(h, "واستعمالها يكون على الوجه المبين بهذا الدستور", 42)),
      At(h, 30, 310, 940, 50).children(Mono(h, "the Belgian tail", 26, color.red)).style({ opacity: tail }),
    ),
    h.group.geometry({ at: { x: 1340, y: 640 + 420 * (1 - drawer) }, width: 520, height: 400 }).style({ fill: color.night, radius: 8 }).children(
      ...books.map((b, i) =>
        h.group
          .geometry({ at: { x: 30 + i * 160, y: 60 }, width: 140, height: 300 })
          .overlap({ align: "center" })
          .style({ fill: ["#5B2C2C", "#2C3B5B", "#3B4A2C"][i] ?? color.red, radius: 4 })
          .children(h.label.style({ font: font.french, fontSize: 22, fill: color.brass, transform: { rotation: -90 } }).children(b)),
      ),
    ),
    At(h, 1340, 590, 520, 40).children(Mono(h, "1875", 30, color.amber)).style({ opacity: drawer }),
  ])
})

/** S05 The office: the King's 49 plates drop onto the desk, the counter counts them. */
export const S05 = shot("S05", (h, now, p) => {
  const t = secs(now, lineStart(p, 0)) - 0.6
  return Table(h, 0, [
    Sheet(h, 120, 60, 1680, 500, { lines: 8 }, At(h, 0, 50, 1680, 100).children(Ar(h, "دستور ١٩٢٣ — ١٧٠ مادة", 54, color.ink, font.bold))),
    ...Array.from({ length: 49 }, (_, i) => {
      const s = plateSpot(i)
      const drop = easeInOut((t - i * 0.035) / 0.25)
      return Plate(h, s.x, s.y, s.r, drop, { x: 0, y: -60 * (1 - drop) })
    }),
    Counter(h, 1580, 90, 49, (t - 0.2) / 1.7, "الملك"),
  ])
})

/** S06 1930: a new sheet slides over the old, a copier light sweeps it, 118 of 156. */
export const S06 = shot("S06", (h, now, p) => {
  const slide = after(now, p.start, 0, 0.9)
  const sweep = Math.min(1, Math.max(0, (secs(now, lineStart(p, 0)) - 1.5) / 3))
  return Table(h, 0, [
    Sheet(h, 220, 120, 760, 860, { rotation: -3, lines: 15 }),
    Sheet(h, 880, 90, 760, 860, { rotation: 3, lines: 15, fill: "#EFE6D2", translate: { x: 900 * (1 - slide), y: 0 } }),
    h.rect.geometry({ at: { x: 860, y: 120 + 760 * sweep }, width: 820, height: 50 }).style({ fill: "#BDE7FF", opacity: sweep > 0 && sweep < 1 ? 0.55 : 0 }),
    At(h, 220, 60, 760, 60).children(Mono(h, "1923", 40, color.amber)),
    At(h, 880, 30, 760, 60).children(Mono(h, "1930", 40, color.amber)).style({ opacity: slide }),
    Counter(h, 1560, 640, 118, sweep, "من ١٥٦ مادة"),
  ])
})

/** S07 1934: the lamp clicks off; 377 days count in the dark. */
export const S07 = shot("S07", (h, now, p) => {
  const off = after(now, lineStart(p, 0), 0.3, 0.12)
  return Table(h, off, [Sheet(h, 560, 120, 800, 860, { rotation: 2, lines: 15 })], [
    Counter(h, 790, 440, 377, after(now, lineStart(p, 1), 0, 2.2, (x) => x), "يومًا بلا دستور", off),
  ])
})

/** S08 1935: the drawer opens, the 1923 sheet comes back up, the lamp comes on. */
export const S08 = shot("S08", (h, now, p) => {
  const on = 1 - after(now, p.start, 0.1, 0.25)
  const rise = after(now, lineStart(p, 0), 0.4, 1.2)
  return Table(h, on, [
    h.group.geometry({ at: { x: 200, y: 560 }, width: 1520, height: 460 }).style({ fill: color.night, radius: 8 }),
    Sheet(h, 560, 300, 800, 700, { rotation: -4, lines: 12, translate: { x: 0, y: 380 * (1 - rise) } },
      At(h, 0, 40, 800, 60).children(Mono(h, "1923", 40, color.ink)),
    ),
  ])
})

/** S09 1952: the long dark; dust in the window's light; 1,291 days. */
export const S09 = shot("S09", (h, now, p) => {
  const off = after(now, p.start, 0, 0.15)
  return Table(h, 0.95 * off, [Sheet(h, 560, 120, 800, 860, { rotation: 2, lines: 15 })], [
    Shaft(h, off),
    ...Dust(h, now),
    Counter(h, 770, 440, 1291, after(now, lineStart(p, 0), 0.5, 3.5, (x) => x), "يومًا بلا دستور", off),
  ])
})

/** S10 1956: light again; the sentence re-typed; the plates swept away but one. */
export const S10 = shot("S10", (h, now, p) => {
  const on = 1 - after(now, p.start, 0, 0.3)
  const sweep = after(now, lineStart(p, 0), 1.2, 1.2, easeInOut)
  const typed = Math.min(1, Math.max(0, secs(now, lineStart(p, 1)) / 2.2))
  const text = "السيادة للأمة ، وتكون ممارستها"
  const shown = text.slice(0, Math.round(text.length * typed))
  const tail = after(now, lineStart(p, 2), 0.2, 0.6)
  return Table(h, on, [
    Sheet(h, 200, 60, 1100, 560, { lines: 8, fill: "#F6F1E4" },
      At(h, 0, 90, 1100, 110).children(Ar(h, shown.length ? shown : " ", 60, color.ink, font.bold)),
      h.rect.geometry({ at: { x: 130 + 840 * (1 - tail), y: 230 }, width: 840 * tail, height: 90 }).style({ fill: color.highlight, radius: 6 }),
      At(h, 130, 230, 840, 90).children(Ar(h, "على الوجه المبين فى هذا الدستور", 48)),
    ),
    h.group.geometry({ at: { x: 1380, y: 640 }, width: 420, height: 320 }).style({ fill: color.night, radius: 6 }),
    ...Array.from({ length: 49 }, (_, i) => {
      const s = plateSpot(i)
      if (i === 0) return Plate(h, 900, 680, -3)
      const go = easeInOut(sweep * 1.4 - (i / 49) * 0.4)
      return Plate(h, s.x + (1500 - s.x) * go, s.y + (760 - s.y) * go, s.r, 1 - 0.7 * go)
    }),
    Counter(h, 1560, 80, 49 - 48 * sweep, 1, "الملك"),
  ])
})

/** S11 1964: the pencil strikes «للأمة» and writes «للشعب» above. */
export const S11 = shot("S11", (h, now, p) => {
  const strike = after(now, lineStart(p, 0), 1.2, 0.6)
  const write = after(now, lineStart(p, 0), 2.2, 0.9)
  const tip = pen({ x: 1035, y: 486, w: 150, p: strike }, { x: 980, y: 390, w: 260, p: write })
  const hold = after(now, lineStart(p, 0), 0.6, 0.5) * (1 - after(now, lineStart(p, 0), 3.4, 0.5))
  return Table(h, 0, [
    Sheet(h, 260, 200, 1400, 560, { lines: 8 },
      At(h, 0, 40, 300, 60).children(Mono(h, "1964", 44, color.ink)),
      At(h, 0, 210, 1400, 140).children(
        h.group.row({ gap: 30, align: "center" }).children(
          Ar(h, "، وتكون ممارستها …", 64, color.faint),
          Ar(h, "للأمة", 72),
          Ar(h, "السيادة", 72),
        ),
      ),
    ),
    Strike(h, 1035, 482, 150, strike),
    Written(h, 960, 290, 300, 130, "للشعب", 80, write),
    Pencil(h, tip.x, tip.y, -150, hold),
  ])
})

/** S12 1971: the pencil comes back and adds one word, «وحده». */
export const S12 = shot("S12", (h, now, p) => {
  const write = after(now, lineStart(p, 0), 1.4, 0.9)
  return Table(h, 0, [
    Sheet(h, 260, 200, 1400, 560, { lines: 8 },
      At(h, 0, 60, 1400, 60).children(Mono(h, "1971 · art. 3", 36, color.faint)),
      At(h, 0, 210, 1400, 140).children(
        h.group.row({ gap: 24, align: "center" }).children(Ar(h, "وهو مصدر السلطات …", 60, color.faint), h.group.geometry({ width: 170 }), Ar(h, "السيادة للشعب", 72)),
      ),
    ),
    Written(h, 880, 400, 200, 140, "وحده", 84, write),
    Pencil(h, 890 + 180 * (1 - write), 500, -150, after(now, lineStart(p, 0), 0.8, 0.5) * (1 - after(now, lineStart(p, 0), 2.6, 0.5))),
  ])
})

/** S13 Two desks over: the real 1971 Gazette page; art. 77's phrase; the ×1 badge. */
export const S13 = shot("S13", (h, now, p) => {
  const phrase = after(now, lineStart(p, 1), 0, 0.6)
  const badge = Animation.spring({ frame: Video.since(now, lineStart(p, 2)), fps: now.fps, stiffness: 220, damping: 12 })
  return Table(h, 0, [
    h.image.source(Gazette1971).geometry({ at: { x: 120, y: 40 }, width: 740, height: 1018 }).style({ fit: "contain", shadow: { x: 10, y: 16, blur: 30, color: "#000000", opacity: 0.45 } }),
    At(h, 900, 300, 920, 120).children(Ar(h, "المادة ٧٧ — ١٩٧١", 64, color.cream, font.bold)),
    Strip(h, 900, 460, 920, 140, { opacity: phrase, translate: { x: 60 * (1 - phrase), y: 0 } }, Ar(h, "ويجوز إعادة انتخاب رئيس الجمهورية لمدة تالية ومتصلة", 36)),
    h.group
      .geometry({ at: { x: 1700, y: 410 }, width: 90, height: 90 })
      .overlap({ align: "center" })
      .style({ fill: color.brass, radius: 45, transform: { scale: badge } })
      .children(Mono(h, "×1", 36, color.woodDark)),
    At(h, 900, 640, 920, 60).children(Mono(h, "Gazette, 12 Sept 1971, p. 7", 26, color.faint)),
  ])
})

/** S14 1980: three words become two; the ×1 falls off the table. The centre of the film. */
export const S14 = shot("S14", (h, now, p) => {
  const reach = after(now, lineStart(p, 0), 0.4, 0.6)
  const strike = after(now, lineStart(p, 0), 1.6, 0.7)
  const write = after(now, lineStart(p, 0), 2.5, 1.1)
  const fall = Math.max(0, secs(now, lineStart(p, 1)) - 0.2)
  return Table(h, 0, [
    Sheet(h, 160, 260, 1600, 420, { lines: 6 },
      At(h, 0, 100, 1600, 140).children(
        h.group.row({ gap: 26, align: "center" }).children(
          Ar(h, "تالية ومتصلة", 66),
          Ar(h, "لمدة", 66),
          Ar(h, "… إعادة انتخاب رئيس الجمهورية", 56, color.faint),
        ),
      ),
    ),
    Strike(h, 330, 430, 330, strike),
    Written(h, 480, 230, 640, 130, "لمدد أخرى", 88, write),
    (() => {
      const tip = pen({ x: 330, y: 434, w: 330, p: strike }, { x: 520, y: 330, w: 560, p: write })
      return Pencil(h, tip.x, tip.y, -150, reach * (1 - after(now, lineStart(p, 1), 0, 0.4)))
    })(),
    h.group
      .geometry({ at: { x: 1640, y: 820 + 900 * fall * fall }, width: 90, height: 90 })
      .overlap({ align: "center" })
      .style({ fill: color.brass, radius: 45, transform: { rotation: 35 + 400 * fall } })
      .children(Mono(h, "×1", 36, color.woodDark)),
  ])
})

/** S15 Same referendum: art. 2 gains «ال» twice, red, popping into place. */
export const S15 = shot("S15", (h, now, p) => {
  const pop = (d: number) => Animation.spring({ frame: Video.since(now, lineStart(p, 0)) - d * now.fps, fps: now.fps, stiffness: 240, damping: 14 })
  const al = (d: number) => h.span.style({ fill: color.red, font: font.bold, opacity: Math.min(1, pop(d)) }).children("ال")
  return Table(h, 0, [
    Sheet(h, 260, 240, 1400, 480, { lines: 7 },
      At(h, 0, 70, 1400, 60).children(Mono(h, "art. 2 · 1971 → 1980", 34, color.faint)),
      At(h, 0, 180, 1400, 130).children(
        h.group.row({ gap: 22, align: "center" }).children(
          Ar(h, "للتشريع", 70),
          h.label.style({ font: font.body, fontSize: 70, fill: color.ink }).children(al(3.2), "مصدر ", al(3.6), "رئيسي"),
          Ar(h, "ومبادئ الشريعة الإسلامية", 56, color.faint),
        ),
      ),
      At(h, 0, 330, 1400, 60).children(Mono(h, "a principal source → the principal source", 32, color.red)).style({ opacity: Math.min(1, pop(4.2)) }),
    ),
  ])
})

/** S16 Twenty-five still years: only the calendar moves. */
export const S16 = shot("S16", (h, now, p) => {
  const roll = Math.min(1, Math.max(0, (secs(now, lineStart(p, 0)) - 1) / 2.6))
  const year = Math.round(1980 + 25 * easeInOut(roll))
  return Table(h, 0, [
    Sheet(h, 300, 280, 900, 640, { rotation: -1, lines: 11 }),
    h.group.geometry({ at: { x: 1320, y: 260 }, width: 420, height: 400 }).column({ align: "center", justify: "center", gap: 10 }).style({ fill: color.cream, radius: 6, shadow: { x: 8, y: 12, blur: 20, color: "#000000", opacity: 0.4 } }).children(
      h.rect.geometry({ width: 420, height: 60 }).style({ fill: color.red }),
      Mono(h, String(year), 120, color.ink),
    ),
    At(h, 1320, 700, 420, 60).children(Mono(h, "9,135 days, unchanged", 30, color.amber)).style({ opacity: roll >= 1 ? 1 : 0 }),
  ])
})

/** S17 2011-13: dark; a flicker of light for 190 days; dark again. */
export const S17 = shot("S17", (h, now, p) => {
  const second = secs(now, lineStart(p, 1))
  const third = secs(now, lineStart(p, 2))
  const flicker = second > 0 && third < 0 ? 0.25 + 0.15 * Animation.noise(now.frame / 3, 5) : 0.95
  return Table(h, flicker, [Sheet(h, 660, 160, 600, 760, { rotation: 1, lines: 13 })], [
    Counter(h, 180, 420, 681, after(now, lineStart(p, 0), 0.2, 1.5, (x) => x), "2011 · dark"),
    Counter(h, 790, 420, 190, after(now, lineStart(p, 1), 0.2, 2, (x) => x), "2012 · in force", second > 0 ? 1 : 0),
    Counter(h, 1440, 420, 199, after(now, lineStart(p, 2), 0, 0.8, (x) => x), "2013 · dark", third > 0 ? 1 : 0),
  ])
})

/** S18 2014 copies 58 articles from 2012. */
export const S18 = shot("S18", (h, now, p) => {
  const slide = after(now, p.start, 0, 0.9)
  const sweep = Math.min(1, Math.max(0, (secs(now, lineStart(p, 0)) - 1.6) / 3))
  return Table(h, 0, [
    Sheet(h, 220, 120, 760, 860, { rotation: -3, lines: 15, fill: "#F7F3EA" }),
    Sheet(h, 900, 90, 760, 860, { rotation: 3, lines: 15, translate: { x: 900 * (1 - slide), y: 0 } }),
    h.rect.geometry({ at: { x: 880, y: 120 + 760 * sweep }, width: 820, height: 50 }).style({ fill: "#BDE7FF", opacity: sweep > 0 && sweep < 1 ? 0.55 : 0 }),
    At(h, 220, 60, 760, 60).children(Mono(h, "2012 (190 days)", 36, color.amber)),
    At(h, 900, 30, 760, 60).children(Mono(h, "2014", 40, color.amber)).style({ opacity: slide }),
    Counter(h, 1600, 640, 58, sweep, "مادة"),
  ])
})

/** S19 Art. 140: four years, once (2014) → six years, two terms (2019). */
export const S19 = shot("S19", (h, now, p) => {
  const first = after(now, lineStart(p, 0), 0.4, 0.6)
  const strike = after(now, lineStart(p, 1), 0.6, 0.8)
  const write = after(now, lineStart(p, 1), 1.4, 1.2)
  return Table(h, 0, [
    Sheet(h, 160, 200, 1600, 600, { lines: 8 },
      At(h, 0, 100, 1600, 110).children(
        h.group.style({ opacity: first }).row({ gap: 24, align: "center" }).children(
          Ar(h, "لمرة واحدة", 60),
          Ar(h, "…", 60, color.faint),
          Ar(h, "أربع سنوات", 60),
          Mono(h, "2014", 40, color.faint),
        ),
      ),
    ),
    Strike(h, 570, 356, 281, strike),
    Strike(h, 949, 356, 281, strike),
    h.group.geometry({ at: { x: 160, y: 460 }, width: 1600, height: 130 }).overlap({ align: "center" }).style({ clip: { x: 1600 * (1 - write), y: -50, width: 1600 * write, height: 210 } }).children(
      h.group.row({ gap: 24, align: "center" }).children(Ar(h, "مدتين متتاليتين", 64, color.red, font.hand), Ar(h, "…", 60, color.faint), Ar(h, "ست سنوات", 64, color.red, font.hand), Mono(h, "2019", 40, color.red)),
    ),
    (() => {
      const tip = pen({ x: 949, y: 360, w: 281, p: strike }, { x: 455, y: 560, w: 1010, p: write })
      return Pencil(h, tip.x, tip.y, -150, after(now, lineStart(p, 1), 0.2, 0.4) * (1 - after(now, lineEnd(p, 1), 0, 0.4)))
    })(),
  ])
})

/** S20 The ledger: the dark days, line by line, then the total. */
export const S20 = shot("S20", (h, now, p) => {
  const row = (i: number) => after(now, lineStart(p, 0), 0.3 + i * 0.5, 0.3)
  const total = Animation.spring({ frame: Video.since(now, lineStart(p, 0)) - 2.6 * now.fps, fps: now.fps, stiffness: 200, damping: 14 })
  const rows = [
    ["1934–35", "377"],
    ["1952–56", "1,291"],
    ["2011–12", "681"],
    ["2013–14", "199"],
  ]
  return Table(h, 0.35, [], [
    h.group.geometry({ at: { x: 560, y: 160 }, width: 800, height: 760 }).column({ align: "end", gap: 18, padding: 60 }).style({ fill: color.cream, radius: 4, shadow: { x: 10, y: 16, blur: 30, color: "#000000", opacity: 0.5 } }).children(
      ...rows.map(([a, b], i) => h.group.style({ opacity: row(i) }).row({ gap: 60 }).children(Mono(h, a ?? "", 44, color.ink), Mono(h, (b ?? "").padStart(5, " "), 44, color.ink))),
      h.rect.geometry({ width: 600 * row(4), height: 4 }).style({ fill: color.ink }),
      h.group.style({ transform: { scale: Math.max(0, total) } }).children(Mono(h, "2,548", 96, color.red)),
      Ar(h, "يومًا بلا دستور", 44, color.ink).style({ opacity: Math.min(1, Math.max(0, total)) }),
    ),
  ])
})

/** S21 Still at its desk: the lamp goes down; the Belgian tail is the last thing lit. */
export const S21 = shot("S21", (h, now, p) => {
  const down = after(now, lineStart(p, 1), 0, 2.4, easeInOut)
  const tailLight = 1 - after(now, lineEnd(p, 1), 0.6, 1, easeInOut)
  return Table(h, 0.15 + 0.85 * down, [
    Sheet(h, 160, 260, 1600, 480, { lines: 7 },
      At(h, 0, 100, 1600, 120).children(Ar(h, "السيادة للشعب وحده ، يمارسها ويحميها ، وهو مصدر السلطات …", 50, color.ink)),
    ),
  ], [
    h.group.geometry({ at: { x: 560, y: 500 }, width: 800, height: 100 }).overlap({ align: "center" }).style({ fill: color.lamp, radius: 6, opacity: tailLight, shadow: { x: 0, y: 0, blur: 40, color: color.lamp, opacity: 0.6 } }).children(
      Ar(h, "على الوجه المبين فى الدستور", 54, color.ink, font.bold),
    ),
  ])
})

/** S22 End card: sources and notes. */
export const S22 = shot("S22", (h, now, p) => {
  const fade = after(now, p.start, 0.3, 0.8)
  return h.group.geometry({ width: "fill", height: "fill" }).style({ fill: color.night }).children(
    h.group.geometry({ width: "fill", height: "fill" }).column({ align: "center", justify: "center", gap: 20 }).style({ opacity: fade }).children(
      Mono(h, "egypt-law · hzmmohamed.github.io/egypt-law", 34, color.cream),
      Mono(h, "Texts: Wikisource · UMN Human Rights Library · Manshurat Gazette scans", 28, color.faint),
      Mono(h, "Some texts are AI transcriptions not yet checked by a person,", 28, color.faint),
      Mono(h, "and none is yet checked against the Official Gazette.", 28, color.faint),
      Mono(h, "Belgian text: Digithèque MJP · Voice: machine-generated (Kokoro) · Made with corte", 28, color.faint),
    ),
  )
})

export const shots = [S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22] as const
