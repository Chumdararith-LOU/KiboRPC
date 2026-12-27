# Kibo-RPC 7th Engineering Handbook — Authoring Rule Book

> **Where this file lives:** `docs/HANDBOOK_RULEBOOK.md` (outside `docs/source/` so it is version-controlled as authoring documentation without being published into the student Sphinx site).

## How Part A and Part B Work Together

- **Part A** governs **format, visuals, SVGs, photos, interactive widgets, accuracy checks, and Sphinx packaging** (modeled on Module 1.2).
- **Part B** governs **pedagogical structure, physics preservation, analogies, derivations, case studies, labs, and voice** (Rules 1–18, governing rule: *"Simplify the explanation, not the physics."*).
- **Sphinx-publishing adaptations:**
  - Keep everything in **one lesson page** (no separate visual companion).
  - Speak to **any reader** (avoid single-reader lines like `"your module"`).
  - Adapt Part B Rule 16's chat prompt (`"say 'next'"`) into a **Sphinx next-module bridge**, while keeping the teaser question.

---

# Part A — Explanation Rules for Sphinx Pilot Lessons

*Dec 26, 2026 · @Rith*

Module 1.2 is the model. It is the favourite module. Where it and Modules 5.1–5.3 disagree, follow 1.2, except where a rule below says not to copy it.

## The core pattern

Module 1.2 turns a dry rulebook into five characters and one story. The reader meets all five first, then takes one rule at a time.

Each rule goes through the same loop:

1. **Picture it.** Start with a scene the reader knows, such as an exam or a parking space.
2. **State the rule.** One or two plain sentences, then the formula.
3. **Work the cases.** One that passes, one that half-passes and one that fails, each with numbers.
4. **Name the surprise.** Put it in bold: **9 cm passes on distance but still scores Lv2.**
5. **Show the fix.** Say what the robot does about it, and what the fix does not prove.
6. **Play.** Let the reader change the inputs.

| Measured in the files | 1.2 | 5.1 | 5.2 | 5.3 |
|---|---:|---:|---:|---:|
| Numbered sections | 23 | 24 | 25 | 25 |
| Prose words (approximate) | 5,100 | 4,158 | 4,610 | 5,168 |
| SVG diagrams and graphs | 15 | 52 | 55 | 52 |
| Photographs | 0 | 6 | 6 | 7 |
| Calculators, labs and quiz widgets | 6 | 21 | 20 | 23 |
| Words per visual or widget | 214 | 53 | 57 | 63 |
| Median sentence length, words | 8 | 12 | 12 | 11 |
| Display equations | 120 | 7 | 5 | 6 |
| Data tables | 26 | 9 | 11 | 7 |
| Sections with no visual | 5 | 0 | 0 | 0 |

The 1.2 word count leaves out equations. Its five sections without a figure rely on tables, worked maths or plain recap.

## Simple explanation and lesson sections

1. Open with what the last lesson taught, what this one answers, and its one main principle, set apart as a quote.
2. Introduce the whole cast before the details. Give each rule a nickname and one line: "the weakest-link grader", "the one-shot lock".
3. Give each rule its own numbered section with short subsections. Name the rule or ask the question: "Why reporting at 9 cm is dangerous".
4. Talk to the reader: "you", "imagine", "suppose", "notice what happened".
5. Keep sentences near 8–10 words and paragraphs to one or two sentences.
6. Use analogies from daily life: exams, balancing on one leg, parking, a weighing scale, collecting keys in a game. Say where each stops being true.
7. Walk through time or code in a table: distance at 0.00, 0.25 and 0.50 s, or a loop one pass at a time.
8. Do maths one step per line: formula, numbers put in, result, then what it means in words.
9. Leave out maths the reader does not need. 1.2 drops the quaternion formulas in its source notes and draws a top view instead.
10. Show code after the ideas, cut to the lines that matter, with an example input, a trace and the output. Say when it is simplified.
11. Tell one real failure as a story: what happened, the sum step by step, the points lost, the mistakes by name and a before-and-after table.
12. State prerequisites briefly, and say which numbers come from the notes and were not reproduced.
13. End with labs, a quiz, a cheat sheet (rules, constants, formulas) and the whole module as one mission in numbered steps. A glossary and a bridge to the next module are welcome.
14. Keep everything in one lesson page. Do not make a separate visual companion.

**Do not copy:** 1.2 has lines meant for one person, such as "your module" and a mention of the reader's own project. A published lesson speaks to any reader. In 5.1–5.3, state each caveat once, not stacked in dense paragraphs.

## SVG diagrams and graphs

1. Give each figure one message and a short title that says it.
2. Pick the lightest form that shows the idea. Use HTML cards for comparisons and flows, and SVG for geometry and graphs.

| Idea | Form |
|---|---|
| A set of rules | Card list with an icon and one line each |
| A quantity changing | Line graph with axes, units and the limit line |
| Many checks in one second | Strip of coloured squares, one per sample |
| Scores compared | Horizontal bars with the value printed |
| Before and after | Two panels side by side, each with a badge |
| All or nothing | One icon per item, then the result |
| A decision | Flow boxes with both branches |
| Steps in time | Timeline bar with durations |
| Geometry or motion | Small top view with robot, target and path |
| Parts adding to a limit | Stacked bar with the limit marked |

3. Keep colour meanings fixed: green passes, orange is weaker, red fails, blue is the robot or its action.
4. Pair colour with a word or label, so colour never carries meaning alone.
5. Add a short caption that states assumptions or how to read the figure.
6. Give each SVG a `<title>`, and write alt text as a full description.
7. Give every teaching section something to look at: a figure, a table or a worked sum. Do not add figures to fill space.
8. Generate figures from one script, so numbers and style stay consistent.
9. Render every figure and look at it before shipping, also for lines through labels and piled-up arrowheads.

**Draw small, as 1.2 does:** most figures are 340 units wide (150 for side-by-side pairs) with 9–13 unit text and few labels. They look large on a desktop and stay readable on a phone. The 5.1–5.3 figures are 900 wide, so their text shrinks to about 5–6 px on a phone.

**Do not copy:** the 1.2 score chart is 580 wide, so its labels are about 5 px on a phone. Its alt text reads like a file name ("distance position"), and only 1 of its 15 SVGs has a `<title>`.

## Photographs and attribution

Photos are optional. Module 1.2 has none. Add one only when it shows something a diagram cannot. Never reuse a photo across modules: no photo is better than a repeated one.

1. Use a photo to make something real: the actual robot, the actual module, or an analogy object.
2. Follow an analogy photo with a diagram that carries the technical point.
3. Say in the caption what the photo is and its date when known.
4. Say what it is not, for example "analogy, not a measured robot run".
5. Credit the creator with a link to the source page, and name the licence.
6. Say if the image was resized or cropped.
7. Use public domain, CC0 or CC BY images. The modules use all three, mostly from Wikimedia Commons and NASA.
8. Store the files locally, and list every one in `photos/credits.html`.
9. Write alt text for every image.
10. Never present a generated picture or a stock photo as competition evidence.

## Calculators and simulators

Place each one right after the idea it tests, about one for each big idea. Module 1.2 has six. Give each this anatomy:

1. One line above it that sets a task: "Change the position and speed. Can the robot keep Lv3?"
2. Sliders that show value and unit, so input cannot be invalid. If a typed field is needed, show a plain error, never a stale or NaN result.
3. Large result tiles coloured by grade, and a verdict in words: "Accepted at intermediate grade".
4. The parts of the answer in view: each measurement's grade, then the lowest.
5. A button that applies the fix or returns to the good case: "Apply the team's safety limits".
6. One caption line stating the model's assumptions.

Build each as a single offline HTML file with no external scripts. Support dark mode, keyboard focus and narrow screens. Embed it in an iframe that resizes to its content.

Labs reveal one solution at a time, with a one-line reason, so the reader answers first. The quiz offers choices to click.

Test each one: presets, invalid input, and results checked against a second implementation. The packaged tests used a simulated page, not a real browser. I opened 3 calculators at 360 px and 760 px: no script errors and no sideways scrolling.

## Accuracy, packaging and checks

### Accuracy

1. Recompute every number, and check each formula only inside its valid range.
2. Fix source errors openly, once, where they matter: "A small correction: 20.3° is Lv1, not Lv2." List each one in the README.
3. Separate four things: what the model predicts, what the notes report, what was measured, and what is a policy choice.
4. Keep the original notes byte for byte in `reference/`.

### Package layout, with `N.m` as the module number

| Path | Holds |
|---|---|
| `docs/source/part-NN-name/module-N.m.md` | The lesson |
| `docs/source/_static/images/module-N.m/` | SVGs, and any photos with credits |
| `docs/source/_static/interactive/module-N.m/` | Calculators, labs and quiz |
| `docs/source/_static/visuals/module-N.m/` | Reusable figure fragments |
| `docs/source/_static/module-N.m.css` | Styling for this module only, light and dark |
| `reference/` | Original notes, teaching master, placement list |
| `tools/` | Builders and validators |
| `README.md`, `AGENT_TASK.md`, `SHA256SUMS` | Notes, handoff and checksums |

Write the lesson with `[[VIS:name]]` and `[[WIDGET:name]]` placeholders. A script swaps in the HTML, and the validator confirms the text is otherwise unchanged.

Before delivery, run the validators, build Sphinx with warnings as errors, and view it on desktop and phone. The three READMEs say the Sphinx build and browser check were still to be done.

I built 1.2 in a minimal Sphinx project: no broken images or script errors. At 390 px wide, though, the page scrolls 36 px sideways because of a wide table. Check every page for that.

## Record: the Module 5.5 plan (already built)

Lesson 24 is much shorter than the earlier modules, so aim for about 16 sections, 25 SVGs, 3 photos and 6 calculators. This is a proposed outline.

| Sections | Simple question | Visual | Photo | Interactive |
|---|---|---|---|---|
| 1–2 | Must the robot reach the exact centre? | Centre target and 0.10 m zone | Int-Ball2 (reuse) | |
| 3–4 | How much time does 5 cm save? | Time–distance curve, two speed profiles | | Slack-to-seconds calculator |
| 5 | What if the brakes are inexact? | Parking margin, side view | Parked car (new, to source) | |
| 6–7 | Why not stop right at the edge? | Command + error inside the Lv3 circle | | Arrival-error simulator |
| 8–9 | How does the study fake a smaller course? | Legs shrinking before pricing | | Distance and angle shrinker |
| 10–11 | Should we aim for Lv2 or Lv1? | Grouped bars against the 300 s line | Stopwatch (reuse) | Strategy and score comparer |
| 12–13 | How does `__edge_target` fall back? | Flow chart: 100%, 50%, centre | | Step-through audit |
| 14 | What did run W4 show? | Reported distances against the limits | | |
| 15 | Can you work it yourself? | Small figure per lab | | 4 labs and a 10-question quiz |
| 16 | What comes next? | Turn-then-move against both at once | | |

This plan reused photos. The photo rules above no longer allow that.

## Record: problems found in Lesson 24

Several claims need fixing before they are turned into pictures, or the diagrams will teach them as fact. Timing figures below use the 5.1 refit model (0.010 m/s², 0.20 m/s).

| Lesson 24 says | Problem | Fix |
|---|---|---|
| The last 5 cm of a 20 cm move take longer than the first 5 cm | It is the reverse: 1.20 s saved, against 4.47 s for a 5 cm move from rest | Say each extra centimetre costs less on longer moves |
| Overshooting leaves the rear bumper outside the garage | Overshooting goes deeper in | Say the car stops short |
| Hard Lv1 median is 298 s, yet only 6 of 30 courses fit | A median under 300 s means at least half finish under 300 s | Define "fits". With pad 1.03 and reserve 6 s, the raw limit is 285.4 s |
| The fallback protects against a 4 cm offset leaving the zone | As described, offsets are at most 4 cm and 4°, inside the 5 cm and 4.5° audit | Check the real `scorer.evaluate`; the fallback may never trigger |
| Edge targeting saved about 8 s in W4 | The study's Lv3 figures use 5 cm and 6°; the code uses 4 cm and 4° | Re-run the study with 4 cm and 4°, or call 8 s an estimate |
| Lv1 and Lv2 are a trap because Lv3 points are lost | No points per level are given | Add the point table and compare total scores |

The code excerpt also uses `away_from_target` without defining it. `early / turn` divides by zero when no turn is needed. Check both against `user_template.py`, which was not supplied.

The Lv3 position margin does hold on the stated figures: 0.05 m plus 0.024 m error is 0.074 m, under 0.10 m. The angle margin also holds: 4.5° plus 3.5° is 8°, under 10°.

---

# Part B — Pedagogical & Content Rule Book (Rules 1–18)

**Purpose:** Turn a dense technical article into a teaching version without losing the physics.

**Governing one-line rule:**

> **Simplify the explanation, not the physics.**

When in doubt, ask: does this change make the reader understand the math better, or does it just make the math disappear? If the second, keep the math and find a better analogy.

*Note: Rule 13 is intentionally omitted from this edition. Original numbering is retained for traceability.*

### Rule 1 — Preserve every number, formula, and unit

Never simplify by deleting physics. Every constant (`MASS = 3.216`, `FMAX = 0.06`, `INERTIA = diag(...)`), every equation ($F=ma$, $d=v^2/(2a)$, $\alpha=\tau/I$, $t=2\sqrt{\theta/\alpha}$), and every derived value (`0.181 N`, `0.0563 m/s²`, `1.415 m`, `21 s`) must survive. The simplification is around the math, not a replacement for it.

- **Good:** keep $d_{\text{stop}} = v^2/(2a)$ and add "doubling speed quadruples braking distance."
- **Bad:** replace the formula with "the robot needs a lot of space to stop."

### Rule 2 — Start with learning objectives and prerequisites

Open the lesson with a table:

| Field | Content |
|---|---|
| Track | Master |
| Prerequisites | Modules 1.1–1.3 |
| Estimated time | 75–90 minutes |
| Files touched | `fans.py`, `ib2sim.py`, `fanctl.py`, `station.py` |

Then a numbered list: "By the end of this module you will be able to…" Each objective must map to a computation or a lab the student will actually do.

Why: the reader must know what "done" looks like before they start, and must know which files/constants they will touch.

### Rule 3 — Use Step structure, not topic structure

Replace numbered topics ("1. Understanding Int-Ball2", "2. What is microgravity") with Step 0 → Step N where each step is a cognitive move, not a fact.

- **Good:**
  - Step 0 — Answer the previous module's teaser
  - Step 1 — Plain English: what the robot actually is
  - Step 2 — Analogy
  - Step 3 — The physics, slowly
  - Step 4 — Numeric examples: feel the robot
  - Step 5 — The code: where the hardware lives
  - Step 6 — Case study
  - Step 7 — Labs and checkpoint
- **Bad:** 26 flat sections with no progression.

### Rule 4 — Answer the previous teaser in Step 0

Every module must open by explicitly answering the teaser left by the previous module. This creates a chain across the course and stops students from skipping.

Format:

> "The same eight fans, each 0.06 N, give a strongest push of 0.181 N and a weakest of 0.071 N — a 2.5× difference depending only on which way the robot faces. How can a sphere have a 'strong side'?"

Because the ball is round, but its muscles are not arranged evenly. …

### Rule 5 — Explain the Why, then the What, then the How

For each concept, use this three-beat order:

1. **Why it matters** — "stopping is the hard problem."
2. **What the fact is** — "microgravity removes weight but not mass."
3. **How to compute it** — $a = F/m = 0.181/3.216 = 0.0563\text{ m/s}^2$.

Never lead with the formula. Never lead with the code. Lead with the question.

- **Bad opening:** "The inertia tensor is `diag(0.0136245, 0.0139967, 0.0130568)`."
- **Good opening:** "How hard is the ball to spin? The answer is three numbers, one per axis…" → then the tensor.

### Rule 6 — One physical analogy per abstract concept

Every abstract idea gets exactly one concrete analogy, chosen from everyday life. Do not stack three analogies; pick the clearest one and reuse it.

| Concept | Use this analogy |
|---|---|
| Microgravity stopping | Shopping cart on Earth vs air-hockey puck on perfect ice |
| Braking distance | Highway exit ramp: you must slow long before the corner |
| Anisotropic thrust | Swimmer: strong forward stroke, weak sideways stroke |
| Torque | Door handle far from the hinge |
| Moment of inertia | Office chair (mass far from axis) vs bicycle wheel (mass near axis) |
| Delayed + biased sensing | GPS that shows where you were a moment ago, with a fixed offset |
| Mass still present in microgravity | A 3-litre water bottle that floats but still resists being pushed |

The analogy must be numerically consistent with the physics it illustrates. If the analogy is air-hockey, do not then talk about friction stopping the robot.

### Rule 7 — Translate every number to human scale

After a numeric result, immediately give a human-scale comparison. This is mandatory for the "feel" numbers.

| Number | Human-scale line |
|---|---|
| 0.06 N per fan | "the weight of 6 grams — six 1-yen coins" |
| 0.48 N installed | "the weight of ~49 g — a small egg" |
| 0.181 N best push | "the weight of ~18 g — three US nickels" |
| 0.0563 m/s² | "0 → walking pace (1.4 m/s) in 25 s; 0 → 100 km/h in 8.2 min" |
| 0.25 m/s cruise | "~6× slower than a walk" |
| 1.41 m weakest braking from cruise | "a big step's worth of slide" |
| 3.216 kg | "a 3-litre bottle of water, plus a bit" |
| 20 cm diameter | "a cantaloupe melon" |

Rule of thumb: if a number would not feel different from "a lot" or "a little" to a student, add a comparison.

### Rule 8 — Derive every headline number, do not assert it

Any number the lesson relies on must be derivable from the inputs in the lesson itself. Show the arithmetic.

- **Good:**
  $$F_x = 4 \times 0.06 \times 0.754 = 0.181\text{ N}$$
- **Bad:** "The maximum nose thrust is 0.181 N."

And if a number is asserted, say so explicitly and point to its derivation:

> "`N_SAT = 4` — we will derive the consequence of this rule in Module 2.5."

### Rule 9 — Use tables for any 3+ way comparison

Any comparison of three or more items must be a table, not prose. Each table has a header that names the quantity and a unit.

- **Good:**

| Direction | Max force | $a = F/m$ | Time to 0.25 m/s | Braking distance |
|---|---|---|---|---|
| ±x | 0.181 N | 0.0563 m/s² | 4.44 s | 0.555 m |
| ±y | 0.0996 N | 0.0310 m/s² | 8.07 s | 1.009 m |
| ±z | 0.1222 N | 0.0379 m/s² | 6.59 s | 0.824 m |
| Weakest | 0.071 N | 0.0221 m/s² | 11.3 s | 1.41 m |

- **Bad:** "In the x direction it's about 4.44 s, in y about 8.07 s, in z about 6.59 s, and weakest about 11.3 s."

### Rule 10 — Call out the two or three numbers that matter, then move on

After a table, name the numbers the reader must remember and explain the asymmetry.

- **Good pattern:** "Read the last column twice: it is both 'how far to get up to speed' and 'how far to stop from that speed.' In the weakest direction, going from cruise to rest costs 1.4 metres — a large fraction of the 7 m corridor. That single number explains why pulses are expensive and why the goal's 11 cm clearance is dangerous."
- **Bad:** repeat every number in prose after the table.

### Rule 11 — Every lesson ends with a real case study

The lesson must include at least one real incident from the project (a competition failure, a logged anomaly, a W-number case). Use this structure:

1. **Symptom** — what the log shows ("the Very hard goal leg ran 21 s over plan").
2. **Arithmetic** — plug the observed numbers into the lesson's formula.
3. **Resolution** — is this a code bug, a tuning issue, or a physics limit?
4. **Lesson** — the one-sentence takeaway.

- **Good:** "Nothing in the code was wrong. The controller commanded full braking; physics simply charges 8.5 s and 0.7 m for that stop. The team tested 'faster recovery' ideas (S7) and rejected them: the excursion is braking physics, not a tuning error."
- **Bad:** "In W11 the robot lost 21 seconds because of a disturbance." (No arithmetic, no lesson.)

### Rule 12 — Labs must be solvable and their answers must be shown

Every lab has the same structure:

1. Numbered sub-tasks ("Compute nose max accel: 0.181/3.216.")
2. What to verify ("Verify 0.0563.")
3. A short explanation sentence the student must produce.
4. Solutions section at the end of the module, with the exact answer to each sub-task.

The solutions must be short — one or two lines per task. Long prose solutions defeat the purpose.

### Rule 14 — Preserve the "misconception → correction" pattern

When the source article corrects a common misunderstanding, keep the correction explicit and bold the corrected statement.

- **Good:** "**Microgravity does not remove mass or inertia.** A 3.2 kg ball still resists being pushed and still resists being stopped. What disappears is the weight that, on Earth, quietly pins things to the floor and lets friction stop them for free."
- **Bad:** just state the correct fact without naming the misconception.

### Rule 15 — Code blocks appear only when the code is the point

Code should appear in the lesson when:

- A constant is being introduced (`FMAX = 0.06`, `N_SAT = 4`, `CG = [...]`).
- A function's contract is being explained (`force_cap(u_body)`).
- A lab requires the student to run code (the `fans.allocate` sweep).

Code should not appear as an illustration of a concept the student has not been given yet. If the source article quotes `ib2sim.step`, the simplified version must introduce $F = ma$ and $\tau = I\alpha$ first, then show the code line as "this is how the model implements that equation."

### Rule 16 — Close with a glossary, a teaser, and a "next" prompt

Every module ends with three blocks in this order:

1. **Running glossary** — append to the course glossary, one plain-English line per new term.
2. **What's next** — one-paragraph teaser for the next module, ending with a specific question the reader cannot answer yet.
3. **The call to action** — "When you've done Labs A–D and the quiz, say 'next' and we begin Module 2.2." *(In Sphinx, adapt this to a next-module bridge/link while keeping the teaser question.)*

The teaser must be answerable by the next module, and must be unanswerable by this one. That is the contract.

### Rule 17 — Keep the conversational voice

The simplified version may use:

- Second person ("you will be able to…").
- Contractions ("it's", "we'll").
- Short imperative asides ("Read the last column twice.", "Keep that inequality in mind.").
- Occasional rhetorical questions as section openers ("So where did those 21 seconds go?").

It may not:

- Use jargon without a plain-English definition in the same paragraph.
- Use a formula without a sentence explaining what it means.
- Use an acronym (`ISS`, `CG`, `PD`, `ETA_F`, `N_SAT`) without expanding it the first time it appears in the module.

### Rule 18 — Never let the simple version be less true

This is the tie-breaker rule. If any simplification would make a statement false, add the nuance back.

- **Bad simplification:** "The robot uses 4 of its 8 fans, so half the fans are wasted."
- **Good simplification:** "A pure +x command loads exactly four fans at full; the other four are commanded to zero. This is a geometric fact (only four fans have a positive x-component of the right sign) reinforced by `N_SAT = 4`. It does not mean the other four are broken — a +y command would load a different four."

The simple version is allowed to be shorter, warmer, and slower, but never less correct.

## The one-line rule

> **Simplify the explanation, not the physics.**

Every rule above is a consequence of that sentence. When in doubt, ask: does this change make the reader understand the math better, or does it just make the math disappear? If the second, keep the math and find a better analogy.
