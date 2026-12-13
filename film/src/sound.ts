// The film's sound (stage 8): the drafting table's own noises, synthesized (nothing to license), a
// clock that ticks only in the dark, a room tone, and a sparse plucked motif in the Hijaz scale,
// "the clerk's theme", that changes register with the story and stops for the 1980 edit.
//
// Each shot has a cue sheet: sounds placed at the same moments its picture keys to (src/shots.ts),
// counted from the shot's start, from a line's start, or back from a line's end.
import { Foley, Mix, Sound } from "corte-video"
import { Duration, Effect, Schema } from "effect"

const tau = 2 * Math.PI
const hz = (note: number) => 440 * 2 ** ((note - 69) / 12)
const ms = (seconds: number) => `${Math.round(seconds * 1000)} millis` as const

/** The score's bus: one small room, ducking under the voice. */
export const Score = Mix.group("Score", { role: "music", gain: 0.14, filters: [Mix.reverb({ tail: "1.6 seconds", wet: 0.22 })] })
/** The table's room: effects share it, so they sound like one place. */
export const Room = Mix.group("Room", { role: "effects", gain: 0.45, filters: [Mix.reverb({ tail: "0.5 seconds", wet: 0.12 })] })

// ---- the table's sounds -------------------------------------------------------------------------

/** The lamp's pull chain: two small clicks and a tick of metal. */
const lampClick = Sound.synth("film/lamp-click", {
  length: "0.25 seconds",
  render: (age, noise) =>
    noise() * (Math.exp(-age / 0.0025) + 0.6 * (age > 0.07 ? Math.exp(-(age - 0.07) / 0.002) : 0)) +
    0.25 * Math.sin(tau * 2600 * age) * Math.exp(-age / 0.03),
})

/** Graphite on paper: noise in strokes, `length` long. Its colour is set where it's played. */
const scratch = Sound.make("film/scratch", { args: { seconds: Schema.Finite, rate: Schema.Finite } }, ({ seconds, rate }) => ({
  length: Duration.seconds(seconds),
  render: (age, noise) => {
    const stroke = Math.pow(Math.abs(Math.sin(Math.PI * rate * age)), 0.6)
    const edge = Math.min(1, age * 40, (seconds - age) * 30)
    return noise() * stroke * edge * 0.8
  },
}))

/** A wooden drawer on its runners. */
const drawer = Sound.synth("film/drawer", {
  length: "0.8 seconds",
  render: (age, noise) => {
    const judder = 0.6 + 0.4 * Math.sin(tau * 38 * age)
    return noise() * judder * Math.min(1, age * 20) * Math.exp(-Math.max(0, age - 0.55) / 0.05) * 0.9
  },
})

/** A rubber stamp: a felt thump and a slap. */
const stamp = Sound.synth("film/stamp", {
  length: "0.4 seconds",
  render: (age, noise) => Math.sin(tau * 85 * age) * Math.exp(-age / 0.07) + 0.5 * noise() * Math.exp(-age / 0.008),
})

/** One typewriter key and its bar striking the platen. */
const key = Sound.synth("film/key", {
  length: "0.12 seconds",
  render: (age, noise) => noise() * Math.exp(-age / 0.004) + 0.3 * Math.sin(tau * 1800 * age) * Math.exp(-age / 0.015),
})

/** A brass name plate set down: inharmonic partials, a few pitches so 49 don't sound like one. */
const clink = Sound.make("film/clink", { args: { pitch: Schema.Finite } }, ({ pitch }) => ({
  length: "0.35 seconds",
  render: (age) => {
    const f = 2100 * pitch
    return (
      (Math.sin(tau * f * age) + 0.6 * Math.sin(tau * f * 1.63 * age) + 0.35 * Math.sin(tau * f * 2.48 * age)) *
      Math.exp(-age / 0.07) *
      Math.min(1, age * 3000) *
      0.5
    )
  },
}))

/** The copier: a mains hum and its lamp's sweep. */
const copier = Sound.synth("film/copier", {
  length: "3 seconds",
  render: (age, noise) => {
    const env = Math.min(1, age * 4, (3 - age) * 4)
    return env * (0.35 * Math.sin(tau * 100 * age) + 0.15 * Math.sin(tau * 200 * age) + 0.25 * noise() * (0.5 + 0.5 * Math.sin(tau * 0.33 * age)))
  },
})

/** A desk calendar's pages riffled: `count` flips over `seconds`. */
const riffle = Sound.make("film/riffle", { args: { count: Schema.Finite, seconds: Schema.Finite } }, ({ count, seconds }) => ({
  length: Duration.seconds(seconds + 0.1),
  render: (age, noise) => {
    const step = seconds / count
    const into = age % step
    return age < seconds ? noise() * Math.exp(-into / 0.012) * 0.7 : 0
  },
}))

/** A wall clock's tick. */
const tick = Sound.synth("film/tick", {
  length: "0.08 seconds",
  render: (age, noise) => 0.5 * noise() * Math.exp(-age / 0.003) + 0.4 * Math.sin(tau * 3200 * age) * Math.exp(-age / 0.01),
})

/** The room: a low wash of air under everything. Its lows and highs are shaped where it's played. */
const room = Sound.synth("film/room", { length: "4 seconds", role: "ambience", render: (_age, noise) => noise() * 0.5 })

/** The dark: a low drone, two sines a fifth apart, slowly beating. */
const drone = Sound.make("film/drone", { args: { seconds: Schema.Finite } }, ({ seconds }) => ({
  length: Duration.seconds(seconds),
  role: "music",
  render: (age) => {
    const env = Math.min(1, age / 1.2, (seconds - age) / 1.2)
    return env * (0.6 * Math.sin(tau * 55 * age) + 0.4 * Math.sin(tau * 82.6 * age) + 0.2 * Math.sin(tau * 55.4 * age))
  },
}))

/** An electric flicker: a buzz at mains frequency, stuttering. */
const buzz = Sound.synth("film/buzz", {
  length: "3 seconds",
  render: (age) => {
    const on = Math.sin(tau * 7 * age) + Math.sin(tau * 11.3 * age) > 0.3 ? 1 : 0.15
    return on * 0.3 * Math.sign(Math.sin(tau * 100 * age)) * Math.min(1, age * 10, (3 - age) * 10)
  },
})

// ---- the clerk's theme --------------------------------------------------------------------------

/** A plucked string, oud-like: a few harmonics, a quick attack, a short ring. */
const pluck = Sound.make("film/pluck", { args: { note: Schema.Finite } }, ({ note }) => ({
  length: "1.6 seconds",
  role: "music",
  render: (age) => {
    const f = hz(note)
    const decay = Math.exp(-age / 0.45)
    return (
      (Math.sin(tau * f * age) + 0.5 * Math.sin(tau * 2 * f * age) * Math.exp(-age / 0.2) + 0.25 * Math.sin(tau * 3 * f * age) * Math.exp(-age / 0.1)) *
      decay *
      Math.min(1, age * 1500) *
      0.6
    )
  },
}))

/** The motif in D Hijaz (D Eb F# G A): steps in semitones from D4 and beats; a lopsided waltz. */
const motif: ReadonlyArray<readonly [number, number]> = [
  [0, 1],
  [1, 0.5],
  [4, 0.5],
  [5, 1],
  [4, 1],
  [1, 1],
  [0, 2],
]

/**
 * The motif from `at` seconds: `transpose` semitones, `beat` seconds a beat, and `last` to end
 * somewhere else (the ending stops on Eb, unresolved).
 */
const theme = (at: number, opts: { transpose?: number; beat?: number; gain?: number; last?: number } = {}) =>
  Effect.gen(function* () {
    let t = at
    for (let i = 0; i < motif.length; i++) {
      const [step, beats] = motif[i]!
      const note = 62 + (opts.transpose ?? 0) + (i === motif.length - 1 && opts.last !== undefined ? opts.last : step)
      yield* Sound.play(pluck({ note }), { offset: ms(t), through: Score, gain: opts.gain ?? 1 })
      t += beats * (opts.beat ?? 0.6)
    }
  })

// ---- cue sheets ---------------------------------------------------------------------------------

const play = (sound: Sound.Sound, at: number, gain: number, filters: ReadonlyArray<Mix.Filter> = []) =>
  Sound.play(sound, { offset: ms(at), through: Room, gain, filters: [...filters] })

const graphite = [Mix.highpass(1800), Mix.lowpass(7000)]
const woody = [Mix.lowpass(700)]
const paper = (at = 0, length = 0.6, gain = 0.35) =>
  Sound.play(Foley.whoosh({ length: `${length} seconds` }), { sync: "peak", offset: ms(at), through: Room, gain, filters: [Mix.lowpass(2500)] })
const ticks = (from: number, every: number, count: number, gain = 0.5) =>
  Effect.forEach(Array.from({ length: count }, (_, i) => i), (i) => play(tick, from + i * every, gain), { discard: true })

/** When a cue plays: `start` of the shot, a line's start (`line`), or back from a line's end (`end`). */
export type Anchor = { readonly from: "start" } | { readonly from: "line"; readonly line: number } | { readonly from: "end"; readonly line: number }
type Placing = ReturnType<typeof play>
export interface Cue {
  readonly anchor: Anchor
  readonly play: Effect.Effect<void, Effect.Error<Placing>, Effect.Services<Placing>>
}

const cue = (anchor: Anchor, p: Effect.Effect<unknown, Effect.Error<Placing>, Effect.Services<Placing>>): Cue => ({ anchor, play: Effect.asVoid(p) })
const atStart = (p: Parameters<typeof cue>[1]) => cue({ from: "start" }, p)
const atLine = (line: number, p: Parameters<typeof cue>[1]) => cue({ from: "line", line }, p)
const atEnd = (line: number, p: Parameters<typeof cue>[1]) => cue({ from: "end", line }, p)

/** Under every shot: the room. */
export const roomTone = Sound.loop(room, { gain: 0.06, filters: [Mix.highpass(60), Mix.lowpass(380)] })

/** Each shot's cues, S01 first. Times match the picture's in src/shots.ts. */
export const cues: ReadonlyArray<ReadonlyArray<Cue>> = [
  // S01 the line lifts; the stamp lands as the line ends
  [atStart(theme(0.2, { gain: 0.8 })), atStart(paper(0.9, 1, 0.25)), atEnd(0, play(stamp, -0.4, 0.8))],
  // S02 push in
  [atStart(paper(0, 0.6, 0.3))],
  // S03 the strip travels; its words re-set, one key each
  [atStart(paper(0, 0.8, 0.4)), atLine(1, Effect.forEach([0, 1, 2, 3], (i) => play(key, 0.3 + i * 0.45, 0.6), { discard: true }))],
  // S04 the tail highlighted; the drawer
  [atLine(0, play(scratch({ seconds: 1.3, rate: 3 }), 0.2, 0.25, [Mix.highpass(900), Mix.lowpass(4000)])), atLine(1, play(drawer, 0, 0.7, woody))],
  // S05 forty-nine plates set down
  [
    atStart(theme(0.1, { gain: 0.6 })),
    atLine(0, Effect.forEach(Array.from({ length: 49 }, (_, i) => i), (i) => play(clink({ pitch: 0.9 + 0.05 * (i % 5) }), 0.6 + i * 0.035 + 0.2, 0.06), { discard: true })),
  ],
  // S06 a sheet slides in; the copier
  [atStart(paper(0, 0.6, 0.35)), atLine(0, play(copier, 1.5, 0.15, [Mix.lowpass(3000)]))],
  // S07 the lamp off; 377 days tick by
  [atLine(0, play(lampClick, 0.3, 0.7)), atStart(Sound.play(drone({ seconds: 7 }), { offset: ms(0.4), through: Score, gain: 0.6 })), atLine(1, ticks(0, 0.25, 9, 0.35))],
  // S08 the drawer, the lamp on
  [atStart(play(lampClick, 0.1, 0.7)), atLine(0, play(drawer, 0.3, 0.7, woody)), atLine(0, paper(1, 0.8, 0.2))],
  // S09 the long dark: a slow clock
  [atStart(play(lampClick, 0.1, 0.6)), atStart(Sound.play(drone({ seconds: 9 }), { offset: ms(0.3), through: Score, gain: 0.7 })), atStart(ticks(0.8, 1, 7, 0.45))],
  // S10 light; the plates swept; the typewriter; the theme returns, an octave up
  [
    atStart(play(lampClick, 0, 0.7)),
    atLine(0, paper(1.8, 1.2, 0.3)),
    atLine(0, Effect.forEach([0, 1, 2, 3, 4, 5], (i) => play(clink({ pitch: 0.95 + 0.04 * i }), 2.3 + i * 0.03, 0.15), { discard: true })),
    atLine(1, Effect.forEach(Array.from({ length: 26 }, (_, i) => i), (i) => play(key, i * 0.085 + 0.02 * Math.sin(i * 7), 0.4), { discard: true })),
    atLine(2, theme(0.2, { transpose: 12, gain: 0.6 })),
  ],
  // S11 strike, then write
  [atStart(paper(0, 0.5, 0.25)), atLine(0, play(scratch({ seconds: 0.6, rate: 2 }), 1.2, 0.25, graphite)), atLine(0, play(scratch({ seconds: 0.9, rate: 7 }), 2.2, 0.25, graphite))],
  // S12 one word
  [atLine(0, play(scratch({ seconds: 0.9, rate: 7 }), 1.4, 0.25, graphite))],
  // S13 two desks over; the theme low and slow; the ×1 badge
  [atStart(paper(0, 0.8, 0.35)), atLine(0, theme(0.3, { transpose: -12, beat: 0.8, gain: 0.7 })), atLine(2, play(clink({ pitch: 0.7 }), 0, 0.35))],
  // S14 the centre: no music; the pencil; the badge falls off the table
  [
    atStart(paper(0, 0.6, 0.3)),
    atLine(0, play(scratch({ seconds: 0.7, rate: 2 }), 1.6, 0.25, graphite)),
    atLine(0, play(scratch({ seconds: 1.1, rate: 7 }), 2.5, 0.25, graphite)),
    atLine(1, Sound.play(Foley.whoosh({ length: "0.5 seconds" }), { offset: ms(0.25), through: Room, gain: 0.2 })),
    atLine(1, play(clink({ pitch: 0.6 }), 1.05, 0.45)),
    atLine(1, play(clink({ pitch: 0.62 }), 1.35, 0.2)),
    atLine(1, play(clink({ pitch: 0.64 }), 1.5, 0.08)),
  ],
  // S15 two letters, two pops
  [atStart(paper(0, 0.6, 0.3)), atLine(0, play(Foley.pop(), 3.2, 0.35)), atLine(0, play(Foley.pop(), 3.6, 0.35))],
  // S16 twenty-five years riffled; a steady clock
  [atStart(paper(0, 0.5, 0.25)), atLine(0, play(riffle({ count: 25, seconds: 2.6 }), 1, 0.35, [Mix.highpass(500)])), atStart(ticks(0.5, 1, 5, 0.3))],
  // S17 dark; a flicker; dark
  [
    atStart(play(lampClick, 0.2, 0.6)),
    atStart(Sound.play(drone({ seconds: 10 }), { offset: ms(0.4), through: Score, gain: 0.6 })),
    atLine(1, play(lampClick, 0, 0.6)),
    atLine(1, play(buzz, 0.05, 0.12, [Mix.lowpass(1500)])),
    atLine(2, play(lampClick, 0, 0.6)),
    atLine(2, ticks(0.2, 0.8, 3, 0.35)),
  ],
  // S18 light; a sheet slides in; the copier
  [atStart(play(lampClick, 0, 0.6)), atStart(paper(0.1, 0.6, 0.35)), atLine(0, play(copier, 1.6, 0.15, [Mix.lowpass(3000)]))],
  // S19 strike, then write
  [atStart(paper(0, 0.5, 0.25)), atLine(1, play(scratch({ seconds: 0.8, rate: 2 }), 0.6, 0.25, graphite)), atLine(1, play(scratch({ seconds: 1.2, rate: 7 }), 1.4, 0.25, graphite))],
  // S20 the ledger: four entries, the total stamped
  [atStart(paper(0, 0.6, 0.35)), atLine(0, Effect.forEach([0, 1, 2, 3], (i) => play(scratch({ seconds: 0.25, rate: 9 }), 0.3 + i * 0.5, 0.25, graphite), { discard: true })), atLine(0, play(stamp, 2.6, 0.7))],
  // S21 the theme, slower, ending unresolved; the lamp out after the last word
  [atStart(paper(0, 0.6, 0.3)), atLine(0, theme(0.4, { beat: 0.85, gain: 0.7, last: 1 })), atEnd(1, play(lampClick, 0.6, 0.7))],
  // S22 silence
  [],
]
