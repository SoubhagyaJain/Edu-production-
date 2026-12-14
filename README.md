# Mechanism Studio

[![CI](https://github.com/SoubhagyaJain/Edu-production-/actions/workflows/ci.yml/badge.svg)](https://github.com/SoubhagyaJain/Edu-production-/actions/workflows/ci.yml) · [MIT](LICENSE) · [Third-party terms](THIRD_PARTY.md) · [Security](SECURITY.md)

Give Codex a topic, paper, PDF, chapter, URL, script or reference clip in a chat opened in this project. A request such as “Explain why two dice make seven more often than twelve” is enough. The active chat researches and directs the lesson, writes editable scene data, runs the tools, inspects the encoded film and fixes deficiencies. See [the standing instructions](AGENTS.md) and the [production skill](.agents/skills/produce-explainer/SKILL.md).

The Python tools run locally. They never launch another reasoning session or contact a language model. Model selection and reasoning effort belong to the current chat. No project credentials or separate inference service are needed. A terminal by itself can replay authored plans and prepare new inputs. New reasoning and creative work require an active Codex conversation.

## Sample videos

Select a preview for the full MP4 with narration and selectable English captions.

| The Riemann Hypothesis | The camera that bends time | One booking, two requests | Why seven beats twelve |
| :---: | :---: | :---: | :---: |
| [![A point climbs the critical line as the zeta function traces a curve to zero](docs/previews/the-riemann-hypothesis.gif)](https://github.com/SoubhagyaJain/Edu-production-/releases/download/sample-videos/the-riemann-hypothesis.mp4) | [![A seaplane propeller appears bent in a photograph](docs/previews/the-camera-that-bends-time.gif)](https://github.com/SoubhagyaJain/Edu-production-/releases/download/sample-videos/the-camera-that-bends-time.mp4) | [![A phone waits for confirmation while the server holds a seat](docs/previews/one-booking-two-requests.gif)](https://github.com/SoubhagyaJain/Edu-production-/releases/download/sample-videos/one-booking-two-requests.mp4) | [![Blue and gold dice form a grid of possible rolls](docs/previews/why-seven-beats-twelve.gif)](https://github.com/SoubhagyaJain/Edu-production-/releases/download/sample-videos/why-seven-beats-twelve.mp4) |
| Why the zeros line up · [8:34 MP4](https://github.com/SoubhagyaJain/Edu-production-/releases/download/sample-videos/the-riemann-hypothesis.mp4) | Rolling shutter · [1:25 MP4](https://github.com/SoubhagyaJain/Edu-production-/releases/download/sample-videos/the-camera-that-bends-time.mp4) | Idempotent retries · [1:10 MP4](https://github.com/SoubhagyaJain/Edu-production-/releases/download/sample-videos/one-booking-two-requests.mp4) | Dice probability · [0:55 MP4](https://github.com/SoubhagyaJain/Edu-production-/releases/download/sample-videos/why-seven-beats-twelve.mp4) |
| [Chapters, sources and replay](docs/riemann.md) | [Replay `make shutter`](#reproduce-a-production) | [Editable scene](examples/booking/story.json) | [Editable scene](examples/compact-dice/story.json) |

## Set up a checkout


Use 64-bit Python 3.12 with venv, Git, FFmpeg with libx264 and ffprobe on PATH. On Ubuntu install `ffmpeg libegl1 libegl-mesa0 libgl1 libfontconfig1` and the matching Python venv package. The project includes a production skill, fonts, artwork, reference measurements and local execution tools. No personal skill installation or private reference clip is required.

```sh
git clone https://github.com/SoubhagyaJain/Edu-production-.git
cd Edu-production-
python bootstrap.py --no-weights
```

Use `python3.12` if that is your interpreter name. For a first silent render on Linux or macOS with compatible wheels, run the following in the checkout.

```sh
export STUDIO_SKILLS=builtin
.venv/bin/python -m pytest -q
.venv/bin/python -m studio prepare "Two hops" --out productions/first
cp examples/relay/*.json productions/first/
.venv/bin/python -m studio render productions/first --width 360 --strict
```

Open `productions/first/build/video.mp4`. On Windows use PowerShell after the same clone and bootstrap steps.

```powershell
$env:STUDIO_SKILLS = "builtin"
$python = ".venv/Scripts/python.exe"
& $python -m pytest -q
& $python -m studio prepare "Two hops" --out productions/first
Copy-Item examples/relay/*.json productions/first/
& $python -m studio render productions/first --width 360 --strict
```

For narration, run full setup once. On POSIX replace `& $python` with `.venv/bin/python`.

```powershell
python bootstrap.py
$python = ".venv/Scripts/python.exe"
& $python -m studio doctor
& $python -m studio make shutter --out productions/shutter-demo --strict
```

Bootstrap installs [pinned packages](requirements.lock) into the project environment and verifies SHA-256 checksums for Kokoro speech weights, stock voices and English acoustic alignment assets. It reuses cached files and downloads missing assets. Rendering saved inputs works offline after setup. New source URLs and chat research can require network access. With no override, existing [trusted companion skills](ARCHITECTURE.md#companion-skills) are detected automatically. Use `STUDIO_SKILLS=builtin` to reproduce the clean-checkout path.

## Repository map

| Directory | Contents |
| --- | --- |
| [studio](studio/) | Renderer, narration, alignment, compositing, review and the [rolling shutter demonstration](studio/shutter.py) |
| [library](library/) | Vector symbols and licensed fonts |
| [schemas](schemas/) and [examples](examples/) | Story, evidence and review contracts with editable lessons |
| [.agents/skills](.agents/skills/) | Codex production workflow |
| [tests](tests/), [tools](tools/) and [benchmarks](benchmarks/) | Regression coverage, measurement scripts, reference profiles and editorial observations |

Keep generated outputs under `productions/`. This directory, private source media, weights and development caches stay local. See [contributing](CONTRIBUTING.md) for checks and [third-party notices](THIRD_PARTY.md) for redistribution considerations.

## Reproduce a production

The commands below are contributor tools. In normal use Codex runs them on the user's behalf.

```powershell
$python = ".venv/Scripts/python.exe"
& $python -m studio make "Explain gradient descent."
& $python -m studio prepare "Why seven beats twelve" --out productions/dice-replay
Copy-Item -LiteralPath examples/compact-dice/story.json,examples/compact-dice/evidence.json -Destination productions/dice-replay
$p = "productions/dice-replay"
& $python -m studio validate $p
& $python -m studio render $p --board
& $python -m studio render $p --strict
& $python -m studio inspect $p --scene swap --seconds 4
& $python -m studio review $p
& $python -m studio package $p
```

Use a fresh directory for every new production. The `make` command replays built-in lessons on geometry, gradient descent, idempotent retries, the pendulum, attention, the KV cache, rolling shutter and the Riemann Hypothesis. For new subjects, `prepare` creates the brief. Codex then authors the story in chat. The renderer accepts new drawings without adding a template.

## Author and iterate

Use [event-driven drawings](ARCHITECTURE.md#event-driven-drawings) when an arrival, a missed message or a calculation changes what the viewer sees. [One booking, two requests](examples/booking/story.json) shows a failed reply and a replay with the same key. [Where the average lives](examples/scale/story.json) moves two of twelve weights and checks both landings. To reproduce either example, use the commands above with the corresponding example directory and a fresh production path. For these films, review the actual media and save editorial.json against the rendered hash before packaging.

Use [compact drawing layers](ARCHITECTURE.md#compact-drawings) for repeated artwork, timing and layout. The [dice lesson](examples/compact-dice/story.json) uses 15 layers to generate 148 vector tracks. The [relay example](examples/relay/story.json) combines shared symbols, original artwork, motion along a path and an explicit track. Existing drawings, compositions and built-in lessons still work.

Keep the same directory for revisions. Normal renders reuse intact video segments, then remux and check the whole movie. See build/segments.json for the decisions. The [efficiency benchmark](benchmarks/efficiency/README.md) includes a reproducible specification comparison and a full-resolution edit test.

| Job | Command after `python -m studio` |
| --- | --- |
| Prepare a paper | `prepare "Explain the result" --source paper.pdf --paper --pages 2-8 --out productions/paper` |
| Preserve supplied wording | `prepare "Water cycle" --script examples/water.txt --out productions/water-film` |
| Extend benchmark measurements | `reference "clip.mp4" --version v1` |
| Extract an actual reference window | `inspect "clip.mp4" --at 7 --seconds 4 --out .cache/review` |
| Time the voice | `render PROJECT --audio-only` |
| Check the expanded track budget, script and evidence | `validate PROJECT` |
| Inspect generated geometry in build/expanded.json | `expand PROJECT` |
| Rebuild changed cuts automatically | `render PROJECT --strict` |
| Render a smaller proof | `render PROJECT --width 360` |
| Force one scene to regenerate and remux | `render PROJECT --scene swap --strict` |
| Decode and compare the current film | `review PROJECT` |

Render options persist in story.json. The default is portrait 1080 × 1920, 30 fps, English guide narration and selectable captions. Use --aspect 1:1 or 16:9 for a centered adaptation. Check the composition for that format. --target fits pauses to a feasible duration. --voice recorded expects audio/BEAT.wav files. --music adds a quiet synthesized bed. Language and pronunciation are story fields. Word-level alignment currently supports English. Check other languages with a suitable recorded voice, fonts and explicit cue offsets.

## Deliverables and review

The editable project includes story.json, script.md, art/*.svg and build/ with video.mp4, narration.wav, mix.wav, captions.srt, timeline.json and sample boards. The JSON story drives regeneration. Exported SVGs are editable snapshots. Changes to the SVG snapshots alone will be replaced by the next build.

Read quality.md and quality.json. Review the real film, record findings against its hash in editorial.json, then rerun review. A technical pass alone leaves the film awaiting editorial review. `package` creates editable.zip with the movie, working files, renderer and benchmark profiles. It omits raw reference videos, document contents, model weights and caches.

See [architecture and data contracts](ARCHITECTURE.md) for extension points, review limitations and testing.

See the [production evidence](benchmarks/production/README.md) for the comparison against four reference videos and [contributor guide](CONTRIBUTING.md) for the test and review process.
