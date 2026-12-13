# Production evidence

This was a single-chat self-review using the [100x solo instructions](https://github.com/DeadInternetStudios/100x-engineer-skill/blob/main/skills/100x-solo/SKILL.md). No other agent or model reviewed the work. The CLI was absent. The workflow was applied manually with two booking cuts, one short generalization proof, one legacy replay, focused negative controls and a full regression run. No official CLI acceptance or formal proof is claimed.

[Acceptance plan](plan.md) · [Reference observations and baseline](findings.md) · [First cut findings](pass-one.md) · [Measured results and hashes](results.json)

## What changed

| Requirement | Reproducible evidence |
| --- | --- |
| Reference-led direction | Full SHA-256 checks matched all four private originals. See the four timestamped visual and audio observations in findings.md and the [versioned direction](../v1/direction.json). |
| Visual clarity | Compare the legacy retry film at 44–48 s with the [new booking plan](../../examples/booking/story.json). The original had status lights and a detached mapping. The revised ledger shows calls, key and seat together. K7 travels in a clear lane. Seat borders and Held labels change from the same state. |
| Animation and temporal continuity | At 13.16 s the reply is lost while A1 stays reserved. At 35.31 s the key and seat change together. At 45.75 s the repeated call increments only Calls. At 50.74 s the phone changes from Waiting to Seat A1. Inspect the loss, retry and receipt with audio. |
| Reuse across subjects | The [weight example](../../examples/scale/story.json) uses the same fields, guards, word timing and update checks with custom artwork. At 10.35 and 18.33 s the settled groups become 3, 4, 5 and 4, 4, 4. All twelve blocks remain distinct. |
| Technical correctness | The independent allocation test compares keyed and unkeyed requests. The weight test counts artwork at each landing and checks the sum. Both are in [test_interactions.py](../../tests/test_interactions.py). The booking story states the retention, caller and transaction assumptions. Its evidence uses the [AWS retry design](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) and [Stripe request contract](https://docs.stripe.com/api/idempotent_requests). |
| Negative controls | The initial focused test run failed for a payload that crossed the ledger and for a missing B → A audit row. Both passed after revision. A synthetic heading-only change fails the field check. Invalid transitions, out-of-order anchors, lost writes, missing words, stale evidence and a missing manifest are tested. |
| Architecture and reliability | [Interaction contract](../../ARCHITECTURE.md#event-driven-drawings), [state evaluation](../../studio/interactions.py), [field audit](../../studio/field_audit.py) and [segment dependencies](../../studio/segments.py). Cross-cut launches and inherited values participate in cache tests. Legacy paths remain available. |
| Compatibility | All 15 plans in the workspace validated. The fresh dice replay matched the delivered MP4 byte for byte. Its SHA-256 is recorded in results.json. The full suite passed 55 tests with Python 3.12. Ruff checks passed. |
| Contribution and operation | [Contributor process](../../CONTRIBUTING.md), [AGENTS.md](../../AGENTS.md) and [project skill](../../.agents/skills/produce-explainer/SKILL.md) describe the checks, budgets and editable interfaces. Changes are local. No model client, agent process or new inference dependency was added. |

## Full-resolution comparison

| Metric | Four references | Legacy booking | New booking | Equal sharing |
| --- | ---: | ---: | ---: | ---: |
| Active frames | 24.21–60.45% | 24.80% | 27.69% | 24.42% |
| Median bright area | 2.42–4.31% | 5.82% | 4.71% | 6.23% |
| Flagged beats with long holds | — | 8 | 3 | 2 |
| Cue warnings | — | 3 | 0 | 0 |
| Decoded value changes checked | — | — | 27 | 4 |
| Audio drift | — | 0 ms | 2 ms | 8.33 ms |
| Loudness | −19.33 to −19.17 LUFS | −19.61 | −19.61 | −20.01 |

The new films use the guide voice, 1080 × 1920 output and 30 fps. The 70.30 s booking film had 2,109 frames and 21 caption cues. The 30.43 s arithmetic film had 913 frames and eight cues. Both passed technical checks with zero sampled label warnings. The reference medians still show less bright area. The explicit seat borders and brass weights help identify the changing objects. Counting, replay and comparison holds remain. Local pixel changes cannot establish semantic accuracy, phone readability for every viewer, learning outcomes or full aesthetic parity.

## Reproduce the checks

```powershell
$python = ".venv/Scripts/python.exe"
& $python -m pytest -q
foreach ($name in "booking","scale") {
    $p = "productions/check-$name"
    & $python -m studio prepare $name --out $p
    if ($LASTEXITCODE -ne 0) { throw "Choose a fresh proof directory" }
    Copy-Item -LiteralPath "examples/$name/story.json","examples/$name/evidence.json" -Destination $p
    & $python -m studio validate $p
    & $python -m studio render $p --strict
    & $python -m studio inspect $p --at 0 --seconds 4
}
& $python -m studio inspect productions/check-booking --at 44 --seconds 4
& $python -m studio inspect productions/check-scale --at 16 --seconds 4
```

Inspect the decoded samples, timeline, captions, quality report and final hold. Record a new editorial review against the actual hash before packaging. Generated movies and private references stay local. Exact output hashes depend on the provisioned environment.
