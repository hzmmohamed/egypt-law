// Voice audition: one line of the script (beat 6) in three Supertonic 3 Arabic voices.
//   bunx corte render audition/voices.ts --output out/audition.wav
import { Composition, Film, Speech, Video } from "corte-video"
import { Effect } from "effect"

class M1 extends Speech.Voice<M1>()("audition/M1", { speaker: "M1" }) {}
class M3 extends Speech.Voice<M3>()("audition/M3", { speaker: "M3" }) {}
class F2 extends Speech.Voice<F2>()("audition/F2", { speaker: "F2" }) {}

const line =
  "سنةَ ألفٍ وتسعمئةٍ وثمانين، صارت ثلاثُ كلماتٍ كلمتين: «لمددٍ أخرى»… واختفى الحد."
const caption = 'In 1980, three words became two: "for further terms"… and the limit was gone.'

const Blank = Video.view({ name: "Blank", view: (h) => h.group.style({ fill: "#F3ECDC" }) })

const timeline = () =>
  Film.shot(
    Blank,
    Effect.gen(function* () {
      yield* M1.say(line, { caption })
      yield* Effect.sleep("1 second")
      yield* M3.say(line, { caption })
      yield* Effect.sleep("1 second")
      yield* F2.say(line, { caption })
      yield* Effect.sleep("0.5 seconds")
    }),
  )

export default Film.composition({ video: { width: 640, height: 360, fps: 30 }, timeline }).pipe(
  Composition.provide([
    M1.toLayer(Speech.model("supertonic-3", { voice: "M1", language: "ar" })),
    M3.toLayer(Speech.model("supertonic-3", { voice: "M3", language: "ar" })),
    F2.toLayer(Speech.model("supertonic-3", { voice: "F2", language: "ar" })),
  ]),
  Composition.entry,
)
