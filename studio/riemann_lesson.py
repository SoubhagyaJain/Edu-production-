"""Narration and references for the prime-counting instrument, 14 December 2026."""

SOURCES = {
    "Q": "Ernvall-Hytönen and Palojärvi, formula (1) and Theorem 1. https://www.ams.org/mcom/2022-91-335/S0025-5718-2022-03691-7/S0025-5718-2022-03691-7.pdf",
    "A": "Levent Alpöge, announcement and discovery timeline, 20 Nov. https://alpo.ge/remark.pdf",
    "O": "Original Lean source, five headline theorems. https://github.com/leanprover-community/riemann-hypothesis/blob/original/src/Main.lean",
    "B": "Michael Rubinstein, An outline of the shortened proof, v1.5.15, 11 Dec. https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/rh-outline.pdf",
    "M": "Community Lean source, bounds and cancellation. https://github.com/leanprover-community/riemann-hypothesis/blob/main/src/New/Reduction/MainInequality.lean",
    "C": "Joint certification by Lean FRO and Mathlib Initiative, 21 Nov. https://leanprover-community.github.io/blog/posts/riemann-hypothesis/",
    "S": "Andrew Sutherland, MIT, machine checks of original export, 27 Nov. https://math.mit.edu/~drew/grh/",
    "V": "Waterloo check of shortened proof, 26 Nov. https://mrubinst.github.io/grh-lean-compact-check/",
    "K": "Clay Mathematics Institute, 4 Dec. https://www.claymath.org/news/millennium-prize-problems-update/",
    "H": "Clay Mathematics Institute, original question. https://www.claymath.org/millennium/Riemann-Hypothesis/",
    "Z": "NIST DLMF §25.2, continuation and Euler product. https://dlmf.nist.gov/25.2",
    "N": "NIST DLMF §25.10, zeros and symmetry. https://dlmf.nist.gov/25.10",
    "F": "KTH, Prime Numbers, lecture 8, explicit formula. https://www.math.kth.se/math/GRU/2008.2009/SF2724/primenumbers.pdf",
    "P": "Yuxin Lin, §5.5, equivalent prime count bound. https://math.uchicago.edu/~may/REU2019/REUPapers/Lin%2CYuxin.pdf",
    "W": "Rubinstein, checks of both editions and scope of working guides. https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/",
    "L": "Lior Silberman, UBC colloquium, 4 Dec. https://www.math.ubc.ca/events/oct-23-2025-riemann-hypothesis",
    "I": "Illustration. Distinct primes divide the positive integer, so their product 3 × 5 × 7 = 105 divides it. 105 − 100 = 5.",
    "J": "Worked scale model. At x = 64, m = 4 or 8 gives m² = 16 or 64. This illustrates the powers in Rubinstein §10, suppressing other factors.",
}

# Final column names a source and, where applicable, a page.
LINES = """
hook|hundred|Can it fit?|Light the ten by ten array and lock its copper boundary.|Pick a positive whole number, at most a hundred.|I
challenge|seven|Can all three divide it?|Trace the three prime discs in spoken order. Hold the last row open for a prediction.|Can it divide evenly by three, five, and seven, all at once?|I
product|five|The smallest multiple|Join the factors and count to 105. Illuminate five dots beyond the fixed grid.|Those are distinct primes. You need at least their product, a hundred and five. Five too many.|I
reveal|size|The Riemann Hypothesis|Pull back from the five dots to the critical line. Bring in the two credits separately.|That clash between divisibility and size unlocks a much bigger puzzle. Levent Alpöge and Claude used it to prove the Riemann Hypothesis.|A1 B4
prime|twelve|The building blocks|Isolate twelve and split it twice. Show how the two and the three survive reordering.|A prime has exactly two positive divisors, one and itself. Every whole number above one has a unique prime recipe. Twelve is two times two times three.|H Z
stairs|jumps|Counting primes|Raise the step at every prime, then draw the smooth logarithmic integral below the same cursor.|Count the primes as you go. The staircase jumps at each prime. A smooth curve estimates the count. How far apart can they get?|H P
series|squares|The zeta function|Set s to two and assemble terms with common numerators. Reveal the partial sum as more terms arrive.|To see what controls that gap, meet the zeta function. At two, it adds the reciprocals of the squares. One, plus a quarter, plus a ninth, and so on.|Z
recipe|twelve|One factor per prime|Highlight the choice of four from powers of two and three from powers of three. Multiply the fractions into one term.|You can build that same sum by multiplying one series for each prime. Pick a quarter from the twos and a ninth from the threes. There's twelve squared on the bottom, exactly once.|Z
plane|vertical|A number with two coordinates|Grow a second axis out of the real line. Pull the projections apart and label the imaginary unit.|Now let the exponent be a complex number. Think of a point. Its real part gives the horizontal position, its imaginary part the vertical one.|Z N
extend|continuation|Where the sum stops|Shade the convergence region only. Sweep a continuation across the boundary and mark the pole.|The sum works only to the right of one. A rule called analytic continuation uniquely extends zeta beyond that boundary, except at one itself.|Z
orbit|origin|When zeta gives zero|Follow the input and its calculated complex output in separate planes. Lock the target at zero.|Watch the input climb. Below, its output curls toward the origin. When the output hits zero, we call that input a zero of zeta.|Z N
critical|half|The critical line|Expand the input plane from the first positive zero. Trace the center through the next six. Set aside the trivial zeros.|Set aside the zeros at negative even integers. In eighteen fifty-nine, Riemann proposed that every other zero lies exactly here, where the real part is one half.|N H
mirror|reflected|Why 167 years?|Keep the line. Two speculative rings appear at opposite offsets, clearly apart from measured zeros.|Trillions of checks still leave infinitely many zeros. And symmetry allows a pair to sit off the line, reflected like this. How do you rule out even one such pair?|H N
weigh|powers|Change the count|Turn prime ticks into bars, adding powers of each prime at the height of the log of its base.|Turn the question around. Give each prime a weight, its logarithm. That's a measure of size that turns multiplication into addition. Give each of its powers the same weight. So two, four and eight all count equally.|B8 F L
wave|wave|A zero leaves a wave|Draw the actual weighted staircase and its trend. Isolate the first conjugate pair contribution to the error on a separate axis.|This weighted count closely follows a straight line. An exact formula connects the wiggles to zeta. Each zero above the real axis pairs with its mirror below. Together, they contribute one wave.|F B8
growth|faster|What would give it away?|Transform the horizontal position into the exponent. Compare envelopes and hold the half-power guide.|The real part sets how fast that wave grows. One half means square root growth. Move the zero to the right, and the wave grows faster.|F B8
ceiling|upward|One side is enough|Let a hypothetical crest break through a reference envelope. Separate a sample wave from the claim about their sum.|Waves can cancel. But a theorem of Landau shows they can't hide that zero forever. Even just ruling out overly large upward swings would do it.|B8
filter|filter|Choose the primes|Weigh two eligible candidates with one filter selected. Illuminate the survivor and taper the weight toward the cutoff.|The shorter version of the proof uses a more selective count. It filters prime powers by their remainders after division, then gives less weight to terms near a cutoff we'll call x.|B3
inert|split|Why these primes?|Factor five over the Gaussian integers. Leave three intact. Label these as a model field.|Why that filter? In a larger number system, some primes split into factors. Others stay prime. Those are called inert. They're the ones that force divisibility.|B4 B18
model|ninth|A small model|Draw the lemniscate sine from its differential equation. Build the derivative sequence at zero and isolate 3024.|Here's a small model from Michael Rubinstein's guide. Measure how this curve changes, then how that change changes. Repeat nine times. At zero, the ninth derivative is three thousand twenty-four.|B18
factors|seven|A pattern in the factors|Break 3024 into a product of powers. Transfer a marker from the inert list to each guaranteed factor.|Look inside that number. Three and seven both divide it. In this square lattice model, every prime leaving remainder three when divided by four is guaranteed to divide all these derivatives at zero, once the order reaches that prime.|B18
theta|derivatives|From grids to functions|Shear the square grid to an oblique one. Replace the model curve with a schematic of lattice data feeding derivatives.|The proof uses different lattices, repeating grids of points, and special functions attached to them called theta functions. The symmetry of the grid forces selected prime factors into combinations of their derivatives.|B4 B20
logsum|sum|From factors to a sum|Expand a log of a product into colored terms. Separate repeated contributions, then return to the full comparison.|Here's the payoff. Logarithms turn multiplication into addition. So a guarantee about factors becomes a lower limit on size, written as a sum over primes.|B14 B15
obstacle|twice|How to count it again?|Demonstrate a repeated root. Two coincident factors vanish, then contrast the integer marks.|Alpöge took inspiration from Stepanov's work on curves, where a root can count twice, or more. He needed a way to repeat the gain from divisibility over the integers.|A1 A3
power|double|Would squaring help?|Square two copies of the same inequality. Double both logarithmic lengths at once.|Why not just square the number? You double the factors, but you also double the logarithm of its size. You've gained nothing.|B40
lift|lifts|Theta lifts|Route vectors through successive spaces. Each transition lays down one more copy of the prime contribution.|Alpöge says he guided Claude from a simpler model to the right setting. Together they chained transformations called theta lifts. Each moves information into a new space and contributes the prime sum again.|A1 A4 B40 B42
seesaw|finite|The seesaw identity|Open the integral into a finite matrix of derivative sums. Preserve the same output up to a known scale.|One way of writing the lifts uses complicated integrals. A result called the seesaw identity rewrites the relevant outputs using finite sums of theta derivatives. Now those prime factors are visible.|B42 B43
volume|area|Measure once at the end|Land the transformed arrows at one origin. Project one onto the other, then open the included angle.|Only after the last lift do they measure the vectors together. For two arrows, picture the area they enclose. Even long arrows give almost no area if they point the same way.|B25 B40
gram|volume|A Gram determinant|Sweep the parallelogram up into a three-dimensional volume and link it to its squared measure.|In more dimensions the same idea gives a volume. Its square is called a Gram determinant. Now the proof can squeeze one quantity from both sides.|B25 B26
upper|cap|The upper limit|Add independent directions. Use lengths to outline a maximum area, then lower the ceiling as the weighted remainder increases.|First, they construct enough independent vectors to fill nearly all the available dimensions. Their lengths cap the volume. After removing guaranteed factors, a bigger excess in the prime sum pushes that cap down.|M B38
lower|formula|The lower limit|Raise a floor against the same upper mark. Pair the arithmetic lower estimate with the geometric upper estimate.|For the lower bound, they compare the lift with modified versions called twists, chosen prime by prime. A rule called the product formula combines these comparisons. Even allowing for denominators, the corrected measure has a floor.|M B39 B47
cancel|cancel|The same huge term|Align the common baseline, strike the matching terms, then collect the multiplied remainder on one side.|Both estimates contain the same enormous baseline. It can cancel without anyone calculating it. What's left limits the excess, multiplied by the number of lifts.|M B39
claude|square|How many lifts?|Extend a single chain. Expose Claude's square root proposal and tie x to the cutoff.|How long should the chain be? Alpöge credits Claude with a crucial suggestion. Use roughly the square root of x lifts. Here's why that scale works.|A1 B40
budget|four|The cost of repetition|Grow a row and square from the same m. Show 4 and 16, then 8 and 64 against a fixed 8 by 8 boundary.|Double the lifts and the gain doubles. But some error bounds grow by a factor of four. In a scale model with a budget of sixty-four, eight squared already uses it all.|B40 J
divide|divide|Where the half comes from|Reduce m squared against x. Divide the bound by m, then expose the exponent and arbitrary positive slack.|So the square root keeps those costs under control. Divide by the number of lifts. A classical estimate handles the leftover terms at a much larger cutoff. For large x, the excess, scaled by x, is bounded by x raised to one half plus any tiny positive number.|B40 B41
twist|cancel|Could it disappear?|Bring an opposite contribution into the imaginary zero's neighborhood. Retain a ghost of the hypothetical pair.|One danger remains. Filtering introduces other functions whose zeros might cancel the effect of our hypothetical zero.|B3
density|rare|Choose a clear window|Keep a box at fixed height and real part. Change only the auxiliary filter and its competing zeros.|But zeros that far to the right are rare across the available filters. A density estimate lets them choose one with no competing zero in the crucial region.|B3 B13
exclude|contradiction|No room off the line|Show the competing growth rates on the same axis and remove the right and left counterexamples in sequence.|Suppose the real part were zero point seven. Choose a bound with exponent zero point six. That zero would force an upward swing beyond the bound. A contradiction. That rules out the right side, and symmetry rules out the left. Only the critical line remains.|B11 B12 N
lean|Lean|What did Lean check?|Build the theorem from dependencies. Match the exported conclusion against the existing mathematical statement.|On November twentieth, twenty twenty-six, Alpöge released the proof he and Claude had formalized in Lean, a language for writing precise mathematical arguments. Its kernel checks each logical step against precise rules.|A1 A2 C S
checks|independent|Checking the proof|Match Mathlib, reveal the three standard axioms, then route the export to independent kernels.|Reviewers matched the conclusion to the existing statement of the Riemann Hypothesis. Only standard axioms were used. Independent checkers also accepted the proof.|S C
status|understanding|Verified and still being studied|Connect the certification date with the revised study guide. Keep the prize status separate.|The Lean and Mathlib teams certified the statement and proof. As of December fourteenth, mathematicians are still building a full human understanding. The Clay Institute has yet to award the prize.|K W C
reach|progressions|What changes for primes?|Reassemble the staircase. Sort the same primes into the two odd remainder classes modulo four.|The result also covers a family of functions called Dirichlet L-functions. That gives tight control over prime counts in arithmetic progressions, like numbers leaving remainder one when divided by four.|O W Q1
return|gap|The gap has a limit|Retrace the count against the logarithmic integral. Project the error into its own axis.|For the ordinary prime count, the gap from this smooth estimate grows at most on the scale of the square root of x times the logarithm of x.|P H Q1
close|fit|Why the line holds|Return to the hundred places. Pull the five surplus marks onto the critical line as a visual rhyme.|Remember those five dots that wouldn't fit? That's the idea to keep. A zero off the line would demand more divisibility than the geometry allows.|B4 M I
"""


def make_plan():
    from .lessons import lesson

    plan = lesson(
        "riemann",
        "The Riemann Hypothesis • Why the zeros line up",
        "An off-line zero would force excess in a weighted prime sum beyond what a geometric volume bound permits.",
        "Based on the shortened proof, with the discovery account attributed to Alpöge. The square lattice, the tiny cost model and the hypothetical waves illustrate parts of the logic. Status on 14 December 2026.",
        SOURCES["Q"],
        list(SOURCES.values())[1:],
        "\n".join(line.rsplit("|", 1)[0] for line in LINES.strip().splitlines()),
    )
    plan.update(hold=1.65, width=1080, speed=0.98, aspect="9:16")
    for b in plan["beats"]:
        t = b["say"]
        for original, spoken in [
            ("Alpöge", "Alpuh gay"),
            ("Dirichlet L-functions", "Dirishlay ell functions"),
            ("Landau", "Lan dow"),
            ("Stepanov", "Stepanoff"),
            ("Mathlib", "Math lib"),
        ]:
            t = t.replace(original, spoken)
        if t != b["say"]:
            b["tts"] = t
        if b["id"] in ("product", "orbit", "model", "cancel", "exclude"):
            b["sfx"] = True
        if b["id"] in ("challenge", "mirror"):
            b["gap"] = 0.95
        if b["id"] in (
            "reveal",
            "model",
            "divide",
            "budget",
            "exclude",
            "critical",
            "ceiling",
            "status",
            "return",
        ):
            b["gap"] = 0.36
    plan["beats"][-1]["gap"] = 0
    plan["why_this_insight"] = (
        "The hundred places show how divisibility sets a minimum size. In the proof the floor and ceiling concern a corrected logarithmic volume. Numerical verification of zeros cannot replace the uniform bound."
    )
    return plan


def records(plan):
    import re

    for b, line in zip(plan["beats"], LINES.strip().splitlines(), strict=True):
        refs = line.rsplit("|", 1)[1].split()
        keys = [re.fullmatch(r"([A-Z])(\d*)", r).groups() for r in refs]
        yield {
            "id": b["id"],
            "say": b["say"],
            "source": " · ".join(
                SOURCES[k] + (f" p. {n}" if n else "") for k, n in keys
            ),
            "page": int(keys[0][1] or 0) or None,
            "status": "illustration" if refs[0] == "I" else "reviewed",
        }
