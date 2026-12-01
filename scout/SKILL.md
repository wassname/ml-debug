---
name: ml-debug-scout
description: "Choose the next ML run before a working baseline exists. Agree on a result mock-up, then iterate on the most promising end-to-end attempt within budget. Prefer ten-minute train-and-eval cycles when their outcomes would change the next decision."
---

# Find a working method

## First: show the user what success would look like

In chat, work through one real input together. Show a **mock result, not a measurement**: the input, what the model does now, what the user wants it to do instead, and what evidence would tell the difference. Agree on scope and budget. Get approval for this mock-up before running; reuse an already approved one. Approval is for the goal, not for each iteration.

## Choose the next attempt

Brainstorm complete methods that could produce the approved result. Consider changes to the formulation, data, model and training together; consult an oracle if another perspective would help. Reject a candidate if even its best possible output would only diagnose something. Put that diagnostic inside a candidate that could succeed.

**Try to get a useful result in ten minutes, training and evaluation included.** Use partial training data, a small representative evaluation or a more tractable formulation that still requires the target behavior. Compare what you would expect to observe if the method works with what you would expect if it doesn't. A noisy difference can change the next decision; if both predict the same output, shortening the run has bought nothing. Choose the attempt with the best prospect of reaching the goal within budget, including what you could try next after seeing its result. An hour costs up to six ten-minute opportunities to update and adapt. Spend it only when it beats that sequence.

Save and show this **Before** block before launch:

```text
Target: <approved input → desired output; subset and what it cannot establish>
Attempt: <named training script and command; changes together; why these could work>
Budget: <time to evaluated output; if longer than ten minutes, why shorter attempts lose>
Prediction: <current belief and basis; observations that would raise or lower it; next action for each>
Failure check: <shortcut or bug that could mimic the result; record that will reveal it>
```

## Implement, run, diagnose, repeat

1. Give the method one named training script; import shared code where useful. That script trains, generates and evaluates on the real task. Use [ml-debug-logging](../logging/SKILL.md) to write `run.md`: actual examples, stage metrics, and `SHOULD [basis]:` or `TODO validate:` beside each measurement. Put probes, controls and timing **inside the run**, not in a separate quick check, pilot or side experiment.
2. Run it. Read examples before scores. Use [ml-debug](../SKILL.md#the-steps) to trace an unexpected result from input through training to evaluation. Compare predictions with saved records and update your belief. Look for a bug in the evaluation as well as in the method.
3. Fix plausible causes together and rerun. Don't ration changes one per run. If three changes work together, keep the working combination; you needn't know which helped yet. No extra seeds, sweeps or ablations before you have a working base.
4. If this method is exhausted, say which plausible fixes the evidence rules out and return to brainstorming, within budget. A flat score alone does not exhaust a method. If budget is exhausted, report the evidence rather than silently extending it.
5. When a method works, show the **After** beside the approved mock-up: actual input and output, comparison, evaluation size, and what remains unknown. A subset result is not a full-data claim. Use `annoy-less`: lead with what the model did, link `run.md`, and check with the user before spending time on confirmation or attribution.

For the reasoning behind run selection, see [Bayesian experimental design](../references/research_taste.md#bayesian-experimental-design). For choosing inline measurements in mechanistic steering, see [causal screens](references/causal-screens.md).

<!-- Drafted by PI/OpenAI from wassname's exploratory research loop. -->
