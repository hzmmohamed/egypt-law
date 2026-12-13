// Voice audition 2: the same line in Chatterbox's own voice, read flat (0.5) and acted (1.0).
//   bunx corte render audition/chatterbox.ts --output out/audition-chatterbox.wav
import { Composition, Film, Speech, Video } from "corte-video"
import { Effect } from "effect"

class Narrator extends Speech.Voice<Narrator>()("audition/Chatterbox", { speaker: "Chatterbox", acts: ["intensity"] }) {}

const line =
  // Plain letters: Chatterbox's tokenizer has no ids for tashkeel, «» or … (it failed on them).
  "سنة ألف وتسعمئة وثمانين، صارت ثلاث كلمات كلمتين: لمدد أخرى. واختفى الحد."
const caption = 'In 1980, three words became two: "for further terms"… and the limit was gone.'

const Blank = Video.view({ name: "Blank", view: (h) => h.group.style({ fill: "#F3ECDC" }) })

const timeline = () =>
  Film.shot(
    Blank,
    Effect.gen(function* () {
      yield* Narrator.say(line, { caption, intensity: 0.5 })
      yield* Effect.sleep("1 second")
      yield* Narrator.say(line, { caption, intensity: 1 })
      yield* Effect.sleep("0.5 seconds")
    }),
  )

export default Film.composition({ video: { width: 640, height: 360, fps: 30 }, timeline }).pipe(
  Composition.provide([Narrator.toLayer(Speech.model("chatterbox", { voice: "default", language: "ar" }))]),
  Composition.entry,
)
