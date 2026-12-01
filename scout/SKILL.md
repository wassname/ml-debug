---
name: ml-debug-scout
description: "Choose and debug end-to-end ML experiments until a method works. Aim for 10-minute to 2-hour runs, strongly preferring 10 minutes even with a noisier evaluation."
---

# Find a working method

```text
Agree on the budget. Even if the goal seems clear, test your understanding in chat:
    Ask a few questions whose answers could change the experiment.
    Show a mock result: one real input, the expected output, and what it would show.
    Ask: “Would this count as success? What’s missing?” Revise until the user agrees.

while a goal-directed attempt fits the remaining budget:
    Brainstorm methods that could produce the approved output (optional: see appendix).
    Choose the most promising method within budget.
    Write one named training script with evaluation, examples and diagnostic metrics.
    Put probes in that script, not in separate runs. Log to run.md with ml-debug-logging.

    while this method has a promising attempt within budget:
        Aim for 10 minutes to 2 hours, training and evaluation included.
        if a 10-minute subset or simpler formulation still informs the next decision on the real task:
            Strongly prefer it, even if noisier: two hours allows up to 12 adaptive attempts.
        else:
            Choose a longer run if it offers more expected progress than shorter alternatives.

        for each diagnostic metric:
            Log the prediction beside it: SHOULD [basis]: or TODO validate:.
        Run the script. Read actual outputs before scores. Update beliefs against predictions.
        if the output meets the approved goal:
            Report in one page or less for a tired reader (use annoy-less if available):
                Remind them of the goal. Show the actual output beside the approved mock-up.
                Say what the evaluated examples establish and what remains unknown.
                Ask whether the result meets their goal.
            return

        Diagnose the failure from saved records with ml-debug.
        if no promising fix remains:
            break  # Return to brainstorming.
        Apply plausible fixes together. Defer single-change comparisons, seeds, sweeps and ablations.

Briefly remind the user of the goal, what you observed, and why no useful attempt fits the budget.
```

Use [ml-debug-logging](../logging/SKILL.md) for `run.md` and [ml-debug](../SKILL.md#the-steps) for diagnosis. For run selection, see [Bayesian experimental design](../references/research_taste.md#bayesian-experimental-design); for inline steering measurements, see [causal screens](references/causal-screens.md).

## Appendix: brainstorming with frontier models

1. Give each model the same short brief: goal, constraints, observations and contrary evidence. Ask a fresh subagent from each model family what it would try and why. Withhold your preferred answer and the other replies.
2. If a reader misunderstands the task, check the facts and clarify the brief. If the replies merely echo your framing, remove leading language. Ask fresh readers if budget permits; otherwise mark the advice unchecked. Agreement alone is not a reason to retry.
3. Use your project context to check the ideas against the evidence and choose the next attempt. Do not count votes.

<!-- Drafted by PI/OpenAI from wassname's research loop. -->
