---
name: ml-debug-scout
description: "Scout, debug, and iterate ML runs toward the real goal. Use when designing an exploratory run, diagnosing a weak result, brainstorming next hypotheses, or reporting Before/After predictions. Sub-skill of ml-debug."
---

# Scout one experiment

> A "theory" also allows you to assign "information value" to different experiments: "what will this experiment teach me?" -- [frmsaul, *The Expensive-Loop Problem*](https://www.lesswrong.com/posts/2mStxuNDMdaWdyHu6/the-expensive-loop-problem)

> Most of your probability mass should normally be on "something I haven't thought of yet" ... prioritise by information gain per unit time. -- Neel Nanda (see [research_taste.md](../references/research_taste.md))

## First: do the Before / After exercise and show the user

Show the completed **Before** block before launching and save it with the run config. Do not wait for approval unless scope or budget requires it. When results arrive, show **After** beside the original prediction. A link to a log does not replace either block.

```text
Before | <question this iteration answers>
Goal: Observable behavior on which dev examples counts as proof of concept, compared with what. Trace one example from entry point to saved output; every run must have a real path to the full goal plus stage metrics to debug a miss. Lead with any mismatch if a perfect run still would not produce the requested demo.
Search scope: What full eligible space is screened (all layers, pathways, positions, controls) vs what is intentionally excluded and why. Do not pre-narrow to a tiny subset.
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
Debug / Brainstorm (required when weak, flat, or surprising): List 2-3 hidden assumptions or constraints that could have masked the real effect (narrow search subset, pooling/averaging cancellation, tiny dose, short horizon, prefill-only vs held writes, missing routing/nonlinear path) and the cheapest check that separates them.
Next: Execute the cheapest discriminating next run within the approved budget; do not end on "the next test would be."
```

## Core discipline

- **Every run must have a chance to reach the goal.** Keep the real training, generation, and evaluation path in one entry point, and log stage-by-stage metrics so a miss reveals the first failing link to debug and steer. Do not make a proxy-only pilot a prerequisite unless its outcome changes the next decision; test broad transfers before pruning and look for early "signs of life" on the real task before paying for sweeps or extra seeds (Alex Irpan, quoted in [research_taste.md](../references/research_taste.md#prioritisation-and-speed)).
- **Search everything, not a pre-narrowed subset.** Screen all eligible layers, pathways, and positions before shortlisting, and log eligible vs screened vs tested so blind spots stay visible.
- **Keep going diligently until the goal works or the human stops you.** You may run tests that try to disprove the goal, but without a hard, definitive proof that it cannot exist, treat any weak run, null check, or brittle gate as a debugging clue, never a stop signal. Read the raw outputs, test competing explanations against saved records first, and launch the next discriminating experiment inside the approved budget.
- **Run a real end-to-end smoke before renting compute.** Use tiny random weights through the exact entry point and open its `run.md`: it must show actual untouched and edited outputs and the task metric (even zero). Hook or gradient checks alone are plumbing, not a smoke.
- **Iterate lean, then confirm.** Change the combination when several fixes are needed together; defer sweeps, extra seeds, and ablations until one variant shows the target behavior on dev.

## Specialized references

- For mechanistic steering, manipulated-variable (MV) discovery, lag-resolved screens, gain control, and behavior readouts, read [references/causal-screens.md](references/causal-screens.md).
- For Bayesian experimental design, Wason 2-4-6 negative testing, and when to repeat runs, read [../references/research_taste.md](../references/research_taste.md) and [../references/research_loop.md](../references/research_loop.md).
- For clear user-facing summaries, use the `annoy-less` skill.

If blocked, state which field cannot be filled and why. Never reconstruct a prediction after seeing results.

<!-- Drafted by Moltark; tightened into an exercise-first, expert-grounded runbook 2026-11-29. -->
