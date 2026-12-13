// Stage 6 animatic: the storyboard stills cut to the temp voice, Arabic captions burned in.
// It locks the pace: each shot lasts as long as its lines and the pauses after them.
//   bunx corte timeline animatic/Animatic.ts
//   bunx corte render animatic/Animatic.ts --output out/animatic.mp4 --loudness -14
import { Captions, Composition, Film, GoogleFonts, Speech, Video } from "corte-video"
import { Effect, Schema } from "effect"
import { boardFonts, boardImages, shots, Slate } from "../storyboard/Board.ts"
import { lines } from "./lines.ts"

const CaptionFont = GoogleFonts.Amiri({ weight: 400 })

class Narrator extends Speech.Voice<Narrator>()("film/Narrator", { speaker: "NARRATOR" }) {}

// corte 0.1.2 lays text out LTR: a caption mixing Arabic with digits needs an RTL isolate; a pure
// Arabic one must not get one (it then measures too narrow).
const caption = (text: string) => (/[0-9٠-٩A-Za-z]/.test(text) ? "⁧" + text + "⁩" : text)

const Still = Video.view({
  name: "Still",
  props: Schema.Struct({ index: Schema.Number }),
  view: (h, { index }) => {
    const draw = shots[index] ?? shots[0]!
    return h.group.geometry({ width: "fill", height: "fill" }).children(draw(h), Slate(h, index + 1, ""))
  },
})

const shotProgram = (index: number) =>
  Effect.gen(function* () {
    for (const line of lines[index] ?? []) {
      yield* Narrator.say(line.say, { caption: caption(line.caption) })
      yield* Effect.sleep(line.after ?? "0.25 seconds")
    }
    return { index }
  })

const timeline = () =>
  Effect.gen(function* () {
    for (let index = 0; index < lines.length; index++) yield* Film.shot(Still, shotProgram(index), { key: `S${String(index + 1).padStart(2, "0")}` })
    yield* Film.shot(Still, Effect.as(Effect.sleep("5 seconds"), { index: lines.length }), { key: "S22" })
  })

export default Film.composition({
  video: { width: 1920, height: 1080, fps: 12 },
  assets: { fonts: [...boardFonts, CaptionFont], images: boardImages },
  timeline,
  captions: {
    linger: "0.3 seconds",
    draw: Captions.box({ fontSize: 46, font: CaptionFont, fill: "#F6EBD3", background: "#120D0A", opacity: 0.88, speaker: false }),
  },
}).pipe(Composition.provide([Narrator.toLayer(Speech.model("kokoro", { voice: "bm_george", speed: 0.95 }))]), Composition.entry)
