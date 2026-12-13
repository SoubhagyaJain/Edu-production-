# Baseline findings and triage

The baseline is the existing set of delivered MP4s. The four originals matched their full SHA-256 values in benchmarks/v1. Each interval below was sampled at six frames with its actual audio. The sample times are seconds from the original files.

| Profile | Window | Observation at phone size | Change to test |
| --- | --- | --- | --- |
| 7f52c547ed42 | 75–79 | A small mark moves up to the existing review panel on “push”. The next comment occupies the space left open. | Keep the receiver fixed and animate a single labeled message. |
| 9bed87b49ca8 | 146–150 | A selected set of rows travels into the upper table on “insert”. Other rows survive. | Bind related fields to one event, preserve untouched values. |
| a64693c48144 | 152–156 | The disconnected device and pause marker are visible while the other endpoint still shows typing. | Separate local status from remote truth and show the lost route. |
| acd6f5abfe00 | 83–87 | A packet changes at the router on “removes”. The inner payload stays visible. | Make the route endpoints and payload identity explicit through the replay. |

## Findings before fixes

- Major P1. In the old retry film at 42.12–46.12 s, K7 is present on the wire but the server rack only shows lights. Its actual mapping sits below it. The phone returns to a booking button during the return flight. The opening, lost reply and replay share positions, which is worth retaining. Its median bright fraction was 5.82% against 2.42–4.31% across the references. The dice grid measured 9.32%. Treat these as diagnostics, never as a reason to remove necessary content.
- Major P2. studio/scenes.py implements the retry state through beat indices and duplicated paths. The layer transfer leaves its payload and trail in place. A generic lost message, atomic update and retry with unchanged state need an explicit event model. Keep existing rendering paths available.
- Major P3. studio/quality.py measures motion anywhere near the word. A heading alone can satisfy that signal. Test field regions on decoded frames and keep semantic review independent. Test stale expectations, missing words, ordering and attempts to commit through a lost message.
- Major P4. studio/handoff.py permits a missing manifest for legacy projects. Preserve access to legacy footage but ensure new interactive drawings cannot silently bypass the manifest or ship a stale evidence file. Test that a downstream field change invalidates its dependent cuts.
- P5. Add a small second example outside booking, a bounded contributor protocol and a verifiable delivery table. Avoid replacing the deterministic drawing and speech engines.

Pass one covers the reusable behavior and the narrated proof. Pass two addresses findings visible in that cut, runs cross-topic checks and verifies the package.
