---
name: ml-debug-scout
description: "Choose and debug end-to-end ML experiments until a method works. Aim for 10-minute to 2-hour runs, strongly preferring 10 minutes even with a noisier evaluation."
---

# Find a working method

```text
Agree on the goal and budget in chat.
Get approval for a mock-up: one real input, current output, desired output.

while a goal-directed attempt fits the remaining budget:
    Brainstorm methods that could produce the approved output.
    if another perspective would help:
        Give frontier models a short brief: goal, constraints, observations, contrary evidence.
        Start each as a fresh subagent. Ask what it would try and why.
        Leave out your preferred answer and the other models' replies.
        while a reader misunderstands the task or the replies only echo the brief:
            Check the facts. Clarify missing context or remove leading language.
            If no budget remains for a fresh reader, mark the advice unchecked and break.
            Ask fresh readers. Seek useful ideas, not disagreement for its own sake.
        Weigh their ideas against the project evidence; do not count votes.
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

<!-- Drafted by PI/OpenAI from wassname's research loop. -->
