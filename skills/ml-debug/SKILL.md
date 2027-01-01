---
name: ml-debug
description: "Empirical ML debugging: read raw data, controls, and your own code before theorizing, follow clues and surprises, visibly update and simplify your mental model, and reconsider what the evidence means for the real goal. Routes setup, logging, evals, scout, run spot-checks, journal, RL, PINN, and LLM R&D references."
---

# ML debug: look at the data, follow the clues, simplify your model

Good debugging feels like lab science, not compliance paperwork. Read the raw outputs and your own code yourself, spot-check what actually happened before telling a story about it, pull on the strangest clue, and visibly update and simplify your mental model against the real goal.

*(If your task is repo setup, `run.md` logging, eval/judge design, autonomous scouting, a quick run spot-check, or journaling rather than working through a run/result, jump to [Other situations and sub-skills](#other-situations-and-sub-skills) below.)*

Two habits keep you honest:
- **Look before you theorize:** Once you latch onto one plausible bug (or one nice headline number), it is easy to stop reading and explain away everything that doesn't fit. Lay out what you actually saw first, then reason about it.
- **Stay concrete:** Define any metric before its first number (what is measured, over what denominator). Compute exact diffs and numbers in Python instead of eyeballing them, and quote raw text verbatim. Keep your notes dense and readable — no raw log dumps, no byte-count manifests, and no repeating observations in the discussion.

## Look first: what actually happened (before telling a story)

Read the run outputs and the script that produced them yourself, and put the concrete observations down **before** offering an explanation:

- **Read the whole run, not just the tail:** Scan the main log/report from start to finish and pull out any `WARNING`, `ERROR`, failed `SHOULD`, `FIXME`, or `NaN`/`inf` lines.
- **Read the full table and controls:** Look at every row and column — baselines, unsteered/random/zero floors, ceilings, and side metrics (KL, coherence, breakage, flips, NLL). Call out any control or side metric that clashes with the headline, or say plainly that all rows and controls agree.
- **Check step-0 and exact diffs in Python:** When comparing conditions or runs, measure whether raw outputs, trajectories, and step-0 / token-0 / init state actually moved as expected (norm, loss, KL, first token, weight delta). Never guess whether a flag took effect without checking step-0.
- **Spot-check real raw examples (as the model saw them):** Quote three unedited examples directly from the raw records — a strong win, a failure/weird case, and a random or baseline draw (saying how you picked it). For each, ask plainly: *does this satisfy the real goal, or how does it break it?* Do not invent flaws on an output that already works.
- **Read your own code against your mental model:** Open the training, evaluation, and metric paths that produced this run (not only logs). Check whether the code actually computes what your idea says — join/dict keys, masking, train-vs-eval parity (such as thinking mode or chat template), target alignment, and degenerate baselines (like copy-last). Matching a summary table's arithmetic never proves the code behind it is right.
- **Name the clues and clashes:** List anything that surprises you or contradicts another stage (metric says pass while text is broken; Stage 1 fires while Stage 3 shows zero change; script computes A while your hypothesis assumes B). **If the code, controls, metrics, and raw samples all agree, say so plainly** — do not manufacture fake contradictions out of normal noise.

## Think it through: follow the clues and update your mental model

Once the observations are on the table, think like a scientist talking to a labmate:

1. **What this run actually shows:** Answer directly — what is solid, what is broken, what is still unknown, and which files/runs are affected. **When controls, code, and raw samples confirm a win, approve it and move forward** without burying it under defensive caveats.
2. **Follow the clues & weigh competing explanations:** For each real clash or surprise, trace the concrete mechanism that makes both observed facts true at once (never wave away a contradiction as "weak effect" or "noise"). Compare 2 to 3 distinct explanations with credences summing to 100% — including a real effect when supported, a bug in your own code or metric, and an `Unknown` share — noting concrete evidence *For* and *Against* each.
3. **Visibly update and simplify your mental model:** State out loud:
   - *Before:* what you expected and why.
   - *Clue / update:* what surprised you and how your belief moved.
   - *Simpler model now:* can one cleaner mechanism explain more of the data, or can you delete a hack, extra loss term, or wrong premise?
   - *For the real goal:* what does this change about the path toward what the user actually wants?
4. **Next move:** Either the smallest targeted fix + a fail-fast assertion that would catch a recurrence (with the behavior you expect on rerun), or the single next experiment/scaling step that most reduces uncertainty.

Close with a 2–4 line `cowsay -f cat` outside-view punchline poking at the sharpest remaining assumption or blind spot.

```text
 _________________________________________
/ We checked every decimal in the table,  \
| while the training loop was overwriting |
\ prompt A with prompt B the whole time.  /
 -----------------------------------------
        \  /\_/\
         \( o.o )
           > ^ <
```

---

## Other situations and sub-skills

- **Before queueing a run (`PREDICT`):** Record in `run.md` and the job label (`why: ...; resolve: ...`): target behavior, proxy metric, falsifier (how the opposite result stays visible), planted positive control, inline check that new weights/changes actually took effect, and prior credence `%`. For open-ended exploration, use [ml-debug-scout](../ml-debug-scout/SKILL.md); for confirmed comparisons, see [sweeps.md](references/research/sweeps.md).
- **Stuck after 2 runs (`REFERENCE + BISECT`):** Diff feature-by-feature against a working reference implementation (`nanochat`, `OLMo-core`, `verl`, `open-instruct`, `Axolotl`, `Unsloth`, `Tinker`, `Megatron-LM`, `CleanRL`, `Atropos`), then bisect numerically on identical batch and weights: `(1) tokens/mask -> (2) logits -> (3) loss -> (4) grads -> (5) 1-step weights`. Only after reading your own code and bisecting, ask a fresh subagent from another model family for an unprimed second opinion (`FRESH EYES`, without your conclusion) and quote its sharpest observations verbatim.
- **Lab habits:** Keep metrics and short stage demos inline in the one training script (no throwaway probe scripts); put run-specific BLUF metrics, `⚠️` anomalies, the governing skill/rule, and an explicit `"read full log and show user verbatim quotes"` directive in the first 10 and last 10–20 lines of each stage log ([ml-debug-logging](../ml-debug-logging/SKILL.md)) so rules stay in context; stop hyperparameter tuning when an anomaly appears until you understand it; a broken implementation never proves an idea fails; in an overnight loop, keep going autonomously.

| Task | Skill or reference |
|---|---|
| Set up a research repo & smoke test | [ml-debug-setup](../ml-debug-setup/SKILL.md) |
| Write or change `run.md` logging & tables | [ml-debug-logging](../ml-debug-logging/SKILL.md) |
| Design or debug LLM evals & judges (`%` vs bool) | [ml-debug-eval](../ml-debug-eval/SKILL.md) ([llm_judges.md](references/judges/llm_judges.md)) |
| Creative exploratory scout loop | [ml-debug-scout](../ml-debug-scout/SKILL.md) |
| Spot-check a finished run's data and code / log to journal | [ml-debug-audit](../ml-debug-audit/SKILL.md) / [ml-debug-journal](../ml-debug-journal/SKILL.md) |
| RL or derivative/PINN losses | [ml-debug-rl](../ml-debug-rl/SKILL.md) / [ml-debug-pinn](../ml-debug-pinn/SKILL.md) |
| LLM pre/mid/post-training, RLVR, distillation & configs | [transformers.md](references/debugging/transformers.md): [pre-training](references/debugging/llm_pretraining.md), [mid-training](references/debugging/llm_midtraining.md), [post-training/RLVR](references/debugging/llm_posttraining_rl.md), [distillation](references/debugging/llm_distillation.md) |
| Post-training model surgery: grafts, merges, Frankenmerges, abliteration, MoE pruning, 2-bit weights | [What moved, and did it help?](references/debugging/llm_model_surgery.md) — community releases, measured trade-offs and controls |
| Domain concept cards (mechanisms, misconceptions & evidence) | `concepts-steering` (pathways, J-lens, virtual KV, calibration), `concepts-character-training` (grafting, base readout, value dilution), `concepts-gradient-routing` (SGTM, localization), `concepts-world-models` (frozen-LLM Dreamer & Sobolev), `concepts-eval-design` (selectivity, eval awareness, rubric vs eval gym) |
| Playbook, diagnostics, static analysis, causal screens | [playbook.md](references/playbook.md), [diagnostics.md](references/debugging/diagnostics.md), [static_analysis.md](references/debugging/static_analysis.md), [causal_screens.md](references/debugging/causal_screens.md) |
