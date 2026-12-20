# Mid-Training, Long-Context Extension & Annealing Debugging

Companion to [transformers.md](transformers.md). Quote-first recipes, failure modes, and diagnostics for annealing mixes, multi-stage curricula, checkpoint souping, RoPE/YaRN context extension, document packing, and catastrophic-forgetting replay ratios.

## Symptom & decision router

| Symptom or decision | Section | Reference code to bisect against |
|---|---|---|
| Continual pretraining lags after Cosine; or decay-branch hurts | [1.1 WSD branching & LR floor for downstream RL](#11-wsd-branching-annealing-compensation--lr-floor-for-rl) | [OLMo-core `optim`](https://github.com/allenai/OLMo-core/tree/main/src/olmo_core/optim) |
| Need to screen candidate mid-training data cheaply | [2.1 Microanneals vs web-only baseline + post-SFT check](#21-microanneals-vs-web-only-baseline--integration-tests) | [OLMo-core](https://github.com/allenai/OLMo-core) |
| Math/code upsampling craters MMLU/GenQA, or small corpora diluted | [2.2 Multi-stage curriculum, domain trade-offs & epoch caps](#22-multi-stage-curriculum-domain-trade-offs--memorization-caps) | [SmolLM2 / nanotron](https://github.com/huggingface/smollm) |
| Base GSM8K drops to 0 after adding SFT/chat data in mid-training | [2.3 Special-token & code-format traps](#23-special-token--format-mismatch-traps-in-mid-training) | [OLMo-core](https://github.com/allenai/OLMo-core) |
| Run-to-run variance across annealing checkpoints | [3. Model souping / checkpoint averaging](#3-model-souping--checkpoint-averaging) | [OLMo-core](https://github.com/allenai/OLMo-core) |
| Short-context accuracy drops after RoPE scaling (`s > 8`) | [4.1 YaRN NTK-by-parts & attention temperature scaling](#41-yarn-ntk-by-parts-attention-temperature--why-pi-fails) | [OLMo-core `rope.py`](https://github.com/allenai/OLMo-core/blob/main/src/olmo_core/nn/rope.py) |
| Hybrid SWA + full-attention model underperforms on RULER | [4.2 Hybrid attention trap & Dynamic KV-cache bug](#42-hybrid-swa-layer-rule--dynamic-scaling-kv-cache-bug) | [OLMo-core `rope.py`](https://github.com/allenai/OLMo-core/blob/main/src/olmo_core/nn/rope.py) |
| Long-context RULER lags despite long training sequences | [4.3 Best-fit packing & intra-document attention masks](#43-best-fit-document-packing--intra-document-masking) | [Megatron-LM `context_parallel.md`](https://github.com/NVIDIA/Megatron-LM/blob/f5c3b49ae74ea7a569e5bb60dc321593d3e783bd/docs/user-guide/features/context_parallel.md) |
| End-of-context retrieval drops, or long-context mid-train is slow | [4.4 Progressive repacking, replay ratios & post-SFT forgetting](#44-progressive-repacking-replay-ratios--sft-forgetting) | [OLMo-core](https://github.com/allenai/OLMo-core) |
| Long-context PPL looks great while retrieval fails (or vice versa) | [4.5 Long-context eval traps (PPL vs retrieval, CoT interference)](#45-long-context-evaluation-traps) | [RULER / HELMET](https://github.com/NVIDIA/RULER) |

---

## 1. Learning-rate schedules, branching, and LR floors

### 1.1 WSD branching, annealing compensation & LR floor for RL

**Check:** Continuing from a Cosine-decayed checkpoint (`Cyclic-Cosine` or `Cosine-WSD`) lags `WSD-S` by `4e-2` in continual-training loss. Conversely, decaying pretraining LR too far (`0.01×` peak) can reduce post-RL performance even if base NLL looks slightly better.

> Our results show that WSD-S outperforms Cyclic-Cosine with a significant performance gap of 4e-2 (Figure 11). A common belief is that loss spiking after increasing the learning rate is the main cause of the performance loss in Cyclic-Cosine . However, this belief does not explain the advantage of WSD-S . We hypothesize that a model trained with a small learning rate for too long, as with Cosine, is implicitly hurt compared to a model trained with a large learning rate for the majority of the run, as with WSD or WSD-S . To show that the model trained with WSD is more suitable for continual training, we conducted ablation studies by interchanging the schedules in the latter half of the runs to create two new learning rates (Cosine-WSD and WSD -Cosine). Among the four runs, the model trained using WSD for the first half consistently achieved lower loss in continual learning, indicating that WSD produces models more suitable for continual learning, even after learning rate decay.
> — Wen et al., *WSD River Valley* ([wen_2024_wsd_river_valley.md#L531-L533](../../../../docs/sources/full/papers/wen_2024_wsd_river_valley.md#L531-L533))

> One of the motivations for this line of experimentation was to find out whether a higher learning rate would make the annealing step more effective. The conjecture is that the worse training loss during pretraining is compensated for when the learning rate decays to zero. ... The results show that a higher learning rate does make mid-training more effective, but it does so by exactly the amount that the pretraining is worse. All four variants show the same training loss at the end of the procedure, though the lowest setting lags behind the others by a small amount.
> — OLMo 2 ([olmo2_technical_report.md#L517](../../../../docs/sources/full/reports/olmo2_technical_report.md#L517), [L521-L523](../../../../docs/sources/full/reports/olmo2_technical_report.md#L521-L523); cutting off the cosine tail for linear decay to 0 at [L494](../../../../docs/sources/full/reports/olmo2_technical_report.md#L494))

> The learning rate follows a linear warmup of approximately 12 B tokens, then decays along a cosine schedule from a peak of 2 × 10 −4 to a minimum of 2 × 10 −5—a final-to-peak ratio of 0.1× rather than the more common 0.01 × as we found that decaying the LR less improved post-RL results.
> — MAI-Thinking-1 ([mai_thinking_1_technical_report.md#L493](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L493); mid-training continues without warmup from `2e-5 → 1e-5` then constant `1e-6` at [L539](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L539))

**Action:** Use WSD if branching into multiple mid-training runs, and never launch a decay branch right after a pretraining loss spike ([wen_2024_wsd_river_valley.md#L539](../../../../docs/sources/full/papers/wen_2024_wsd_river_valley.md#L539), [L554](../../../../docs/sources/full/papers/wen_2024_wsd_river_valley.md#L554)). When targeting downstream RL, validate the pretraining LR floor (`0.1×` vs `0.01×`) on an actual RL probe rather than base NLL alone.

---

## 2. Mid-training data mixes, curricula, formatting & forgetting

### 2.1 Microanneals vs web-only baseline & integration tests

**Check:** Never compare an annealed candidate mix only against the un-annealed base checkpoint — LR decay alone lifts scores. Always compare against a compute-matched **web-only microanneal** and verify winners survive full-mix integration + fast SFT.

> For a standard microanneal we use the following setup: 1) select a target dataset, 2) sample 5B tokens, 3) match this with 5B web tokens, 4) anneal on the resulting 10B mix. We then compare the performance of the resulting checkpoint against that of a baseline microanneal on 10B web-only data, for a cheap and efficient assessment of the impact of the dataset on base model performance, over and above the impact of continued training on web data alone.
> — OLMo 3 ([olmo3_technical_report.md#L1208](../../../../docs/sources/full/reports/olmo3_technical_report.md#L1208); OLMo 2 50/50 microanneal recipe at [olmo2_technical_report.md#L757-L759](../../../../docs/sources/full/reports/olmo2_technical_report.md#L757-L759); Llama 3 30/70 40B annealing screen at [llama3_herd_technical_report.md#L201](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L201))

> In parallel with the microanneal process, we conduct integration tests involving full annealing runs on candidate mixes for the 100B-token midtraining mix. These integration tests evaluate how candidate data sources perform when combined together; further, we can assesss effect of longer 100B midtrain runs (as compared to shorted, 5–10B tokens used in microanneals). Finally, checkpoints from integration runs can be quickly instruction-tuned and evaluated on the post-train eval suite; we use this additional step to verify that gains we observe in midtrain yield improvements beyond base model capabilities.
> — OLMo 3 ([olmo3_technical_report.md#L1214](../../../../docs/sources/full/reports/olmo3_technical_report.md#L1214))

Beware scale dependence: annealing on GSM8K/MATH train splits boosted Llama 3 8B by `+24.0%` / `+6.4%`, yet improvements on the 405B model were negligible ([llama3_herd_technical_report.md#L197](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L197)). Also decontaminate mid-training pools carefully — memorization is strongest late in training, and contaminated GSM8K with mismatched formatting actually *underperformed* decontaminated data in OLMo 3 ([olmo3_technical_report.md#L1428](../../../../docs/sources/full/reports/olmo3_technical_report.md#L1428)).

### 2.2 Multi-stage curriculum, domain trade-offs & memorization caps

**Check:** Monitor *both* target-domain (Math/Code) and off-domain (MMLU/MCQA/GenQA) evals on every mix change, and track the fraction of validation NLL drop coming from already-memorized tokens (`NLL < 0.01`).

> When building SmolLM2, we trained on 11 trillion tokens (approximately two epochs on our collected datasets), employing a multi-stage training approach instead of a fixed dataset mixture throughout pretraining. This design was guided by four key principles: (1) Performance-driven interventions , where we monitor evaluation metrics on key benchmarks and adapt dataset mixtures to address specific capability bottlenecks; (2) Upsampling high-quality math and code during the annealing phase , reserving datasets like FineMath and parts of Stack-Edu for the final stages to maximize their impact (Blakeney et al., 2024; Ai2, 2024); (3) Strategic introduction of medium-sized datasets , such as OWM, InfiMM-WebMath, and Stack-Edu, mid-training to avoid dilution by larger datasets early on; and (4) Avoiding excessive data repetition , in line with Muennighoff et al. (2023) we aimed to stay close to the recommended 4–5 epoch threshold for most datasets.
> — SmolLM2 ([smollm2_technical_report.md#L109](../../../../docs/sources/full/reports/smollm2_technical_report.md#L109); annealing mix kept 58% English web replay at [L144](../../../../docs/sources/full/reports/smollm2_technical_report.md#L144); stage-transition loss spike that persisted across rewinding/skipping batches yet recovered on evals at [L142](../../../../docs/sources/full/reports/smollm2_technical_report.md#L142))

> We see that training on our Gen-QA mix results in a substantial drop in math and code performance, while approximately matching the final mix in MC STEM , MC Non-STEM , and GenQA performance. By contrast, in our math-code-thinking mix, math and code performance substantially exceeds that of our final mix—however, MC STEM , MC Non-STEM , and GenQA performance take a notable hit. These results indicate that there are real tradeoffs when skewing toward certain of these domains over others during midtraining.
> — OLMo 3 ([olmo3_technical_report.md#L1332](../../../../docs/sources/full/reports/olmo3_technical_report.md#L1332); yet combining cross-domain instruction + thinking traces lifted every base cluster at [L1345](../../../../docs/sources/full/reports/olmo3_technical_report.md#L1345); OLMo 2 10% vs 35% math giving `61.0` vs `63.5` GSM* at [olmo2_technical_report.md#L776](../../../../docs/sources/full/reports/olmo2_technical_report.md#L776))

> Memorization‐aware epoch capping. In addition to filtering for quality, we cap data source exposure during mid-training to avoid overfitting sources that appear highly memorized by the end of pre-training. We estimate this using a per-source validation proxy: the fraction of validation loss improvement between two pre-training checkpoints that comes from tokens predicted with near-certainty (NLL < 0.01 ). A higher fraction indicates significant NLL reduction due to memorization or highly repeated structure. We assign stricter epoch caps during mid-training for such sources while allowing proportionally more exposure to those with smaller values.
> — MAI-Thinking-1 ([mai_thinking_1_technical_report.md#L475](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L475); quality-tiered code extension filtering + mixing file-level and repo-level formats at [L467-L471](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L467-L471))

### 2.3 Special-token & format-mismatch traps in mid-training

**Check:** If generative base-model evals suddenly crash to ~0 after adding instruction data to mid-training, inspect raw generations for spontaneously emitted unseen special tokens (`<|im_start|>`, `<|im_end|>`).

> Experiments show that when training on data containing chat templates and special tokens, models consistently output these special tokens at inference time, resulting in evaluation scores that are dramatically reduced (e.g. GSM8K drops from 49.43 to 0, and CruxEval drops from 32.89 to 18.91). Further analysis highlights that simply including a chat template, with ordinary text in place of special tokens, did not produce the same performance drop (46.02 on GSM8K and 29.65 on CruxEval), suggesting that this disruption in model behavior is not due to inclusion of a chat template more generally, but is rather due specifically to the introduction of special tokens to the embedding vocabulary when they have not been seen in pretraining. ... Since this is an undesirable behavior, we ultimately remove both the chat template and special tokens from our instruct data, and revert to simple newline-based formatting.
> — OLMo 3 ([olmo3_technical_report.md#L1349-L1351](../../../../docs/sources/full/reports/olmo3_technical_report.md#L1349-L1351))

> Recall that Tiny-GSM has answers written in the form of code, and that our pretraining mix is only 2% code. We run a microannealing run on a mixture using an inline-annotated form of TinyGSM and compare it to just the ‘Problem Solving’ MIND rewritten variant of TinyGSM. Relative to the baseline, the code version of TinyGSM degrades GSM* performance, while the rewritten version dramatically improves the performance. This suggests the power of rewriting as a tool to cheaply convert data to a more amenable form for training.
> — OLMo 2 ([olmo2_technical_report.md#L784](../../../../docs/sources/full/reports/olmo2_technical_report.md#L784))

---

## 3. Model souping / checkpoint averaging

**Check:** Naive weight averaging across 2–4 annealing runs (different data-order seeds or horizons) or Polyak averaging the final 3 checkpoints of long-context extension reliably lifts scores at 7B–405B — though verify on your eval suite (OLMo 3 saw strong gains at 32B and not at 7B, [olmo3_technical_report.md#L1451](../../../../docs/sources/full/reports/olmo3_technical_report.md#L1451)).

> Performing a naïve average of multiple model checkpoints trained with a different data order has been proven effective in both computer vision (Wortsman et al., 2022) and language modeling (Li et al., 2024) applications. We confirm the effectiveness of this approach, also known as model merging or “souping” , on six different mid-training mixes, as shown in Table 14. For all experiments, we find that merging 3 checkpoints annealed on three permutations of the same data mix consistently produces equal or better performance than any individual training run. Based on this evidence, we extensively use model merging to obtain our final OLMo 2 7B and 13B models. For OLMo 2 7B, we average three checkpoints trained on the 50B sample of Dolmino Mix 1124 . For OLMo 2 13B and 32B, we average four checkpoints: three trained on the 100B sample, and one trained on a 300B sample; we find this approach to be empirically better than averaging just the three 100B runs alone.
> — OLMo 2 ([olmo2_technical_report.md#L801-L805](../../../../docs/sources/full/reports/olmo2_technical_report.md#L801-L805); OLMo 3 32B midtrain & last-3 long-context soup at [olmo3_technical_report.md#L1430-L1432](../../../../docs/sources/full/reports/olmo3_technical_report.md#L1430-L1432) & [L1810-L1812](../../../../docs/sources/full/reports/olmo3_technical_report.md#L1810-L1812); Llama 3 Polyak averaging during final annealing at [llama3_herd_technical_report.md#L423](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L423))

---

## 4. Long-context extension: RoPE/YaRN, packing, masking & replay

### 4.1 YaRN: NTK-by-parts, attention temperature & why PI fails

**Check:** Uniform Position Interpolation (PI) degrades short-context quality past `s ≈ 8`, and blind NTK base scaling forces expensive empirical base search and hurts short-context benchmarks when overscaled.

> In the case of Positional Interpolation (PI), as we strech all dimensions equally by a factor s, it removes the high frequency components of RoPE. This degradation is worsened as the scaling factor s grows, and at some point, the network will not be able to recover. Previous fine-tunes (kaiokendev, 2023) (Chen et al., 2023) (Together.ai, 2023) (Quesnelle et al., 2023) using PI were only able to achieve a scaling factor of roughly s = 8 before the LLM’s outputs starts to degrade, even after fine-tuning. ... One main issue of this "NTK-aware" scaling is that it is very difficult to determine what optimal base should be used for an intended context extension by s times. The best base to use for "NTK-aware" interpolation usually has to be found empirically, which significantly increases the difficulty and cost of obtaining a successful fine-tuned model.
> — Peng et al., *YaRN* ([peng_2023_yarn.md#L113-L115](../../../../docs/sources/full/papers/peng_2023_yarn.md#L113-L115))

> Given these observations, we can see that it is important to not touch the dimensions that only encode relative positional information, as they are crucial for the network to distinguish the relative order of nearby tokens. Meanwhile, dimensions that only encode absolute positional information should always be interpolated, as larger distances will be out of distribution. ... In other words, • if the wavelength λ is much smaller than the context size L, we do not interpolate; • if the wavelength λ is equal to or bigger than the context size L, we want to only interpolate and avoid any extrapolation (unlike the previous "NTK-aware" method); • dimensions in-between can have a bit of both, similar to the "NTK-aware" interpolation.
> — Peng et al., *YaRN* ([peng_2023_yarn.md#L124](../../../../docs/sources/full/papers/peng_2023_yarn.md#L124); default Llama-family bounds `α=1, β=32` at [L134](../../../../docs/sources/full/papers/peng_2023_yarn.md#L134) & [L156](../../../../docs/sources/full/papers/peng_2023_yarn.md#L156))

> The reparametrization of RoPE as a set of 2D matrices has a clear benefit on the implementation of this attention scaling: we can instead use a "length scaling" trick which scales both qm and kn by a constant factor √(1/t) by simply scaling the complex rotary position embeddings by the same amount. With this, YaRN can effectively alter the attention mechanism without modifying its code. Furthermore, it has zero overhead during both inference and training, as rotary position embeddings are generated in advance and are reused for all forward passes.
> — Peng et al., *YaRN* ([peng_2023_yarn.md#L156-L179](../../../../docs/sources/full/papers/peng_2023_yarn.md#L156-L179); recommended Llama scale `sqrt(1/t) = 0.1 * ln(s) + 1`, FlashAttention-2 compatible)

### 4.2 Hybrid SWA layer rule & Dynamic Scaling KV-cache bug

**Check:** (1) In hybrid sliding-window + full-attention architectures, do **not** apply YaRN or RoPE base changes to SWA layers. (2) Under Dynamic Scaling at inference, compare cached vs uncached logits across position `L → L+100` to catch post-RoPE KV-caching bugs.

> We experiment with several methods for extending RoPE beyond the original pretraining context length, including adjusted base frequency scaling (Xiong et al., 2023; Rozière et al., 2024), position interpolation (Chen et al., 2023), and YaRN (Peng et al., 2023). Each approach is applied either to all RoPE instances or is restricted to RoPE used in full attention layers. We find that applying YaRN only to full attention layers yields the best overall performance.
> — OLMo 3 ([olmo3_technical_report.md#L1794](../../../../docs/sources/full/reports/olmo3_technical_report.md#L1794); also [L1455](../../../../docs/sources/full/reports/olmo3_technical_report.md#L1455); reference: [OLMo-core `rope.py`](https://github.com/allenai/OLMo-core/blob/main/src/olmo_core/nn/rope.py))

> We point out that in some implementations when the rotary position embeddings are cached, some care has to be taken in order to modify it for Dynamic Scaling with kv-caching. The correct implementation should cache the kv-embeddings before applying rotary position embeddings, as the RoPE of every token changes when s changes.
> — Peng et al., *YaRN* ([peng_2023_yarn.md#L185](../../../../docs/sources/full/papers/peng_2023_yarn.md#L185))

### 4.3 Best-fit document packing & intra-document masking

**Check:** Audit packed long-context batches for fraction of split documents and verify zero cross-document attention weights. Naive concatenate-then-split and cross-document attention look harmless at 4K–8K yet noticeably degrade long-context RULER scores.

> During pretraining and midtraining, we follow the standard approach of concatenating documents and splitting them into fixed-length training sequences. However, when extending the context length, this strategy produces training instances that are, on average, shorter than the underlying document length distribution. To address this, we adopt best-fit document packing (Ding et al., 2024), which reduces the number of split documents while adding a negligible amount of padding. Compared to the naive concatenate-then-split approach, best-fit packing yields substantially improved performance on long-context benchmarks.
> — OLMo 3 ([olmo3_technical_report.md#L1798](../../../../docs/sources/full/reports/olmo3_technical_report.md#L1798))

> Intra-document masking During long-context extension, we apply intra-document masking to ensure that each training sequence attends only to tokens originating from the same underlying document (Zhao et al., 2024b; Grattafiori et al., 2024). This prevents the model from being distracted by cross-document signals, which can otherwise introduce spurious attention patterns and degrade long-range performance.
> — OLMo 3 ([olmo3_technical_report.md#L1802](../../../../docs/sources/full/reports/olmo3_technical_report.md#L1802); corroborated by Llama 3 at [llama3_herd_technical_report.md#L209](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L209), using all-gather Context Parallelism over GQA to support arbitrary document masks at [L374](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L374))

### 4.4 Progressive repacking, replay ratios & SFT forgetting

**Check:** Do not pay for long-context MFU throughout mid-training; mid-train short, extend progressively at the end, keep **60–66% short-context replay** (or repack the same mix), and verify **end-of-context accuracy** and **post-SFT retention**.

> We experimented with a number of data mixture variants for the context extension phase, including up-weighting long-context documents and adjusting mixture ratios across domains. Ultimately, none of these modifications yielded meaningful improvements. The simplest approach—using the same data mixture as the preceding mid-training stage, re-packed at the target 256K sequence length—works well and is what we adopt for the final model.
> — MAI-Thinking-1 ([mai_thinking_1_technical_report.md#L1651](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L1651); also [L477](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L477))

> At 128K context, the progressive checkpoint matches the NLL of the full 1T-token 128K mid-training run, despite using far fewer tokens at long context lengths. ... This means there is no reason to pay for expensive long-context mid-training if a short extension phase at the end can achieve the same result. The figure supports a general recipe: mid-train at a short, MFU-friendly context length and extend at the end. ... The adaptation is remarkably fast: the vast majority of the NLL improvement occurs within the first 1–10% of training iterations, after which the curve plateaus.
> — MAI-Thinking-1 ([mai_thinking_1_technical_report.md#L1669](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L1669), [L1673](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L1673); asymmetric end-of-context accuracy drop before extension at [L1661](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L1661))

> We increase the supported context length in increments, pre-training until the model has successfully adapted to the increased context length. We assess successful adaptation by measuring whether (1) model performance on short-context evaluations has recovered completely and (2) the model perfectly solves “needle in a haystack” tasks up to that length. In Llama 3 405B pre-training, we increased context length gradually in six stages, starting from the original 8K context window and ending in the final 128K context window. This long-context pre-training stage was performed using approximately 800B training tokens.
> — Llama 3 ([llama3_herd_technical_report.md#L417-L419](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L417-L419))

> All models are pre-trained on hundreds of billions of tokens with a sequence length of 32,768 tokens. The long context corpus includes 75% of text between 16,384 to 32,768 tokens in length, and 25% of text between 4,096 to 16,384 in length. Following Qwen2.5 (Yang et al. 2024b), we increase the base frequency of RoPE from 10,000 to 1,000,000 using the ABF technique (Xiong et al. 2023). Meanwhile, we introduce YARN (Peng et al. 2023) and Dual Chunk Attention (DCA, An et al. 2024) to achieve a four-fold increase in sequence length capacity during inference.
> — Qwen3 ([qwen3_technical_report.md#L82](../../../../docs/sources/full/reports/qwen3_technical_report.md#L82))

**Replay ratios & post-SFT regression:** SmolLM2 kept 60% Stage-4 short mix + 40% long documents (RoPE `130k`) with near-zero short-context drop ([smollm2_technical_report.md#L150](../../../../docs/sources/full/reports/smollm2_technical_report.md#L150), [L162](../../../../docs/sources/full/reports/smollm2_technical_report.md#L162)). Watch for SFT silently erasing long context:

> Naively applying our existing SFT recipe with only short-context data resulted in significant regressions in long-context capabilities from pre-training, highlighting the need to incorporate long-context data in our SFT data mix. ... Through careful ablations, we observe that mixing 0.1% of synthetically generated long-context data with the original short-context data optimizes the performance across both short-context and long-context benchmarks. ... We observe that using only short context training data in DPO did not negatively impact long-context performance as long as the SFT model is high quality in long context tasks. We suspect this is due to the fact that our DPO recipe has fewer optimizer steps than SFT.
> — Llama 3 ([llama3_herd_technical_report.md#L622](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L622), [L628](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L628), [L632](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L632))

### 4.5 Long-context evaluation traps

**Check:** Never sign off a long-context checkpoint on perplexity alone *or* passkey retrieval alone, and benchmark reasoning models separately in non-thinking vs thinking mode with a thinking-token cap.

> Here we can observe that the lowest perplexity point alone does not provide a comprehensive depiction on the "effective context size" that an LLM can attend to. While the Code Llama 13b model exhibits increasing perplexity above 100k context lengths, it was still able to accurately retrieve the passkey at a context length of 128k. This suggest that while the output of Code Llama might start to degrade in quality above 100k context size, it is still able to maintain strong retrieval capabilities. In addition, as YaRN with s = 32 was trained for 200 more steps than YaRN with s = 16 while having a higher passkey accuracy with similar perplexity, we hypothesize that perplexity may not be a great indicator of whether an LLM is able to attend to all tokens and does not exhaustively determine long context performance.
> — Peng et al., *YaRN* ([peng_2023_yarn.md#L381](../../../../docs/sources/full/papers/peng_2023_yarn.md#L381))

> To enable length extrapolation, we utilize YARN (Peng et al. 2023) with a scaling_factor=4. In thinking mode, we set the thinking budget to 8192 tokens to mitigate overly verbose reasoning on the extremely long inputs. ... In thinking mode, the model’s performance slightly degrades. We hypothesize that the thinking content does not provide significant benefits for these retrieval tasks, which do not rely on reasoning and may instead interfere with the retrieval process.
> — Qwen3 ([qwen3_technical_report.md#L617](../../../../docs/sources/full/reports/qwen3_technical_report.md#L617), [L625](../../../../docs/sources/full/reports/qwen3_technical_report.md#L625))
