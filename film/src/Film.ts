// The film: "The Sentence That Wouldn't Leave". 22 shots on the drafting table (src/shots.ts), each
// as long as its lines (animatic/lines.ts) and the pauses after them, which the animatic locked.
//   bunx corte timeline src/Film.ts
//   bunx corte strip src/Film.ts --samples 24 --output out/film-sheet.png
//   bunx corte render src/Film.ts --output out/film.mp4 --loudness -14
import { Captions, Composition, Film, GoogleFonts, Speech } from "corte-video"
import { Effect } from "effect"
import { lines } from "../animatic/lines.ts"
import { font, Gazette1971, rtl } from "./look.ts"
import { shots } from "./shots.ts"
import { cues, roomTone } from "./sound.ts"

class Narrator extends Speech.Voice<Narrator>()("film/Narrator", { speaker: "NARRATOR" }) {}

const CaptionFont = GoogleFonts.Amiri({ weight: 400 })

type Kind = "fade" | "wipe" | "slide" | "iris" | "slice" | "zoom"
/**
 * How each shot enters (index 1 = S02). A transition says something: zoom is a push in or out, slide
 * is "next desk", fade is time passing, wipe turns a page. None means a cut: the lamp's own
 * clicks (S07, S08, S10) are cuts, so the light does the work.
 */
const enters: ReadonlyArray<readonly [Kind, number] | null> = [
  null, // S01
  ["zoom", 0.6], // S02 push in on the strip
  ["slide", 0.8], // S03 the strip travels to Cairo
  null, // S04
  ["zoom", 0.5], // S05 pull out to the desk
  ["slide", 0.6], // S06 a new sheet arrives
  null, // S07 lamp off
  null, // S08 lamp on
  ["fade", 0.6], // S09 years pass
  null, // S10 lamp on
  ["zoom", 0.5], // S11 closer
  ["fade", 0.5], // S12 same sheet, seven years on
  ["slide", 0.8], // S13 two desks over
  ["zoom", 0.6], // S14 push in on the phrase
  ["slide", 0.6], // S15 next sheet
  ["zoom", 0.5], // S16 pull out
  ["fade", 0.7], // S17 time passes
  ["slide", 0.6], // S18 a new sheet
  ["zoom", 0.5], // S19 push in on art. 140
  ["wipe", 0.6], // S20 the ledger page
  ["slide", 0.6], // S21 back to the hero's desk
  ["fade", 1], // S22 the lamp is out
]

const program = (index: number) =>
  Effect.gen(function* () {
    const start = yield* Film.now
    const sheet = cues[index] ?? []
    const at = (match: (c: (typeof sheet)[number]) => boolean) => Effect.forEach(sheet.filter(match), (c) => c.play, { discard: true })
    yield* roomTone
    yield* at((c) => c.anchor.from === "start")
    const said = []
    for (const [i, line] of (lines[index] ?? []).entries()) {
      yield* at((c) => c.anchor.from === "line" && c.anchor.line === i)
      const { start: s, end } = yield* Narrator.say(line.say, { caption: rtl(line.caption) })
      said.push({ start: s, end })
      yield* at((c) => c.anchor.from === "end" && c.anchor.line === i)
      yield* Effect.sleep(line.after ?? "0.25 seconds")
    }
    if (index === lines.length) yield* Effect.sleep("6 seconds")
    return { start, lines: said }
  })

const timeline = () =>
  Effect.gen(function* () {
    for (let index = 0; index < shots.length; index++) {
      const view = shots[index]!
      const enter = enters[index]
      yield* Film.shot(view, program(index), enter ? { enter: { kind: enter[0], over: `${enter[1]} seconds` } } : {})
    }
  })

export default Film.composition({
  video: { width: 1920, height: 1080, fps: 30 },
  assets: { fonts: [font.body, font.bold, font.hand, font.french, font.mono, CaptionFont], images: [Gazette1971] },
  timeline,
  captions: {
    linger: "0.3 seconds",
    draw: Captions.box({ fontSize: 44, font: CaptionFont, fill: "#F6EBD3", background: "#120D0A", opacity: 0.88, speaker: false }),
  },
}).pipe(Composition.provide([Narrator.toLayer(Speech.model("kokoro", { voice: "bm_george", speed: 0.95 }))]), Composition.entry)
