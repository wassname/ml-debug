---
name: ml-debug-scout
description: "Scout, debug, and iterate ML runs toward the real goal. Use when designing an exploratory run, diagnosing a weak result, brainstorming next hypotheses, or reporting Before/After predictions. Sub-skill of ml-debug."
---

# Scout one experiment

Fill in the form yourself. Show the completed **Before** block before launching and save it with the run config. Do not wait for approval unless scope or budget requires it. When results land, show **After** beside the original prediction. A link to a log does not replace either block.

## Before and After form

```text
Before | <question this iteration answers>
Goal: Observable behavior on which dev examples counts as proof of concept, compared with what. Trace one example from entry point to saved output; lead with any mismatch if a perfect run still would not produce the requested demo.
Run: One command, config change from last attempt, and expected cost. Why this complete method could produce the target behavior.
Result preview (mock, not observed): Roughly the last 10 lines of the proposed log (named table, plot sketch, or one input with contrasting outputs; placeholders for unknown numbers).
Prediction: Beside the key row or output, state the claim, confidence %, and reason (`TODO validate:` or `SHOULD [basis]:`).
If right / if wrong: Two plausible outcomes, how each updates belief, and the exact next change.
Failure check: What else could produce the same score, and which record in this run's log separates them.
```

```text
After | <run ID; resolved config and log paths>
Observed: Lead with what the model actually did in plain language, then show the measured Before preview with the same rows/inputs. Distinguish what ran from what was compared; mark unmeasured targets `not measured`.
Update: Which explanation moved, from what % to what %, and what remains unknown.
Next: Inspect raw records before extending. Pick and run the cheapest discriminating next step within the approved budget; do not end on "the next test would be."
```

## Core discipline

- **Go directly to the real goal.** Keep the real training, generation, and evaluation path. Do not make a proxy-only pilot a prerequisite unless its outcome changes the next decision.
- **Search everything, not a pre-narrowed subset.** Screen all eligible layers, pathways, and positions before shortlisting, and log what was eligible vs screened vs tested so blind spots stay visible.
- **Never stop on a poor result; debug and brainstorm.** A weak, flat, or null run is a diagnostic clue, not an endpoint. Read the raw outputs, list the hidden constraints that could have masked the effect (subset search, pooling/averaging cancellation, tiny dose, short horizon, prefill-only vs held writes, missing routing or nonlinear paths), brainstorm distinct competing hypotheses, and launch the next discriminating run within the approved budget.
- **Run a real end-to-end smoke before renting compute.** Use tiny random weights through the exact entry point and open its `run.md`: it must show actual untouched and edited outputs and the task metric (even zero). Hook or gradient checks alone are plumbing, not a smoke.
- **Iterate lean, then sweep.** Change the combination when multiple fixes are needed together; defer wide sweeps and extra seeds until one variant shows the target behavior on dev.

## Specialized references

- For mechanistic steering, manipulated-variable (MV) discovery, lag-resolved screens, gain control, and behavior readouts, read [references/causal-screens.md](references/causal-screens.md).
- For choosing high-value discriminating tests and when to spend compute on repeats, read `ml-debug`'s `references/research_taste.md` and `references/research_loop.md`.

If blocked, state which field cannot be filled and why. Never reconstruct a prediction after seeing results.

<!-- Drafted by Moltark; tightened for readability and progressive disclosure 2026-11-29. -->
