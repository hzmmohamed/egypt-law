# The film: how Egypt's constitution evolved

A 2-3 minute short made with [corte](https://github.com/fedeya/corte), pinned at
`corte-video@0.1.2` (public alpha: the online docs are already ahead of it; read the local
skill in `.agents/skills/corte/`, which matches the installed version, and the `.d.ts` files).

## Setup

```sh
nix develop .#film          # Bun 1.4.5, FFmpeg 8, libstdc++ for corte's Skia addon
cd film && bun install      # ~500 MB of node_modules, most of it onnxruntime (voices)
bunx corte doctor
bunx corte frame spike/Arabic.ts --at 1.5s --output out/spike.png
```

Renders go to `out/` (ignored by git).

## Stages

| Stage | Folder | State |
|---|---|---|
| 0 Setup and Arabic spike | `spike/` | done |
| 1 Research and fact sheet | `research/` | done |
| 2 Premise and treatments | `treatments/` | done: A in B's tabletop world |
| 3 Script | `script/`, `animatic/lines.ts` | approved |
| 4 Style frames | `style/` | done: 1A Lamp & Gazette |
| 5 Storyboard | `storyboard/` | approved |
| 6 Animatic | `animatic/` | locked at 2:47 |
| 7 Production | `src/shots.ts`, `src/look.ts`, `src/Film.ts` | built |
| 8 Sound | `src/sound.ts` | built: -14 LUFS, -1.5 dBTP |
| 9 Captions | `captions/` | Arabic burned in; SRT/VTT in Arabic and English |

Render the film: `bunx corte render src/Film.ts --output out/film.mp4 --loudness -14 --processes 4`.
Decisions and why: `decisions.md`. What every frame may claim: `research/facts.md`.

## Arabic in corte 0.1.2: what the spike found

`spike/Arabic.ts`, frames in `spike/arabic-before-isolates.png` and `spike/arabic.png`.

- **Shaping works.** Letters join, lam-alef ligatures form, Arabic-Indic digits draw, and joining
  survives a colour change in the middle of a word (`ال` + span `ملك`). Fonts tried: Amiri,
  Noto Kufi Arabic, Noto Naskh Arabic (all Google Fonts, downloaded once).
- **The paragraph base direction is left-to-right.** A line that is all Arabic still reads right,
  but a line mixing Arabic with Latin or numbers comes out in the wrong order. Fix: wrap the
  text in a right-to-left isolate, `"⁧" + text + "⁩"` (RLI … PDI). `textAlign: "end"`
  aligns a wrapped Arabic paragraph to the right; `"start"` is left.
- **Badge spans (`h.span` with `box`) break the order** even inside an isolate: the badge is
  placed as an inline box outside the bidi run. Spans also can't `translate` in 0.1.2.
  So: for an animated phrase (a word struck out, a word replaced), build a **row of one label per
  word, laid out right to left**, and animate each label; draw strikes and highlights as shapes.
- Check glyphs with `bunx corte check`: Noto Kufi Arabic has no `←`.
- **The isolate wrapper makes corte measure a label too narrow**, so a pure-Arabic label wrapped
  in RLI…PDI breaks onto two lines inside a row. Use the isolate only for lines that mix in
  Latin letters or digits.
- Voices: Supertonic 3 speaks Arabic but wasn't good enough; Chatterbox's Arabic fails in 0.1.2
  ("indices element out of data bounds", token 2353 of 2352). The film narrates in English.
