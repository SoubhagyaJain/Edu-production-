# Architecture and data contracts

## The conversation owns direction

The current chat reads AGENTS.md and the repository skill. Codex examines the source, checks claims and calculations, selects a teaching strategy, authors the script and graphics, inspects actual playback samples and decides revisions. Python never invokes another conversation. There are no model, endpoint, credential or reasoning settings in the project. A chat session can use its own tools for research, image and audio inspection.

## Execution path

| Component | Responsibility |
| --- | --- |
| studio/research.py and handoff.py | Extract text, hash sources, keep selected PDF pages, preserve scripts, sample encoded media and assemble delivery ZIPs. |
| studio/director.py and schemas/ | Validate finite data structures, persistent identities, references, timing bounds and shape parameters. |
| studio/layers.py and library/assets.json | Expand reusable vector artwork and animation recipes to the existing drawing format. |
| studio/lessons.py and scenes.py | Keep the original reviewed scripts, drawings, equations and simulations available for replay. |
| studio/art.py, compose.py and tracks.py | Share deterministic primitives, diagram state, drawing layers, camera and animation curves. |
| studio/voice.py | Synthesize or ingest speech, align words with CTC, generate cues, timed scripts, captions and audio tracks. |
| studio/render.py and segments.py | Evaluate frames, export Skia SVG snapshots, cache verified H.264 segments and mux the AAC and subtitle streams. |
| studio/measure.py and quality.py | Use the same decoder and thresholds on references and productions. Report media tests independently from editorial decisions. |

## Companion skills

The repository includes [the production skill](.agents/skills/produce-explainer/SKILL.md) and all local execution interfaces. [studio/voice.py](studio/voice.py) selects the backend once per process. In a clean checkout [studio/soundtrack.py](studio/soundtrack.py) synthesizes or reads mono audio at 24 kHz, fits gap lengths in samples and builds the SRT and mix from the same clips used for alignment. [studio/deliverables.py](studio/deliverables.py) writes the script before and after timing, plots the waveform, verifies decoded video and compares subtitle timestamps and text. Silent tests skip both speech models.

Set `STUDIO_SKILLS=builtin` for reproducibility. With no override, an existing installation of both companion skills under `~/.codex/skills` takes precedence. Alternatively set `STUDIO_SKILLS` to a trusted absolute root containing explainer-script/scripts/script.py and simple-explainer/scripts/{sound,review,draw}.py with their font assets. Those modules execute with the user's permissions. Input projects cannot set this path. Existing installations retain their own script formatting, captions, voice cache and mix. Timing, effects and media bytes can differ between backends. Both feed the same scene pipeline and quality gates.

## Source and evidence flow

The prepare command saves brief.json and any locked script as input.txt. Each supplied source is hashed and extracted into inputs/document-N.json. research.json contains a bounded set of ranked passages with source names and page numbers. The full extracts matter when the relevant equation, limitation or result falls outside the ranking. Source URLs are restricted to public HTTP(S) and validated at each redirect. Scans need OCR or page inspection in chat. Do not execute embedded content.

Codex writes a concise understanding.md and [evidence.json](schemas/evidence.schema.json). Each record uses the exact id and say of one beat. Use reviewed for a checked claim with an identified source or explicit derivation, supported for a quotation that can be matched to an extracted passage, question for a genuine question, and illustration for an example. Uncertain claims remain open. Contradicted claims block rendering. --strict also blocks missing, changed or uncertain records. String matching only establishes that words occur in a source. Codex must check their meaning, conditions and units.

## Authoring a story

Start with [the story schema](schemas/story.schema.json). Use a unique letter-first beat id, spoken say, short label, motion direction and a cue word for each beat. The English aligner selects the final matching cue in the spoken line. It reports the measured anchor and confidence in build/timeline.json. A tts override changes pronunciation, while say preserves the script. Use caption for readable spelling. Named word markers require the corresponding measured word. Caption splitting falls back to phrase length if displayed and spoken words differ. The renderer never evaluates formula strings or arbitrary SVG markup.

Choose the smallest mechanism that teaches the idea.

- **drawing** accepts compact layers, explicit tracks, or both. The renderer evaluates up to 150 persistent tracks with up to 100 keys each. Their order controls paint order. Compare [compact dice](examples/compact-dice/story.json) with [the original tracks](examples/dice/story.json). Every track has a unique id. Supported shapes are text, circle, orb, box, polygon, line, arrow and camera. A camera key uses x and y as the center of the view. A typical center is (360, 620).
- **composition** uses four persistent diagram objects with form, detail, units and optional position or initial level. Use origin and destination indexes from zero through three. The actions include route, compare, connect, block, fill, empty, zoom, split, repeat and transform. Explicit level changes persist after a beat. See cache_lesson in studio/lessons.py.
- **Specialized scenes** implement geometry, descent, retry, pendulum, attention and shutter. Their ordered beat IDs bind narration to specific physical or mathematical states. Keep these IDs stable. Add genuinely new mechanics as reviewed Python primitives with deterministic time inputs, schema checks and tests.

## Directing vector shots

[cinema.py](studio/cinema.py) provides drawing calls for reviewed scenes on the existing Stage. The portrait design uses 720 × 1280 coordinates. Positions inside a layer are local, positive angles rotate clockwise in degrees, and reveal progress runs from zero to one. Project JSON contains no callbacks.

| Purpose | Interface |
| --- | --- |
| Move the camera or a whole assembly | `with layer(s, x, y, scale, angle, opacity)` isolates the transform and composites overlapping parts as a group. Nest a layer inside a fixed window to move only its contents. |
| Reveal an image or field | `with aperture(s, left, top, width, height, radius)` clips subsequent drawing within the scope. Vary height to follow a scan or use half the side length for a round window. |
| Establish light and geometry | `wash(s, bounds, colors, horizontal=False)` paints a gradient in an x, y, width, height rectangle. `polar(radius, degrees)` and `arc(s, x, y, radius, start, sweep, color)` share the same axes. |
| Direct attention | `phrase(s, baseline, [(word, color), ...], size, progress)` keeps final spacing as words emerge. `leader(s, four_points, progress)` draws a cubic pointer ending at its target. |
| Model an optical transition | `iris(s, x, y, radius, progress, ink)` closes nine leaves. `spin_exposure(s, draw, center, travel, radius)` averages 51 orientations of a foreground drawing about the local origin. Allow enough radius for every orientation. Inspect the MP4 for compositing effects that SVG viewers may simplify. |

See [the rolling shutter scene](studio/shutter.py) for a sensor becoming a photograph. Its `project(points, mid, sweep)` solves exposure at each projected row over a 600-unit image. The single-outline model requires peak radius times absolute sweep in radians divided by 600 to be below one. The shutter cache includes both source modules. Include cinema.py for any additional scene that imports it.

An example of a movable dot follows. The dot reaches its destination at the measured word in the transfer beat.

```json
{
  "id": "sample",
  "shape": "circle",
  "color": "#59d7e9",
  "size": 17,
  "keys": [
    {"at": "transfer.start", "x": 120, "y": 600},
    {"at": "transfer.land", "x": 600, "y": 600}
  ]
}
```

Keys inherit omitted properties. Use beat.start, beat.land, beat.end or beat.word with a signed offset in seconds. A named word selects the first matching occurrence. Times must increase after alignment. Set alpha to zero before a delayed entrance. Scale and angle transform about the local origin. Local points define a path, progress draws a line or arrow progressively. Smoothstep is the default, linear works for uniform travel. Keep essential marks within x 60–660 and y 120–1060 in the 720 × 1280 portrait coordinate space. Leave the lower portion open for the separate subtitles.

## Compact drawings

Use the same version 1 story, beats, script and evidence. Put reusable vector groups in `symbols` and ordered recipes in `layers`. The optional legacy `assets` list holds script notes. The example below is the visual portion of a story with a beat named `cross`.

```json
{
  "symbols": {
    "gate": [
      {"shape":"box","size":32,"height":96,"color":"#293747"},
      {"shape":"circle","size":7,"xy":[0,-22],"color":"#69e1ab"}
    ]
  },
  "layers": [
    {"op":"place","id":"gates","art":"gate","xy":[140,520],"at":"cross.start",
     "repeat":{"count":3,"step":[220,0],"stagger":0.12}},
    {"op":"transfer","id":"letter","art":"packet","points":[[140,620],[360,690],[580,620]],
     "at":"cross.land","duration":1.4},
    {"op":"labels","id":"result","lines":[{"at":"cross.land","text":"Two hops"}]}
  ]
}
```

Each layer ID starts with a letter and contains up to 32 letters, digits, underscores or hyphens. The first generated track inherits this ID. Later tracks use `_1`, `_2` and so on. Explicit `tracks` paint above the layers. All camera tracks apply before vector painting. Duplicate IDs fail validation. Use [the working relay example](examples/relay/story.json) for a mixed drawing.

### Artwork and timing

- `art` can be an inline shape with optional local `xy`, a symbol name, or a procedural die such as `{"die":4,"color":"#ffca64"}`. A symbol is an ordered array of up to 50 shapes. Shared names are defined in [library/assets.json](library/assets.json). Use project symbols for original subjects and promote useful ones to the library with tests. Names are looked up in memory. File paths, executable expressions and recursive symbols are unsupported.
- `place` accepts a base `xy` and either standard `keys` relative to that base or a reveal starting `at` a cue. A reveal starts at alpha 0 and scale 0.7 and reaches full visibility and scale in `duration` seconds (default 0.4). An optional signed `offset` shifts its start. An optional `until` cue starts fading 0.4 seconds before that cue and ends 0.04 seconds before it. Child positions are rotated and scaled at each authored key, then interpolated between poses. Add intermediate poses for curved motion or use a simulation for rigid dynamics.
- Add `repeat` with a `count`, displacement `step: [dx, dy]` and optional `stagger` in seconds per copy. Use `columns` with `rowStep: [dx, dy]` to wrap rows. Give one `art` value for identical copies or a list of exactly `count` entries for a sequence. Each stagger shifts the entire key sequence.
- `table` sets the first tile center with `xy`, column and row spacing with `step: [dx, dy]`, and `rows` and `cols`. Use `values` with a rectangular matrix of strings, `sum` or `product`. Arithmetic starts at `first: [row, column]` (default [1,1]). Each tile uses two tracks. Reveal options apply, with `stagger: [rowDelay, columnDelay]`. Customize `size`, `tile` color, `fontSize` and text `color`.
- `labels` accepts a shared `xy`, `size`, `color` and ordered `lines`. Each line needs `text` and `at` and may override color and reveal timing. Each line fades before the next line's beat starts unless it specifies `until`. Use separate layers for simultaneous labels.
- `trace` reveals one or more `paths` with `points` and `color` during a named `beat`. The default `fade` takes 0.4 seconds. The paths finish `lead` seconds before the measured landing (default 0.4) and fade out by 0.15 seconds before speech ends. Short cues may require shorter durations.
- `transfer` carries `art` through 2–100 distinct consecutive `points` and traces its path. The object waits at the start, arrives `at` the cue plus `offset` and stays at the end. The default `duration` is 1.15 seconds. Time per leg follows its length. Default easing is linear, with optional `smooth` per leg. Adjust trail `color` and `stroke`.
- `pulse` moves `art` invisibly between 1–25 `positions`. Starting `at` the cue plus `offset`, the default `envelope` reaches full visibility at 0.07 s, holds to 0.28 s and fades by 0.36 s. Default `stagger` is 0.38 s. Supply one rise time per position with `peaks` for individual accents.

### Compilation and extension

`validate_story(plan)` checks the authoring schema and returns a validated drawing with ordinary tracks. `python -m studio validate PROJECT` reports expansion counts and checks the approved script and evidence. Use `python -m studio expand PROJECT` for a diagnostic snapshot at build/expanded.json. Rendering reads story.json, independently resolves actual word times, and rejects missing marks or unordered keys before encoding. Compact stories keep derived speech and cue data in build/. Persistent command options and explicit mechanical repairs can update the source.

For a new reusable operation, add a closed schema to the layer union, a bounded generator in studio/layers.py and tests for geometry, timing, invalid inputs and frame equivalence. Yield ordinary tracks without IDs. For new continuous physics or unbounded conceptual complexity, use a reviewed instrument and describe every visual dependency in studio/segments.py. Projects contain data only.

## Event-driven drawings

Add an optional `interactions` object to a version 1 drawing. It works with a compact layer list or explicit tracks. The following fragment assumes a beat named `deliver`.

```json
{
  "interactions": {
    "fields": {
      "tray": {"xy":[530,620],"width":180,"label":"Tray","initial":"Empty"}
    },
    "events": [
      {"at":"deliver.land","expect":{"tray":"Empty"},"set":{"tray":"Full"},
       "send":{"text":"A1","points":[[155,620],[380,620]],"duration":1.2}},
      {"at":"deliver.land","offset":1.4,"expect":{"tray":"Full"},"focus":["tray"]}
    ]
  }
}
```

Fields use a center coordinate, width, starting text, optional label and color. Up to 32 non-overlapping readouts stay in screen space above the drawing camera. Keep values short. For each of up to 160 events, use a beat or word anchor and an optional signed offset in seconds. Events must resolve in strictly increasing order after speech alignment. Put the first visible state in `initial` and allow at least one full frame between changes.

- `expect` checks the previous values. A single `set` applies all changes together at the anchor. Values are strings. No formulas, code, file paths or service calls are evaluated.
- `focus` outlines named fields for `span` seconds (default 0.85). A `meter` advances along the first focused field. Use this for a timeout. A repeated value can be emphasized without changing it.
- `send` takes a label, a 2–24 point route and a duration. Its first appearance precedes the event by that duration. Leave clearance for half the label width at both ends. A lost transfer ends at a red cross at its final coordinate and cannot change a field. Model a local timeout separately.
- `when` on a place layer or non-camera track is a map of field names to required values. The entire shape appears only when every required value matches. A drawing with a moving camera must account for fixed screen-space readouts.

studio/interactions.py checks the state transitions, resolves measured words and computes the current values and active effects at any time. studio/segments.py includes inherited values and all overlapping effects in each cache key, including a flight launched in an earlier beat. Interaction drawings retain segment caching and disable within-cut raster reuse to protect timers and pulses.

studio/field_audit.py compares the interior of each changed readout across its landing frame in the same downsampled decode used for reference metrics. At least three pixels must change by more than 12 in any RGB channel. Missing change fails the render. quality.json records the expected text, timestamp and observed count. This is a visibility test. Unrelated motion in the same region can still pass, and extremely small changes can fail. Check the actual text, timing and unchanged results in chat. Packaging these films requires a build manifest, a matching editorial review and current hashes for the story, script lock, research, evidence and editorial records. Existing legacy exports remain inspectable.

## Incremental rendering

The encoder hashes the visual inputs of each half-open frame range. Each project keeps content-addressed, video-only segments and SHA-256 sidecars under build/.segments. Missing, changed or corrupt files are regenerated. build/segments.json records the latest encode, including reused cuts, frame counts and elapsed encoding time on misses. Old versions can be reused on undo. The directory is disposable between runs. Run one writer per project.

| Input | Invalidation |
| --- | --- |
| Heading or repair | Affected beat only |
| Drawing | Visible shapes in paint order, camera, resolved poses, interpolation endpoints on either side of the cut and inherited state |
| Composition | Current action and readouts, objects, layout, persistent levels and links |
| Specialized simulation | Current label and index plus all measured times and word starts, since these scenes can read cues across the whole film |
| Output or renderer | Frame boundaries, resolution, aspect, style, palette, fonts, Skia, FFmpeg and rendering code |

Audio and subtitle changes still trigger soundtrack assembly, mux and full checks. Timing changes can move later frame boundaries and invalidate downstream cuts. During exact holds in a drawing the encoder can reuse one raster within a beat. It waits for the heading to settle, includes camera keys, disables reuse during emphasis repairs and emits every frame. The original resolution, 30 fps, CRF 15 and audio settings are unchanged. See the [benchmark protocol](benchmarks/efficiency/README.md).

## Review and iteration

The v1 reference library stores timestamped technique notes, design choices, per-clip checksums and metrics. A change means a luminance delta over 12 at a sampled pixel. An active frame has changes in at least 0.06% of downsampled pixels. Bright-area coverage uses luminance above 65. These are comparison signals. They cannot judge how clearly a mechanism was taught. The four initial profiles have 24–60% active frames and a median around −19.25 LUFS.

The technical pass checks decoded dimensions, frame count, drift, loudness, true peak, blank frames, subtitle parity, label bounds and holds. Review warnings in context. Inspect the opening, a decisive action and the closing hold with sound. Store [editorial.json](schemas/editorial.schema.json) only after examining the film. The sha256 must refer to this exact MP4. New builds include a manifest binding the video, script data, timeline and captions. Review refuses mismatched builds.

The optional --iterations and --repairs control bounded mechanical adjustments. Default editorial decisions remain with Codex chat. --scene forces regeneration of the named segment. Frame evaluation is seekable. The manifest binds the expanded tracks so revisions to used symbols also require rendering before review or packaging. Byte-identical results across different fonts, encoder builds or machines are not guaranteed.

## Contributor checks

Run the full test suite with the pinned interpreter. It exercises seekability across renderers, acoustic alignment, data validation, document extraction, evidence binding, offline media encoding, scene regeneration, inspection, packaging and stale build rejection. For new visual changes use a fresh project and inspect a real narrated MP4. Keep private media, raw extracts and generated productions out of version control.
