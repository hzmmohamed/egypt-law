// Stage 0 spike: does corte (Skia) shape Arabic and lay it out right to left?
//   bunx corte frame spike/Arabic.ts --at 1s --output out/spike-arabic.png
import { Composition, Film, GoogleFonts, Video } from "corte-video"

const Naskh = GoogleFonts.Amiri({ weight: 400 })
const Kufi = GoogleFonts.Noto_Kufi_Arabic({ weight: 700 })
const Latin = GoogleFonts.Noto_Naskh_Arabic({ weight: 400 })

// corte 0.1.2 lays paragraphs out with an LTR base direction. A Unicode right-to-left isolate
// (RLI … PDI) makes the bidi algorithm order mixed Arabic/Latin/digit text as Arabic reads.
const RLI = "\u2067"
const PDI = "\u2069"
const rtl = (text: string) => RLI + text + PDI

const Spike = Video.view({
  name: "Spike",
  reads: { time: Video.Time },
  view: (h) => {
    const t = Math.min(1, h.reads.time.frame / 30)
    return h.group
      .column({ gap: 28, align: "center", justify: "center" })
      .style({ fill: "#F3ECDC" })
      .children(
        // Pure Arabic, Naskh: joining, lam-alef ligature, diacritics-free.
        h.label.style({ font: Naskh, fontSize: 84, fill: "#1E1A16" }).children("جميع السلطات مصدرها الأمة"),
        // Art. 77 (1971) and the 1980 change, Kufi display face.
        h.label.style({ font: Kufi, fontSize: 64, fill: "#1E1A16" }).children(
          RLI + "لمدة ",
          h.span.style({ fill: "#8C1D18", opacity: 1 - 0.6 * t, box: { fill: "#E9C46A", padding: { x: 6, y: 0 }, radius: 4 } }).children("تالية ومتصلة"),
          " — ",
          h.span.style({ fill: "#1D4E89" }).children("أخرى" + PDI),
        ),
        // A span cutting inside a word: does joining survive the boundary?
        h.label.style({ font: Naskh, fontSize: 72, fill: "#1E1A16" }).children("ال", h.span.style({ fill: "#8C1D18" }).children("ملك"), " / الملك"),
        // Mixed direction: Arabic with Latin and digits inside.
        h.label.style({ font: Latin, fontSize: 48, fill: "#1E1A16" }).children(rtl("المادة 77 من دستور 1971 (Article 77) — الملك: 49 مرة")),
        // Arabic-Indic digits and a long line that must wrap right-aligned.
        h.label
          .geometry({ width: 1400 })
          .style({ textAlign: "end", font: Naskh, fontSize: 44, fill: "#1E1A16", opacity: t })
          .children("الإسلام دين الدولة، واللغة العربية لغتها الرسمية، ومبادئ الشريعة الإسلامية المصدر الرئيسي للتشريع. المادة ٢ — ١٩٨٠"),
      )
  },
})

export default Film.composition({
  video: { width: 1920, height: 1080, fps: 30 },
  assets: { fonts: [Naskh, Kufi, Latin] },
  timeline: () => Film.shot(Spike, { length: "5 seconds" }),
}).pipe(Composition.entry)
