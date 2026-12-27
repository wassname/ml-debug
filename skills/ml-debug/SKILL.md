---
name: ml-debug
description: "Predict and diagnose ML runs in two phases: observe raw data, controls, and code FIRST (inventory, full table and controls, exact condition diffs and step-0 state, 3 verbatim raw quotes, code-vs-hypothesis check, contradictions) BEFORE forming any diagnosis, then either approve a verified win proportionally or resolve every contradiction with competing causes and fail-fast assertions. Routes setup, logging, evals, scout, run inspection, journal, RL, PINN, and LLM R&D references."
---

# ML debug: read the data and code before diagnosing

Rule 0: **Do NOT form or write any diagnosis, cause, or conclusion until Phase 1 (Direct observations) is complete.** Early theories cause premature closure: once you spot one plausible bug (or one passing headline), you stop reading the rest of the files and rationalize away evidence. Read the raw outputs and your own code yourself — do not outsource debugging to a subagent or turn it into a bookkeeping checklist. *(If your task is repo setup, logging, eval design, queueing a new run, scouting, inspecting a run, or journaling rather than diagnosing a run/artifact, jump to [Other situations and sub-skills](#other-situations-and-sub-skills) below.)*

Every technical quantity you cite must be defined before its first number (what is measured, over what denominator/population). Never fabricate runs, seeds, or mental arithmetic: compute exact numbers with Python and paste verbatim quotes/stdout. Keep both phases concise and dense: do not dump raw multi-hundred-row files or repeat Phase 1 tables in Phase 2 (refer back to them by item number).

## Phase 1: Direct observations (facts only; zero conclusions allowed)

Inspect the target directory and the script that produced it read-only, and fill all 6 items below in your reply **before** writing any explanation:

1. Inventory (full-coverage read):
   - List every file in the directory with its line/byte count.
   - Read the beginning, middle, and end of every main log/report (never just head and tail). Record exact line ranges read and any file left unread.
   - Quote every `WARNING`, `ERROR`, `SHOULD`, `TODO`, failed check (`false`), or `NaN`/`inf` line found anywhere in the folder.

2. Full table and controls (no cherry-picked rows or columns):
   - Inspect every row and every column of the main results/comparison table(s), including random, zero, passthrough, no-op, or unsteered floors, upper ceilings, and secondary columns (KL, breakage, coherence, flips, NLL, auxiliary stats). Summarize compactly (key rows, extremes, and every baseline/control row; never omit a contradicting row or column).
   - Flag any column or baseline row that contradicts the headline row (or state `all rows/controls consistent`).

3. Exact condition diff and step-0 / token-0 state:
   - Whenever two or more conditions or runs exist, run a quick Python check to measure exact equality or difference across conditions on raw outputs, trajectories, and step-0 / token-0 / init values.
   - Explicitly record what step-0 / token-0 / init actually shows (norm, loss, KL, first token, weight delta). If two conditions are identical or zero, record which condition's expected behavior matches step-0; never guess which flag failed without checking step-0.

4. Three verbatim raw-record quotes (`>=10` words each):
   - Quote three exact, unedited raw records/outputs directly from the raw data files (NOT summaries):
     - (a) Best / largest-gain example,
     - (b) Worst / broken / failure example,
     - (c) Random / baseline example (state how chosen).
   - For each quote, write one line: `BREAKS GOAL HOW:` naming the specific defect if it fails the real goal, or write `none: satisfies goal` if it satisfies the goal (do NOT invent flaws on a passing output).

5. Code-vs-hypothesis check (read the script yourself):
   - Read the actual training, evaluation, and metric code paths that produced this run (not only logs or summary tables). Check whether the code computes what your hypothesis claims: dictionary/join keys, train-vs-eval parity (thinking mode, chat template, masking), target/label alignment, and degenerate baselines (such as copy-last). Exact arithmetic agreement on a summary table never proves the code behind it is right.

6. Contradictions list (cross-stage mismatches only):
   - List every actual contradiction between code, stages, or files (e.g., metric says pass while raw text is garbage; Stage 1 fires while Stage 3 shows zero diff; Table A says win while Table B says loss; prompt asks X while evaluator scores Y; script computes A while hypothesis assumes B). Do NOT stop after finding one bug.
   - **If all code paths, stages, controls, denominators, and raw samples agree, write `None: all code paths, stages, controls, and raw samples agree.`** Do not manufacture a contradiction out of an expected target effect or minor operational noise.

---

## Phase 2: Conclusion and mechanism (only after Phase 1)

Only after Phase 1 is complete, write your diagnosis (citing Phase 1 items rather than re-pasting tables):

1. Direct conclusion (approve verified wins or block broken runs): Answer the user's question directly (what is true, what is false, what is unproven, and which runs and files are affected). **If Phase 1 found no contradiction, confound, or defect and controls and raw samples confirm the gain, explicitly approve or promote the run**, noting minor normal caveats proportionally without blocking.
2. Contradiction resolution (concrete mechanism): For each contradiction in Item 6 (if any), state the concrete causal mechanism that makes both observed facts true at the same time. Never dismiss a real contradiction as "weak effect" or "noise" when a zero/identity/collapse measurement contradicts it.
3. Competing causes (credences summing to 100%):
   - Give at least 2 to 3 distinct explanations (including a real effect when supported, own code/pipeline bug, metric/eval confound, and an `Unknown` share).
   - Under each explanation, state *For:* (quoted evidence) and *Against:* (what it fails to explain or what was not tested).
4. Next action (minimal fix and fail-fast assertion, or next scaling step):
   - If a bug/confound was found: state the smallest targeted fix (keeping unaffected work intact), write concrete inline assertions/unit checks that crash loudly on recurrence, and state exact numbers expected on rerun.
   - If the run is unconfounded and passing: state the next promotion/scaling step and which health metrics to keep watching.

Close with a hand-drawn 2–4 line `cowsay -f cat` outside-view punchline calling out the sharpest misconception or remaining untested assumption.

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

## Other situations and sub-skills

- Before queueing a run (`PREDICT`): Record in `run.md` and job label (`why: ...; resolve: ...`): target behavior, proxy metric, falsifier (how the opposite result stays visible), planted positive control, inline novelty check (did new weights load/move/matter?), and prior belief `%`. For exploratory runs, follow [ml-debug-scout](../ml-debug-scout/SKILL.md); for confirmed comparisons, see [sweeps.md](references/research/sweeps.md).
- Stuck after 2 consecutive runs (`REFERENCE + BISECT` and second-family review): Diff feature-by-feature against a working reference implementation (`nanochat`, `OLMo-core`, `verl`, `open-instruct`, `Axolotl`, `Unsloth`, `Tinker`, `Megatron-LM`, `CleanRL`, `Atropos`), then run 5-stage numerical bisection on identical batch and weights: `(1) tokens/mask -> (2) logits -> (3) loss -> (4) grads -> (5) 1-step weights`. Only after you have read your own code and bisected, give a fresh subagent from another model family the entry point and log without your diagnosis (`FRESH EYES`) and quote its top bugs verbatim.
- Rules: Build metrics and short stage demos inline into the one training script (no throwaway separate probe scripts); an anomaly stops hyperparameter tuning until explained; a failed implementation does not prove the method fails; in an overnight loop, do not stop to ask whether to continue.

| Task | Skill or reference |
|---|---|
| Set up a research repo & smoke test | [ml-debug-setup](../ml-debug-setup/SKILL.md) |
| Write or change `run.md` logging & tables | [ml-debug-logging](../ml-debug-logging/SKILL.md) |
| Design or debug LLM evals & judges (`%` vs bool) | [ml-debug-eval](../ml-debug-eval/SKILL.md) ([llm_judges.md](references/judges/llm_judges.md)) |
| Exploratory scout loop | [ml-debug-scout](../ml-debug-scout/SKILL.md) |
| Check a finished run's raw data and code / log to journal | [ml-debug-audit](../ml-debug-audit/SKILL.md) / [ml-debug-journal](../ml-debug-journal/SKILL.md) |
| RL or derivative/PINN losses | [ml-debug-rl](../ml-debug-rl/SKILL.md) / [ml-debug-pinn](../ml-debug-pinn/SKILL.md) |
| LLM pre/mid/post-training, RLVR, distillation & configs | [transformers.md](references/debugging/transformers.md): [pre-training](references/debugging/llm_pretraining.md), [mid-training](references/debugging/llm_midtraining.md), [post-training/RLVR](references/debugging/llm_posttraining_rl.md), [distillation](references/debugging/llm_distillation.md) |
| Playbook, diagnostics, static analysis, causal screens | [playbook.md](references/playbook.md), [diagnostics.md](references/debugging/diagnostics.md), [static_analysis.md](references/debugging/static_analysis.md), [causal_screens.md](references/debugging/causal_screens.md) |
