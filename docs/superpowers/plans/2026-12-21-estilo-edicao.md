# Mono Motion: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A code-driven motion-graphics engine in the reference Reels style, a 1:1 replica of the reference video, a style guide and a Claude skill that reuses all of it.

**Architecture:** Each video is an HTML page whose every element is a pure function of time `t` (no CSS transitions). `window.__seek(t)` lays out a frame; a Playwright renderer steps `t` at 30 fps across parallel Chromium pages, writes JPEG frames, and ffmpeg muxes them with the narration track. Scenes are composed from a small component library (text reveals, highlight box, cursor, glass card, waveform, 3D objects in Three.js).

**Tech Stack:** Node 22, Playwright (preinstalled Chromium), Three.js (npm), ffmpeg, Inter Display / JetBrains Mono (system) + one script font, faster-whisper for transcription.

**Spec:** `docs/superpowers/specs/2026-12-21-estilo-edicao-design.md`

## Global Constraints
- Output 1080x1920, 30 fps, H.264 yuv420p + AAC; design coordinates are the reference's 720x1280 (deviceScaleFactor 1.5).
- Strictly monochrome: no hue anywhere (grays only).
- Deterministic: same `t` always yields the same frame; no `Date.now`, no `Math.random` without a seeded PRNG.
- Replica is private study material: original narration used only for sync; avatar placeholder instead of the creator's photo.

## Review Focus
- Seeking backwards / out of order (parallel workers) must give identical frames to sequential seeking: the renderer test compares one frame rendered both ways.
- Fonts not loaded before the first screenshot: renderer waits on `document.fonts.ready` and a `__ready` flag (Three.js scenes built).
- Words whose timing in the transcript is wrong by a few frames: scenes key off named cue times in one `cues.json`, editable without touching scene code.
- Audio/video length mismatch: mux uses `-shortest` against the narration and the renderer derives frame count from the project duration.
- Long render killed mid-way: renderer skips frames that already exist so it can resume.

---

### Task 1: Engine core (time math)
**Files:** Create `mono-motion/engine/time.js`, Test `mono-motion/tests/time.test.mjs`
**Produces:** `ease.{linear,outCubic,inOutCubic,outExpo,outBack,inCubic}(x)`, `clamp01(x)`, `prog(t, a, b, easeFn?) -> 0..1`, `kf(t, [[time, value], ...], easeFn?) -> number` (piecewise interpolation, holds ends), `mix(a, b, p)`, `seeded(seed) -> () => number`.
- [ ] Tests: `prog(5,0,10)===0.5`; `prog(-1,0,10)===0`; `kf(15,[[0,0],[10,1],[20,3]])===2`; `kf(25,...)===3`; `seeded(1)()` equals itself across calls with a fresh generator.
- [ ] Implement; `node --test` passes; commit.

### Task 2: Renderer
**Files:** Create `mono-motion/render/render.mjs`, `mono-motion/render/compare.sh`
**Consumes:** a project dir with `index.html` exposing `window.__seek(t)`, `window.__ready`, `window.__duration`.
**Produces:** `node render/render.mjs <projectDir> --out out.mp4 [--audio file] [--from s --to s] [--workers 4] [--scale 1.5]`.
- [ ] Smoke project `mono-motion/projects/_smoke` (2 s); render; `ffprobe` shows 1080x1920, 60 frames; frame 30 rendered alone equals frame 30 from the full run (pixel diff < 1%).
- [ ] Commit.

### Task 3: Component library + style tokens
**Files:** Create `mono-motion/engine/styles.css`, `mono-motion/engine/components.js`
**Produces (all `(parent, opts) -> {el, update(t)}`):** `BlurText` (per-word/per-char blur+rise reveal and blur-out exit), `HighlightBox` (white box behind a word, text inverts), `Cursor` (arrow path with click squash), `GlassCard`, `InputBar` (typing caret + send button), `Waveform` (seeded bars, playhead), `Vignette`/`Background` (dark radial or light radial), `ScriptUnderline` (stroke draw).
- [ ] Visual check page `projects/_gallery` renders each component at 3 times; inspect PNGs.
- [ ] Commit.

### Task 4: 3D + illustrated objects
**Files:** Create `mono-motion/engine/objects3d.js` (Three.js: `Lens`, `Coin`, `CoinStack`, `Keycap`, `RetroMac`, `Phone`), `mono-motion/engine/objects2d.js` (SVG: `Speaker`, `Vinyl`, `ClockDial`, `FilmStrip`, `ClaudeMark`, `Avatar`).
- [ ] Gallery frames compared against reference stills at 0:00, 0:05, 0:46, 0:53, 1:09, 1:20.
- [ ] Commit.

### Task 5: Replica scenes
**Files:** Create `mono-motion/projects/replica/{index.html,cues.json,scenes/*.js}` (one file per ~15 s section: a 0–25, b 25–53, c 53–71, d 71–97).
- [ ] For each section: dense reference frames (6 fps) → build → render section → side-by-side sheet vs reference → fix → commit.

### Task 6: Final render + comparison
- [ ] Full render with original audio; `compare.sh` builds side-by-side MP4; spot-check 10 timestamps.

### Task 7: Style guide + skill
**Files:** Create `mono-motion/GUIA_DE_ESTILO.md`, `mono-motion/README.md`, `.claude/skills/edicao-mono-motion/SKILL.md`.
- [ ] Guide holds palette, type scale, timings (ms) per animation, scene catalog, sound rules, script-writing rules from the reference.
- [ ] Skill describes the input (recorded narration or script) → transcribe → cue sheet → scenes → render workflow.
- [ ] Commit and push.
