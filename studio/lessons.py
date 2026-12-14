"""Reviewed teaching sequences. Numbers are tied to the executable examples in scenes."""


def lesson(kind, title, answer, assumptions, source, notes, lines):
    beats = []
    for line in lines.strip().splitlines():
        key, cue, label, action, say = line.split("|")
        beat = {
            "id": key,
            "cue": cue.strip("*"),
            "label": label,
            "motion": action,
            "say": say,
            "gap": 0.68 if say.endswith("?") else 0.16 if key != "insight" else 0,
        }
        if cue.startswith("*"):
            beat["sfx"] = True
        beats.append(beat)
    return {
        "version": 1,
        "kind": kind,
        "title": title,
        "answer": answer,
        "assumptions": assumptions,
        "audience": "Curious beginner",
        "voice": "guide",
        "lang": "en-us",
        "speed": 0.94,
        "hold": 1.45,
        "assets": [b["motion"] for b in beats],
        "sources": [source, *notes],
        "beats": beats,
        "why_this_insight": beats[-1]["motion"] + " " + answer,
    }


def geometry():
    return lesson(
        "geometry",
        "Where did the extra square go?",
        "Rearranging four congruent right triangles preserves the uncovered area.",
        "The sides of the worked example measure three and four units. The construction works for any two perpendicular legs.",
        "University of Virginia, Easy Proof of Pythagoras. https://galileoandeinstein.phys.virginia.edu/more_stuff/Applets/Pythagoras/pythagoras.html",
        [
            "Outer area 7 × 7 = 49. Four triangles occupy 4 × 3 × 4 ÷ 2 = 24. Both arrangements leave 25."
        ],
        """
hook|two|One square or two?|Trace the rotated window, then mark its four corners.|Can one square turn into two without changing its area?
tiles|triangles|Four identical tiles|Pick out four congruent triangles clockwise.|Imagine four identical triangular tiles inside a square frame.
legs|four|A right triangle|Dimension the top and left legs on the first tile.|Each tile has a square corner. Its short sides measure three and four.
edge|middle|What is left?|Trace the center edges, one opposite each square corner.|The long edges form the opening in the middle. All four edges match.
angles|ninety|A square opening|Mark the two acute angles and the remaining right angle.|The two sharp angles of a tile add to ninety degrees.
corner|square|A square opening|Trace the four right angle marks.|So where neighboring tiles meet, that leaves another right angle. Our opening really is a square.
guess|tiles|Will the area change?|Keep the frame fixed and identify movable pieces.|What happens to the uncovered area if we just slide and turn the tiles?
move|*openings|Same tiles, same frame|Move rigid tiles to opposite rectangles. Reveal both holes.|Watch the corners. Now we have two separate openings.
count|sixteen|Count the squares|Lay down three by three and four by four grids.|One is three by three, or nine little squares. The other is four by four, or sixteen.
sum|*five|9 + 16 = 25|Combine the two counts into twenty-five.|Together that's twenty five. We used exactly the same tiles in exactly the same frame.
back|five|Same uncovered area|Reassemble the diamond and mark twenty-five.|So the original square also covers twenty five. What length makes that square?
root|*five|5 × 5 = 25|Show five intervals along the hypotenuse.|Five. Five times five gives us twenty five.
rule|theorem|Pythagorean theorem|Relate the two leg areas to the square on the long side.|That's the Pythagorean theorem. The squares on the two shorter sides add up to the square on the longest.
insight|corner|Check the corner first|Return to the tile and expose the required right angle.|Before you use it to find a diagonal, check the corner. The whole rearrangement depends on that right angle.
""",
    )


def descent():
    return lesson(
        "descent",
        "How far should a model move?",
        "A gradient gives a local uphill direction. The learning rate controls how far a step goes in the opposite direction.",
        "One scalar prediction w. Target zero. Loss L = w² with derivative 2w. Moving dots interpolate between discrete updates.",
        "Google Machine Learning Crash Course, Gradient descent. https://developers.google.com/machine-learning/crash-course/linear-regression/gradient-descent",
        [
            "w = 4, α = 0.25 gives 2, 1, 0.5. At α = 1.25 the first new w is −6, and its loss is 36."
        ],
        """
hook|worse|Downhill, but worse?|Trace an uphill curve from the center and pick out a starting point.|Can a bigger step make your prediction worse?
target|zero|Aim for zero|Mark zero and locate the guess at four.|Say a model predicts four, and the right answer is zero.
loss|*sixteen|Give the error a score|Project the point onto the vertical loss scale.|Square the error to score it. Four times four gives a loss of sixteen.
bowl|bottom|Lower is better|Draw the other side and mark the minimum.|Try every possible guess and you get this bowl. The best guess is at the bottom.
slope|eight|Read the slope|Grow a tangent through four, then show the local slope.|The slope tells us how steeply loss rises. For this bowl, it's twice the guess. Here, that's eight.
rate|quarter|Choose a step size|Measure a quarter of the slope on a ruler.|Let's take a quarter of that slope. That's two. We call the fraction the learning rate.
step|*two|Move against the slope|Carry the same point down the curve from four to two.|Subtract that step from four. Our new guess is two.
check|four|Check the loss|Project the new height and keep the former point as a ghost.|Square it again. Loss has fallen from sixteen to four.
repeat|one|Read the slope again|Rotate the tangent and step to one.|Now the slope is only four. A quarter of four is one, so we move to one.
half|*half|Gradient descent|Take the next smaller step and compare distances.|The next step takes us to one half. That's gradient descent.
question|bigger|What if we step farther?|Return the marker to four while preserving the bowl.|Back at four, what if we make the learning rate five times bigger?
jump|*six|One step of ten|Show the ten-unit step crossing zero, ending at minus six.|Now we subtract ten. We fly past zero, all the way to minus six.
cost|six|16 to 36|Raise the loss guide to thirty-six and compare it with the original.|The loss jumps to thirty six. We started in the right direction and still ended up worse.
insight|smaller|Test a smaller step|Replay the gentle update from the same starting point.|If training loss keeps climbing, try a smaller learning rate and compare again from the same starting point.
""",
    )


def retry():
    return lesson(
        "retry",
        "One booking, two requests",
        "Within its retention window a service can recognize the same intent and return the stored result without repeating the effect.",
        "Illustrative booking service. A unique key belongs to one caller and intent. Concurrent requests are serialized, and all effects are local to one transaction.",
        "AWS Builders’ Library, Making retries safe with idempotent APIs. https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/",
        [
            "The example assumes the same payload. A changed payload using the same key should be rejected. External payment effects need their own guarantees."
        ],
        """
hook|twice|Did you book twice?|Two adjacent reserved seats expose the risk.|You tapped once. So why did you get two tickets?
request|server|One tap|Carry a single booking request from the phone to the service.|You ask for one seat. Your phone sends a request to the booking server.
save|*seat|Seat A1 reserved|Fill the first seat and prepare a receipt.|The server reserves a seat and sends back a confirmation.
drop|lost|No reply|Break the return path halfway. Keep the seat filled.|But the reply gets lost. Your phone is still waiting.
unknown|failed|What happened?|Run out the timer, then mark the hidden server outcome.|From the phone's perspective, that looks exactly like a booking that failed.
again|another|Try again?|Send the same payload again without an identity.|So the phone tries again. To the server, that's another request.
double|*two|Two bookings|Fill the neighbor without clearing the first seat.|It reserves another seat. Now you have two.
key|key|One booking key|Rewind the seats and stamp one intent with K7.|Let's replay that tap. This time the phone creates a unique booking key.
atomic|*together|Save together|Move K7 to the server. Bind the first seat and result in one commit.|The server saves the key, the reservation, and the result together. Either all three stick, or none do.
lost|again|Same lost reply|Lose the confirmation at the same location.|We lose the reply again. Which key should the phone send this time?
match|*same|Reuse K7|Send K7 again and align it with the existing record.|The same one. The server recognizes the key and checks that the booking details match.
return|original|Same receipt|Bring the original seat number to the phone and leave the second seat empty.|It returns the original confirmation. Look at the seats. Still just one.
name|idempotency|Idempotency|Bracket both requests and the single reservation.|That property is called idempotency. Repeating the request has the same effect as doing it once.
insight|new|One key per intention|Show the same key for retries and a distinct key for a new purchase.|Reuse the key for retries while the server remembers it. For a genuinely new booking, generate a new key.
""",
    )


def pendulum():
    return lesson(
        "pendulum",
        "Which pendulum comes back first?",
        "For small swings the period grows with the square root of length and is independent of bob mass.",
        "Small-angle, frictionless, point-mass approximation. The drawn angle peaks at 12 degrees. Earth gravity is approximated by 9.81 m/s².",
        "Idaho State University, Simple Pendulum. https://www.isu.edu/physics/outreach/physics-class-demos/oscillation-and-wave-demonstrations/simple-pendulum/",
        [
            "T ≈ 2π√(L/g). For 0.25 m and 1 m the periods are about 1.003 s and 2.006 s. The oscillation trace uses the same analytical clock as the bobs."
        ],
        """
hook|first|Which returns first?|Hold two equal pendulums at the same small angle.|Which pendulum comes back first, the heavy one or the light one?
setup|mass|Twice the mass|Mark the lengths and double one mass at fixed radius.|Both strings are the same length. The gold ball has twice the mass.
go|*go|Watch the turning points|Release both from the same angle on the same frame.|Pull them back by the same small angle, and let go.
tie|together|A perfect tie|Overlay the two angle traces and mark their shared peaks.|They turn around together, pass the middle together, and reach the start together.
why|pull|Twice the pull|Show two gravity vectors scaled in proportion to mass.|Gravity gives the heavier ball twice the pull.
inertia|change|Twice the inertia|Compare force divided by mass. Keep the angles synchronized.|But it also takes twice the force to change its motion by the same amount.
length|quarter|Change just the length|Pause at a turning point and shorten the blue string about its pivot.|Let's change something else. Shorten the blue string to a quarter of its original length.
guess|four|Four times faster?|Dimension the strings and await the prediction.|Will it complete four swings while the long one completes one?
race|*start|Count the returns|Release both. Count only full returns to the starting side.|Start the clock. Count a full swing only when the ball returns to the side it started from.
two|two|Two for one|Mark the two blue peaks against a single gold cycle.|By the time gold comes back once, blue has come back twice.
period|period|One round trip|Bracket a complete oscillation on the trace.|The time for one round trip is called the period.
root|half|Square root of length|Relate one quarter in length to one half in time.|For small swings, the period follows the square root of length. A quarter of the length means half the time.
insight|shorten|Speed up a slow clock|Identify the shorter effective length and faster trace.|So if a pendulum clock runs slow, shorten the pendulum a little. Making the ball heavier won't fix the timing.
""",
    )


def attention():
    return lesson(
        "attention",
        "How does attention mix information?",
        "Scaled dot-product attention normalizes similarities and uses the resulting weights to mix values.",
        "Vaswani et al. 2017. Simplified single-head, two-key, scalar-value illustration. Chosen scaled scores ln(3) and 0. No measured word associations.",
        "Vaswani et al., Attention Is All You Need. Sections 1, 3.2, 4, 6.1 and Table 2. https://arxiv.org/pdf/1706.03762",
        [
            "Softmax of [ln(3), 0] is [0.75, 0.25]. Values [8, 4] yield 6 + 1 = 7. Equal scores give 6.",
            "The big Transformer scored 28.4 BLEU on WMT 2014 English-to-German. This is a translation benchmark for the full model, not a score for a single head.",
        ],
        """
hook|river|Which bank?|Bring a river and a coin into view on either side of bank.|A bank can hold your money. Or it can border a river.
question|meaning|Read the context|Connect the same word to its neighbors.|How can a translation model use nearby words to work out the meaning?
past|sequence|One position at a time|Advance a state through word positions in order.|Older recurrent models passed information along a sequence, one position at a time.
paper|parallel|Attention Is All You Need|Open parallel connections to the same positions.|The Transformer paper proposed a different route. During training, positions can compare information in parallel.
query|keys|One attention head|Expose one query and two key-value pairs.|Here's a tiny invented example. One word sends a query. Two other words offer keys.
scores|score|Measure the match|Show two scaled dot products next to the keys.|Take the dot product of the query with each key. That's a match score.
scale|dimension|Scale the scores|Draw the scaling divisor to control score magnitude.|Divide each score by the square root of the key dimension, which helps keep the scores manageable.
softmax|*quarter|Softmax|Convert scaled scores to normalized weights.|Softmax turns those scores into shares that sum to one. Here they're three quarters and one quarter.
values|four|Mix the values|Reveal the two scalar values beside the shares.|Each key comes with a value. Let's use eight and four.
mix|*seven|Weighted sum|Send six units down one path and one down the other. Join at seven.|Three quarters of eight gives six. A quarter of four gives one. Add them and we get seven.
guess|equal|Change the match|Reset the contributions and align both score bars.|What if the two match scores were equal?
mean|*six|Equal weights|Set each share to half and merge four and two.|Then each gets half. The result is six. Attention can blend information instead of picking a single winner.
result|four|Translation benchmark|Reveal the reported score with its dataset, direction and model size.|On the paper's English to German translation test, the large Transformer scored twenty eight point four on a metric called blue.
limit|model|What was measured?|Enclose all heads and layers to separate the model from the example.|That score belongs to the whole model. Our toy numbers only explain one operation.
insight|values|Follow the values|Return to the original two paths and combine the weighted contributions.|When you read an attention diagram, follow the values. A strong match controls the share, but the value determines what gets through.
""",
    )


def shutter():
    plan = lesson(
        "shutter",
        "The camera that bends time",
        "A moving blade can look curved when rows of a photograph record different moments.",
        "Illustrative top-to-bottom scan, short exposures, stationary camera, straight rigid two-blade propeller and constant angular speed. Global and rolling views share a midpoint.",
        "Basler, Electronic Shutter Types. https://docs.baslerweb.com/electronic-shutter-types",
        [
            "Basler, CMOS rolling shutter cameras. https://www.baslerweb.com/en/learning/cmos-rolling-shutter-cameras/",
            "Illustrative turn period 60 ms. Rotation across 20 ms is 360 × 20 / 60 = 120 degrees. Across 10 ms it is 60 degrees.",
        ],
        """
hook|bent|Why is it bent?|Open on the impossible photograph. Trace the curve of the yellow-tipped blade.|Look at this propeller. Why is it bent?
real|straight|Straight blades|Pull the captured photo away to reveal a rigid propeller turning over the lake.|Here's the same plane a moment later. Both blades are perfectly straight.
sensor|sensor|Inside the camera|Close the iris. Open onto the sensor and bring its pixel rows forward.|The trick is inside the camera. Let's zoom in on the sensor.
rows|later|Row by row|Illuminate neighboring rows in sequence with a temporal offset.|On this sensor, the top row starts collecting light first. The next row starts a tiny bit later.
roll|rolling|Rolling shutter|Sweep a fine line down the grid, expanding the chip into the viewfinder.|That delay repeats all the way down the picture. It's called a rolling shutter.
period|sixty|One turn|Time one slowed revolution against a graduated scale.|Let's slow things down. Say the propeller makes one full turn every sixty milliseconds.
scan|twenty|One scan|Bracket a twenty millisecond window against the sixty millisecond turn.|Our camera takes twenty milliseconds to get from the first row to the last.
turn|third|A third of a turn|Show the angular travel over just the highlighted interval.|That's a third of a turn, all inside one photo.
early|tip|Hold the early rows|Begin a slow exposure sweep. Pin the first yellow tip in the captured portion.|Watch the yellow tip. The camera catches it over here.
middle|middle|Halfway through|Move the sampling boundary to the hub and show the straight live blade below.|By the time the scan reaches the middle, the blade is upright.
late|again|Finish the scan|Finish sampling as the lower blade rotates. Keep the captured rows fixed.|And down at the bottom, it's tilted again.
join|moments|Many moments|Label the early and late strips and follow the entire curved outline.|Join those rows together, and you're looking at different moments stitched into one curved blade.
predict|half|What changes?|Hold the first picture and reserve a second view for the prediction.|Keep the propeller spinning just as fast. What if we cut the scan time in half?
faster|less|Ten milliseconds|Show the second computed profile, keeping the yellow tips and midpoint aligned.|In ten milliseconds, the propeller turns only sixty degrees. So the blade bends less.
global|together|Global shutter|Expand the faster view and expose all the rows simultaneously.|A global shutter goes one step further. All the rows start and finish their exposure together.
blur|blur|Timing and blur|Contrast an aligned short exposure with a longer exposure around the same center.|That removes the bend. A long exposure can still give you motion blur.
close|when|Read the curve|Return to the original photograph and trace the difference in capture times.|So that curve tells you something about the camera. It tells you when different parts of the picture were taken.
""",
    )
    for b in plan["beats"]:
        if b["id"] == "predict":
            b["gap"] = 1.1
        if b["id"] in ("early", "late", "global"):
            b["sfx"] = True
    return plan


def riemann():
    from .riemann_lesson import make_plan

    return make_plan()


LESSONS = {
    f.__name__: f
    for f in (geometry, descent, retry, pendulum, attention, shutter, riemann)
}


def cache_lesson():
    """A reviewed composition using the same grammar as the model."""
    actors = [
        ("Next token", "cells", "none", 1),
        ("This layer", "network", "none", 3),
        ("Saved pairs", "memory", "none", 3),
        ("Attention", "layers", "none", 3),
    ]
    rows = [
        (
            "Every word again?",
            0,
            1,
            "route",
            "Three tokens",
            "Two are familiar",
            "again",
            "If I add one word to a sentence, should a model process every earlier word again?",
        ),
        (
            "One piece at a time",
            0,
            1,
            "zoom",
            "A token",
            "A piece of text",
            "token",
            "A model generates text one piece at a time. Each piece is called a token.",
        ),
        (
            "A key and a value",
            1,
            2,
            "route",
            "First two tokens",
            "Two pairs to save",
            "value",
            "Imagine two tokens already processed. Each produced two lists of numbers at this layer, called a key and a value.",
        ),
        (
            "What stays the same?",
            2,
            1,
            "compare",
            "Earlier tokens",
            "Same keys and values",
            "change",
            "In a causal model, earlier tokens cannot look ahead. Their keys and values stay the same when later tokens change.",
        ),
        (
            "Reuse the work",
            1,
            2,
            "zoom",
            "KV cache",
            "Two saved pairs",
            "cache",
            "So we keep those pairs in memory. That store is called the key value cache.",
        ),
        (
            "Add a third token",
            0,
            1,
            "route",
            "One new token",
            "One new pair",
            "third",
            "Now a third token arrives. How many new pairs do we need at this layer?",
        ),
        (
            "Just one",
            1,
            2,
            "fill",
            "Append the pair",
            "Three pairs in memory",
            "one",
            "Just one. We compute its key and value, then add them to the saved pairs.",
        ),
        (
            "Where to look",
            1,
            3,
            "route",
            "New query",
            "Compare with all keys",
            "query",
            "The new token also produces a query. Attention compares that query with all three keys.",
        ),
        (
            "Use the old values",
            2,
            3,
            "route",
            "Keys and values",
            "Mix all three values",
            "mix",
            "Those comparisons determine how much of each value goes into the mix. The old information still matters.",
        ),
        (
            "Time and memory",
            2,
            3,
            "compare",
            "Longer conversation",
            "More stored pairs",
            "memory",
            "Caching saves repeated work. With a growing cache, a longer conversation also needs more memory.",
        ),
    ]

    objects = [
        {"label": l, "form": f, "detail": d, "units": n} for l, f, d, n in actors
    ]
    beats = []
    for i, (label, a, b, action, payload, result, cue, say) in enumerate(rows):
        key = "insight" if i + 1 == len(rows) else f"pair{i + 1}"

        beats.append(
            {
                "id": key,
                "label": label,
                "origin": a,
                "destination": b,
                "action": action,
                "payload": payload,
                "consequence": result,
                "cue": cue,
                "say": say,
                "gap": 0 if key == "insight" else 0.62 if say.endswith("?") else 0.16,
                "motion": f"{action} · {actors[a][0]} to {actors[b][0]} · {result}",
                "sfx": action == "fill",
            }
        )
    objects[2]["initial"] = 0
    beats[2]["level"] = 2 / 3

    return {
        "kind": "composition",
        "version": 1,
        "title": "How does the KV cache work?",
        "layout": "journey",
        "objects": objects,
        "beats": beats,
        "audience": "Curious beginner",
        "lang": "en-us",
        "voice": "guide",
        "hold": 1.4,
        "answer": "A causal decoder can reuse previously computed keys and values at each attention layer.",
        "assumptions": "An illustrative single sequence. Standard causal self-attention and a growing cache during decoding.",
        "why_this_insight": "Each new token adds a key and a value at this layer. The model still attends to previous tokens.",
        "assets": [a[0] for a in actors],
        "sources": [
            "Hugging Face Transformers, How caching works. https://huggingface.co/docs/transformers/en/cache_explanation"
        ],
    }
