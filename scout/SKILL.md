---
name: ml-debug-scout
description: "Choose and debug end-to-end ML experiments until a method works. Aim for 10-minute to 2-hour runs, strongly preferring 10 minutes even with a noisier evaluation."
---

# Find a working method

1. Agree on the goal and budget in chat. Show one input, its current output, and a mock-up of the desired output. Ask the user to approve the mock-up.
2. Brainstorm methods that could produce the approved output. If the user's private `/oracle` skill is available, use it when a second model's assessment would help. Choose the most promising attempt within budget.
3. Write one named training script that trains and evaluates the method. Reuse shared code as needed. Put examples, probes, controls and diagnostic metrics in the script; do not launch separate checks. Use [ml-debug-logging](../logging/SKILL.md) to write `run.md`.
4. Aim for 10 minutes to 2 hours, including evaluation. Strongly prefer 10 minutes: use partial data or a simpler formulation if the noisier result can still guide the next attempt on the real task. Two hours buys up to 12 ten-minute iterations, each informed by the last. Choose a longer run only if you expect it to advance the goal more than those shorter attempts. If no useful attempt fits the remaining budget, go to step 8.
5. Before launch, record what you expect if the method works or fails. Put `SHOULD [basis]:` or `TODO validate:` beside the corresponding metric. Run the script. Read actual outputs before scores and update your belief against those predictions.
6. If the output meets the approved goal, go to step 7. Otherwise use [ml-debug](../SKILL.md#the-steps) to trace the failure through the saved records. If no promising fix remains, go back to step 2. Otherwise fix plausible causes together and go back to step 4. Defer single-change comparisons, extra seeds, sweeps and ablations until a method works.
7. Using `annoy-less`, show the actual output beside the mock-up, state which examples were evaluated, and check with the user. Stop.
8. Report what you observed, what remains unknown, and why the remaining budget is insufficient. Stop.

For [Bayesian run selection](../references/research_taste.md#bayesian-experimental-design) or [inline steering measurements](references/causal-screens.md), see the linked references.

<!-- Drafted by PI/OpenAI from wassname's research loop. -->
