---
name: produce-explainer
description: Produce or revise a narrated educational animation in this repository from a topic, paper, PDF, article, URL, chapter, technical concept or supplied script. Use for reference analysis, production and review. Respect narrower requests for research, writing or engineering alone.
---

# Produce an educational video

Do the thinking and authoring directly in the active conversation. Use the project commands as deterministic tools. Do not invoke an inference service or another conversation.

## Set up the work

Run from the repository root. The examples use PowerShell with `$python = ".venv/Scripts/python.exe"`. In a POSIX shell use `.venv/bin/python` in place of `& $python`. Run `& $python -m studio doctor`. If unprovisioned, run `python bootstrap.py` with Python 3.12. For silent work use `bootstrap.py --no-weights` and `doctor --core`. See [setup](../../../README.md#set-up-a-checkout). If the trusted companion skills are available, read their instructions and check prior editorial lessons with simple-explainer/scripts/lessons.py. Otherwise use the bundled workflow below. Keep reference films private. When originals are unavailable, use the versioned profiles and [timestamped observations](../../../benchmarks/production/findings.md) and identify that limitation in the review.

Read benchmarks/v1/direction.json and the profiles relevant to the job. For each new reference use `& $python -m studio reference "clip.mp4" --version v1` to add its SHA-identified measurements. Inspect its sheet and use `& $python -m studio inspect "clip.mp4" --at 4 --seconds 5 --out .cache/review` around the hook, change, and result. Open the generated JPG and listen to the WAV through the chat tools. Map the verb or quantity to the frame, what holds, what moves, why this teaches, what the audience can predict and how rhythm, contrast and silence help. Record a timestamped pattern and reusable recipe in the library under its hash. For a new version carry forward the profiles and direction that should still apply and choose the version with --benchmark. Keep the actual reference media private.

## Understand, verify and direct

1. Create a fresh project with `& $python -m studio prepare "Topic" --out productions/name`. Add --source for each PDF, URL or text, --paper for research, --pages 12-24 for a chapter, or --script for exact narration. Use `$p = "productions/name"` below. For text supplied directly in chat, write an approved script into input.txt if verbatim preservation applies. Read brief.json, research.json and the relevant full sections in inputs. Check the actual PDF pages for equations and charts. Use chat browsing for primary evidence as needed. Never infer the paper's conclusions from snippets alone.
2. Write understanding.md with the learning objective, prerequisites, misconception, verified mechanism, source links and limitations. Work through a small example. If a supplied claim is wrong, identify it and reconcile it with the user's wording requirements. Avoid silently changing an approved script.
3. Author story.json and evidence.json using schemas/ and ARCHITECTURE.md. Start from examples/compact-dice/story.json for a grid or examples/relay/story.json for an object in motion. Inspect studio/lessons.py for specialized mechanisms. Keep source metadata outside the narration. For evidence use the exact beat ID and spoken line, then a direct source and page, derivation or clearly scoped illustration. A source match alone cannot establish truth.
4. Choose specific shapes, labels, landmarks, camera, easing and causal transitions for each beat. Draw the initial problem immediately. Plan object changes at actual words and keep captions separate. If a composition needs distinctive objects, draw original geometry with tracks or extend the components with focused tests.

## Direct the picture

Before drawing, compare one comparable action in the reference footage with the latest relevant export at phone size. Name the landmark your eye follows, the first thing that changes and the frame where the viewer can infer the result. Put the times and one specific improvement into understanding.md. Use the references to set the standard for clarity, craft and timing. Give each new subject its own shapes and palette.

* Open on the puzzle itself. Sketch a recognizable silhouette at thumbnail scale. Add details that establish its material, function or orientation. Keep the most important detail readable as the view shrinks. Build foreground, mechanism and setting separately so one can move or dim without disturbing the others.
* Compose by causal step. Establish a scene, move in on the part responsible, then show its consequence. Preserve a landmark through the move. For an interface, promote the relevant field out of its panel, retain its source and clear obsolete controls. For a measurement, distinguish the event from the record. If one hides the other, show synchronized views. Collapse them when the comparison ends.
* Give type a job. Reserve strong display type for the puzzle, quantity or conclusion. Put small handwritten notes beside the feature they identify. Reveal phrases at a measured word, leave time to read them and delay pointers until the target exists. Keep captions clear. Check that the eye can follow one change at a time.
* Direct a transition around a shared shape, route or operation. Match the outgoing and incoming positions. Clip a reveal to the object that produces it. Derive linked motions from one physical state and ease the camera independently. For a prediction, hold the control, leave the outcome open, then match viewpoint and scale for the answer. Use a still frame where the viewer needs to think.

For a worked example see [shutter.py](../../../studio/shutter.py). The same stripe survives a print, a live view, a timed capture and a controlled comparison. Reuse the directing choices selectively. Reserve this particular artwork, optical effect and iris for subjects that warrant them.

In reviewed Python scenes, import only the needed helpers from [cinema.py](../../../studio/cinema.py). See the [shot interfaces](../../../ARCHITECTURE.md#directing-vector-shots) for coordinates and cues. Keep every shot seekable and remember its source dependencies in studio/segments.py. Existing drawing layers remain the quickest route to ordinary diagrams.

## Reuse without changing the lesson

For `kind: drawing`, write a short ordered `layers` list. Choose each operation for its teaching purpose. The [authoring guide](../../../ARCHITECTURE.md#compact-drawings) specifies defaults and timing. Keep the original subject's geometry, color identities and motion constraints.

| Need | Interface |
| --- | --- |
| Many objects, one motion | `place` takes `art`, `xy` and either `keys` or a reveal `at`. Add `repeat` with `count`, `step`, `stagger` and optionally `columns` plus `rowStep`. |
| Data or worked example | `table` takes a string matrix, `sum` or `product`. Verify every value and the row and column order. |
| Readout, guide, or highlight | `labels.lines` times text, `trace.paths` draws guides toward a beat's cue, and `pulse.positions` visits targets without sliding between them. |
| Travel along a route | `transfer` takes `art`, `points`, `duration` and the arrival cue `at`. A synchronized trail follows the object. |
| A transient message or lost reply | Use `interactions.events[].send` with text, route points and duration. Place `at` on arrival. Set `lost` inside `send` to interrupt delivery at the last point. |
| A persistent value or repeated result | Declare `interactions.fields`, check `expect`, write related fields together with `set` or highlight the unchanged result with `focus`. Bind `place.when` or a track's `when` to real values. |

Reference library/assets.json or project `symbols` by name. Add original shapes and explicit `tracks` where needed, including cameras. Use a tested deterministic simulation for a physical mechanism if interpolation would misteach it. Limit expansion to 150 tracks and 100 keys per track. Use `& $python -m studio expand $p` to inspect individual tracks in build/expanded.json only when useful. Edit story.json and rerun validation. Never author or paste the entire expansion just to revise a cue.

## Confirm cause and effect

Use [booking](../../../examples/booking/story.json) and [equal shares](../../../examples/scale/story.json) for the event contract. Pick a relevant reference moment from benchmarks/v1/direction.json. Write what should move, what must stay fixed and the value expected at the end. Keep the destination clear of the entire moving label. Use the initial state for changes at time zero. Test arithmetic, assumptions and counterexamples independently from the renderer.

Use the current chat for both authoring and self-review. Inspect the initial encoded cut silently at phone size and then with sound. Use two focused revision passes by default. In the first, repair illustration, staging and causal readability against actual reference moments. In the second, recheck the revised sequences and refine cue timing, legibility, transitions and visual finish. Inspect frames between poses, including both sides of cuts, the prediction pause and final hold. Record specific before and after observations with times and remaining limitations in understanding.md. Keep the final review bound to the delivered file. Avoid repeated renders for cosmetic code changes. For engine work follow [the contributor checks](../../../CONTRIBUTING.md).

## Execute and review

1. Run `& $python -m studio validate $p` and `& $python -m studio render $p --audio-only`. Listen to build/narration.wav across joins, technical terms and contrasting quantities. Inspect build/waveform.png and build/timeline.json. Adjust tts, speed, pauses and cues, preserving say. Spell out numbers for English alignment. Check non-English speech and glyph coverage explicitly.
2. Run `& $python -m studio render $p --board`. Open build/board.png and the action strips in build/motion, including intermediate states. Check a phone-size view for overlap and the silent causal sequence. Fix the plan.
3. Run `& $python -m studio render $p --strict` after resolving evidence. A draft with uncertain claims may be rendered for internal review without --strict. Do not present unresolved claims as verified.
4. Read quality.json, build/review.json and build/sheet.jpg. Run `& $python -m studio inspect $p --scene beatID --seconds 4` for critical cues and `--at 0` for the opening. Inspect the first frame, both sides of a change, densest frame, failure/replay, ending and flagged holds. Listen to extracted WAVs and check captions. Confirm the mechanism against the sources and reference patterns. Separate meaningful pauses from stalled action.
5. For a film with interactions, read quality.json field_checks and compare the decoded regions to the intended result. Check the value just before and just after each critical cue. A pixel change can come from another object crossing the field. For an unchanged result, verify that the request arrived and the value held. Check claims against the original sources.
6. Edit the affected text, art, timings or component in the same project. Run `& $python -m studio render $p --strict` for automatic incremental encoding. Check build/segments.json for reused and rebuilt beats. Add `--scene beatID` to force a specific redraw. Inspect the new encoded samples, neighboring transitions and downstream state. Keep full quality settings and all checks on cache hits. Never certify stale media. Record actual findings, improvements and gaps in editorial.json with the current metrics.sha256. Run `& $python -m studio review $p --strict`, then `& $python -m studio package $p`. Report what was checked and any limitations. Link the finished film, report and editable package.
