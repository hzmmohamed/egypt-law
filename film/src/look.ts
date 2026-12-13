// The film's look, 1A "Lamp & Gazette" (style/decision.md): colours, faces, and the parts every
// shot is built from. Every part is a function of numbers the shot animates (how dark the lamp is,
// how far a strike has drawn), so the motion lives in the shots and the drawing lives here.
import { Animation, Assets, GoogleFonts, Moment, Scene, Video } from "corte-video"
import { Schema } from "effect"

export const font = {
  body: GoogleFonts.Amiri({ weight: 400 }),
  bold: GoogleFonts.Amiri({ weight: 700 }),
  hand: GoogleFonts.Aref_Ruqaa({ weight: 700 }),
  french: GoogleFonts.Libre_Baskerville({ weight: 400 }),
  mono: GoogleFonts.IBM_Plex_Mono({ weight: 500 }),
} as const

export const Gazette1971 = Assets.image("Gazette1971", new URL("../storyboard/assets/gazette-1971-p7.png", import.meta.url))

export const color = {
  woodDark: "#2A1D15",
  wood: "#5A3E2B",
  woodDeep: "#3B2A1F",
  lamp: "#FFE2A0",
  paper: "#F1E4C8",
  paperLine: "#DCCDAE",
  ink: "#1E1A16",
  faint: "#8F8169",
  red: "#B3261E",
  brass: "#B08D57",
  highlight: "#F3D98B",
  night: "#120D0A",
  cream: "#F6EBD3",
  amber: "#FFD98A",
} as const

/** Where a line was said: what a shot's picture keys to. */
export const Said = Schema.Struct({ start: Moment.Moment, end: Moment.Moment })
export type Said = typeof Said.Type

/** Every shot's props: the moment it starts and where each of its lines was said. */
export const ShotProps = Schema.Struct({ start: Moment.Moment, lines: Schema.Array(Said) })
export type ShotProps = typeof ShotProps.Type

type H = Video.H
type Now = Video.Now
export type Font = typeof font.body

const clamp01 = (x: number) => Math.min(1, Math.max(0, x))
export const easeOut = (x: number) => 1 - Math.pow(1 - clamp01(x), 3)
export const easeInOut = (x: number) => {
  const t = clamp01(x)
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2
}

/** Seconds since a mark (negative before it). */
export const secs = (now: Now, mark: Moment.Moment) => Video.since(now, mark) / now.fps

/** 0 → 1 over `dur` seconds, starting `delay` seconds after a mark, eased out. */
export const after = (now: Now, mark: Moment.Moment, delay: number, dur: number, ease = easeOut) =>
  ease((secs(now, mark) - delay) / dur)

/** A line's start, or the shot's start when the shot has fewer lines. */
export const lineStart = (p: ShotProps, i: number) => p.lines[i]?.start ?? p.start
export const lineEnd = (p: ShotProps, i: number) => p.lines[i]?.end ?? p.start

// corte 0.1.2 lays text out LTR: a line mixing Arabic with digits or Latin needs a right-to-left
// isolate; pure Arabic must not get one (it then measures too narrow and wraps).
export const rtl = (text: string) =>
  /[؀-ۿ]/.test(text) && /[A-Za-z0-9٠-٩]/.test(text) ? "⁧" + text + "⁩" : text

export const Ar = (h: H, text: string, size: number, fill: string = color.ink, face: Font = font.body) =>
  h.label.style({ font: face, fontSize: size, fill }).children(rtl(text))

export const Fr = (h: H, text: string, size: number, fill: string = color.ink) =>
  h.label.style({ font: font.french, fontSize: size, fill }).children(text)

export const Mono = (h: H, text: string, size: number, fill: string = color.cream) =>
  h.label.style({ font: font.mono, fontSize: size, fill }).children(text)

/** A box at a point of the 1920×1080 frame, its children centred in it. */
export const At = (h: H, x: number, y: number, w: number, hh: number) =>
  h.group.geometry({ at: { x, y }, width: w, height: hh }).overlap({ align: "center" })

const shadow = { x: 10, y: 16, blur: 30, color: "#000000", opacity: 0.45 }

/**
 * The table: dark wood, the lamp's pool of light, and `dark` from 0 (lamp on) to 1 (off). Shots
 * put their paper inside it; `over` is drawn after the darkness, lit by something else.
 */
export const Table = (h: H, dark: number, children: ReadonlyArray<Video.Content>, over: ReadonlyArray<Video.Content> = []) =>
  h.group.geometry({ width: "fill", height: "fill" }).children(
    h.rect.geometry({ width: "fill", height: "fill" }).style({
      fill: Scene.Gradient.Linear({
        from: { x: 0, y: 0 },
        to: { x: "100%", y: "100%" },
        stops: [
          { offset: 0, color: color.woodDeep },
          { offset: 0.5, color: color.wood },
          { offset: 1, color: color.woodDark },
        ],
      }),
    }),
    h.rect.geometry({ width: "fill", height: "fill" }).style({
      fill: Scene.Gradient.Radial({
        center: { x: "50%", y: "42%" },
        radius: 1000,
        radiusY: 640,
        stops: [
          { offset: 0, color: color.lamp, opacity: 0.42 },
          { offset: 1, color: "#000000", opacity: 0.55 },
        ],
      }),
    }),
    ...children,
    h.rect.geometry({ width: "fill", height: "fill" }).style({ fill: "#000000", opacity: 0.86 * clamp01(dark) }),
    ...over,
  )

/** A sheet of paper with ruled lines and the real Gazette scan faint in it. */
export const Sheet = (
  h: H,
  x: number,
  y: number,
  w: number,
  hh: number,
  opts: { rotation?: number; lines?: number; fill?: string; translate?: { x: number; y: number }; opacity?: number } = {},
  ...children: ReadonlyArray<Video.Content>
) => {
  const lines = opts.lines ?? Math.round(hh / 60)
  return h.group
    .geometry({ at: { x, y }, width: w, height: hh })
    .style({
      fill: opts.fill ?? color.paper,
      transform: { rotation: opts.rotation ?? 0 },
      translate: opts.translate ?? { x: 0, y: 0 },
      opacity: opts.opacity ?? 1,
      shadow,
      clip: "box",
    })
    .children(
      h.image.source(Gazette1971).geometry({ width: "fill", height: "fill" }).style({ fit: "cover", opacity: 0.09 }),
      ...Array.from({ length: lines }, (_, i) =>
        h.rect
          .geometry({ at: { x: w * 0.08 + (i % 3) * 12, y: hh * 0.1 + i * ((hh * 0.82) / lines) }, width: w * 0.84 - (i % 3) * 12, height: 5 })
          .style({ fill: color.paperLine, opacity: 0.8 }),
      ),
      ...children,
    )
}

/** A paper strip holding one phrase: the hero, or a quoted article. */
export const Strip = (
  h: H,
  x: number,
  y: number,
  w: number,
  hh: number,
  style: { rotation?: number; translate?: { x: number; y: number }; scale?: number; opacity?: number; fill?: string },
  ...children: ReadonlyArray<Video.Content>
) =>
  h.group
    .geometry({ at: { x, y }, width: w, height: hh })
    .overlap({ align: "center" })
    .style({
      fill: style.fill ?? color.paper,
      transform: { rotation: style.rotation ?? 0, scale: style.scale ?? 1 },
      translate: style.translate ?? { x: 0, y: 0 },
      opacity: style.opacity ?? 1,
      shadow,
    })
    .children(...children)

/**
 * A red strike drawn from right to left (Arabic reads that way) as `p` goes 0 → 1, over a phrase
 * whose box is (x, y, w); a pencil rides its tip.
 */
export const Strike = (h: H, x: number, y: number, w: number, p: number) =>
  p <= 0
    ? h.group
    : h.rect.geometry({ at: { x: x + w * (1 - p), y }, width: w * p, height: 8 }).style({ fill: color.red, transform: { rotation: -2 } })

/** The red pencil lying at an angle, its tip at (x, y). */
export const Pencil = (h: H, x: number, y: number, rotation = -30, opacity = 1) =>
  h.group
    .geometry({ at: { x: x - 20, y: y - 20 }, width: 460, height: 40 })
    .style({ opacity, transform: { rotation, origin: { x: 0, y: 20 } }, shadow: { x: 8, y: 14, blur: 16, color: "#000000", opacity: 0.35 } })
    .children(
      h.rect.geometry({ at: { x: 40, y: 6 }, width: 400, height: 28 }).style({ fill: color.red, radius: 4 }),
      h.rect.geometry({ at: { x: 400, y: 6 }, width: 40, height: 28 }).style({ fill: "#8E1B15", radius: 4 }),
      h.path.d("M 0 20 L 40 6 L 40 34 Z").style({ fill: "#E8C9A0" }),
      h.path.d("M 0 20 L 12 16 L 12 24 Z").style({ fill: color.ink }),
    )

/**
 * Text written in by hand (Ruqaa, red), revealed right to left as `p` goes 0 → 1: a box (x, y,
 * w, hh) clipped to the part already written.
 */
export const Written = (h: H, x: number, y: number, w: number, hh: number, text: string, size: number, p: number) =>
  h.group
    .geometry({ at: { x, y }, width: w, height: hh })
    .style({ clip: { x: w * (1 - clamp01(p)), y: -hh, width: w * clamp01(p), height: hh * 3 } })
    .overlap({ align: "center" })
    .children(Ar(h, text, size, color.red, font.hand))

/** A counter in a small dark plaque, counting up to `value` as `p` goes 0 → 1. */
export const Counter = (h: H, x: number, y: number, value: number, p: number, label: string, opacity = 1) => {
  const shown = Math.round(value * clamp01(p))
  return h.group
    .geometry({ at: { x, y } })
    .column({ gap: 4, padding: { x: 26, y: 14 }, align: "center" })
    .style({ fill: color.night, radius: 6, opacity, shadow })
    .children(Mono(h, shown.toLocaleString("en-US"), 64, color.amber), Ar(h, label, 30, color.faint))
}

/** Dust in a shaft of window light: specks that drift with the film's time. */
export const Dust = (h: H, now: Now, count = 46) =>
  Array.from({ length: count }, (_, i) => {
    const t = now.frame / now.fps
    const x = 1120 + ((i * 97) % 340) + 18 * Animation.noise(t * 0.3 + i, 11)
    const y = (((i * 173) % 1040) + t * (8 + (i % 5) * 3)) % 1080
    return h.ellipse.geometry({ at: { x, y }, width: 5, height: 5 }).style({ fill: color.lamp, opacity: 0.35 + 0.3 * Animation.random(i, 3) })
  })

/** The window's shaft of light across a dark table. */
export const Shaft = (h: H, opacity: number) =>
  h.rect.geometry({ at: { x: 1100, y: 0 }, width: 380, height: 1080 }).style({ fill: color.lamp, opacity: 0.12 * opacity, transform: { skewX: -18 } })

/** The King's brass name plate. */
export const Plate = (h: H, x: number, y: number, rotation: number, opacity = 1, translate = { x: 0, y: 0 }) =>
  h.group
    .geometry({ at: { x, y }, width: 140, height: 56 })
    .overlap({ align: "center" })
    .style({ fill: color.brass, radius: 4, opacity, translate, transform: { rotation }, shadow: { x: 4, y: 6, blur: 6, color: "#000000", opacity: 0.4 } })
    .children(Ar(h, "الملك", 30, color.woodDark, font.bold))
