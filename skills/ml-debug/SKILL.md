---
name: ml-debug
description: "Predict and diagnose ML runs with a two-phase forensic evidence lock: fill a raw Evidence Ledger (inventory, full tables, exact arm diffs + step-0 state, 3 verbatim raw quotes, Paradox List) BEFORE any diagnosis, then resolve every paradox with competing causes and fail-loud guards. Routes setup, logging, evals, scout, audit, journal, RL, PINN, and LLM R&D references."
---

# ML Debug — Two-Phase Forensic Ledger

Rule 0: **Do NOT form or write any diagnosis, cause, or verdict until Phase 1 (Evidence Ledger) is complete.** Early theories cause premature closure: once you spot one plausible bug, you stop reading the rest of the files and rationalize away contradictions. *(If your task is repo setup, logging, eval design, queueing a new run, scouting, auditing, or journaling rather than diagnosing a run/artifact, jump to [Other Situations & Sub-Skills](#other-situations--sub-skills) below.)*

Every technical quantity you cite must be defined before its first number (what is measured, over what denominator/population). Never fabricate runs, seeds, or mental arithmetic — compute exact numbers with Python and paste verbatim quotes/stdout. Keep both phases concise and dense: do not dump raw multi-hundred-row files or repeat Phase 1 tables in Phase 2 (refer back to them by item number).

## Phase 1 — Blind Evidence Ledger (Facts Only; Zero Conclusions Allowed)

Inspect the ENTIRE target directory read-only and fill all 5 items of the ledger below in your reply **before** writing any explanation:

1. **INVENTORY (Full-Coverage Read):**
   - List every file in the directory with its line/byte count.
   - Read the **beginning, middle, AND end** of every main log/report (never just head + tail). Record exact line ranges read and any file left unread.
   - Quote every `WARNING`, `ERROR`, `SHOULD`, `TODO`, failed gate (`false`), or `NaN`/`inf` line found anywhere in the folder.

2. **COMPLETE TABLE AUDIT (No Cherry-Picked Rows or Columns):**
   - Inspect **every row AND every column** of the main results/comparison table(s) — including random/zero/passthrough/no-op/unsteered floors, upper ceilings, and secondary columns (KL, breakage, coherence, flips, NLL, auxiliary stats). Summarize compactly (key rows, extremes, and every baseline/control row; never omit a contradicting row or column).
   - Flag any column or baseline row that contradicts the headline row.

3. **EXACT ARM DIFF & STEP-0 / TOKEN-0 STATE:**
   - Whenever two or more arms/runs/conditions exist, run a quick Python check to measure **exact equality/difference** across arms on raw outputs, trajectories, and step-0 / token-0 / init values.
   - Explicitly record what **step-0 / token-0 / init** actually shows (norm, loss, KL, first token, weight delta). If two arms are identical or zero, record **which arm's expected behavior matches step-0** — never guess which flag failed without checking step-0!

4. **THREE VERBATIM RAW-RECORD QUOTES (`>=10` words each):**
   - Quote three exact, unedited raw records/outputs directly from the raw data files (NOT summaries):
     - **(a) Best / largest-gain example**,
     - **(b) Worst / broken / failure example**,
     - **(c) Random / baseline example** (state how chosen).
   - For each quote, write one line: `BREAKS GOAL HOW:` (how could this raw output still fail the true research goal even if the metric looks good?).

5. **PARADOX LIST (Every Cross-Stage Contradiction):**
   - List **every pair of facts** in the folder that seem to contradict each other (e.g., metric says pass while raw text is garbage; Stage 1 shows huge signal while Stage 3 shows zero diff; Table A says win while Table B says loss; prompt asks X while evaluator scores Y).
   - Do NOT stop after finding one bug or one warning — list **every** unresolved contradiction across all files and stages.

---

## Phase 2 — Verdict & Mechanism (Must Explain EVERY Paradox in Item 5)

Only after Phase 1 is complete, write your diagnosis (citing Phase 1 items rather than re-pasting tables):

1. **DIRECT VERDICT:** Answer the user's question directly (what is true, what is false, what is unproven, and what is the exact blast radius on prior or downstream results).
2. **PARADOX RESOLUTION (No Hand-Waving):** For **each** paradox in Item 5, state the concrete causal mechanism that makes **both** observed facts true at the same time. Never dismiss a contradiction as "weak effect" or "noise" when a zero/identity/collapse measurement contradicts it.
3. **COMPETING CAUSES (Credences summing to 100%):**
   - Give at least 2–3 genuinely distinct hypotheses (including your own code/pipeline bug, metric/eval confound, and an `Unknown` share).
   - Under each hypothesis, state **For:** (quoted evidence), **Against:** (what it fails to explain or what wasn't tested).
4. **MINIMAL FIX + FAIL-LOUD GUARD:**
   - State the smallest targeted fix (distinguishing what must be redone vs kept).
   - Write concrete inline assertions / unit checks that would have crashed loudly on this bug, and state the **exact numbers expected on rerun** if the fix works.

Close with a hand-drawn 2–4 line `cowsay -f cat` outside-view punchline calling out the core trap/misconception.

```text
 _________________________________________
/ They spent all night making the bot say \
| "I checked." Did anyone ask what the    |
\ customer needed it to check?            /
 -----------------------------------------
        \  /\_/\
         \( o.o )
           > ^ <
```

---

## Other Situations & Sub-Skills

- **Before queueing a run (`PREDICT`):** Record in `run.md` + job label (`why: ...; resolve: ...`): target behavior, proxy metric, falsifier (how the opposite result stays visible), planted positive control, inline novelty check (did new weights load/move/matter?), and prior belief `%`. For exploratory runs, follow [ml-debug-scout](../ml-debug-scout/SKILL.md); for confirmed comparisons, see [sweeps.md](references/research/sweeps.md).
- **Stuck after 2 consecutive runs (`REFERENCE + BISECT` & `FRESH EYES`):** Diff feature-by-feature against a working reference implementation (`nanochat`, `OLMo-core`, `verl`, `open-instruct`, `Axolotl`, `Unsloth`, `Tinker`, `Megatron-LM`, `CleanRL`, `Atropos`), then run 5-stage numerical bisection on identical batch + weights: `(1) tokens/mask -> (2) logits -> (3) loss -> (4) grads -> (5) 1-step weights`. Give a fresh subagent the entry point + log without your diagnosis (`FRESH EYES`) and quote its top bugs verbatim.
- **Rules:** Build metrics and short stage demos inline into the one training script (no throwaway side-car probes); an anomaly stops hyperparameter tuning until explained; a failed implementation does not prove the method fails; in an overnight loop, do not stop to ask whether to continue.

| Task | Skill or reference |
|---|---|
| Set up a research repo & smoke test | [ml-debug-setup](../ml-debug-setup/SKILL.md) |
| Write or change `run.md` logging & tables | [ml-debug-logging](../ml-debug-logging/SKILL.md) |
| Design or debug LLM evals & judges (`%` vs bool) | [ml-debug-eval](../ml-debug-eval/SKILL.md) ([llm_judges.md](references/judges/llm_judges.md)) |
| Exploratory scout loop | [ml-debug-scout](../ml-debug-scout/SKILL.md) |
| Verify a finished run's headline number / log to journal | [ml-debug-audit](../ml-debug-audit/SKILL.md) / [ml-debug-journal](../ml-debug-journal/SKILL.md) |
| RL or derivative/PINN losses | [ml-debug-rl](../ml-debug-rl/SKILL.md) / [ml-debug-pinn](../ml-debug-pinn/SKILL.md) |
| LLM pre/mid/post-training, RLVR, distillation & configs | [transformers.md](references/debugging/transformers.md): [pre-training](references/debugging/llm_pretraining.md), [mid-training](references/debugging/llm_midtraining.md), [post-training/RLVR](references/debugging/llm_posttraining_rl.md), [distillation](references/debugging/llm_distillation.md) |
| Playbook, diagnostics, static analysis, causal screens | [playbook.md](references/playbook.md), [diagnostics.md](references/debugging/diagnostics.md), [static_analysis.md](references/debugging/static_analysis.md), [causal_screens.md](references/debugging/causal_screens.md) |
