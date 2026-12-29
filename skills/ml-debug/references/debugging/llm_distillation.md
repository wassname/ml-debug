# Distillation & Synthetic Data Hygiene Debugging

Companion to [transformers.md](transformers.md). Quote-first decisions, failure modes, and diagnostics for pretraining logit distillation, strong-to-weak on-policy distillation (GKD/OPD), offline top-k logit caching, recursive model collapse, and synthetic-data / judge-bias guardrails.

## Symptom & decision router

| Symptom or decision | Section | Reference code to bisect against |
|---|---|---|
| Small dense model (2B–9B) plateaus on 10T+ one-hot pretraining | [1.1 Pretraining logit distillation past Chinchilla](#11-pretraining-logit-distillation-beyond-chinchilla) | [Megatron-LM offline KD](https://github.com/NVIDIA/Megatron-LM/blob/f5c3b49ae74ea7a569e5bb60dc321593d3e783bd/docs/user-guide/features/offline_logits_distillation.md) |
| Pure RL on 7B–32B small model loops/stalls; RL vs distillation? | [1.2 Small-model RL vs strong-to-weak on-policy distillation](#12-small-model-rl-vs-strong-to-weak-on-policy-distillation) | [tinker `on_policy_distillation.py`](https://github.com/thinking-machines-lab/tinker-cookbook/blob/b5432cbdc486b0e5615905331cdb80f0fabdb369/tinker_cookbook/recipes/distillation/on_policy_distillation.py), [verl `opd.md`](../../../../docs/sources/full/training/documentation/verl_opd.md) |
| Low training KD loss but student cascades into errors at inference | [2.1 Exposure bias & divergence choice (forward vs reverse KL)](#21-exposure-bias-forward-vs-reverse-kl--capacity-mismatch) | [verl `examples/on_policy_distillation_trainer`](https://github.com/volcengine/verl/tree/f46cf8c2efbc6109a33facfcd563931bbd0764c8/examples/on_policy_distillation_trainer) |
| OPD gradients ignore teacher, wrong sign, or dead clamped tokens | [2.2 PG OPD vs GKD OPD bugs & `forward_kl_topk_tail`](#22-pg-opd-vs-gkd-opd-bugs-top-k-tail--pipeline-wiring) | [verl `opd.md`](../../../../docs/sources/full/training/documentation/verl_opd.md) |
| Cached top-k teacher logits drift, missing shards, or batch mismatch | [3. Offline top-k logit caching traps](#3-offline-top-k-logit-caching-pitfalls) | [Megatron-LM `offline_logits_distillation.md`](../../../../docs/sources/full/training/documentation/megatron_lm_offline_logits_distillation.md) |
| Multi-generation synthetic data narrows diversity / loops | [4.1 Model collapse & why repetition penalty backfires](#41-early-vs-late-model-collapse--repetition-penalty-backfire) | — |
| Self-training frontier model degrades; or strict judge hurts hard tasks | [4.2 Execution feedback, judge separation & difficulty bias](#42-synthetic-filtering-execution-feedback--teacherjudge-bias) | [Nous Atropos](https://github.com/NousResearch/atropos) |
| Self-distillation narrows RL exploration or unbalances MoE experts | [4.3 Self-distillation checkpoints, trace count & MoE balance](#43-self-distillation-pitfalls-for-long-rl-climbs) | — |

---

## 1. Strategic choices: logit distillation vs from-scratch vs RL

### 1.1 Pretraining logit distillation beyond Chinchilla

**Check:** When training 2B–9B models past 10×–50× Chinchilla compute-optimal tokens, compare matched-token validation perplexity and benchmark averages against a from-scratch baseline before scaling to trillions of tokens.

> One solution is to improve the quality of information received by the network at each training step by replacing the next token prediction task with a richer objective. In particular, we focus our efforts on knowledge distillation (Hinton et al., 2015), which replaces the one-hot vector seen at each token with the distribution of potential next tokens computed from a large model. This approach is often used to reduce the training time of smaller models by giving them richer gradients. In this work, we instead train for large quantities of tokens with distillation in order to simulate training beyond the number of available tokens. Concretely, we use a large language model as a teacher to train small models, namely 2B and 9B models, on a quantity of tokens that is more than 50 × the compute-optimal quantity predicted by the theory (Hoffmann et al., 2022).
> — Gemma 2 ([gemma2_technical_report.md#L25-L27](../../../../docs/sources/full/reports/gemma2_technical_report.md#L25-L27); 2B distilled from 7B over 500B tokens lifted 3-bench average `60.3 → 67.7` and dropped validation PPL by `-2` across 200M/400M/1B at [L137-L141](../../../../docs/sources/full/reports/gemma2_technical_report.md#L137-L141) & [L167](../../../../docs/sources/full/reports/gemma2_technical_report.md#L167))

At frontier MoE scale, the same pattern appears as **pretraining co-distillation** from an unserved teacher (dynamic soft-logit + hard-token loss amortizing the teacher's forward pass across shared data, e.g., Meta Llama 4 Behemoth 2T → 17B-active Maverick/Scout; see [Section 3](#3-offline-top-k-logit-caching-pitfalls) for Megatron-LM offline top-k logit caching) and **mid-training expert pruning + distillation healing**:

> Inkling 2 Mini started training with a sparsity of 48, with 8 experts being chosen out of 384. At a single point during midtraining, we pruned two-thirds of the experts, leaving the 128 experts that were most used in each layer. ... After pruning, the model trained on 1T tokens distilled from a larger internal Inkling model. This step recovered the performance the model had before pruning by training the remaining experts to take over the work of the ones that were deleted.
> — Thinking Machines Lab, [*Inkling 2 Mini*](https://thinkingmachines.ai/news/inkling-2-mini/) (followed by SFT, 2.2T-token RL, and on-policy distillation)

### 1.2 Small-model RL vs strong-to-weak on-policy distillation

**Check:** Track `pass@1`, `pass@64`, mean rollout length, and repetition rate. Pure RL on small base models loops as CoT grows, and outcome RL on a small post-SFT model leaves `pass@64` stagnant while burning ~10× the GPU hours of on-policy distillation.

> The importance of base checkpoint: During the initial phase of our development, we experimented with smaller-scale models, specifically a 7B dense model and a 16B Mixture-of-Experts (MoE) model, as the foundational architectures for RL training. However, these configurations consistently failed to yield meaningful improvements when evaluated on the AIME benchmark, which we employed as the primary validation set. We observed that as response lengths increased, these smaller models exhibited a tendency toward repetition and were unable to effectively leverage long chains of thought (CoT) to improve reasoning accuracy. To address these limitations, we transitioned to larger-scale models, including a 32B dense model (Qwen, 2024b), a 230B MoE model (DeepSeek-AI, 2024a), and a 671B MoE model (DeepSeek-AI, 2024b).
> — DeepSeek-R1 ([deepseek_r1_technical_report.md#L959](../../../../docs/sources/full/reports/deepseek_r1_technical_report.md#L959); even at 32B after >10K RL steps, `DeepSeek-R1-Distill-Qwen-32B` beat `Qwen2.5-32B-Zero` `72.6` vs `47.0` on AIME 2024 at [L941-L951](../../../../docs/sources/full/reports/deepseek_r1_technical_report.md#L941-L951))

> The results, summarized in Table 21, show that distillation achieves significantly better performance than reinforcement learning while requiring approximately only 1/10 of the GPU hours. Furthermore, distillation from teacher logits enables the student model to expand its exploration space and enhance its reasoning potential, as evidenced by the improved pass@64 scores on the AIME’24 and AIME’25 benchmarks after distillation, compared to the initial checkpoint. In contrast, reinforcement learning does not lead to any improvement in pass@64 scores. These observations highlight the advantages of leveraging a stronger teacher model in guiding student model learning.
> — Qwen3 ([qwen3_technical_report.md#L524-L531](../../../../docs/sources/full/reports/qwen3_technical_report.md#L524-L531): on Qwen3-8B, `+ On-policy Distillation` hit AIME'24 `74.4 (pass@64 93.3)` in `1,800` GPU hours vs `+ RL` at `67.6 (pass@64 90.0)` in `17,920` GPU hours; two-phase off-policy → on-policy pipeline at [L386-L392](../../../../docs/sources/full/reports/qwen3_technical_report.md#L386-L392); Tinker Cookbook reports ~65% off-policy at 3000 steps vs ~76.7% on-policy at 200 steps at [tinker_distillation_readme.md#L24](../../../../docs/sources/full/training/documentation/tinker_distillation_readme.md#L24), [L37](../../../../docs/sources/full/training/documentation/tinker_distillation_readme.md#L37))

To avoid cross-domain interference during long RL runs, train separate domain specialist teachers and consolidate them via SFT/OPD plus lightweight consolidation RL (retaining reasoning data so complex reasoning does not degrade):

> The preceding sections describe three teacher models, trained independently for STEM and competitive coding (Sec. 3.2), agentic capabilities (Sec. 3.3), and helpfulness and safety (Sec. 3.4). We consolidate them into a single model in two stages, shown in Fig. 12. ... Consolidation SFT. The SFT stage distills the three teachers into a single model. ... Consolidation RL. The final stage of lightweight RL further improves safety, over-refusals, and style. ... We train at a maximum sequence length of 128k tokens and retain a small proportion of STEM and coding data in the RL mixture; we found both to be important, as reasoning performance on complex tasks otherwise degrades slowly over the climb.
> — MAI-Thinking-1 ([mai_thinking_1_technical_report.md#L1202-L1206](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L1202-L1206))

**Ceiling caveat:** Reserve pure RL on large clean bases when the goal is surpassing all existing teachers; MAI-Thinking-1 notes that "intelligence imitated through distillation lacks the steerability and robustness essential to long, enduring climbs" ([mai_thinking_1_technical_report.md#L20-L30](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L20-L30)).

---

## 2. On-policy distillation (GKD / OPD): divergence & implementation traps

### 2.1 Exposure bias, forward vs reverse KL & capacity mismatch

**Check:** Low training KL on teacher sequences paired with cascading inference errors signals exposure bias. Hallucinations and low-probability filler tokens under temperature sampling on a much smaller student signal forward-KL mode-covering mismatch.

> As discussed above, commonly-used KD approaches use a fixed dataset of output sequences, either using ground-truth targets or teacher-generated sequences. However, distilling auto-regressive student models using such approaches results in train-inference distribution mismatch. This is because the partial sequences encountered by the student during the auto-regressive generation phase at inference can be quite different from the ones seen during the training phase. Since predictions at any step are contingent upon previous steps in auto-regressive models, this mismatch can have a cascading effect where error in prediction at early step can affect the future predictions, resulting in poor quality text generation.
> — Agarwal et al., *On-Policy Distillation (GKD)* ([agarwal_2023_gkd_on_policy_distillation.md#L196](../../../../docs/sources/full/papers/agarwal_2023_gkd_on_policy_distillation.md#L196), [L264](../../../../docs/sources/full/papers/agarwal_2023_gkd_on_policy_distillation.md#L264); SFT warm-start requirement before on-policy rollouts at [L312](../../../../docs/sources/full/papers/agarwal_2023_gkd_on_policy_distillation.md#L312); algebraic-vs-geometric proof state-alignment intuition at [verl_opd.md#L25-L39](../../../../docs/sources/full/training/documentation/verl_opd.md#L25-L39))

> Choice of Divergence in GKD . While forward KL is commonly-used for distillation, it requires the student to cover the entire support of the teacher token-level distribution pT(.|y<n , x ). In doing so, the student might end up assigning probability mass to tokens v which have low probability under pT(.|y<n , x ), which can result in hallucination and low-quality generations. When the student has much lower model capacity than the teacher, this issue is likely to happen with temperature sampling ( e.g. , Figure A.16). Alternatively, mode-seeking divergences, such as reverse KL, prioritize the tokens where the teacher assigns high probability, which can avoid low-quality generations but at the expense of less diverse generations for a given input.
> — Agarwal et al., *On-Policy Distillation (GKD)* ([agarwal_2023_gkd_on_policy_distillation.md#L314](../../../../docs/sources/full/papers/agarwal_2023_gkd_on_policy_distillation.md#L314); reverse KL beating forward KL on task-agnostic instruction tuning at [L451](../../../../docs/sources/full/papers/agarwal_2023_gkd_on_policy_distillation.md#L451); reverse KL or `JSD(0.9)` when integrating with RL at [L344](../../../../docs/sources/full/papers/agarwal_2023_gkd_on_policy_distillation.md#L344))

### 2.2 PG OPD vs GKD OPD bugs, top-k tail & pipeline wiring

**Check:** Unit-test that perturbing teacher logprobs changes student gradients, and run a **`student == teacher` smoke test** (`actor/distillation/loss ≈ 0` up to engine numerics, [verl_opd.md#L707](../../../../docs/sources/full/training/documentation/verl_opd.md#L707)). Watch `actor/distillation/teacher_mass` to catch small-`k` truncation or off-distribution rollout collapse ([L697-L699](../../../../docs/sources/full/training/documentation/verl_opd.md#L697-L699)).

> The stop-gradient is required because the reward is used inside a policy-gradient objective. Without it, differentiating through the estimator with respect to student parameters would zero the teacher's logprob, leading to a loss that is independent of the teacher signal.
> — verl On-Policy Distillation ([verl_opd.md#L134](../../../../docs/sources/full/training/documentation/verl_opd.md#L134))

> - `use_policy_gradient=False` + `loss_mode="k1"` or `"kl"` → `ValueError`. The direct loss gradient is independent of the teacher log probabilities.
> - `use_policy_gradient=True` with `abs`, `mse`, `k2`, `k3`, or `low_var_kl` raises `ValueError`. Use `k1` or `kl` for reverse-KL policy gradients. These non-negative losses can be large whether the student overestimates or underestimates the teacher's token probability. As negative rewards, they favor tokens with smaller penalties, which can move the student away from the teacher.
> — verl On-Policy Distillation ([verl_opd.md#L348-L357](../../../../docs/sources/full/training/documentation/verl_opd.md#L348-L357); why `forward_kl_topk` with `use_policy_gradient=true` misassigns credit to the sampled token at [L502-L513](../../../../docs/sources/full/training/documentation/verl_opd.md#L502-L513))

> The truncated objective above is not itself a KL between normalized distributions: both the teacher and student top-k masses can be smaller than one, so an individual token loss can be negative. The existing `forward_kl_topk` mode clamps those negative per-token values to zero, which keeps the scalar loss well behaved but discards the gradient of every token whose student top-k mass exceeds the teacher's. `forward_kl_topk_tail` preserves the same teacher request and adds one aggregate category for every token outside the teacher top-k.
> — verl On-Policy Distillation ([verl_opd.md#L441-L450](../../../../docs/sources/full/training/documentation/verl_opd.md#L441-L450))

At trillion-parameter scale, DeepSeek-V4 replaced mixed RL with multi-teacher **full-vocabulary** reverse-KL OPD because the 1-token PG-OPD shortcut (`sg[log(pi_T/pi_S)]`, used in [GLM-5 §3.5](https://arxiv.org/html/2602.15763v1) for cross-stage distillation) had too much gradient variance:

> In this stage, more than ten teacher models covering various domains are employed to distill a single student model. In handling the above OPD objective, prior works usually simplify the full-vocabulary KL loss into a token-level KL estimate at each token position, and reuse RL framework ... Although this approach is resource-efficient, it leads to high variance in gradient estimation and often causes training instability. Therefore, we adopt full-vocabulary logit distillation in our OPD. Preserving the complete logit distribution in calculating reverse KL loss yields more stable gradient estimates and ensures faithful distillation of the teachers’ knowledge. ... all teacher weights are offloaded to a centralized distributed storage and are loaded on demand during the teacher forward pass with ZeRO-like parameter sharding to alleviate both I/O and DRAM pressure.
> — DeepSeek-V4 ([arXiv:2606.19348 §5.1.2 & §5.2.2](https://arxiv.org/html/2606.19348v1))

**Critical pipeline invariants** ([verl_opd.md#L411-L413](../../../../docs/sources/full/training/documentation/verl_opd.md#L411-L413), [L765-L772](../../../../docs/sources/full/training/documentation/verl_opd.md#L765-L772); [tinker_distillation_readme.md#L95](../../../../docs/sources/full/training/documentation/tinker_distillation_readme.md#L95); [nous_atropos_readme.md#L375-L379](../../../../docs/sources/full/project-readmes/nous_atropos_readme.md#L375-L379)):
1. **Identical tokenizer/vocabulary:** Decoding and re-tokenizing breaks per-position token supervision.
2. **Disable reference-policy KL** (`use_kl_loss=false`, `use_kl_in_reward=false`) so the student is not tugged simultaneously toward the weak initial model and the teacher.
3. **Force teacher scoring `temperature=1.0`** (beware Hydra interpolation inheriting rollout `temperature=0.7`).
4. **Mask environment/tool/prompt tokens** in multi-turn distillation so only student-generated tokens contribute loss.

---

## 3. Offline top-k logit caching pitfalls

**Check:** On step 1 of loading cached teacher logits, decode student input tokens next to teacher top-k token IDs to verify actual token alignment — sample-index checks alone cannot catch seed/packing/tokenizer drift.

> Buffered iterations are flushed asynchronously as `.tar` shards (zstd-compressed, one shard per DP rank per flush) through Megatron's async checkpoint queue: the flush is enqueued from `save_checkpoint()` (`megatron/training/checkpointing.py`), so **buffered logits are written to disk at the same cadence as regular checkpoints, i.e. every `--save-interval` iterations** — not every iteration. ... A dedicated teacher-dump run should also pass `--freeze-all-layers`; without it, the model keeps training (LM loss computed, gradients applied) while logits are saved on the side.
> — NVIDIA Megatron-LM Offline Logits Distillation ([megatron_lm_offline_logits_distillation.md#L111-L120](../../../../docs/sources/full/training/documentation/megatron_lm_offline_logits_distillation.md#L111-L120))

> The student run must use the **same dataset seed (`data.dataset.random_seed`) and data pipeline** as the teacher run that produced the cached log-probs, so the global sample ordering matches. ... The loader enforces sequential, non-overlapping shard consumption per saved DP rank, and checks every iteration that the cached teacher data starts at the same global sample as the student's batch (`consumed_train_samples`). ... teacher data that is ahead (missing shards, or a global batch size that changes mid-run such as `--rampup-batch-size`) raises a clear error instead of training on misaligned targets. These checks verify sample positions, not token contents.
> — NVIDIA Megatron-LM Offline Logits Distillation ([megatron_lm_offline_logits_distillation.md#L193-L206](../../../../docs/sources/full/training/documentation/megatron_lm_offline_logits_distillation.md#L193-L206))

---

## 4. Synthetic data collapse, filtering & teacher-bias guardrails

### 4.1 Early vs late model collapse & repetition-penalty backfire

**Check:** Score each synthetic generation with the original Gen-0 real-data model and plot the per-sample perplexity histogram. Watch for both bulk shift toward high-likelihood bland text *and* a widening high-perplexity error tail. Never mask synthetic repetition with a heavy repetition penalty (`2.0`).

> Definition 3.1 (Model Collapse ). Model Collapse is a degenerative process affecting generations of learned generative models, where generated data end up polluting the training set of the next generation of models; being trained on polluted data, they then mis-perceive reality. We separate two special cases: early model collapse and late model collapse . In early model collapse the model begins losing information about the tails of the distribution; in the late model collapse model entangles different modes of the original distributions and converges to a distribution that carries little resemblance to the original one, often with very small variance.
> — Shumailov et al., *The Curse of Recursion* ([shumailov_2023_model_collapse.md#L93](../../../../docs/sources/full/papers/shumailov_2023_model_collapse.md#L93))

> We find that preservation of the original data allows for better model fine-tuning and leads to only minor degradation of performance. ... At the same time, we discover that generated data has much longer tails, suggesting that some of the data would never be produced by the original model – these are the errors that accumulate because of the learning with generational data . ... to rule this out as the cause of Model Collapse , we further provide numerical experiments when models are explicitly encouraged to produce non-repeating sequences with repeating penalty of 2.0. We find that this causes the models to produce lower score continuations to avoid using repeats, which as a result causes the consequent models to perform even worse. ... In particular, enforcing this for the LLM experiments causes the perplexity to double, compared to the original.
> — Shumailov et al., *The Curse of Recursion* ([shumailov_2023_model_collapse.md#L651](../../../../docs/sources/full/papers/shumailov_2023_model_collapse.md#L651); preserving 10% real human data vs 0% at [L631-L633](../../../../docs/sources/full/papers/shumailov_2023_model_collapse.md#L631-L633) & [L657](../../../../docs/sources/full/papers/shumailov_2023_model_collapse.md#L657))

In clean base pretraining, MAI-Thinking-1 bans synthetic pretraining text and restricts LLM HTML/STEM extractors strictly to binary keep/remove decisions on original human text ([mai_thinking_1_technical_report.md#L266](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L266), [L287-L289](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L287-L289), [L1609-L1611](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L1609-L1611)).

### 4.2 Synthetic filtering, execution feedback & teacher/judge bias

**Check:** (1) Plot prompt-difficulty histograms before vs after judge filtering — strict filtering silently drops hard prompts and regresses benchmarks. (2) Enforce `judge_model_weights != answer_generator_weights`. (3) Audit surviving traces for thinking/summary contradictions, teacher identity leaks, emojis, and apology openers.

> The 8B and 70B models show significant performance improvements when trained on data generated by a larger, more competent model. However, our initial experiments revealed that training Llama 3 405B on its own generated data is not helpful (and can even degrade performance). To address this limitation, we introduced execution feedback as a source of truth, enabling the model to learn from its mistakes and stay on track.
> — Llama 3 ([llama3_herd_technical_report.md#L532](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L532); parser + linter + containerized unit tests + iterative revision rescued ~20% of initially wrong solutions at [L538-L544](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L538-L544))

> We retain only those samples that achieve a perfect score of 2. Initially, this stringent filtering led to a regression in downstream benchmark performance, primarily because it disproportionately removed examples with challenging prompts. To counteract this, we strategically revise the responses of some coding data categorized as most challenging until they met the Llama-based “model-as-judge” criteria.
> — Llama 3 ([llama3_herd_technical_report.md#L564](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L564); high RM vs LLM-judge disagreement requiring union recall at [L512](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L512); cleaning excessive emojis, exclamation marks, and `"I'm sorry"` openers at [L500-L504](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L500-L504); Gemma 2 mistaken self-identification filter at [gemma2_technical_report.md#L129](../../../../docs/sources/full/reports/gemma2_technical_report.md#L129))

> We take care to guarantee that the judge model always has different weights from the answer model as a precautionary measure against LLM judges recognizing and favoring their own generations [41].
> — Hermes 4 ([hermes4_technical_report.md#L91](../../../../docs/sources/full/reports/hermes4_technical_report.md#L91); selective loss-masking to avoid collapse when tuning `</think>` on self-generated traces at [L215-L223](../../../../docs/sources/full/reports/hermes4_technical_report.md#L215-L223))

> For queries with positive Pass@N, further stringent filtering criteria are applied to remove responses that (1) yield incorrect final answers, (2) contain substantial repetition, (3) clearly indicate guesswork without adequate reasoning, (4) exhibit inconsistencies between the thinking and summary contents, (5) involve inappropriate language mixing or stylistic shifts, or (6) are suspected of being overly similar to potential validation set items. ... To achieve this objective effectively, it is preferable to minimize both the number of training samples and the training steps during this preparatory phase.
> — Qwen3 ([qwen3_technical_report.md#L328](../../../../docs/sources/full/reports/qwen3_technical_report.md#L328); query filtering to drop unverifiable or no-CoT-solvable queries first at [L326](../../../../docs/sources/full/reports/qwen3_technical_report.md#L326))

### 4.3 Self-distillation pitfalls for long RL climbs

> Our main findings are: • O(1 M) reasoning traces are sufficient to match teacher performance while retaining the stability benefits of SFT. Using substantially larger datasets provides diminishing returns and risks over-constraining the policy, narrowing its output distribution and leaving little room for exploration once RL resumes (Zheng et al., 2024; Gao et al., 2025). ... • Using traces from later stages of the climb is important. Including traces from very early checkpoints leads to noticeable performance degradation and requires many subsequent RL steps to recover. Generating traces from only the final RL checkpoint results in weaker performance after resuming RL.
> — MAI-Thinking-1 ([mai_thinking_1_technical_report.md#L937-L943](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L937-L943); rebalancing MoE experts with `1e-2` load-balancing coef during self-distillation before dropping back to `1e-5` during RL at [L992](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L992))
