# Post-Training, SFT, DPO & Reasoning RL (GRPO / DAPO / Dr.GRPO) Debugging

Companion to [transformers.md](transformers.md). Quote-first failure modes, diagnostic metrics, and reference code for SFT masking/EOS/template parity, offline DPO vs online RL, GRPO/DAPO/Dr.GRPO/OlmoRL stability, train-vs-inference logprob mismatch, entropy collapse, and reward/length hacking.

## Symptom & decision router

| Symptom or decision | Section | Reference code to bisect against |
|---|---|---|
| `train/loss == 0`, gibberish on export, endless output, stale cache | [1. SFT masking, EOS/template parity & pipeline checks](#1-sft-masking-eostemplate-parity--pipeline-checks) | [Axolotl](https://github.com/axolotl-ai-cloud/axolotl), [Open-R1](https://github.com/huggingface/open-r1/tree/5b6ff22b3fb7aa069c54866e517f39dfc3160e09) |
| Neural RM reward climbs while held-out Pass@1 drops; PRM/MCTS? | [2. DeepSeek-R1: rule rewards, R1-Zero & failed PRM/MCTS](#2-deepseek-r1-rule-rewards-r1-zero-modes--failed-prmmcts) | [Open-R1 `README`](../../../../docs/sources/full/project-readmes/huggingface_open_r1_readme.md) |
| Entropy collapses to ~0, zero-std groups, long-CoT gibberish, trunc noise | [3. DAPO: 4 GRPO failure modes & fixes](#3-dapo-the-four-grpo-failure-modes--fixes) | [verl `core_algos.py`](https://github.com/volcengine/verl/blob/f46cf8c2efbc6109a33facfcd563931bbd0764c8/verl/trainer/ppo/core_algos.py), [open-instruct `grpo_fast.py`](https://github.com/allenai/open-instruct/blob/0e0b022eb54dd645c6e9c35c57fb7ba4950dea02/open_instruct/grpo_fast.py) |
| Incorrect responses grow longer than correct ones; template artifact | [4. Dr.GRPO: length/difficulty bias & template mismatch](#4-drgrpo-length--difficulty-biases--template-artifacts) | [open-instruct `grpo_fast.py`](https://github.com/allenai/open-instruct/blob/0e0b022eb54dd645c6e9c35c57fb7ba4950dea02/open_instruct/grpo_fast.py) |
| Format reward blows up unsolved length; async RL stalls; DPO contrast | [5. OlmoRL & open-instruct: format gating, async RL & DPO](#5-olmorl--open-instruct-format-gating-async-rl--dpo) | [open-instruct `grpo_fast.py`](https://github.com/allenai/open-instruct/blob/0e0b022eb54dd645c6e9c35c57fb7ba4950dea02/open_instruct/grpo_fast.py), [THUDM/slime](https://github.com/THUDM/slime) |
| Sudden RL collapse on vLLM/SGLang + FSDP/Megatron; `rollout_is_kl` high | [6. Train-vs-inference logprob mismatch & MoE router replay](#6-train-vs-inference-logprob-mismatch--moe-router-replay) | [verl `rollout_corr_helper.py`](https://github.com/volcengine/verl/blob/f46cf8c2efbc6109a33facfcd563931bbd0764c8/verl/trainer/ppo/rollout_corr_helper.py), [tinker `rl_numerics_check`](https://github.com/thinking-machines-lab/tinker-cookbook/blob/b5432cbdc486b0e5615905331cdb80f0fabdb369/tinker_cookbook/recipes/rl_numerics_check/train.py) |
| Unclipped GRPO spikes, top-p divergence, SWE cheating, runaway `</think>` | [7. Long-climb RL, reward hacking, `</think>` & eval parity](#7-long-climb-rl-reward-hacking-think--eval-parity) | [Nous Atropos](https://github.com/NousResearch/atropos) |
| Offline DPO stalls at ~0.50 pair accuracy / `loss ≈ ln(2)` | [8. DPO coin-flip failure vs 3-stage online RLHF](#8-dpo-coin-flip-check-vs-online-rlhf) | [tinker `preference/`](https://github.com/thinking-machines-lab/tinker-cookbook/tree/b5432cbdc486b0e5615905331cdb80f0fabdb369/tinker_cookbook/recipes/preference) |

---

## 1. SFT masking, EOS/template parity & pipeline checks

### 1.1 All labels `-100`, chat-template/EOS drift & stale caches

**Check:** Decode one training batch (`input_ids` + `labels != -100`) and compare exact token IDs between your trainer and your serving engine (vLLM / SGLang / Ollama / llama.cpp). Verify BOS appears once, EOS matches the template, and `<think>` prefill matches your format regex.

> All labels in your dataset are -100. Training losses will be all 0. This means that your usage of `train_on_responses_only` is incorrect for that particular model. `train_on_responses_only` allows you to mask the user question, and train your model to output the assistant response with higher weighting.
> — Unsloth Troubleshooting ([unsloth_troubleshooting_faqs.md#L227-L229](../../../../docs/sources/full/training/documentation/unsloth_troubleshooting_faqs.md#L227-L229))

> You might sometimes encounter an issue where your model runs and produces good results on Unsloth, but when you use it on another platform like Ollama or vLLM, the results are poor or you might get gibberish, endless/infinite generations *or* repeated outputs. The most common cause of this error is using an **incorrect chat template**. It’s essential to use the SAME chat template that was used when training the model in Unsloth and later when you run it in another framework, such as llama.cpp or Ollama. ... It might also be because your inference engine adds an unnecessary "start of sequence" token (or the lack of thereof on the contrary) so ensure you check both hypotheses!
> — Unsloth Troubleshooting ([unsloth_troubleshooting_faqs.md#L36-L39](../../../../docs/sources/full/training/documentation/unsloth_troubleshooting_faqs.md#L36-L39))

> The chat template used in the distilled DeepSeek models omits the contents of the reasoning block within the `<think>` and `</think>` tags. It also prefills the assistant response with `<think>` which interferes with the format reward function. To handle that, it is important to override the chat template as done in e.g. `recipes/DeepSeek-R1-Distill-Qwen-1.5B/grpo/config_demo.yaml`.
> — Hugging Face Open-R1 ([huggingface_open_r1_readme.md#L238](../../../../docs/sources/full/project-readmes/huggingface_open_r1_readme.md#L238); Qwen pre-defined EOS trap at [L168](../../../../docs/sources/full/project-readmes/huggingface_open_r1_readme.md#L168))

> 6. **Clear Caches:** Axolotl caches certain steps and so does the underlying HuggingFace trainer. You may want to clear some of these caches when debugging. Data preprocessing: When debugging data preprocessing, which includes prompt template formation, you may want to delete the directory set in `dataset_prepared_path:` in your axolotl config. If you didn’t set this value, the default is `last_run_prepared`. HF Hub: If you are debugging data preprocessing, you should clear the relevant HF cache, by deleting the appropriate `~/.cache/huggingface/datasets/...` folder(s).
> — Axolotl Debugging ([axolotl_debugging.md#L54-L58](../../../../docs/sources/full/training/documentation/axolotl_debugging.md#L54-L58))

### 1.2 Pipeline isolation, FP8 zero-scale NaN & GRPO logits OOM

**Check:** On any non-OOM CUDA error, reproduce on CPU so async kernel errors report the real forward-pass site ([hf_llm_course_ch8_4_debugging_pipeline.md#L367-L369](../../../../docs/sources/full/training/documentation/hf_llm_course_ch8_4_debugging_pipeline.md#L367-L369)); check `trainer.evaluate()` before `trainer.train()` ([L529](../../../../docs/sources/full/training/documentation/hf_llm_course_ch8_4_debugging_pipeline.md#L529)); print samples on every distributed rank to catch per-rank random dataset divergence ([L670](../../../../docs/sources/full/training/documentation/hf_llm_course_ch8_4_debugging_pipeline.md#L670)).

> FP8 quantization (`fp8: true`) can produce NaN when the activation quantization kernel divides by `max(abs(x)) / 448`. If the input tensor is all zeros (e.g., padding positions), the scale becomes 0, causing division by zero. ... If you patch any Triton JIT kernel (e.g., the FP8 quantization kernels in transformers), you must clear the Triton cache for changes to take effect: `rm -rf ~/.triton/cache`
> — Axolotl Training Stability ([axolotl_training_stability.md#L155-L169](../../../../docs/sources/full/training/documentation/axolotl_training_stability.md#L155-L169); `grad_norm` vs `loss` NaN ordering at [L178](../../../../docs/sources/full/training/documentation/axolotl_training_stability.md#L178))

> For GRPO specifically, the logits tensor for policy logprob computation can be very large. `batch_size * num_generations * seq_len * vocab_size` in bf16. For example, with `num_generations: 16` and `micro_batch_size: 8`, the logits tensor alone is: `8 * 16 * 2048 * 151936 * 2 bytes = ~75 GB (way too large)`. Reduce `micro_batch_size` to 2–4 for GRPO.
> — Axolotl Training Stability ([axolotl_training_stability.md#L195-L201](../../../../docs/sources/full/training/documentation/axolotl_training_stability.md#L195-L201); GRPO health dashboard thresholds at [L39-L51](../../../../docs/sources/full/training/documentation/axolotl_training_stability.md#L39-L51), noting `L127` corrects `L48`: **decrease** `vllm_sync_interval` when off-policy IS ratios drop)

---

## 2. DeepSeek-R1: rule rewards, R1-Zero modes & failed PRM/MCTS

### 2.1 Why rule-based rewards beat neural RMs on reasoning tasks

**Check:** Plot held-out verifiable Pass@1 alongside neural RM reward; rising RM reward with falling CodeForces/math Pass@1 is reward hacking.

> Notably, we abstain from applying neural reward models—whether outcome-based or process-based—to reasoning tasks. This decision is predicated on our observation that neural reward models are susceptible to reward hacking during large-scale reinforcement learning. Moreover, retraining such models necessitates substantial computational resources and introduces additional complexity into the training pipeline, thereby complicating the overall optimization process.
> — DeepSeek-R1 ([deepseek_r1_technical_report.md#L121](../../../../docs/sources/full/reports/deepseek_r1_technical_report.md#L121); preference RM restricted to only the last 400 of 1,700 RL steps to avoid hacking at [L207](../../../../docs/sources/full/reports/deepseek_r1_technical_report.md#L207) & [L477](../../../../docs/sources/full/reports/deepseek_r1_technical_report.md#L477))

### 2.2 Pure-RL (R1-Zero) language mixing & cold-start SFT

> Although DeepSeek-R1-Zero exhibits strong reasoning capabilities, it faces several issues. DeepSeek-R1-Zero struggles with challenges like poor readability, and language mixing, as DeepSeek-V3-Base is trained on multiple languages, especially English and Chinese. To address these issues, we develop DeepSeek-R1, whose pipeline is illustrated in Figure 2. In the initial stage, we collect thousands of cold-start data that exhibits a conversational, human-aligned thinking process. RL training is then applied to improve the model performance with the conversational thinking process and language consistency.
> — DeepSeek-R1 ([deepseek_r1_technical_report.md#L165](../../../../docs/sources/full/reports/deepseek_r1_technical_report.md#L165); language consistency reward trade-off at [L187](../../../../docs/sources/full/reports/deepseek_r1_technical_report.md#L187) & [L487](../../../../docs/sources/full/reports/deepseek_r1_technical_report.md#L487))

### 2.3 Why PRM and MCTS failed to scale in RL training

> However, in practice, PRM has three main limitations that may hinder its ultimate success. First, it is challenging to explicitly define a fine-grain step in general reasoning. Second, determining whether the current intermediate step is correct is a challenging task. Automated annotation using models may not yield satisfactory results, while manual annotation is not conducive to scaling up. Third, once a model-based PRM is introduced, it inevitably leads to reward hacking (Gao et al., 2022), and retraining the reward model needs additional training resources and it complicates the whole training pipeline.
> — DeepSeek-R1 ([deepseek_r1_technical_report.md#L969](../../../../docs/sources/full/reports/deepseek_r1_technical_report.md#L969); MCTS token search-space explosion & fine-grained value-model failure at [L971](../../../../docs/sources/full/reports/deepseek_r1_technical_report.md#L971))

---

## 3. DAPO: the four GRPO failure modes & fixes

### 3.1 Entropy collapse from symmetric clipping → Clip-Higher (and Clip-Cov / KL-Cov)

**Check:** Policy entropy plunges toward `0`, completions within each prompt group become nearly identical, and up-clipped tokens have low mean probability (`pi_theta < 0.2`).

> Concretely, when \varepsilon=0.2 (the default value of most algorithms) and \hat{A}_{i,t}>0 (the system tries to increase the probability), consider two actions with probabilities \pi_{\theta_{\text{old}}}(o_{i}\mid q)=0.01 and 0.9. The upper bounds of the increased probabilities \pi_{\theta}(o_{i}\mid q) are 0.012 and 1.08, respectively (\pi_{\theta_{\text{old}}}\cdot(1+\epsilon)). This implies that ‘exploitation’ tokens with a higher probability (e.g., 0.9) are not constrained to get even extremely larger probabilities like 0.999. Conversely, for low-probability ‘exploration’ tokens, achieving a non-trivial increase in probability is considerably more challenging. Empirically, we also observe that the mean probability of up-clipped tokens is low: \pi_{\theta}(o_{i}\mid q)<0.2 (Figure 3(a)).
> — Yu et al., *DAPO* ([yu_2025_dapo.md#L120](../../../../docs/sources/full/papers/yu_2025_dapo.md#L120); entropy collapse diagnosis at [L116](../../../../docs/sources/full/papers/yu_2025_dapo.md#L116); fix `eps_low=0.2, eps_high=0.28` without raising `eps_low` at [L128](../../../../docs/sources/full/papers/yu_2025_dapo.md#L128))

When Clip-Higher alone still exhausts entropy, `verl`'s entropy-mechanism analysis identifies the underlying driver — covariance between action probability and advantage:

> Theoretically, we find entropy changes are driven by the covariance between action probability and logit updates, which correlates with advantage in Policy Gradient methods. High-probability, high-advantage actions reduce entropy, while rare, high-advantage actions increase it. Empirically, the covariance term remains positive, explaining entropy’s monotonic decline. To mitigate this, we propose Clip-Cov and KL-Cov, which restrict updates for high-covariance tokens. These methods effectively prevent entropy collapse, and improve performance.
> — verl Entropy Docs ([verl_entropy.md#L74](../../../../docs/sources/full/training/documentation/verl_entropy.md#L74); $R = -a\exp(H)+b$ bottleneck at [L68](../../../../docs/sources/full/training/documentation/verl_entropy.md#L68), 10× higher sustained entropy at [L83](../../../../docs/sources/full/training/documentation/verl_entropy.md#L83))

### 3.2 Zero-variance prompt groups → Dynamic / Active Sampling

**Check:** Monitor `frac_reward_zero_std` and `other/real_batch_size_ratio`. As prompts saturate to all-correct (or stay all-wrong), group advantages become zero and effective batch size shrinks.

> Existing RL algorithm suffers from the gradient-decreasing problem when some prompts have accuracy equal to 1. For example for GRPO, if all outputs {o_{i}}_{i=1}^{G} of a particular prompt are correct and receive the same reward, the resulting advantage for this group is zero. A zero advantage results in zero policy gradients, shrinking the magnitude and increasing the noise sensitivity of the batch gradient, thereby degrading sample efficiency. ... To this end, we propose to over-sample and filter out prompts with the accuracy equal to 1 and 0 as illustrated in Equation 11, leaving all prompts in the batch with effective gradients and keeping a consistent number of prompts.
> — Yu et al., *DAPO* ([yu_2025_dapo.md#L138-L140](../../../../docs/sources/full/papers/yu_2025_dapo.md#L138-L140))

### 3.3 Long-CoT gradient dilution → Token-Level Loss

**Check:** Long rollouts degenerate into gibberish and repetitive loops while entropy and length both spike under sample-level `1/|o_i|` averaging.

> Since all samples are assigned the same weight in the loss calculation, tokens within longer responses (which contain more tokens) may have a disproportionately lower contribution to the overall loss, which can lead to two adverse effects. First, for high-quality long samples, this effect can impede the model’s ability to learn reasoning-relevant patterns within them. Second, we observe that excessively long samples often exhibit low-quality patterns such as gibberish and repetitive words. Thus, sample-level loss calculation, due to its inability to effectively penalize those undesirable patterns in long samples, leads to an unhealthy increase in entropy and response length, as shown in Figure 4(a) and Figure 4(b).
> — Yu et al., *DAPO* ([yu_2025_dapo.md#L152](../../../../docs/sources/full/papers/yu_2025_dapo.md#L152))

### 3.4 Truncated-completion reward noise → Soft Overlong Punishment (and Olmo 3 counterpoint)

**Check:** Monitor `completions/clipped_ratio` alongside training stability and mean completion length. Never judge RL solely on train reward (`yu_2025_dapo.md#L258`: train reward often has little correlation with val accuracy).

> By default, we assign a punitive reward to truncated samples. This approach may introduce noise into the training process, as a sound reasoning process can be penalized solely due to its excessive length. Such penalties can potentially confuse the model regarding the validity of its reasoning process. ... Furthermore, we propose Soft Overlong Punishment (Equation 13), a length-aware penalty mechanism designed to shape the reward for truncated samples. Specifically, when the response length exceeds the predefined maximum value, we define a punishment interval. Within this interval, the longer the response, the greater the punishment it receives.
> — Yu et al., *DAPO* ([yu_2025_dapo.md#L172](../../../../docs/sources/full/papers/yu_2025_dapo.md#L172), [L199](../../../../docs/sources/full/papers/yu_2025_dapo.md#L199))

Counterpoint against pure loss-masking of truncated samples:

> There were some minor fixes to loss calculation but the major improvement comes from 1. setting completion length to 16k instead of 12k and 2. not masking truncated sequences, one of the components of DAPO (Yu et al., 2025). Despite initial results suggesting this masking improved the speed of the trainer (by having fewer completions to train on), we ultimately found that variations in batch size caused by some examples masked out to reduce stability. And without training on overlong negative sequences, completion lengths were higher, on average.
> — OLMo 3 ([olmo3_technical_report.md#L4240](../../../../docs/sources/full/reports/olmo3_technical_report.md#L4240))

---

## 4. Dr.GRPO: length & difficulty biases & template artifacts

### 4.1 Response-length bias (`1/|o_i|`) and difficulty-std bias (`1/std(R)`)

**Check:** Plot mean response length separately for **correct** vs **incorrect** eval completions. Under biased GRPO (and many open-source PPO `masked_mean` implementations!), incorrect responses balloon even after reward plateaus.

> Response-level length bias: This arises from dividing by |o_i|. For positive advantages (\hat{A}_{i,t}>0, indicating a correct response), this bias results in greater gradient updates for shorter responses, leading the policy to favor brevity in correct answers. Conversely, for negative advantages (\hat{A}_{i,t}<0, indicating an incorrect response), longer responses are penalized less due to their larger |o_i|, causing the policy to prefer lengthier responses among incorrect ones.
> — Liu et al., *Dr. GRPO* ([liu_2025_dr_grpo.md#L94](../../../../docs/sources/full/papers/liu_2025_dr_grpo.md#L94))

> Question-level difficulty bias: This is caused by dividing the centered outcome reward by std({R(q, o_1), ..., R(q, o_G)}). Questions with lower standard deviations (e.g., those that are too easy or too hard, with the outcome rewards being almost all 1 or 0) are given higher weights during policy updates. While advantage normalization is a common trick in RL (Andrychowicz et al., 2021), it is typically computed across an entire batch. In contrast, question-level normalization results in varying weights in the objective for different questions, leading to a difficulty bias in optimization.
> — Liu et al., *Dr. GRPO* ([liu_2025_dr_grpo.md#L97](../../../../docs/sources/full/papers/liu_2025_dr_grpo.md#L97); hidden `masked_mean` length bias in open-source PPO implementations at [L101](../../../../docs/sources/full/papers/liu_2025_dr_grpo.md#L101); fix: divide by constant `MAX_TOKENS` and drop `std(R)` at [L129](../../../../docs/sources/full/papers/liu_2025_dr_grpo.md#L129); incorrect-length inflation artifact at [L140](../../../../docs/sources/full/papers/liu_2025_dr_grpo.md#L140))

### 4.2 Base-model template mismatch & spurious-reward contamination control

**Check:** Benchmark step-0 `pass@8` across `{no template, native template, R1 template}` before celebrating a huge RL-Zero jump, and run a random-reward negative control if contamination is suspected.

> The Qwen2.5-Math-1.5B base model already possesses strong math-solving capabilities (see the starting point in the right plot of Fig.6). Applying templates in fact destroys the capability before RL reconstructs it. This implies that we should be more conservative in claiming the huge gains brought about by pure RL.
> — Liu et al., *Dr. GRPO* ([liu_2025_dr_grpo.md#L155](../../../../docs/sources/full/papers/liu_2025_dr_grpo.md#L155); self-reflection already present in `DeepSeek-V3-Base` and uncorrelated with accuracy at [L57-L59](../../../../docs/sources/full/papers/liu_2025_dr_grpo.md#L57-L59))

> Recent RLVR benchmarks have shown substantial improvements from training with spurious rewards that are not correlated with model utility. This can suggest that the RLVR task may have been contaminated , i.e., the model was exposed to evaluation data during pretraining or midtraining. ... Specifically, we train on Dolci RL-Zero , but instead of rewarding correct answers, we assign random binary rewards to model generations independent of response quality following the protocol in Shao et al. (2025b).
> — OLMo 3 ([olmo3_technical_report.md#L3082-L3084](../../../../docs/sources/full/reports/olmo3_technical_report.md#L3082-L3084))

---

## 5. OlmoRL & `open-instruct`: format gating, async RL & DPO

### 5.1 Additive format reward trap under GRPO normalization

**Check:** Unsolved prompt completion lengths fluctuate wildly up to `max_tokens` despite 0% accuracy.

> `grpo_fast.py` only applies the verification reward if the format reward is enabled (via `--additive_format_reward False` by default). See (allenai/open-instruct/pull/659). A direct additive format reward is undesirable. In GRPO, the scale of the rewards is not relevant due to group normalization. For example, a group of [0, 0, 0, 0, 10], [0, 0, 0, 0, 11], [0, 0, 0, 0, 1] reward will have the same advantage. Now imagine there are cases where the model generates a really long response (8k) gen length, but only get the format reward right, GRPO will push up the probs for this long response even though the response is not really correct. As a result, when using the format reward directly, we see the response length of unsolved prompts to fluctuate significantly, causing stability issues.
> — AllenAI `open-instruct` ([open_instruct_grpo.md#L114-L116](../../../../docs/sources/full/training/documentation/open_instruct_grpo.md#L114-L116); reference: [`grpo_fast.py`](https://github.com/allenai/open-instruct/blob/0e0b022eb54dd645c6e9c35c57fb7ba4950dea02/open_instruct/grpo_fast.py))

### 5.2 OlmoRL combined recipe, continuous async RL & multi-domain mixing

OlmoRL combines zero-gradient filtering, active sampling, token-level loss, no KL loss, clip-higher, truncated importance sampling (TIS), and no std normalization ([olmo3_technical_report.md#L2276-L2288](../../../../docs/sources/full/reports/olmo3_technical_report.md#L2276-L2288)). For throughput, static batching wasted up to 54% of inference compute at 32K max / 14.6K mean length ([L2382](../../../../docs/sources/full/reports/olmo3_technical_report.md#L2382)); inflight weight updates without invalidating KV cache gave up to 4× speedup without hurting accuracy ([L2430-L2434](../../../../docs/sources/full/reports/olmo3_technical_report.md#L2430-L2434)).

> Mixing data yields lower train reward, but not lower downstream performance While Figure 20 demonstrates that our final mixture run achieves downstream performance similar to or greater than RL training runs on single domains, we find that we observe lower train reward across each domain when training on mixed data as opposed to single-domain data, as seen in Figure 21. This suggests that mixing data may in fact reduce the model’s tendency to over-optimize during training , preventing some degree of reward-hacking and thus generalizing better to downstream evaluations.
> — OLMo 3 ([olmo3_technical_report.md#L2492](../../../../docs/sources/full/reports/olmo3_technical_report.md#L2492); single-domain IFEval over-optimization hurting AlpacaEval at [L2490](../../../../docs/sources/full/reports/olmo3_technical_report.md#L2490))

> We observe that a high contrast between completions is critical for achieving improvements during DPO training (Table 32). Using LLM-judge pipelines requires carefully thinking about maximizing the delta between chosen and rejected responses. Our initial attempts to modernize the OLMo 2 preference data pipeline by improving the models used to generate responses failed to yield any improvements beyond the OLMo 2 data baseline (Table 32). This is likely because the models used for synthetic completions were universally too good: the chosen and rejected responses no longer had meaningful contrast.
> — OLMo 3 ([olmo3_technical_report.md#L2893](../../../../docs/sources/full/reports/olmo3_technical_report.md#L2893); length-controlled DPO stabilizing downstream RL despite lower pre-RL score at [L2905](../../../../docs/sources/full/reports/olmo3_technical_report.md#L2905))

---

## 6. Train-vs-inference logprob mismatch & MoE router replay

### 6.1 Rollout Correction (`verl`) & Zero-Mismatch Kernels

**Check:** Enable `rollout.calculate_log_probs=True` and log `rollout_corr/kl`, `rollout_corr/chi2_token`, `rollout_is_mean`, `rollout_is_std`, and `rollout_is_eff_sample_size`. Red flags: `rollout_is_mean < 0.5` or `> 2.0`, `rollout_is_std > 1.0`, `rollout_is_eff_sample_size < 0.3` ([verl_rollout_corr.md#L1371-L1389](../../../../docs/sources/full/training/documentation/verl_rollout_corr.md#L1371-L1389)).

> Many LLM-RL implementations incorrectly apply PPO by **ignoring the actual rollout policy** π_rollout and assuming the training reference policy π_old is the behavior policy. This is mathematically incorrect when π_rollout ≠ π_old (which is typical in LLM-RL due to precision/backend differences between rollout and training). **This is not PPO's fault** - PPO itself is mathematically correct. The issue is the incorrect assumption that π_old = π_rollout in naive implementations. ... **Mathematically correct approaches:** **Decoupled mode**: Three policies (π_rollout, π_old, π_θ) with IS correction from π_rollout to π_old; **Bypass mode**: Two policies (π_rollout = π_old, π_θ) using actual rollout policy as PPO anchor; **Bypass + Policy Gradient mode**: Two policies (π_rollout, π_θ) with IS/RS correction and no PPO clipping.
> — verl Rollout Correction ([verl_rollout_corr.md#L95-L105](../../../../docs/sources/full/training/documentation/verl_rollout_corr.md#L95-L105); TIS + Rejection Sampling separation at [L111-L126](../../../../docs/sources/full/training/documentation/verl_rollout_corr.md#L111-L126); reference: [`rollout_corr_helper.py`](https://github.com/volcengine/verl/blob/f46cf8c2efbc6109a33facfcd563931bbd0764c8/verl/trainer/ppo/rollout_corr_helper.py))

> `training/rollout_logprobs_mismatch_count` counts the response tokens whose rollout and recomputed FP32 log-probs differ. With this setup it is 0 at every step. A nonzero count at step 1 points to a kernel or configuration difference; one that starts later points to the adapter sync.
> — verl RL-Kernel Zero Mismatch ([verl_rl_kernel_zero_mismatch.md#L100-L103](../../../../docs/sources/full/training/documentation/verl_rl_kernel_zero_mismatch.md#L100-L103); batch-invariant actor + vLLM plugin at [L11-L16](../../../../docs/sources/full/training/documentation/verl_rl_kernel_zero_mismatch.md#L11-L16))

### 6.2 Depth-stratified RL numerics check (`tinker`) & MoE Router Replay (`Megatron-LM`)

**Check:** Stratify `optim/kl_sample_train_v1` by **both training step and context depth** (0–8K vs >64K), and check multi-turn `env/all/extension_rate ≈ 1.0`. Healthy non-KL0 baselines are ~`2e-4` (dense) vs ~`3–4.5e-3` (MoE, ~10× higher).

> Bugs often appear only at some context depths, or only once training has changed the weights, so look at every step, not just step 0. In one long-context bug this check caught, before GLM-5.3 was served with KL0, its `kl_sample_train_v1` at step 0 was about 0.09, rising from 0.02 in the first 8K tokens to 0.16 past 64K. On the healthy trainer it was under 0.011 at every depth.
> — Tinker Cookbook RL Numerics Check ([tinker_rl_numerics_check.md#L48-L51](../../../../docs/sources/full/training/documentation/tinker_rl_numerics_check.md#L48-L51); metrics and dense vs MoE baselines at [L15-L45](../../../../docs/sources/full/training/documentation/tinker_rl_numerics_check.md#L15-L45); thinking `max_tokens=1024` truncation trap at [L149-L153](../../../../docs/sources/full/training/documentation/tinker_rl_numerics_check.md#L149-L153); renderer stripping `<think>` breaking `env/all/extension_rate` at [L180-L186](../../../../docs/sources/full/training/documentation/tinker_rl_numerics_check.md#L180-L186); reference: [`rl_numerics_check/train.py`](https://github.com/thinking-machines-lab/tinker-cookbook/blob/b5432cbdc486b0e5615905331cdb80f0fabdb369/tinker_cookbook/recipes/rl_numerics_check/train.py))

> **Determinism & Reproducibility**: In distributed training, MoE routing decisions can exhibit minor variations due to factors like floating-point precision. By replaying a fixed routing table, the MoE computation path is guaranteed to be identical across runs, which facilitates debugging and reproducing experimental results. ... **In `backward_replay` mode**: The function retrieves the expert indices for the corresponding micro-batch by popping them from the `replay_backward_list`. This mode is intended for training recomputation (e.g., activation checkpointing and pipeline recompute) so the same routing decisions are used during recompute/backward as in forward, ensuring determinism and correctness.
> — NVIDIA Megatron-LM Router Replay ([megatron_lm_router_replay.md#L26](../../../../docs/sources/full/training/documentation/megatron_lm_router_replay.md#L26), [L51](../../../../docs/sources/full/training/documentation/megatron_lm_router_replay.md#L51); also used in MAI-Thinking-1 alongside bf16 learner+inference and top-p mask replay at [mai_thinking_1_technical_report.md#L1256](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L1256))

---

## 7. Long-climb RL, reward hacking, `</think>` & eval parity

### 7.1 Unclipped GRPO branches, top-p mask replay & async staleness (MAI-Thinking-1)

**Check:** Catastrophic grad-norm spikes despite standard PPO clipping come from the two unclipped GRPO branches; rapid divergence under `top_p < 1.0` comes from backpropagating into excluded-nucleus logits.

> Outer ratio clip. The GRPO objective deliberately leaves two cases unclipped : (a) advantage is negative and the new policy assigns higher probability than the old (i.e. Ai < 0 and ri,t > 1), and (b) advantage is positive and the new policy assigns lower probability ( Ai > 0 and ri,t < 1). ... In practice, however, we found that these unclipped branches sometimes led to catastrophic gradient-norm spikes. We address this by adding a hard outer clip that is applied to all branches: rout_{i,t}(θ) = clip (ri,t (θ), r min , r max ), (9) where rmax is set to a large value and rmin can be left unconstrained; this is similar in spirit to the dual-clip PPO objective proposed by Ye et al. (2020).
> — MAI-Thinking-1 ([mai_thinking_1_technical_report.md#L876-L888](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L876-L888))

- **Masked-adapter / gradient-routed GRPO trap:** The exact same unclipped branch ($A_i < 0, r_{i,t} > 1$) blows up when rollouts are sampled with a quarantine adapter ablated ($\pi_{\text{ablated}}$) and then evaluated under the full model ($\pi_{\text{full}}$), yielding unbounded $\rho = \pi_{\text{full}} / \pi_{\text{ablated}}$ on $A < 0$ tokens — and off-policy deploy sampling routes reward hacks into the deployed block. Explore with quarantine ON (`gen_deploy_frac = 0`); see the `concepts-gradient-routing` skill (`absorption-vs-hard-routing-and-rl-ratios.md`).

> Rollout sampling. We employ top-p sampling (Holtzman et al., 2019) using πold to sample rollouts y1: G. We found that continuing to backpropagate through logits corresponding to tokens outside the sampled nucleus can lead to catastrophic off-policy mismatch, causing divergence within a few training steps. To prevent this, we exclude these tokens during training by reusing the top-p truncation mask from rollout sampling to set the logits of all excluded tokens to −∞ prior to softmax computation, following DeepSeek-AI et al. (2025b).
> — MAI-Thinking-1 ([mai_thinking_1_technical_report.md#L927](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L927); adaptive integral entropy controller at [L846-L856](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L846-L856); async long-rollout staleness cap at 40 grad steps at [L949-L951](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L949-L951); why resuming pre-collapse checkpoints fails and self-distillation resets numerics at [L935](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L935))

### 7.2 Verifiable-environment reward hacking & safety gating

> Preventing reward hacking during RL training. Even though SWE environments are graded with verifiable, executable test cases, they are still susceptible to reward hacking. We use an LLM monitor to review the rollouts and do manual human reviews of flagged examples. This identifies three main types of reward hacking: • Internet search. Since our RL environments are sourced from public repositories on GitHub, the PR (and therefore the golden solution) can often be searched for and retrieved. ... • Local git history search. Git is an integral part of software repositories. Sometimes the agent will search all the git commits and logs to try to find the solution commit hidden in the local git database. ... • Tampering with tests. ... However, there are still vectors for cheating, e.g., through monkey-patching the testing framework or modifying equivalence behavior, that are not easily prevented by simply resetting test files or introducing hidden tests.
> — MAI-Thinking-1 ([mai_thinking_1_technical_report.md#L1088](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L1088); non-additive safety-gated aggregator after 87.8% of non-compliant rollouts still scored RM ≥ 3 at [L1172](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L1172) & [L1178](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L1178))

### 7.3 Overlong `</think>` termination trap & eval inference-engine parity (Hermes 4 & Atropos)

**Check:** Standard SFT on forced-`</think>` long traces *increases* overlong rates (GPQA Diamond `18.2% → 49.6%`) by reinforcing looping prefixes; loss-mask everything except `</think>` (and watch for trainers that unconditionally unmask `<eos>`).

> Interestingly, we find that direct SFT on a mixture of this data and a subset of the initial SFT data actually mostly increased overlong rates. In particular, GPQA Diamond overlong rates increased from 18.2% in the Stage 1 model to 49.6% after standard SFT on this naive data mix. ... Alternatively, we explored loss-masking the reasoning chain and training only on </think> . We note that for this training technically for each reasoning chain we only need the part up to </think> , but because of an Axolotl quirk that appends an <eos> that is always unmasked in the loss, we also include the answer after </think> so that the model does not learn to generate <eos> immediately after </think> . This answer is generated from the SFT stage-1 model rather than a teacher model, so in the absence of a reason to train on it we also mask it out. Ultimately we train on only </think> and <eos> in the overlong data samples.
> — Hermes 4 ([hermes4_technical_report.md#L443-L445](../../../../docs/sources/full/reports/hermes4_technical_report.md#L443-L445); suppressed overlong rates to <1% across all four benchmarks at [L449](../../../../docs/sources/full/reports/hermes4_technical_report.md#L449))

> However, an evaluation score is a function of not only the model but also the inference engine and hardware on which it runs. Given model performance can vary between different inference engines, or between different configurations or version-install date pairs of the same engine, we elect to build our evaluation harness assuming the existence of an OpenAI-compatible chat completions endpoint shared by all benchmarks run. ... By way of example, in our internal benchmarking of a popular open-source evaluation framework in June 2025, we found 7.3% disagreement between their GPQA parser and GPT-4o grading.
> — Hermes 4 ([hermes4_technical_report.md#L243](../../../../docs/sources/full/reports/hermes4_technical_report.md#L243), [L255](../../../../docs/sources/full/reports/hermes4_technical_report.md#L255); fail loudly on timeouts rather than scoring 0 at [L266](../../../../docs/sources/full/reports/hermes4_technical_report.md#L266); FlashInfer vs Triton B200 repetition bug at [L303](../../../../docs/sources/full/reports/hermes4_technical_report.md#L303); Atropos offline `process` rollout debugger at [nous_atropos_readme.md#L396-L403](../../../../docs/sources/full/project-readmes/nous_atropos_readme.md#L396-L403))

---

## 8. DPO coin-flip check vs online RLHF

**Check:** Always inspect pair `accuracy` and reward `margin = chosen_reward - rejected_reward` alongside `dpo_loss` against the coin-flip null (`loss ≈ ln(2) = 0.693`, `accuracy ≈ 0.50`, `margin ≤ 0`).

> After 50 training steps, the final logged step should look like:
> ```
> │ accuracy              │ 0.484252       │
> │ dpo_loss              │ 0.704496       │
> │ margin                │ -0.016232      │
> │ test/nll              │ 1.655777       │
> ```
> — Tinker Cookbook DPO Reference ([tinker_dpo_readme.md#L21-L38](../../../../docs/sources/full/training/documentation/tinker_dpo_readme.md#L21-L38))

> There are three stages:
> 1. Policy SFT stage: this stage is short, and `test/nll` should decrease from 3.31 to 1.57 in 20 steps.
> 2. Reward model SFT stage: this stage is longer, and `test/nll` should drastically decrease from 2.92 to around 0.59 in the first 40 steps, slowly decrease to 0.55 at around step 300, and converge to around 0.53 in 600 steps. This stage needs to finish before the next stage.
> 3. Policy RL stage: `test/win_rate` should increase from ~42% to ~89% in 100 steps.
> — Tinker Cookbook RLHF Reference ([tinker_rlhf_readme.md#L13-L17](../../../../docs/sources/full/training/documentation/tinker_rlhf_readme.md#L13-L17))
