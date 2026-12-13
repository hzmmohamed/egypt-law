// Stage 4 style frames: three looks for the drafting-table world, each shown in three key shots
// (the hero, S02/S03; the centrepiece, S14; a dark gap, S09), with the Arabic caption bar.
//   bunx corte strip style/Styles.ts --frames 1,3,5,7,9,11,13,15,17 --output out/styles.png
// Second n (0-8) shows direction floor(n / 3), shot n % 3.
import { Assets, Composition, Film, GoogleFonts, Scene, Video } from "corte-video"

const Amiri = GoogleFonts.Amiri({ weight: 400 })
const AmiriBold = GoogleFonts.Amiri({ weight: 700 })
const Kufi = GoogleFonts.Noto_Kufi_Arabic({ weight: 800 })
const KufiBody = GoogleFonts.Noto_Kufi_Arabic({ weight: 500 })
const Ruqaa = GoogleFonts.Aref_Ruqaa({ weight: 700 })
const Baskerville = GoogleFonts.Libre_Baskerville({ weight: 400 })
const Mono = GoogleFonts.IBM_Plex_Mono({ weight: 500 })
const Gazette = Assets.image("Gazette1971", new URL("../storyboard/assets/gazette-1971-p7.png", import.meta.url))

type H = Video.H
type Font = typeof Amiri

interface Look {
  readonly name: string
  readonly ground: (h: H, dark: boolean) => Video.Content
  readonly paper: string
  readonly ink: string
  readonly faint: string
  readonly accent: string
  readonly body: Font
  readonly display: Font
  readonly hand: Font
  readonly shadow: { x: number; y: number; blur: number; color: string; opacity: number }
  readonly scan: number
  /** Kufi is wider than Naskh: its sizes are scaled down to set the same words in the same room. */
  readonly scale: number
  /** Filters for the paper and the ground only; type and red edits sit on top, crisp. */
  readonly filters: (frame: number) => ReadonlyArray<Scene.Filter>
  readonly captionGround: string
  readonly captionInk: string
  readonly counter: { ground: string; ink: string; font: Font }
}

const looks: ReadonlyArray<Look> = [
  {
    // 1A Lamp and Gazette: warm, physical, a lamp pool on dark wood; real scans as the paper.
    name: "1A Lamp & Gazette",
    ground: (h, dark) =>
      h.group.geometry({ width: "fill", height: "fill" }).children(
        h.rect.geometry({ width: "fill", height: "fill" }).style({
          fill: Scene.Gradient.Linear({
            from: { x: 0, y: 0 },
            to: { x: "100%", y: "100%" },
            stops: [
              { offset: 0, color: "#3B2A1F" },
              { offset: 0.5, color: "#5A3E2B" },
              { offset: 1, color: "#2A1D15" },
            ],
          }),
        }),
        h.rect.geometry({ width: "fill", height: "fill" }).style({
          fill: Scene.Gradient.Radial({
            center: { x: "50%", y: "42%" },
            radius: 1000,
            radiusY: 640,
            stops: [
              { offset: 0, color: "#FFE2A0", opacity: dark ? 0 : 0.42 },
              { offset: 1, color: "#000000", opacity: dark ? 0.85 : 0.55 },
            ],
          }),
        }),
      ),
    paper: "#F1E4C8",
    ink: "#1E1A16",
    faint: "#8F8169",
    accent: "#B3261E",
    body: Amiri,
    display: AmiriBold,
    hand: Ruqaa,
    shadow: { x: 10, y: 16, blur: 30, color: "#000000", opacity: 0.45 },
    scan: 0.1,
    scale: 1,
    filters: (frame) => [Scene.Filter.Grain({ amount: 0.06, seed: frame })],
    captionGround: "#120D0A",
    captionInk: "#F6EBD3",
    counter: { ground: "#120D0A", ink: "#FFD98A", font: Mono },
  },
  {
    // 1B Ministry Green: flat cut paper on a green baize desk; hard shadows; bold Kufi; stamp red.
    name: "1B Ministry Green",
    ground: (h, dark) =>
      h.rect.geometry({ width: "fill", height: "fill" }).style({ fill: dark ? "#0F1A14" : "#2F4A3A" }),
    paper: "#F4EEDC",
    ink: "#16201B",
    faint: "#7C8A80",
    accent: "#D2372A",
    body: KufiBody,
    display: Kufi,
    hand: Kufi,
    shadow: { x: 14, y: 14, blur: 0, color: "#0E1712", opacity: 0.7 },
    scan: 0,
    scale: 0.72,
    filters: () => [],
    captionGround: "#F4EEDC",
    captionInk: "#16201B",
    counter: { ground: "#D2372A", ink: "#F4EEDC", font: Kufi },
  },
  {
    // 1C Gazette Ink: the whole frame is newsprint, printed in two inks (black, red), dithered.
    name: "1C Gazette Ink",
    // No table: the frame is the page. The real scan fills it, printed faint, and sheets are the
    // same paper, so type looks printed onto the Gazette itself.
    ground: (h, dark) =>
      h.group.geometry({ width: "fill", height: "fill" }).style({ fill: dark ? "#141210" : "#E9E2D0" }).children(
        h.image.source(Gazette).geometry({ width: "fill", height: "fill" }).style({ fit: "cover", opacity: dark ? 0.08 : 0.2 }),
      ),
    paper: "#E9E2D0",
    ink: "#141210",
    faint: "#7D776B",
    accent: "#C1272D",
    body: Amiri,
    display: AmiriBold,
    hand: Ruqaa,
    shadow: { x: 0, y: 0, blur: 0, color: "#000000", opacity: 0 },
    scan: 0,
    scale: 1,
    filters: () => [Scene.Filter.Dither({ palette: ["#141210", "#E9E2D0"], pattern: "bayer4" })],
    captionGround: "#141210",
    captionInk: "#E9E2D0",
    counter: { ground: "#E9E2D0", ink: "#141210", font: Mono },
  },
]

// corte 0.1.2 lays paragraphs out LTR: a line mixing Arabic with digits or Latin needs an RTL
// isolate (RLI … PDI); pure Arabic must not get one (it then measures too narrow and wraps).
const mixed = (text: string) => /[\u0600-\u06FF]/.test(text) && /[A-Za-z0-9\u0660-\u0669]/.test(text)
const Label = (h: H, text: string, font: Font, size: number, fill: string) =>
  h.label.style({ font, fontSize: size, fill }).children(mixed(text) ? "\u2067" + text + "\u2069" : text)

/** A sheet of paper, with the real Gazette scan printed faintly into it. */
const Sheet = (h: H, look: Look, x: number, y: number, w: number, hh: number, rotation: number, ...children: ReadonlyArray<Video.Content>) =>
  h.group
    .geometry({ at: { x, y }, width: w, height: hh })
    .style({ fill: look.paper, fillOpacity: look.name.startsWith("1C") ? 0 : 1, transform: { rotation }, shadow: look.shadow, clip: "box" })
    .children(
      h.image.source(Gazette).geometry({ width: "fill", height: "fill" }).style({ fit: "cover", opacity: look.scan }),
      h.group.geometry({ width: "fill", height: "fill" }).overlap({ align: "center" }).children(...children),
    )

/** The Arabic caption, bottom centre: how the subtitles will look. */
const Caption = (h: H, look: Look, text: string) =>
  h.group.geometry({ width: "fill", height: "fill" }).overlap({ align: { x: "center", y: "end" }, padding: { x: 96, y: 54 } }).children(
    h.group.overlap({ padding: { x: 26, y: 8 } }).style({ fill: look.captionGround, opacity: 0.9, radius: 4 }).children(
      Label(h, text, look.body, 42, look.captionInk),
    ),
  )

const Counter = (h: H, look: Look, x: number, y: number, value: string, label: string) =>
  h.group
    .geometry({ at: { x, y } })
    .column({ align: "center", gap: 2, padding: { x: 30, y: 16 } })
    .style({ fill: look.counter.ground, radius: 4 })
    .children(Label(h, value, look.counter.font, 96 * look.scale, look.counter.ink), Label(h, label, look.body, 36, look.counter.ink))

/** Shot 1: the hero, the sentence of 1923 on its strip, the Belgian original fading above it. */
const Hero = (h: H, look: Look) => [[
  look.ground(h, false),
  Sheet(h, look, 380, 70, 1160, 860, -1.5)], [
  h.group
    .geometry({ at: { x: 330, y: 330 }, width: 1260, height: 170 })
    .overlap({ align: "center" })
    .style({ fill: look.paper, shadow: look.shadow, transform: { rotation: 1 } })
    .children(Label(h, "جميع السلطات مصدرها الأمة", look.display, 96 * look.scale, look.ink)),
  h.group.geometry({ at: { x: 330, y: 230 }, width: 1260, height: 80 }).overlap({ align: "center" }).children(
    Label(h, "Tous les pouvoirs émanent de la Nation.", Baskerville, 40, look.faint),
  ),
  h.group.geometry({ at: { x: 330, y: 530 }, width: 1260, height: 80 }).overlap({ align: "center" }).children(
    Label(h, "المادة ٢٣ · ١٩٢٣", look.body, 44, look.accent),
  ),
  Caption(h, look, "سنة ١٩٢٣ وصلت إلى القاهرة، وتُرجمت جملةً بجملة"),
]]

/** Shot 2: art. 77 in 1980. One row of word labels laid out right to left; strike and edit. */
const Edit = (h: H, look: Look) => [[
  look.ground(h, false),
  Sheet(h, look, 140, 190, 1640, 560, 0.6)], [
    h.group.geometry({ at: { x: 140, y: 190 }, width: 1640, height: 560 }).overlap({ align: "center" }).children(h.group.column({ align: "center", gap: 10 }).children(
      Label(h, "المادة ٧٧", look.display, 56 * look.scale, look.faint),
      h.group.geometry({ height: 260 }).row({ gap: 28, align: "end" }).children(
        h.group.overlap({ align: "center" }).children(
          Label(h, "تالية ومتصلة", look.display, 84 * look.scale, look.ink),
          h.rect.geometry({ width: 430 * look.scale, height: 12 }).style({ fill: look.accent, transform: { rotation: -3 } }),
        ),
        h.group.column({ align: "center", gap: 0 }).children(
          Label(h, "لمدد أخرى", look.hand, 92 * look.scale, look.accent),
          Label(h, "لمدة", look.display, 84 * look.scale, look.ink),
        ),
        Label(h, "ويجوز إعادة انتخاب رئيس الجمهورية", look.body, 58 * look.scale, look.faint),
      ),
    ),
  ),
  Caption(h, look, "سنة ١٩٨٠، صارت ثلاث كلمات كلمتين… واختفى الحد"),
]]

/** Shot 3: a dark gap, 1952-56. */
const Dark = (h: H, look: Look) => [[
  look.ground(h, true),
  Sheet(h, look, 560, 110, 800, 860, 2),
  h.rect.geometry({ width: "fill", height: "fill" }).style({ fill: "#000000", opacity: look.name.startsWith("1C") ? 0.9 : 0.7 })], [
  Counter(h, look, 700, 330, "١٬٢٩١", "يومًا بلا دستور"),
  Caption(h, look, "١٩٥٢: سقط الدستور. ثلاث سنوات ونصف في الظلام"),
]]

const Name = (h: H, look: Look) =>
  h.group.geometry({ at: { x: 40, y: 30 } }).overlap({ padding: { x: 14, y: 6 } }).style({ fill: "#000000", radius: 4 }).children(
    Label(h, look.name, Mono, 30, "#FFFFFF"),
  )

const Styles = Video.view({
  name: "Styles",
  reads: { time: Video.Time },
  view: (h) => {
    const n = Math.min(8, Math.floor(h.reads.time.frame / h.reads.time.fps))
    const look = looks[Math.floor(n / 3)] ?? looks[0]!
    const parts = ([Hero, Edit, Dark][n % 3] ?? Hero)(h, look)
    const back = parts[0] ?? []
    const front = parts[1] ?? []
    return h.group.geometry({ width: "fill", height: "fill" }).children(
      h.layer.geometry({ width: "fill", height: "fill" }).style({ filters: look.filters(h.reads.time.frame) }).children(...back),
      ...front,
      Name(h, look),
    )
  },
})

export default Film.composition({
  video: { width: 1920, height: 1080, fps: 2 },
  assets: { fonts: [Amiri, AmiriBold, Kufi, KufiBody, Ruqaa, Baskerville, Mono], images: [Gazette] },
  timeline: () => Film.shot(Styles, { length: "9 seconds" }),
}).pipe(Composition.entry)
