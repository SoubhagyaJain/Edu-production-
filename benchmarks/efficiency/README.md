# Production efficiency

The benchmark uses the existing **Why seven beats twelve** lesson. The [original drawing](../../examples/dice/story.json) and [compact source](../../examples/compact-dice/story.json) have identical beats and evidence. The compact version expands 15 layers into 148 vector tracks and 362 keys. It retains all 36 outcomes, both guides, the six highlighted sevens, the single twelve and the original prediction and reading pauses.

## Measurements

The table shows one timed pass per case on the same Windows machine with an Intel Core i5-13420H, Python 3.12.10, Skia 144.1 and FFmpeg 8.1.2. Both runs use provisioned speech and alignment weights, a fresh project for the first render and separate CLI processes for each revision. The baseline used the previous whole-story cache. The final pass used the new layer compiler, resolved poses, exact hold reuse and per-cut cache.

| Strict render | Previous | Current | Segments encoded before → after |
| --- | ---: | ---: | ---: |
| Fresh production | 69.805 s | 50.501 s | 10 → 10 |
| Unchanged | 6.573 s | 6.834 s | 0 → 0 |
| Change only the swap heading | 33.595 s | 10.117 s | 10 → 1 |
| Restore the original | 6.404 s | 6.826 s | 0 → 0 |

The heading edit ran 3.32 times as fast. Warm and restored runs took 0.26–0.42 seconds longer. Each run includes process startup, validation, speech or speech reuse, alignment, script and captions, storyboard, SVGs, encoding, mux and full media checks. It excludes setup, research, authoring time, manual inspection and ZIP creation. Results vary with machine load and the scene dependencies. A shifted timeline or global style change can still rebuild many cuts.

[Before measurements](before.json) · [After measurements](after.json) · [Specification measurements](size.json)

| Authoring input | Explicit | Compact | Reduction |
| --- | ---: | ---: | ---: |
| Story lines as stored | 3,944 | 225 | 94.3% |
| Full story, minified UTF-8 bytes | 38,795 | 6,058 | 84.4% |
| Full story, tokenizer count | 14,753 | 1,940 | 86.9% |
| Visual definitions, tokenizer count | 14,056 | 1,242 | 91.2% |

The token comparison serializes keys in sorted order with no whitespace outside strings and counts ordinary tokens with `o200k_base`. Visual definitions include `symbols`, `layers` and `tracks` when present. This measures editable input size. Actual conversation usage depends on research, revisions and other context. Shared code, library assets and evidence are excluded from both sides.

## Fidelity

Every corresponding before and after MP4 had the same SHA-256, including the edited variant. The restored file also matched the previously delivered film. Output remained 1080 × 1920, 30 fps, 1,644 frames, 54.8 seconds, CRF 15, with 15 caption cues and the original guide narration. Both cuts passed technical checks. The original had zero label warnings, 33 ms audio drift, −19.66 LUFS and 25.5% active frames. The four references span 24.2–60.5% active frames. The number grid is brighter than the reference medians. Exact preservation of this film cannot establish how well a different lesson teaches its subject.

## Reproduce

Run from the root after normal setup. Choose a new output directory for each benchmark. The script times a new strict render, a cache hit, one heading edit and its reversal, checking both the rebuilt IDs and local output hashes. The current renderer supports either source. The recorded baseline captures the pre-change engine. Running the explicit source on today's renderer exercises the new cache.

```powershell
$python = ".venv/Scripts/python.exe"
& $python tools/benchmark.py examples/compact-dice .cache/dice-run
& $python tools/benchmark.py examples/dice .cache/explicit-run --compare .cache/dice-run/timings.json
& $python tools/spec_size.py examples/dice/story.json examples/compact-dice/story.json
```

Use `--compare benchmarks/efficiency/before.json` on the original toolchain to assert cross-version MP4 hashes. Different fonts, encoders or speech environments can change bytes. For another self-contained example with evidence, pass `--beat ID --label "Replacement heading"` to the timing script. For optional token counts use an isolated tokenizer installation. Its first run can download the package and vocabulary. No inference service or project dependency is involved.

```powershell
uv run --no-project --with tiktoken==0.12.0 --python 3.12 python tools/spec_size.py examples/dice/story.json examples/compact-dice/story.json --tokens
```
