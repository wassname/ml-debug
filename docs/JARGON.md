# Jargon and preferred terms

Use standard terminology from the canonical textbooks, papers, and library documentation of each
field rather than inventing local terms or falling back on informal LLM phrasing. Most of the
sources below are already archived in [docs/sources/README.md](sources/README.md).

This file has three parts:

1. Positive field vocabulary by discipline, anchored in standard references.
2. The short list of toolkit-specific names unique to `ml-debug` (and deprecated step names).
3. Grader-folk and vague phrases checked by `scripts/check_jargon.py` (`just jargon`).

## Field vocabulary (preferred standard terms)

### Debugging and fault localization

Sources: Agans, [*Debugging*](sources/full/agans/02_the_rules.md); Zeller, *Why Programs Fail*.

| term | what it means | instead of |
|---|---|---|
| defect (bug) vs failure | the error in code or data vs the observable bad behavior it causes | calling every symptom a "bug" |
| run inspection / debugging | reading raw outputs and the training/eval script yourself to find bugs or flawed assumptions | calling post-run debugging an "audit" (triggers compliance-clerk mode) |
| minimal reproducing example | smallest input and code path that triggers the failure | ad-hoc guessing on a full run |
| bisection (delta debugging) | narrowing a mismatch stage by stage on identical inputs and weights | changing several settings at once |
| precondition / invariant assertion | runtime check that raises immediately when an assumption is violated | silent fallback or "fail-loud guard" |

### Machine learning methodology, data, and PyTorch

Sources: Goodfellow, Bengio & Courville, [*Deep Learning* ch. 11](sources/full/course-material/goodfellow_ch11_practical_methodology.md); Ng, [*Machine Learning Yearning*](sources/full/ng_ml_yearning_error_analysis.md); Karpathy, [*A Recipe for Training Neural Networks*](sources/full/training/karpathy_recipe_training_nn_2019.md); PyTorch documentation.

| term | what it means | instead of |
|---|---|---|
| error analysis | manually inspecting mispredicted or broken raw examples to categorize causes | reading aggregate metrics alone |
| avoidable bias vs variance | gap to Bayes/human error vs gap between training and held-out error | vague "underfitting/overfitting" without a reference |
| data leakage / contamination | evaluation targets or test items appearing in training or preprocessing | "leak" without naming which split |
| parameters vs buffers | learned tensors (`model.parameters()`) vs non-learned state (`running_mean`, masks) | treating all model state as weights |
| evaluation mode (`model.eval()`) | disables dropout and freezes batch-norm running statistics | assuming inference leaves state unchanged |
| activation recomputation (gradient checkpointing) | re-runs forward passes during backward, triggering forward hooks twice | forgetting hooks run under `no_grad` on pass 1 |
| `create_graph=True` / `gradcheck` | retains the backward graph for higher-order derivatives; checks autograd against finite differences | assuming first-order autograd trains a derivative loss |
| label mask (`ignore_index=-100`) | masks non-target tokens (such as prompts) out of cross-entropy loss | "loss mask" without naming which tokens are ignored |
| mixed precision (`bf16`, `fp8`) | lower-precision forward/backward compute with master or high-precision accumulation | "half precision" without naming the format |

### Evaluation, experimental design, and statistics

Sources: Miller, [*Adding Error Bars to Evals*](sources/full/papers/miller_2024_error_bars_evals.md); Lones, [*How to Avoid Machine Learning Pitfalls*](sources/full/papers/lones_2021_ml_pitfalls.md); Zheng et al., *Judging LLM-as-a-Judge* (NeurIPS 2023); Panickssery et al. (2024); Shankar et al. (2024); Databricks (2024).

| term | what it means | instead of |
|---|---|---|
| condition, treatment, control | one experimental variant, the intervention, and the reference comparison | "arm", "leg" |
| baseline, floor, ceiling | existing method to beat, unmodified/random lower bound, and oracle upper bound | reporting a score without comparison |
| positive control / negative control | injected known shift that must register / matched no-effect pair that must read zero | assuming an uncalibrated check works |
| confound | third variable (length, learning rate, subset, seed) that varies with the treatment | attributing a gain before separating causes |
| construct validity | whether the proxy metric actually measures the target behavior | treating a proxy score as the goal |
| paired difference | per-item difference between two conditions on the same examples | comparing unaligned group averages |
| item-level / clustered standard error | uncertainty over independent questions after averaging repeat draws per item | pooling draws and questions into one SE |
| position bias (order-flip rate) | judge preference changing when answers A and B are swapped | single-order pairwise judging |
| self-preference bias | judge favoring outputs from its own model family or checkpoint | grading a model with itself |
| verbosity bias | judge favoring longer replies over more accurate concise replies | reading preference gains without checking length |
| criteria drift | rubric definitions shifting as you read outputs (Shankar et al.) | comparing scores across unversioned rubric edits |
| marking guide | per-question domain notes anchoring what earns credit (Databricks) | expecting a weak judge to infer task criteria |
| evaluation awareness | candidate recognizing it is in a test and altering behavior | ignoring hidden reasoning traces on synthetic prompts |
| missing-score / refusal rate | share of failed, truncated, or refused rows reported beside scores | silent `nanmean` or `dropna` |
| saturation | scores piled at 0% or 100% so candidates cannot be separated | calling a ceiling tie "no effect" |
| discriminative bits / mutual information $I(Y; C)$ | information in scores that separates conditions or predicts ground truth, distinct from repeat noise (Cover & Thomas) | treating variance from noise as separation, or scoring `0, 0, 0, 0` as informative |
| full probability vector vs hard threshold | preserving ordered-level probabilities $p_k$ and expected score $\sum_k k\,p_k$ instead of re-binarizing at `< 0.5` | discarding ordering bits by thresholding continuous scores into pass/fail |

### Transformers, LLMs, and post-training

Sources: Vaswani et al. (2017); Elhage et al., *A Mathematical Framework for Transformer Circuits*; Hu et al., *LoRA*; Hugging Face [*Debugging the Training Pipeline*](sources/full/training/documentation/hf_llm_course_ch8_4_debugging_pipeline.md); Yang et al., [*μP*](sources/full/papers/yang_2022_mup_tp5.md); Yu et al., [*DAPO*](sources/full/papers/yu_2025_dapo.md); Liu et al., [*Dr. GRPO*](sources/full/papers/liu_2025_dr_grpo.md); Agarwal et al., [*GKD*](sources/full/papers/agarwal_2023_gkd_on_policy_distillation.md); Shumailov et al., [*Model Collapse*](sources/full/papers/shumailov_2023_model_collapse.md); [OLMo 3](sources/full/reports/olmo3_technical_report.md), [DeepSeek-V3](sources/full/reports/deepseek_v3_technical_report.md), and [Qwen3](sources/full/reports/qwen3_technical_report.md) reports.

| term | what it means | instead of |
|---|---|---|
| residual stream / attention head / MLP | additive activation pathway and the modules reading from and writing to it | vague "hidden activations" without naming the site |
| chat template / special tokens (BOS, EOS) | exact formatted token sequence and boundary tokens the model sees | inspecting raw text without rendered tokens |
| prefill vs decode / KV cache | parallel prompt pass vs autoregressive token generation reusing cached keys/values | assuming prefill logits equal cached decode logits |
| teacher forcing vs free generation | conditioning on reference prefix tokens vs conditioning on the model's own outputs | treating teacher-forced loss as generated behavior |
| low-rank adapter (LoRA `A`, `B`, rank `r`, `alpha/r`) | trainable low-rank weight update initialized to zero (`B = 0`) for step-0 identity | skipping the step-0 base-model identity check |
| coordinate check (μP) | verifying activation and update scales stay width-invariant across model sizes | transferring learning rates across widths blindly |
| stability norms (`QK-norm`, `z-loss`, logit soft-capping) | mechanisms bounding attention logits and softmax partition function growth | lowering learning rate to mask logit explosion |
| positional scaling (`RoPE`, `YaRN`) | rotary frequency schedules and NTK-by-parts interpolation for long context | extending context length without checking attention entropy |
| MoE router replay / load balancing | keeping expert routing consistent across RL updates and preventing expert collapse | ignoring routing divergence between rollout and trainer |
| entropy collapse | policy distribution concentrating prematurely during RLVR/GRPO | interpreting flat reward as convergence |
| train-vs-inference logprob mismatch | divergence between rollout engine logprobs and training-step logprobs (fixed via importance sampling or kernel alignment) | blaming RL objectives for engine numerics |
| on-policy distillation | student learns from teacher logits on student-generated rollouts (reduces exposure bias) | offline SFT on static teacher completions alone |
| model collapse | tail truncation and variance loss from training recursively on synthetic model outputs | dropping real human data from synthetic mixtures |

### Epistemics, Bayesian science, and scout mindset

Sources: Jaynes, *Probability Theory: The Logic of Science*; Platt, *Strong Inference* (1964); Galef, *The Scout Mindset*; Kent / Kesselman, *Words of Estimative Probability*; Kahneman & Tversky (*outside view*); Tetlock, *Superforecasting*; LessWrong epistemics (Yudkowsky, Goodhart's Law).

| term | what it means | instead of |
|---|---|---|
| observation vs inference | directly quoted log, table, or sample vs your causal explanation of it | blending measurement and diagnosis in one sentence |
| scout mindset vs soldier mindset | updating toward an accurate map rather than defending a favored method or hypothesis (Galef) | rationalizing away a contradicting control or sample |
| credence / calibration | explicit probability or fixed estimative word attached to a hypothesis, checked against outcomes over time | stacked hedges (`could potentially possibly`) |
| prior / posterior update | belief before seeing the run and how the new observation shifts it | writing post-hoc predictions after seeing the score |
| likelihood ratio $P(E \mid H_1) / P(E \mid H_2)$ | how strongly evidence $E$ favors $H_1$ over $H_2$ (evidence equally likely under both does not update beliefs) | citing confirming evidence that also fits the null or bug hypothesis |
| crucial experiment / strong inference | test designed so its possible outcomes rule out live competing hypotheses (Platt) | running checks that cannot distinguish competing causes |
| falsifier | specific observation that would lower your credence in the preferred hypothesis | running checks that can only confirm the hypothesis |
| outside view / base rate vs inside view | historical failure rate of similar runs or bugs vs step-by-step story of why this run should work | trusting a plausible mechanism over repeated failure |
| steelmanning | testing the strongest version of the competing explanation (such as a bug or confound) | dismissing a rival cause as "minor noise" |
| Goodharting | optimizing a proxy metric until it decouples from the intended behavior | declaring success from a proxy without reading raw outputs |

### Information theory

Sources: Cover & Thomas, *Elements of Information Theory*; MacKay, *Information Theory, Inference, and Learning Algorithms*; Agarwal et al., [*GKD*](sources/full/papers/agarwal_2023_gkd_on_policy_distillation.md).

| term | what it means | instead of |
|---|---|---|
| entropy $H(X)$ | uncertainty or spread of a distribution in bits or nats | "diversity" without a measure |
| cross-entropy / NLL | negative log-likelihood of target tokens under the model distribution | conflating loss value with task accuracy |
| KL divergence $D_{\text{KL}}(P \parallel Q)$ | directional divergence; forward KL is mode-covering, reverse KL is mode-seeking | "KL" without stating direction or reference |
| expected information gain (EIG) | expected KL update to posterior beliefs over hypotheses from running an experiment | running uninformative sweeps |
| discriminative bits | variation in an eval metric that separates candidates or hypotheses | "signal" without naming what it separates |
| exposure bias / logprob mismatch | gap between teacher-forced or inference-engine rollouts and training-time logprobs | blaming RL algorithm for engine mismatch |

### Optimization and numerical methods

Sources: Nocedal & Wright, *Numerical Optimization* (2nd ed.); McCandlish et al., [*Large-Batch Training*](sources/full/papers/mccandlish_2018_large_batch.md); Rathore et al. (ICML 2024).

| term | what it means | instead of |
|---|---|---|
| condition number $\kappa$ | ratio of largest to smallest Hessian eigenvalue governing first-order convergence | "bad loss landscape" |
| preconditioning | rescaling curvature (e.g. L-BFGS, AdamW, nondimensionalization) to lower $\kappa$ | tuning learning rate on unscaled equations |
| line search (Armijo / strong Wolfe) | step-size acceptance conditions in quasi-Newton methods (L-BFGS stalls when Wolfe fails) | "L-BFGS converged" when gradient norm is still large |
| critical batch size / gradient noise scale | batch size where variance stops dominating the gradient step | guessing batch size by habit |
| pre-clip gradient norm | L2 norm of gradients before `clip_grad_norm_` masks instability | logging only post-clip norm |
| nondimensionalization | dividing physical variables by characteristic scales so PDE coefficients are $O(1)$ | stacking adaptive loss weights over raw SI units |
| hard constraint vs soft penalty | enforcing boundary/symmetry conditions by construction vs adding a weighted loss term | adding competing penalty terms |

### Reinforcement learning

Sources: Sutton & Barto, *Reinforcement Learning* (2nd ed.); Schulman, [*Nuts and Bolts*](sources/full/reinforcement-learning/joschu_nuts_and_bolts.md); Jones, [*Debugging RL*](sources/full/reinforcement-learning/andyljones_rl_debugging.md); Huang et al., [*37 Implementation Details of PPO*](sources/full/training/cleanrl_37_ppo_details.md).

| term | what it means | instead of |
|---|---|---|
| MDP, return, discount factor $\gamma$ | environment dynamics, cumulative discounted reward, and horizon $1/(1-\gamma)$ | shifting reward mean without noting it changes the MDP |
| advantage | return minus baseline value estimate (should stay near mean-zero) | unnormalized or biased return targets |
| explained variance | $1 - \mathrm{Var}(y - \hat{y}) / \mathrm{Var}(y)$ for the value network (negative means worse than predicting zero) | checking critic loss scale alone |
| policy entropy | randomness of action distribution (collapse to 0 halts exploration) | "exploration died" |
| probe environment | tiny synthetic environment isolating value loss, backprop, discounting, or policy update | debugging directly on a noisy full benchmark |
| importance sampling ratio | $\pi_\theta(a \mid s) / \pi_{\text{old}}(a \mid s)$ correcting off-policy or rollout mismatch | ignoring stale rollout experience |

## Toolkit-specific names (canonical in `ml-debug`)

Keep coined names to a minimum. These are the few procedural names specific to this skill suite;
`scripts/check_jargon.py` checks the deprecated names in the `not` column (case-sensitive for
ALL-CAPS and `#anchor` tokens) so sibling skills stay aligned.

| say | not | what it is | from |
|---|---|---|---|
| Direct observations (Phase 1) | `LOOK`, `blind evidence ledger`, `forensic evidence lock`, `forensic ledger` | read-only inventory, full table and controls, condition diff, three verbatim quotes, code-vs-hypothesis check, and contradictions list before any diagnosis | `ml-debug/SKILL.md` (v3.4+) |
| Full table and controls (Phase 1 item 2) | `NULL`, `Complete table audit` | checking every row and column against base, random, zero, or no-op baselines and ceilings | `ml-debug/SKILL.md` (v3.4+) |
| Competing causes (Phase 2 item 3) | `CAUSES` | 2 to 3 distinct explanations with credences summing to 100%, including a code/pipeline bug and an `Unknown` share | `ml-debug/SKILL.md` (v3.1+) |
| `ml-debug/SKILL.md#phase-1-direct-observations` | `#the-steps`, `#phase-1-blind-evidence-ledger` | anchor for the main diagnostic workflow in `ml-debug/SKILL.md` | `ml-debug/SKILL.md` (v3.4+) |
| `REFERENCE + BISECT` | | feature diff against a working reference implementation plus 5-stage numerical bisection | `ml-debug/SKILL.md` |
| `PREDICT` | | pre-run record of target behavior, proxy metric, falsifier, positive control, and prior credence | `ml-debug/SKILL.md` |
| `FRESH EYES` | | unprimed second-family review before a final claim or expensive spend (never mid-loop debugging) | `ml-debug/SKILL.md` |
| run log (`run.md`) | | single Markdown log and result page written by the training or evaluation script | `ml-debug-logging/SKILL.md` |
| raw records (`records.jsonl` or `.eval`) | | verbatim append-only log of prompts, replies, special tokens, judge inputs, and errors | `ml-debug-logging/SKILL.md` |
| lab report (`RESEARCH_JOURNAL.md`) | | oldest-first journal entry separating observed facts from inferred causes, with a replication receipt | `ml-debug-journal/SKILL.md` |
| diagnostic statement (`SHOULD`, `TODO validate:`, `FIXME:`) | | pre-run expectation or observed fault printed beside the metric it interprets | `ml-debug-logging/SKILL.md` |
| smoke test | | foreground end-to-end run on a tiny random model with `BEARTYPE=1` under 3 minutes | `ml-debug-setup/SKILL.md` |
| defect-free round | `clean round`, `clean rounds` | an `ml-debug-audit` round with zero bugs, misconfigurations, or unexplained mismatches | `ml-debug-eval/SKILL.md` |
| `Mental model` (in `AGENTS.md`, or `MENTAL_MODEL.md`) | | short dated summary of live hypotheses, credences, and unexplained observations | `ml-debug-setup/SKILL.md` |

## Grader-folk and vague terms (checked by `just jargon`)

LLMs often substitute informal metaphors for the field terms above. `scripts/check_jargon.py` reads
every backticked entry in the `not` column below and flags matches in `skills/*/SKILL.md` (and
`skills/**/*.md` with `--all`), skipping code blocks, inline code, blockquotes, HTML comments,
and URLs.

This table is not a mechanical find-and-replace. Some rows give a standard term from the sections
above; others describe what concrete detail to write (for example, quote the evidence itself rather
than writing the words "quoted evidence", or name the specific test rather than writing "named
test").

| write instead | not | why |
|---|---|---|
| condition, treatment, method, or run | `arm`, `arms`, `leg`, `legs` | informal substitute for experimental condition |
| parameter, threshold, or setting (name the exact one) | `knob`, `knobs`, `dial`, `dials` | hides which parameter is being varied |
| early check, or name the test itself | `canary`, `canaries`, `tripwire`, `tripwires` | hides which check failed or ran |
| release, merge, publish, or promote | `ship`, `ships`, `shipped`, `shipping` | informal metaphor for advancing verified work |
| check, filter, or milestone condition | `gate`, `gates` | ambiguous outside neural-network multiplicative gates |
| conclusion, decision, assessment, or judgment | `verdict`, `verdicts` | informal substitute (exception: Haize Labs `verdict` library) |
| is in `<file>`, fails, or stops | `lives in`, `lives inside`, `sits inside`, `where it lives` | figurative verb where a literal one is shorter |
| quote the evidence itself | `smoking gun` | figurative claim replacing the actual quoted record |
| state what passed or what defect was absent (e.g. verified, passing, defect-free, unconfounded, directly) | `clean`, `cleanly` | vague quality label that hides what was checked |
| delete the word, or state the concrete condition | `genuinely`, `honestly`, `frankly`, `candidly` | candour label that adds no evidence |
| state the causal mechanism, or say it is untested | `hand-waving`, `hand waving` | vague dismissal instead of naming the missing mechanism |
| list the specific runs, files, or outputs affected | `blast radius` | figurative substitute for affected scope |
| separate script or standalone probe script | `side-car`, `sidecar` | informal substitute for a standalone script |
| exploratory run | `moon-shot`, `moonshot` | informal substitute for an exploratory run |
| fail-fast assertion (or precondition / invariant assertion) | `fail-loud guard`, `fail-loud guards` | non-standard coinage for fail-fast assertion |
| state the measured change (e.g. "made the method learn") | `game-changer`, `game changer` | promotional cliché |
| causally critical, or state what breaks without it | `load-bearing` | metaphor replacing the causal dependency |
| misleading default or error-prone API (state how it fails) | `foot-gun`, `footgun`, `foot gun` | informal metaphor hiding the failure mode |
| module interface, integration code, or connect A to B | `seam`, `seams`, `plumbing`, `wire it up` | informal metaphors for software interfaces |
| read raw data and code yourself (or unprimed second-family review at final claim; label-redacted judge for evals) | `blind-test`, `blind test`, `blind audit`, `blind eyes`, `blind review`, `blind cross-family` | triggers passive checklist mode or outsources debugging to a subagent |
| inspect the run, read raw data and code, or debug | `run audit`, `full run audit`, `table audit`, `self-audit` | triggers bookkeeper/compliance-clerk mode instead of empirical debugging |

## Allowed literal contexts

Some words in the checked list are standard technical terms in specific domains.
`scripts/check_jargon.py` skips exact matches in these contexts:

- `robot arm` (physical manipulator in RL examples).
- Neural-network multiplicative and patching gates: `per-layer gate`, `nonlinear gates`,
  `scalar gates`, `all gates`, `zero-gate`, `gate derivative`, `one_sided gate`,
  `a profile, a gate`, `every gate zero`.
- `Haize Labs, verdict docs` (third-party library named `verdict`).
- `Moonshot/Kimi`, `Moonshot (Kimi)`, and `Moonshot AI` (model provider name).
- `clean base` / `clean base pretraining` / `clean labels` / `clean slide transcript` (literal
  data-hygiene or uncontaminated-base usage).
- `CleanRL` (RL reference library name; matched only as a whole word, so `clean` does not match it).

<!-- AGY/Gemini, 2026-12-22: restructured JARGON.md to lead with standard field vocabulary from canonical textbooks/papers/docs (Goodfellow, Agans, Ng, Miller, Cover & Thomas, Nocedal & Wright, Sutton & Barto, PyTorch), keeping toolkit names and the grader-folk lint table second and third. -->
