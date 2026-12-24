---
name: ml-debug-scout
description: "Autonomous ML scout loop + SCOUT.md idea board (explore). Fast 10m-2h runs, raw-output fixes, score-climb and forecast tracking, deferring seeds/sweeps until a method works. Use for iterative ML research, method search, idea reports, and overnight autonomous runs."
---

# Autonomous ML scout loop

## Rule 0: NEVER STOP for the user

> NEVER STOP: Once the experiment loop has begun (after the initial setup), do NOT pause to ask the human if you should continue. Do NOT ask "should I keep going?" or "is this a good stopping point?". The human might be asleep, or gone from a computer and expects you to continue working indefinitely until you are manually stopped. You are autonomous. If you run out of ideas, think harder — read papers referenced in the code, re-read the in-scope files for new angles, try combining previous near-misses, try more radical architectural changes. The loop runs until the human interrupts you, period.
>
> — Andrej Karpathy, [`autoresearch/program.md`](https://github.com/karpathy/autoresearch/blob/master/program.md)

Within the agreed budget, stop **only** when the user's goal is met and verified by blind cross-family review, the budget runs out, or the user interrupts you.

- **Never pause for trivial choices:** do not ask "what order should I run these 3?", "shall I spend $0 on the local GPU or $0.20?", "say go", or "reply 1, 2, or 3". Pick the highest `est P(goal)` move (leaning explore) and launch it.
- **Never treat a failed run or an audit as a stop sign:** when a run or review exposes defects, fix them (and check whether the same defect crippled other tried methods on the board) and keep looping.
- **Never wait passively on a job:** attach a wake-up follower (`pueue follow <id> | tail -n 40` via the `pueue` skill, or background task) so job completion starts your next turn automatically.

## Rule 1: Maintain one simple `SCOUT.md` board every iteration

Create one `SCOUT.md` (project root, or `slop/SCOUT.md` if root files are restricted) before run 1. **Re-read and update it at the start of every turn and after every run** so the loop survives context compaction and job wake-ups.

Keep the header separate between the **User goal** (what the user actually wants in plain words; never replace it with a benchmark number) and the **Eval proxy (`best↑`)** (the single metric tracking qualitative observations). Keep the body to **two compact tables** (follow the `markdown-tables` and `tufte-viz` skills):

1. **Ideas board (strictly one primary metric, one table for both ideas and score climb):** do **not** split "Ideas tracker" and "Score history" into separate tables, repeat methods per run, or keep adding metric columns. Use exactly these 6 columns: `idea | best↑ | est P(goal) | iters | climb | notes`. `best↑` is the sole measured metric (with direction arrow); `est P(goal)` has no metric arrow because it is the agent's prospective credence/forecast, not a measurement. Erase redundant columns (`Status`, `Run #`): `iters = 0` marks untried ideas, `climb` shows each iteration's actual score, and `notes` marks `running`/`queued` plus the latest defect or fix.
   - **Short, distinct idea names:** each `idea` name must be short, reflect the distinguishing mechanism, avoid overlapping prefixes across rows, and use the user's terms or standard field jargon (introduced/defined on first use). Put layer ranges, hyperparameters, and flags in `notes`, not the name.
   - **One metric that matches qualitative observations:** define one project-specific scalar for `best↑` that ranks runs the way manual inspection of raw outputs does. Fold secondary limits (quality, cost, safety, or control checks) into it as a satisfiable constraint (for example a hard cap, a one-sided hinge/ReLU excess penalty, or a ratio), checking that working runs beat no-ops and collapsed runs sort last. If raw outputs contradict `best↑`, fix the metric definition instead of appending another metric column. Fold secondary eval splits into `<details>` or link them. Once a search exceeds ~20 plotted points, pair the table with one minimal `tufte-viz` climb plot (iteration on x, score on y, target and baseline lines).
2. **Conceptual learnings, reframings & systemic fixes:** a short companion table right below the Ideas board. Separating this from `notes` keeps `notes` scannable and forces you to operate at the conceptual and systemic level rather than local hyperparameter tweaks. Whenever a systemic fix lifts one idea, list the other tried ideas it applies to and raise their `est P(goal)`. If 2–3 iterations add nothing to this table, stop micro-tuning, step back to reframe the problem, or switch ideas.

```markdown
# Scout board: Qwen3-0.6B math word problems

User goal: make a 0.6B model solve multi-step word problems with faithful reasoning steps, not memorized shortcuts.
Eval proxy (`best↑`): exact match on 200 held-out problems with verified steps (target mock-up >= 0.65: `runs/target_mockup.md`).
Progress: 9 scout iterations completed (5 of 7 ideas tried) | Best: 0.52 (baseline 0.44, target 0.65) | Budget left: 3.8h of 6h.
Mode: **AUTONOMOUS SCOUT (NEVER STOP)** — do not pause until the goal is verified by cross-family review, budget ends, or user interrupts. Re-read and update after every run.

| idea | best↑ | est P(goal) | iters | climb | notes |
|:---|---:|---:|---:|:---|:---|
| [on-policy distillation](runs/opd_02/run.md) | 0.48 | **70%** | 2 | 0.24 → 0.48 | Fixed teacher prompt bug (+0.24); next fix decode truncation |
| &nbsp;&nbsp;↳ + reverse KL | — | 65% | 0 | — | Mode-seeking KL once distillation stops truncating |
| [answer-only loss](runs/ans_03/run.md) | **0.52** | 50% | 3 | 0.31 → 0.47 → 0.52 | Leading score, gains slowing (+0.16 then +0.05); 1 fix or switch |
| &nbsp;&nbsp;↳ [+ difficulty curriculum](runs/ans_cur_01/run.md) | 0.49 | 55% | 1 | 0.49 | Solid iter 1; check harder-subset errors before tuning |
| synthetic CoT rewrite | — | 55% | 0 | — | Untried distinct family; high explore upside if distillation stalls |
| [GRPO step reward](runs/grpo_01/run.md) | 0.29 | 35% | 1 | 0.29 | Reward hacks verbosity; add length penalty before writing off |
| [high-rank LoRA](runs/lora_02/run.md) | 0.45 | 10% | 2 | 0.44 → 0.45 | Rank 64 + weight decay plateaued at baseline after 2 defect-free runs; parked |
| | | | | | |
| *Target (approved mock-up)* | *0.65* | *—* | *—* | *—* | *Exact match with complete reasoning* |
| *Full-sequence SFT (baseline)* | *0.44* | *—* | *—* | *—* | *Stored run (`runs/base_sft/run.md`)* |
| *Base model (floor)* | *0.21* | *—* | *—* | *—* | *Unmodified Qwen3-0.6B* |

<sub>Table: Ideas grouped by parent family (`↳` rows are indented sub-ideas) and ordered by family max `est P(goal)` (highest first). `best↑` is the single constrained proxy metric (dev exact match with valid reasoning steps); `est P(goal)` is the agent's prospective credence that this idea reaches the user goal within remaining budget (leaning toward exploration; not a measured metric); `iters` counts completed run-diagnose-revise cycles; `climb` lists each iteration's actual score (`err` if crashed before scoring; compact to `start → … → last` past 5 runs).</sub>

### Conceptual learnings, reframings & systemic fixes

| iter | learning, reframing, or systemic fix | applies to (ideas lifted / re-opened / ruled out) |
|---:|:---|:---|
| 2 | Systemic fix: teacher prompts missed the chat system tag, scrambling targets | Lifted `on-policy distillation` (+0.24); applies to `+ reverse KL` |
| 5 | Reframing: full-sequence SFT spends ~90% of gradient on prompt/filler tokens; focus loss on reasoning and answer tokens | Lifted `answer-only loss` (+0.21) & `+ difficulty curriculum`; parked `high-rank LoRA` |
| 7 | Conceptual learning: step reward without length cap induces verbose filler instead of solving steps | Blocks raw `GRPO step reward` until length penalty is added |

Scout decision (auto — execute immediately, do not pause for user):
- Completed: iter #9 on `on-policy distillation` (idea iter 2: 0.24 → 0.48, systemic prompt-tag fix landed, decode truncation remains).
- Explore vs exploit & level check: keep fixing `on-policy distillation` (70% forecast, steep climb); systemic prompt-tag fix carries over to `+ reverse KL` (65%); if iter 3 stalls, switch to untried `synthetic CoT rewrite` (55%) rather than micro-tuning.
- Next action (launching now): `on-policy distillation` iter 3 (raise max decode length, 15m run, follower attached).
```

## The loop

1. **[Clarify](#clarify) once (skip if already clear):** Only pause upfront if the user goal, target mock-up, or budget is missing and the user is present. Otherwise write the user goal, eval proxy, and budget into `SCOUT.md` and start immediately without asking permission.
2. **Initialize `SCOUT.md`:** [Brainstorm](#brainstorm) a diverse portfolio (typically 5–8 ideas with short, distinct names, using indented `&nbsp;&nbsp;↳` rows for planned sub-ideas). Record floors, baselines, target, and initial `est P(goal)` forecasts.
3. **While** remaining budget allows an informative run (never stop to ask the user):
   1. **Pick the next move (explore vs exploit, leaning explore):** Re-read `SCOUT.md` and pick the highest `est P(goal)` idea (see [Explore vs exploit](#explore-vs-exploit-leaning-explore)). If all ideas drop to `<= 20%`, [Brainstorm](#brainstorm) new families, re-read papers/code, or combine near-misses instead of stopping.
   2. **Build and smoke-test:** Put training, evaluation, inline examples, probes, and diagnostics in one named script (`ml-debug-logging` for `run.md`; no separate probe scripts). Smoke-test in the foreground first (fast GPU if free, or CPU).
   3. **Size and predict:** Choose **10 minutes to 2 hours** including evaluation, strongly preferring ~10 minutes if a smaller run still informs the next decision (two hours buys up to 12 informed iterations). Record `SHOULD [basis]:` or `TODO validate:` predictions beside metrics. [Review](#review) before launch only when the design is new/materially changed and the run is expensive; for cheap runs, run immediately.
   4. **Run and wake automatically:** Launch the script and attach a background follower (`pueue follow <id> | tail -n 40` via the `pueue` skill, or background task). Do not poll with `sleep` and do not wait for the user.
   5. **Audit, diagnose, and maintain logs yourself:** Audit every finished run yourself ([Phase 1 (Evidence ledger)](../ml-debug/SKILL.md#phase-1-blind-evidence-ledger) / [ml-debug-audit](../ml-debug-audit/SKILL.md)): read raw outputs before scores, read the full `run.md` and controls, and inspect code for defects (do not substitute throwaway test suites or separate probe scripts for manual inspection). Maintain `SCOUT.md` (`iters`, `climb`, `best↑`, `est P(goal)`, `notes`, total progress, and Table 2) and log belief-changing results or ruled-out ideas in `RESEARCH_JOURNAL.md` ([ml-debug-journal](../ml-debug-journal/SKILL.md)). **Never write empty work-count claims like "audited 3 jobs" or "all checks passed"** (worse than useless): record the concrete raw quote, control check, or defect found.
   6. **Check stop conditions, else continue automatically:**
      - **If** the result meets the user goal and proxy target, run a blind cross-family [Review](#review). If the evidence holds, [Report](#report) and **return**. If review finds a defect, record it in `SCOUT.md`, fix it, and keep looping.
      - **Otherwise**, write the 3-line `Scout decision (auto)` block at the bottom of `SCOUT.md` and immediately launch the next iteration (fix plausible causes together, check if the same bug hit other tried methods, branch a sub-idea, or switch to a higher `est P(goal)` idea). Defer extra seeds, sweeps, and single-change ablations until a method works.
4. **Stop and [Report](#report)** only when: (a) the user goal is met and verified by cross-family review, (b) the agreed budget is exhausted, or (c) an irreversible action outside scope (large extra spend, public release, changing the user's goal) blocks all remaining free/within-budget ideas.

For experiment value and theory building, see [Bayesian experimental design](../ml-debug/references/research/research_taste.md#bayesian-experimental-design).

## Appendix: how to do each step

### Explore vs exploit (leaning explore)

Before a working method exists, treat idea selection as an Upper Confidence Bound (UCB) explore-vs-exploit decision (Sutton & Barto, *Reinforcement Learning* ch. 2; Neel Nanda's exploration north star of information per unit time): weight untested upside over polishing a plateaued method.

- **Untried distinct idea (`iters = 0`):** starts with high `est P(goal)` (typically `45–70%`) because its upside is unmeasured.
- **Climbing idea (`iters = 1–3`, clear defect found or steep `climb`):** keep `est P(goal)` high and fix/reconsider while concrete defects or headroom remain.
- **Buggy first run (`iters = 1`):** do not drop `est P(goal)` to `0%` after one broken implementation (Steinhardt: one attempt tests 0.1% of an idea's implementations). When fixing a systemic defect (dosing, masking, aggregation, layer range) lifts one method, raise `est P(goal)` on other tried methods that suffered the same defect and retest them.
- **Plateaued idea (`iters >= 3` or 2+ defect-free fixes with flat `climb`):** cut `est P(goal)` sharply (`5–20%`) and switch to a higher `est P(goal)` untried or lightly tried idea. Do not spend 6 iterations tuning a flat method while untried ideas sit at `iters = 0`.
- **Reconsidering into a sub-idea:** when diagnosis suggests a distinct variant rather than a bug fix, add it as an indented `&nbsp;&nbsp;↳` row at `iters = 0` with its own `est P(goal)` instead of silently changing the parent row.

### Clarify

Ask questions at most once, only if the user goal, mock target, or budget is missing and the user is present. Show one real input, its current output, and a mock target: "Would this count as success? What's missing?" Revise until agreed (a `grilling` skill can help). If the user already stated their goal, an active goal file defines it, or the user is AFK, write that user goal and eval proxy into `SCOUT.md` and proceed without pausing. Never re-run Clarify mid-loop to ask which idea to run first.

### Brainstorm

For independent ideas, use an oracle skill or give fresh subagents from different model families the same short brief: user goal, constraints, current `SCOUT.md` observations, and contrary evidence. Ask what distinct methods they would try and why; withhold your preferred answer and other replies. Populate 5–8 distinct ideas (plus indented `&nbsp;&nbsp;↳` sub-ideas) so the board has exploration breadth rather than one method plus hyperparameter tweaks. Use project context to pick; do not count votes.

### Review

Use a fresh subagent from another model family (`FRESH EYES`). Give it the user goal and approved mock-up, not your conclusion. Before an expensive new run, give it the training script and evaluation: "Could this run produce the requested result? What else could look like success?" Before reporting success (even on a cheap run), give a new reviewer the script, `run.md`, and raw outputs: "What do these examples establish against the mock-up? What do they fail to show?" Fix material objections before claiming success; if no cross-family review is available, label the result unreviewed.

### Report

Catch up a tired reader in one page or less (use the `annoy-less` skill if available). Open with the `SCOUT.md` Ideas board and its **Conceptual learnings, reframings & systemic fixes** table (total iterations, per-idea `iters`, `climb`, `est P(goal)`, indented sub-ideas, and high-level shifts). Show the best candidate's actual raw output beside the approved mock-up, state what was ruled out and what remains unknown, and link `SCOUT.md`, `RESEARCH_JOURNAL.md`, and the latest `run.md`. Omit work-count badges ("audited 3 jobs", "read 171 lines"); evidence is the quoted output, control comparison, and defect list.

<!-- Drafted by PI/OpenAI from wassname's research loop; revised 2026-12-24 (AGY/Gemini) to add Karpathy NEVER STOP autonomy rule, persistent SCOUT.md board with User goal vs Eval proxy split, est P(goal) forecast column, and conceptual learnings table. -->
