---
name: ml-debug-scout
description: "Autonomous ML scout loop + SCOUT.md idea board (explore). Fast 10m-2h runs, raw-output fixes, score-climb and forecast tracking, deferring seeds/sweeps until a method works. Use for iterative ML research, method search, idea reports, and overnight autonomous runs."
---

# Autonomous ML scout loop

## Rule 0: NEVER STOP for the user

> NEVER STOP: Once the experiment loop has begun (after the initial setup), do NOT pause to ask the human if you should continue. Do NOT ask "should I keep going?" or "is this a good stopping point?". The human might be asleep, or gone from a computer and expects you to continue working indefinitely until you are manually stopped. You are autonomous. If you run out of ideas, think harder — read papers referenced in the code, re-read the in-scope files for new angles, try combining previous near-misses, try more radical architectural changes. The loop runs until the human interrupts you, period.
>
> — Andrej Karpathy, [`autoresearch/program.md`](https://github.com/karpathy/autoresearch/blob/master/program.md)

Within the agreed budget, stop **only** when the user's real goal is met and verified by your own raw-output and code inspection plus a final second-family review, the budget runs out, or the user interrupts you.

- **Never pause for trivial choices:** do not ask "what order should I run these 3?", "shall I spend $0 on local GPU or $0.20?", "say go", or "reply 1, 2, or 3". Pick the highest `est P(goal)` move (leaning explore) and launch it.
- **Never treat a failed run or a bug discovery as a stop sign:** fix the defects exposed (and retest other tried ideas crippled by the same defect) and keep looping.
- **Never wait passively on a job:** attach a wake-up follower (`pueue follow <id> | tail -n 40` via the `pueue` skill, or background task) so job completion starts your next turn automatically.

## Rule 1: Maintain `SCOUT.md` every iteration (User goal first, one table + learnings list)

Create one `SCOUT.md` (project root, or `slop/SCOUT.md` if root files are restricted) before run 1. **Re-read and update it at the start of every turn and after every run** so the loop survives compaction and job wake-ups.

- **Big picture, User goal, and Eval proxy (`user-intent` and `annoy-less` skills):** open with the project/repo name and 1–2 plain sentences of **Big picture** context (what role this work plays in the wider research program, which model/dataset it uses, and what decision it unlocks) so a reader switching between projects or returning a week later can orient cold. Quote the user's actual goal verbatim from their request, `AGENTS.md`, or goals file in `User goal:` (never replace it with a benchmark threshold or invent a cutoff they did not approve). Put the measuring metric on `Eval proxy (best↑):`; if raw outputs show the proxy drifting from `User goal:`, fix the proxy instead of Goodharting it.
- **One Ideas table (exactly 6 columns):** `idea | best (%)↑ | est P(goal) (%) | iters | climb | notes` (follow `markdown-tables`). Put units in the header, one right-aligned number per cell, and the same number of decimals on every row of a column. Always carry the italic baseline and floor rows at the bottom (after a blank row) and show best vs baseline in the progress line. Never split "Ideas tracker" and "Score history" into separate tables, repeat methods per run, or append extra columns (`Status`, `Run #`, second metrics).
  - `idea`: short, distinct, non-overlapping name reflecting the core mechanism in the user's terms or standard field jargon (defined on first use); put full settings in the linked `run.md`. Group variants as indented `&nbsp;&nbsp;↳` sub-ideas.
  - `best↑`: one project-specific scalar matching manual raw-output inspection, folding secondary limits in as a satisfiable constraint (hard cap, one-sided hinge/ReLU excess penalty, or ratio) so working runs beat no-ops and collapsed runs sort last. Fix this metric if raw outputs disagree instead of adding columns; fold secondary splits into `<details>` or link them. Past ~20 plotted points, pair the table with one minimal `tufte-viz` climb chart.
  - `est P(goal)` (no metric arrow): the agent's own prospective credence of satisfying `User goal:` within remaining budget (leaning explore; not a measured metric).
  - `notes`: at most 4 words: the eval split, one side cost, or `parked` (`virgin160, 29% dmg`). Diagnoses and next steps go in the learnings list or `Scout decision`.
  - `iters` / `climb`: completed run-diagnose-revise cycles (`0` = untried) and each iteration's actual score chronologically (`err` on crash; compact to `start → … → last` past 5 runs). `best↑` must be the highest score in `climb`; if the eval split or metric changed, say so below the table.
- **Key learnings, reframings & systemic fixes (short plain-English list below the table):** write 1–2 plain sentences per bullet (`annoy-less` style, no cramped table cells or telegraphic jargon) naming what changed conceptually or which systemic bug fix lifts other tried ideas (raise their `est P(goal)`). If 2–3 iterations add nothing here, stop micro-tuning and reframe or switch ideas.

```markdown
# Scout board: math-distill — Qwen3-0.6B faithful reasoning

Big picture: Testing whether small-model reasoning transfers from distillation before scaling to 7B in `math-distill`; this board covers 0.6B training recipes on GSM-style word problems, not final held-out evaluation.
User goal: "Make Qwen3-0.6B solve multi-step word problems with faithful reasoning steps, not memorized shortcuts." (from `AGENTS.md`)
Eval proxy (`best↑`): % of 200 held-out problems solved with verified reasoning steps (approved mock-up: `runs/target_mockup.md`).
Progress: 9 scout iterations (5 of 7 ideas tried) | Best vs baseline: 52.0% vs 44.0% (+8.0 points; floor 21.0%) | Budget left: 3.8h of 6h.
Mode: **AUTONOMOUS SCOUT (NEVER STOP)** — do not pause until the user goal is verified by cross-family review, budget ends, or user interrupts. Re-read and update after every run.

| idea | best (%)↑ | est P(goal) (%) | iters | climb | notes |
|:---|---:|---:|---:|:---|:---|
| [On-policy distillation](runs/opd_02/run.md) | 48.0 | **70** | 2 | 24.0 → 48.0 | decode truncated |
| &nbsp;&nbsp;↳ + reverse KL | — | 65 | 0 | — | untried |
| [Answer-only loss](runs/ans_03/run.md) | **52.0** | 50 | 3 | 31.0 → 47.0 → 52.0 | gains slowing |
| &nbsp;&nbsp;↳ [+ difficulty curriculum](runs/ans_cur_01/run.md) | 49.0 | 55 | 1 | 49.0 | harder subset weak |
| Synthetic CoT rewrite | — | 55 | 0 | — | untried |
| [GRPO step reward](runs/grpo_01/run.md) | 29.0 | 35 | 1 | 29.0 | verbose reward hacking |
| [High-rank LoRA](runs/lora_02/run.md) | 45.0 | 10 | 2 | 44.0 → 45.0 | rank 64, parked |
| | | | | | |
| *[Full-sequence SFT](runs/base_sft/run.md) (baseline)* | *44.0* | *—* | *—* | *—* | *stored run* |
| *Unedited Qwen3-0.6B (floor)* | *21.0* | *—* | *—* | *—* | *no training* |

<sub>Table: Grouped by parent family (`↳` = indented sub-idea), ordered by family max `est P(goal)`. `best↑` is the single qualitatively aligned proxy metric; `est P(goal)` is the agent's prospective credence of satisfying `User goal:` within remaining budget (leaning explore; not a measured metric); `iters` = completed cycles; `climb` = chronological per-iter scores.</sub>

### Key learnings, reframings & systemic fixes

- Iter 2 (systemic fix): Teacher prompts were missing the chat system tag, which scrambled distillation targets. Fixing the tag lifted `on-policy distillation` by 24 points and carries straight over to `+ reverse KL`.
- Iter 5 (reframing): Full-sequence training spent most of its gradient on prompt and filler tokens instead of reasoning. Restricting loss to reasoning and answer tokens lifted `answer-only loss` (+21 points) and `+ difficulty curriculum`, and parked `high-rank LoRA`.
- Iter 7 (learning): Rewarding intermediate steps without a length cap caused verbose filler instead of solving steps. `GRPO step reward` needs a length cap before retrying.

Scout decision (auto — execute immediately, do not pause for user):
- Completed: iter #9 on `on-policy distillation` (idea iter 2: 24.0 → 48.0, systemic prompt-tag fix landed, decode truncation remains).
- Big picture & explore/exploit: 0.6B distillation still climbs steeply (70% forecast; not hitting a model-size wall yet) and the prompt-tag fix carries to `+ reverse KL` (65%); if iter 3 stalls, question whether 0.6B capacity or eval difficulty is the bottleneck and test `synthetic CoT rewrite` (55%).
- Next action (launching now): `on-policy distillation` iter 3 (raise max decode length, 15m run, follower attached).
```

## The loop

1. **[Clarify](#clarify) once (skip if already clear):** Only pause upfront if the user goal, mock-up, or budget is missing and the user is present. Otherwise quote the user goal from their message or `AGENTS.md` into `SCOUT.md` and start immediately.
2. **Initialize `SCOUT.md`:** [Brainstorm](#brainstorm) 5–8 distinct ideas (plus indented `&nbsp;&nbsp;↳` sub-ideas) with short names, baseline/floor rows, and initial `est P(goal)` forecasts.
3. **While** remaining budget allows an informative run (never stop to ask the user):
   1. **Pick next move (big picture + explore over exploit):** Re-read `SCOUT.md`. Every ~3 iterations (or when 2–3 iterations add nothing to `Key learnings`), step outside the current table and question the big picture: *Is the eval/proxy measuring the wrong thing? Is the model size, dataset, or setup the bottleneck? Does this whole track still serve `User goal:`?* Then pick the highest `est P(goal)` idea (see [Explore vs exploit](#explore-vs-exploit-leaning-explore)), or [Brainstorm](#brainstorm) fresh families / reframe the problem if all ideas drop to `<= 20%`.
   2. **Build and smoke-test:** Put training, evaluation, inline examples, probes, and diagnostics in one named script (`ml-debug-logging` for `run.md`; no separate probe scripts). Smoke-test in the foreground first (fast GPU if free, or CPU).
   3. **Size and predict:** Run **10 minutes to 2 hours** including evaluation, strongly preferring ~10 minutes if a smaller run informs the next decision. Record `SHOULD [basis]:` or `TODO validate:` predictions beside metrics. [Review](#review) before launch only when a design is new/materially changed and expensive; for cheap runs, run immediately.
   4. **Run and wake automatically:** Launch and attach a background follower (`pueue follow <id> | tail -n 40` via `pueue`, or background task). Never poll with `sleep` or wait for the user.
   5. **Read raw data, check your own code, and rethink:** After every finished run, inspect it yourself ([Phase 1 (Direct observations)](../ml-debug/SKILL.md#phase-1-direct-observations) / [ml-debug-audit](../ml-debug-audit/SKILL.md)) — do **not** outsource post-run debugging to a subagent or write routine per-job compliance memos. Read raw outputs before scores, read the full `run.md` and controls, and re-read your own training/evaluation code to verify it actually computes what your hypothesis claims (keys, masks, train/eval parity, degenerate targets; never substitute throwaway tests or separate probe scripts for reading and thinking yourself). Step back and reconsider what you think you know before queueing the next run. Update `SCOUT.md` (Ideas table + learnings list) and log belief-changing results or ruled-out ideas in `RESEARCH_JOURNAL.md` ([ml-debug-journal](../ml-debug-journal/SKILL.md)). **Never write empty work-count claims like "checked 3 jobs" or "all checks passed"** (worse than useless): record the concrete raw quote, control check, or defect found.
   6. **Check stop conditions, else continue automatically:**
      - **If** raw outputs and proxy meet `User goal:`, run a final second-family [Review](#review). If the evidence holds, [Report](#report) and **return**. If review finds a defect, record it in `SCOUT.md`, fix it, and keep looping.
      - **Otherwise**, write the 3-line `Scout decision (auto)` block at the bottom of `SCOUT.md` and launch the next iteration immediately (fix plausible causes together, retest other tried ideas hit by the same systemic bug, branch a sub-idea, or switch to a higher `est P(goal)` idea). Defer extra seeds, sweeps, and single-change ablations until a method works.
4. **Stop and [Report](#report)** only when: (a) `User goal:` is met and verified by cross-family review, (b) the agreed budget is exhausted, or (c) an irreversible action outside scope (large extra spend, public release, changing the user's goal) blocks all remaining free/within-budget ideas.

For experiment value and theory building, see [Bayesian experimental design](../ml-debug/references/research/research_taste.md#bayesian-experimental-design).

## Appendix: how to do each step

### Explore vs exploit (leaning explore)

Before a working method exists, treat idea selection as an Upper Confidence Bound (UCB) explore-vs-exploit decision (Sutton & Barto, *Reinforcement Learning* ch. 2; Neel Nanda's exploration north star of information per unit time): weight untested upside over polishing a plateaued method.

- **Untried distinct idea (`iters = 0`):** starts with high `est P(goal)` (typically `45–70%`) because its upside is unmeasured.
- **Climbing idea (`iters = 1–3`, clear defect found or steep `climb`):** keep `est P(goal)` high and fix/reconsider while concrete defects or headroom remain.
- **Buggy first run (`iters = 1`):** do not drop `est P(goal)` to `0%` after one broken implementation (Steinhardt: one attempt tests 0.1% of an idea's implementations). When fixing a systemic defect (dosing, masking, aggregation, layer range) lifts one method, raise `est P(goal)` on other tried methods that suffered the same defect and retest them.
- **Plateaued idea (`iters >= 3` or 2+ defect-free fixes with flat `climb`):** cut `est P(goal)` sharply (`5–20%`) and switch to a higher `est P(goal)` untried or lightly tried idea.
- **Branching a sub-idea:** when diagnosis suggests a distinct variant rather than a bug fix, add it as an indented `&nbsp;&nbsp;↳` row at `iters = 0` with its own `est P(goal)` instead of mutating the parent row.

### Clarify

Ask questions at most once, only if the user goal, mock-up, or budget is missing and the user is present. Show one real input, its current output, and a mock result: "Would this count as success? What's missing?" Revise until agreed (`grilling` skill can help). If the user already stated their goal, `AGENTS.md` or a goals file defines it, or the user is AFK, quote that goal into `SCOUT.md` and proceed without pausing. Never re-run Clarify mid-loop to ask which idea to run first.

### Brainstorm

Use an oracle skill or give fresh subagents from different model families the same short brief: `User goal:`, constraints, current `SCOUT.md` observations, and contrary evidence. Ask what distinct methods they would try and why; withhold your preferred answer and other replies. Populate 5–8 distinct ideas (plus indented `&nbsp;&nbsp;↳` sub-ideas) with short names. Use project context to pick; do not count votes.

### Review

Use a fresh subagent from another model family (`FRESH EYES`) **only** before an expensive new run or before claiming final success — never mid-loop as a substitute for reading your own code and raw outputs. Give it `User goal:` and the approved mock-up, not your conclusion. Before an expensive new run, give it the training script and evaluation: "Could this run produce the requested result? What else could look like success?" Before reporting success (even on a cheap run), give a new reviewer the script, `run.md`, and raw outputs: "What do these examples establish against `User goal:` and the mock-up? What do they fail to show?" Fix material objections before claiming success; if no cross-family review is available, label the result unreviewed.

### Report

Catch up a tired reader juggling several projects in one page or less (`annoy-less` skill if available). Open with the project name, big-picture context, and `SCOUT.md` (the Ideas table and Key learnings list) — never drop a bare context-free table. Show the best candidate's actual raw output beside the approved mock-up, state what was ruled out and what remains unknown, and link `SCOUT.md`, `RESEARCH_JOURNAL.md`, and the latest `run.md`. Omit work-count badges ("checked 3 jobs", "read 171 lines"); evidence is the quoted output, control comparison, and defect list.

<!-- Drafted by PI/OpenAI from wassname's research loop; revised 2026-12-24 (AGY/Gemini) to add Karpathy NEVER STOP autonomy rule, user-intent verbatim User goal vs Eval proxy split, persistent one-table SCOUT.md board + plain-English learnings list, and self-audit requirements. -->
