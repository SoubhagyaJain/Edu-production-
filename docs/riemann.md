# The Riemann Hypothesis · Why the zeros line up

[Watch the full film (MP4, 8:34, 55 MiB)](https://github.com/SoubhagyaJain/Edu-production-/releases/download/sample-videos/the-riemann-hypothesis.mp4)

Can a positive integer up to 100 be divisible by 3, 5 and 7? Their smallest common multiple is 105. The five dots that spill over the edge illustrate the tension between the factors a number has to contain and the room available for them. The film follows that idea from a small example to the bounds on a geometric volume in the proof.

## Chapters

| Time | What to watch for |
| --- | --- |
| 0:00 | Five dots that will not fit |
| 0:24 | How prime factors build the zeta function |
| 1:07 | Complex inputs, the first zero and the critical line |
| 2:01 | How zeros affect a weighted count of primes |
| 2:50 | Selecting primes and finding them inside a derivative |
| 4:08 | Why squaring fails and how theta lifts help |
| 4:56 | Bounding one volume from above and below |
| 6:00 | Claude’s suggestion for the number of lifts |
| 6:40 | Ruling out cancellation and a hypothetical zero off the line |
| 7:18 | What Lean checked and what independent reviewers verified |
| 7:58 | Consequences for prime counts |

## Sources and scope

The discovery story follows [Levent Alpöge’s account](https://alpo.ge/remark.pdf). The mathematical explanation follows [Michael Rubinstein’s guide to the shortened proof](https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/rh-outline.pdf). The square lattice, the 8 × 8 cost example and the hypothetical zero with real part 0.7 illustrate steps in the argument. The [formal inequality](https://github.com/leanprover-community/riemann-hypothesis/blob/main/src/New/Reduction/MainInequality.lean) contains the full estimates.

The status segment is dated 14 December 2026. It draws on the [original theorem statements](https://github.com/leanprover-community/riemann-hypothesis/blob/original/src/Main.lean), [Lean and Mathlib certification](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/), [MIT verification report](https://math.mit.edu/~drew/grh/), [Waterloo’s checks of the shorter proof](https://mrubinst.github.io/grh-lean-compact-check/) and [Clay Mathematics Institute update](https://www.claymath.org/news/millennium-prize-problems-update/). The production reports those checks. Replaying the film does not run Lean.

## Replay the lesson

After [setting up the Python environment and narration](../README.md#set-up-a-checkout), run this command from the repository root with the virtual environment active.

```sh
python -m studio make riemann --out productions/riemann-demo --strict
```

Use a fresh output directory. Add `--plan-only` to inspect the story and its per-scene sources without rendering. The [lesson](../studio/riemann_lesson.py) supplies the narration, timing cues and references. The [renderer](../studio/riemann.py) computes the curves and draws the scenes.

The release contains a 1080 × 1920, 30 fps MP4 with a synthetic guide voice and 129 selectable English caption cues. The README preview comes from the film at 1:28.4–1:35.9. The gold dot shows the input climbing the critical line as the cyan output approaches zero.
