# First cut review

The first 70.30 s booking render had SHA-256 1102c9dba845e41c592b70d99cfd13740168fd8eb0c8e17b17bb88211f007aba. The legacy retry export was df7ab7653f17c2cd4059379033396a50de6104e4bb870efa8005571599acaf06. Both use the original spoken script. The first cut had 2,109 frames, 21 caption cues, 27.7% active frames, 4.42% median bright coverage, two flagged holds and zero cue warnings.

## Findings before revision

- Major. At 32.808–37.808 s and 44–48 s the K7 payload briefly covers the start of the Calls row just before arrival. The chip has width but the route was laid out for a point. Reserve clearance on both ends and test the full travel bounds.
- Major. The decoded report says the phone changes from Book 1 to Seat A1 at 50.736 s. The film shows Waiting immediately before that. The audit compared each event against the initial record. Add a regression for A → B → A and a title-only change. The render should remain seekable, with the report following the same field transitions.
- Major. The lower row says Held while the illustrated seats themselves look unchanged. Tie the artwork to the same field data, including the unchanged A2 on the keyed retry. Make this a reusable conditional drawing rule.
- Minor. During the keyed flight the phone briefly still offers Book 1. Switch it to Waiting at departure. Keep the original narration. The measured words put the server commit at 35.308 s and recognition at 45.747 s.
- Minor. Avoid line noise from repeated field borders. Keep the label size and contrast. Evaluate the new result at phone size before declaring any visual improvement.

## Second pass acceptance

Inspect the new decoded loss, second request, accepted receipt and last frame. The message must be readable without covering the ledger, A1 must stay reserved, and no second seat may appear on the retry. Compare an unrelated worked arithmetic example, run negative controls and package only reviewed cuts. Keep the full-render budget to these two booking cuts and a short cross-topic example.
