// Fallback audition: English narration (Kokoro) with Arabic captions.
//   bunx corte render audition/english.ts --output out/audition-english.wav
import { Composition, Film, Speech, Video } from "corte-video"
import { Effect } from "effect"

class George extends Speech.Voice<George>()("audition/George", { speaker: "bm_george" }) {}
class Lewis extends Speech.Voice<Lewis>()("audition/Lewis", { speaker: "bm_lewis" }) {}
class Heart extends Speech.Voice<Heart>()("audition/Heart", { speaker: "af_heart" }) {}

const line = "In nineteen eighty, three words became two: for further terms… and the limit was gone."
const caption = "سنة ١٩٨٠، صارت ثلاث كلمات كلمتين: «لمدد أخرى»… واختفى الحد."

const Blank = Video.view({ name: "Blank", view: (h) => h.group.style({ fill: "#F3ECDC" }) })

const timeline = () =>
  Film.shot(
    Blank,
    Effect.gen(function* () {
      yield* George.say(line, { caption })
      yield* Effect.sleep("1 second")
      yield* Lewis.say(line, { caption })
      yield* Effect.sleep("1 second")
      yield* Heart.say(line, { caption })
      yield* Effect.sleep("0.5 seconds")
    }),
  )

export default Film.composition({ video: { width: 640, height: 360, fps: 30 }, timeline }).pipe(
  Composition.provide([
    George.toLayer(Speech.model("kokoro", { voice: "bm_george", speed: 0.92 })),
    Lewis.toLayer(Speech.model("kokoro", { voice: "bm_lewis", speed: 0.95 })),
    Heart.toLayer(Speech.model("kokoro", { voice: "af_heart", speed: 0.95 })),
  ]),
  Composition.entry,
)
