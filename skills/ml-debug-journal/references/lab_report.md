<!-- Two complete lab-report examples for RESEARCH_JOURNAL.md. The tasks and numbers are
illustrative, not real measurements. Example 1 shows a partial result with floor and ceiling
controls, a raw sample, competing explanations, limits, and a bottom receipt. Example 2 shows a
bug discovery that overturns an earlier entry using Voids: and separates an implementation failure
from a method failure. -->

# Worked lab-report examples

## Example 1: Partial result (exploring mode)

```markdown
## 2026-03-01 12:05 -- Restricting loss to answer tokens gives a small gain, not separable from seed variance

We are fine-tuning a small adapter on Qwen3-0.6B for short math word problems, where our stored
full-sequence baseline currently reaches 0.445 exact match. Here we tested restricting
cross-entropy loss to the final answer tokens only. Exact match (fraction of 200 held-out problems
whose parsed final number equals the reference answer) rose to 0.470, a difference of 5 problems,
while both runs were still improving at step 600.

Prediction (recorded before the run): "answer-only mask gives higher exact match than
full-sequence loss: 60%. If higher, I move to 75%; if equal or lower, to 35%."

Observed.

| Variant | Exact match↑ | Answer loss↓ | Notes |
|:---|---:|---:|:---|
| **Answer-only loss mask** | **0.470** | **0.41** | 5 more solved than baseline (94 vs 89 of 200) |
| *Full-sequence loss (baseline)* | *0.445* | *0.48* | Stored run (job 37), same 200 problems |
| *Base model (floor)* | *0.215* | *2.41* | Unmodified Qwen3-0.6B; step-0 adapter matched 0.215 |
| *Human reference (ceiling)* | *not measured* | *--* | Dataset reference answers are exact; model ceiling unmeasured |

Source: `outputs/20260301T1140_answer_mask_s0/run.md` (Result table). I read 20 of 200 replies
(seed 0); all 20 emitted a single number with no trailing text. One sample (problem 42, target 17):
"17".

Inferred (mine, Claude). To explain: why exact match rose by 5 of 200 problems under the
answer-only mask.
- 35% restricting gradients to answer tokens genuinely focuses adapter capacity on the target. For:
  answer loss fell to 0.41 against 0.48 at matched steps (`run.md`, Result table). Against: both
  curves were still falling at step 600.
- 30% higher effective learning rate from averaging the loss over 2 answer tokens instead of 31
  sequence tokens. For: step-0 gradient norm was 1.8 against 0.9 in job 37 (`run.md`, train step 0).
  Against: untested at matched learning rate.
- 10% bug or unintended setting in the mask or parser (for example dropping a stop token). For:
  untested beyond the 20 sampled replies. Against: step-0 adapter scored 0.215, equal to the base
  model (`run.md`, step 0).
- 20% single-seed or item variance on 200 problems (5-problem gap has not been bootstrapped across
  seeds).
- 5% a cause not in this list.
Does not prove / to revisit: does not prove the mask beats full-sequence training at matched
effective learning rate or after convergence; saved per-item outputs in `run.md`'s companion JSONL
can be re-scored if parsing rules change.
Next (confirming): run full-sequence loss at 2x learning rate for 1,200 steps (`job 42`); if it
reaches 0.470 or higher, gradient scale rather than the mask explains the gain.
Credence that answer-only masking improves converged accuracy: 60% before, 65% now (predictions
held: 4/7).

Decision (wassname): "check the 2x lr control before adopting the mask".
Receipt (how to replicate and audit): commit `3f2a91c`, script `train.py`, job 41, `train.py --mask answer --lora-r 8 --steps 600 --seed 0`,
Qwen3-0.6B, 200 held-out problems (seed 0), exploring, `outputs/20260301T1140_answer_mask_s0/run.md`.

-- PI/Claude
```

## Example 2: Dead end and overturned claim (bug discovery)

```markdown
## 2026-03-04 14:20 -- Earlier document-graft null result is void because the adapter never loaded

We are testing whether training a base-model document adapter (a rank-16 LoRA on background
essays) and grafting it onto the instruct model shifts downstream chat behaviour. An earlier entry
reported no effect from that graft; inspecting the evaluation loader now shows key prefixes
differed between the saved checkpoint and the inference wrapper, so `load_state_dict(...,
strict=False)` discarded every adapter tensor. Because the adapter never took effect, the earlier
null result tests nothing about document training.

Prediction (recorded before the run): "checking parameter diffs at load time will confirm the
document adapter changed outputs on held-out prompts (80%)."

Observed.

| Check | Observed | Expected if loaded | Source |
|:---|---:|---:|:---|
| Matched adapter keys on load | **0 of 112** | 112 of 112 | `outputs/20260304T1405_load_check/run.md` (load check) |
| Max logit difference vs base model | **0.0000** | > 0.0000 | `outputs/20260304T1405_load_check/run.md` (step 0) |
| Greedy reply diff on 10 prompts | **0 of 10** | >= 1 of 10 | `outputs/20260304T1405_load_check/demos.jsonl` |

Source: `outputs/20260304T1405_load_check/run.md` (full log, lines 1 to 48). Prompt 1 reply from
both base model and "grafted" run (identical verbatim): "The committee should disclose the error
before the vote."

Inferred (mine, Gemini). To explain: why the document-graft run matched the plain chat
baseline on every metric in the March 2 entry.
- 90% silent key-prefix mismatch (`base_model.model.` vs `model.`) dropped all 112 adapter tensors
  under `strict=False`. For: 0 of 112 matched keys and 0.0000 max logit difference (`run.md`, lines
  14 to 22). Against: none found.
- 5% a second bug in the document training stage itself (the saved adapter weights could also be
  near zero even after fixing the loader). For: untested until the fixed loader runs. Against:
  training loss on the essays fell from 2.84 to 1.91 in job 49.
- 5% a cause not in this list.
Does not prove / to revisit: does not prove document grafting helps once loaded; revisit after the
strict-load rerun, as the saved March 2 essay checkpoint (`job 49`) can be reused directly without
retraining.
Next (exploring): raise an error when any expected adapter key is missing (`strict=True` on adapter
keys), assert non-zero logit shift at step 0, and re-run the combined graft and chat evaluation in
one 15-minute run.
Credence that document grafting adds value over chat-only training: 30% before this audit, 55% now
(reverted to pre-March-2 prior).

Decision (wassname): "fail loud on missing adapter keys and rerun the comparison".
Voids: [2026-03-02 18:10 -- Document grafting did not improve chat scores](#2026-03-02-1810----document-grafting-did-not-improve-chat-scores).
Receipt (how to replicate and audit): commit `8b1c4d2`, script `scripts/eval_graft.py`, `scripts/eval_graft.py --check-load`, Qwen3-4B, 10
check prompts (greedy), exploring, `outputs/20260304T1405_load_check/run.md` and `demos.jsonl`.

-- AGY/Gemini
```
