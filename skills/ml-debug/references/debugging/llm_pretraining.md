# Pre-training, Architecture, Optimizers, Scaling Laws & Data Debugging

Companion to [transformers.md](transformers.md). Quote-first failure modes, diagnostic signals, and working reference code for LLM pre-training, architecture stability, optimizers, scaling laws, and data/tokenization pipelines.

## Symptom & decision router

| Symptom or decision | Section | Reference code to bisect against |
|---|---|---|
| Growing grad norms preceding loss spikes as scale increases | [1.1 Post-sublayer RMSNorm + QK-Norm](#11-growing-gradient-norms--spikes-post-sublayer-rmsnorm--qk-norm) | [OLMo-core `attention`](https://github.com/allenai/OLMo-core/tree/main/src/olmo_core/nn/attention), [x-transformers](https://github.com/lucidrains/x-transformers) |
| Late-run softmax logit growth, or loss-kernel switch diverges | [1.2 Z-loss & fused-kernel backward parity](#12-softmax-logit-growth-z-loss--fused-kernel-backward-parity) | [OLMo-core `cross_entropy_loss.py`](https://github.com/allenai/OLMo-core/blob/main/src/olmo_core/nn/cross_entropy_loss.py) |
| Embedding norm shrinks while early-layer grad norms climb | [1.3 Embedding weight decay & post-emb norm](#13-embedding-weight-decay-shrinkage--post-embedding-norm) | [OLMo-core `optim`](https://github.com/allenai/OLMo-core/tree/main/src/olmo_core/optim) |
| Wide model diverges early, or FP16 `Q @ K^T` overflows | [1.4 Init scale & pre-matmul attention scaling](#14-initialization-scale--attention-pre-scaling) | [Megatron-LM](https://github.com/NVIDIA/Megatron-LM) |
| Sudden spike; step `t-1` batch looks normal or has repeats | [1.5 Repeated n-grams & delayed spike triggers](#15-data-induced-spikes-repeated-n-grams--delayed-triggers) | [OLMo-core](https://github.com/allenai/OLMo-core) |
| Resume "step-up spike", or BOS dataloader changes val loss | [1.6 Resume repetition & fake BOS loss drops](#16-resume-step-up-spikes--bos-dataloader-comparability) | [nanochat `dataloader.py`](https://github.com/karpathy/nanochat/blob/master/nanochat/dataloader.py) |
| FP8/NVFP4 diverges vs BF16, slow `torchao`, or Hopper `K>=4096` drift | [2.1 FP8/NVFP4 mixed precision & Megatron troubleshooting](#21-fp8-mixed-precision-high-precision-retention-tile-scaling--hopper-accumulation) | [Megatron-LM low-precision docs](https://github.com/NVIDIA/Megatron-LM/blob/f5c3b49ae74ea7a569e5bb60dc321593d3e783bd/docs/user-guide/features/low_precision_training.md), [TML 4-bit blog](https://thinkingmachines.ai/blog/end-to-end-4-bit-training/) |
| Loss differs across TP/PP/DP, per-rank grad clip bug, or silent MFU drops | [2.2 Distributed parity, local grad clip, stragglers & goodput](#22-parallelism-parity-local-grad-clipping--hardware-stragglers) | [nanochat `optim.py`](https://github.com/karpathy/nanochat/blob/master/nanochat/optim.py) |
| MoE routing collapses or aux loss hurts validation loss | [3.1 Auxiliary-loss-free MoE balancing](#31-auxiliary-loss-free--global-batch-moe-load-balancing) | [OLMo-core `moe/loss.py`](https://github.com/allenai/OLMo-core/blob/main/src/olmo_core/nn/moe/loss.py) |
| Looped / recursive-depth FLOPs mismatch or cross-loop norm drift | [3.2 Looped / recursive-depth transformers](#32-looped--recursive-depth-transformers) | [Wilson et al. arXiv:2609.19107](https://arxiv.org/abs/2609.19107), [Ouro arXiv:2510.25741](https://arxiv.org/abs/2510.25741) |
| Hyper-Connections / multi-stream residual explodes at scale | [3.3 Residual topology (mHC) & hybrid sparse attention](#33-residual-topology-mhc--hybrid-sparse-attention) | [mHC arXiv:2512.24880](https://arxiv.org/abs/2512.24880), [DeepSeek-V4 arXiv:2606.19348](https://arxiv.org/abs/2606.19348), [TorchTitan](https://github.com/pytorch/torchtitan) |
| AdamW early instability or late-run `eps` divergence | [4.1 AdamW epsilon](#41-adamw-epsilon-1e-8-vs-1e-5) | [nanochat `optim.py`](https://github.com/karpathy/nanochat/blob/master/nanochat/optim.py) |
| Optimal LR shifts with width, or μP implementation suspect | [4.2 μP coordinate check & reverse-μTransfer](#42-μp-scaling-coordinate-checking--reverse-μtransfer) | [microsoft/mup `coord_check.py`](https://github.com/microsoft/mup/blob/main/mup/coord_check.py) |
| Scaling weight decay or batch size with `N`, `D`, or `TPP` | [4.3 Power Lines: `τ_EMA`, weight decay & `B_opt`/`B_crit`](#43-power-lines-adamw-timescale-weight-decay--batch-size-scaling) | [nanochat `base_train.py`](https://github.com/karpathy/nanochat/blob/master/scripts/base_train.py) |
| WSD stable loss trails cosine, or decay-near-spike hurts | [4.4 WSD river valley & LR crossover traps](#44-wsd-river-valley-false-lr-crossovers--decay-near-spike) | [OLMo-core `optim`](https://github.com/allenai/OLMo-core/tree/main/src/olmo_core/optim) |
| Muon setup, `@torch.compile` stalls, small-proxy over-tuning | [4.5 Muon & small-proxy scale cliffs](#45-muon-torchcompile-traps--small-proxy-over-tuning) | [modded-nanogpt `train_gpt.py`](https://github.com/KellerJordan/modded-nanogpt/blob/4ea6b937337a4889b8cfe3f38a93d120048d8f71/train_gpt.py), [nanochat `optim.py`](https://github.com/karpathy/nanochat/blob/master/nanochat/optim.py) |
| Global MinHash dedup hurts quality, or noisy small-model evals | [5. Data curation, dedup, tokenization & eval SNR](#5-data-curation-deduplication-tokenization--small-scale-evals) | [FineWeb / datatrove](https://github.com/huggingface/datatrove) |

---

## 1. Architecture stability, norms, init, and data-induced spikes

### 1.1 Growing gradient norms & spikes: post-sublayer RMSNorm + QK-Norm

**Check:** Track L2 gradient norm over steps (not just loss). Gradual upward drift in grad norm accompanied by increasingly frequent grad spikes precedes loss divergence at larger width/depth.

> While OLMo-0424 achieved performance within expected ranges for its compute budget, the training dynamics were characterized by a couple of concerns: • Sudden spikes in the loss, and more frequently, in the gradient norm during training. In experiments, we found that increasing model size increased the frequency of spikes. Furthermore, our experiments revealed that more dramatic spikes in gradient norm often preceded training loss spikes. • Slow growth in the magnitude of the gradient norm over the training run. This was correlated with increasing frequency of spikes in the gradient norm (and training loss). Ultimately, a combination of these issues would lead to training divergence, making training at larger scales impossible.
> — OLMo 2 ([olmo2_technical_report.md#L297](../../../../docs/sources/full/reports/olmo2_technical_report.md#L297))

> Figure 7 shows the effect of applying the layer normalization to the outputs of the MLP and attention blocks instead of the inputs. We further apply another normalization, also RMSNorm, to the queries and keys in the attention block. In isolation, neither of these changes yield good results, but together they improve both the growth and the spikiness of the L2 norm of the gradient.
> — OLMo 2 ([olmo2_technical_report.md#L426](../../../../docs/sources/full/reports/olmo2_technical_report.md#L426); Figure 7 at [L442](../../../../docs/sources/full/reports/olmo2_technical_report.md#L442): gradient spike score drops from `0.108` to `0.069`)

> Besides, we remove QKV-bias used in Qwen2 (Yang et al. 2024a) and introduce QK-Norm (Dehghani et al. 2023) to the attention mechanism to ensure stable training for Qwen3.
> — Qwen3 ([qwen3_technical_report.md#L37](../../../../docs/sources/full/reports/qwen3_technical_report.md#L37))

> This paper proposes to l2 normalize the queries and keys along the head dimension before the dot product (cosine similarity), with the additional change of the scale being learned rather than static. The normalization prevents the attention operation from overflowing, and removes any need for numerical stability measures prior to softmax. Both are perennial problems when training transformers.
> — Phil Wang, `x-transformers` ([lucidrains_x_transformers_readme.md#L1230](../../../../docs/sources/full/project-readmes/lucidrains_x_transformers_readme.md#L1230); Sandwich Norm at [L1108](../../../../docs/sources/full/project-readmes/lucidrains_x_transformers_readme.md#L1108))

**Action:** Pair RMSNorm on Q/K projections with reordered post-sublayer RMSNorm (`h = x + RMSNorm(Attn(x))`, `h = h + RMSNorm(MLP(h))`) or Sandwich Norm — do not ablate post-sublayer norm without QK-Norm. Verify that L2 grad norm stays flat across 10k+ steps.

### 1.2 Softmax logit growth, z-loss & fused-kernel backward parity

**Check:** Monitor `log Z` (softmax log-normalizer) over training. Never swap loss kernels mid-run on forward-pass parity alone; check backward gradients in BF16/FP32.

> Following Chowdhery et al. (2022), Chameleon Team (2024), and Wortsman et al. (2023), we apply z-loss regularization by adding 10 −4 ⋅ log 2 Z to our loss function, where Z is the denominator in the softmax over the logits. This discourages the activations in the final softmax from growing too large, improving the stability of the model. Figure 8 shows a stark difference between the z-loss implementation of the popular Flash Attention library (Dao, 2024), and an implementation using only Python primitives. Apart from the attention mechanism it is known for, Flash Attention also provides an optimized implementation of cross-entropy loss, which includes a version of z-loss. To retain flexibility in settings that are not compatible with Flash Attention, we have a separate implementation written in PyTorch. Both implementations produce the same result in the forward pass, but exhibit different behavior in the backward pass. We suspect the root cause lies in differences in precision. In our experiments, this does not affect cross entropy loss during training, or the model’s performance on downstream tasks. However, out of an abundance of caution we abandon the fork with custom z-loss implementation and re-train from the original point of divergence. During a training run we cannot switch implementations safely, so we avoid doing so as much as possible.
> — OLMo 2 ([olmo2_technical_report.md#L446](../../../../docs/sources/full/reports/olmo2_technical_report.md#L446))

Logit softcapping (`tanh(logits / cap) * cap`) is an alternative used in Gemma 2 and nanochat, with a clear caveat on scaling:

> Quick experiment to tune logit softcap on d24 scale. Tried 5..30. 5 was terrible, the rest of them were all about equal with the exception of 20, which was the best. Minor but solid improvement: val loss improved by ~1e-3 (0.716 -> 0.715). Setting as default.
> — Karpathy, `nanochat` ([karpathy_nanochat_experiments.md#L141](../../../../docs/sources/full/training/karpathy_nanochat_experiments.md#L141))

> Also, I would agree that some of the methods used in the speedrun are unlikely to scale, particularly those which *impose additional structure* on the network, such as logit softcapping.
> — Keller Jordan, `modded-nanogpt` ([kellerjordan_modded_nanogpt_readme.md#L359](../../../../docs/sources/full/project-readmes/kellerjordan_modded_nanogpt_readme.md#L359))

**Action:** Use z-loss (`1e-4` in OLMo 2, `1e-5` in OLMo 3; reference: [OLMo-core `cross_entropy_loss.py`](https://github.com/allenai/OLMo-core/blob/main/src/olmo_core/nn/cross_entropy_loss.py)) and lock one kernel for the entire run. If using logit softcap, keep cap ~15–20 (never 5) and test transfer at target scale.

### 1.3 Embedding weight decay shrinkage & post-embedding norm

**Check:** Log token-embedding L2 norm separately. Monotonic shrinkage alongside climbing global grad norm signals LayerNorm Jacobian amplification in early layers.

> OLMo uses a standard formulation of weight decay, where every parameter is multiplied by 1 − (0.1 ⋅ lr ) at every step. This regularization term discourages parameters from growing too large, but in the case of token embeddings it overshoots the mark and results in very small embeddings. As discussed by Takase et al. (2024), small embeddings can produce large gradients in early layers because the Jacobian of layer _norm (x) w.r.t. x is inversely proportional to ∥x∥, and, in early layers, the norm of the residual stream is essentially the norm of the embeddings. We experiment with the full range of remedies discussed in Takase et al. (2024), but found that they impacted the speed of convergence. Instead, we simply turn off weight decay for embeddings and observe that embedding norms settle in a healthy region as training progresses.
> — OLMo 2 ([olmo2_technical_report.md#L473-L477](../../../../docs/sources/full/reports/olmo2_technical_report.md#L473-L477); Figure 10 at [L482](../../../../docs/sources/full/reports/olmo2_technical_report.md#L482): spike score drops from `0.16` to `0.092`)

**Action:** Exclude token embeddings (and norm weights/biases) from AdamW weight decay; alternatively use `post_emb_norm` or `l2norm_embed` (never both, per [lucidrains_x_transformers_readme.md#L366-L368](../../../../docs/sources/full/project-readmes/lucidrains_x_transformers_readme.md#L366-L368)).

### 1.4 Initialization scale & attention pre-scaling

**Check:** Inspect per-layer activation and gradient norms at step 0 before launching. Wide models diverge early under default `std=0.02` in pre-norm SP, and FP16 `Q @ K^T` overflows if scaling happens after the matmul.

> Correctly initializing the initial distribution of the tensors can have a tremendous impact on training's stability. The `std` value isn't fixed and depends on the hidden dimension size. This proved to be a very crucial setting in our pre-BLOOM 104B experiments and we couldn't break past the first few thousands iterations until we figured out that the 0.02 default `--init-method-std` in Megatron-LM was a way too big for our model.
> — Stas Bekman ([bekman_ml_engineering_instabilities.md#L21-L23](../../../../docs/sources/full/debugging/bekman_ml_engineering_instabilities.md#L21-L23); BLOOM-176B used `sqrt(1/(NHIDDEN*3)) = 0.00482` at [L37](../../../../docs/sources/full/debugging/bekman_ml_engineering_instabilities.md#L37))

> Specifically this line shows that the `norm_factor` may be multiplied after the Query * Key matrix multiplication. If the dim of Q and K are very large, the output may blow up and the `norm_factor` won't be able to save it. Proposal: move the `norm_factor` inward, so Q and K are scaled down before matrix multiply:
> — Stas Bekman ([bekman_ml_engineering_instabilities.md#L52-L54](../../../../docs/sources/full/debugging/bekman_ml_engineering_instabilities.md#L52-L54))

Under OLMo 2's reordered post-norm + QK-Norm, uniform `N(0, 0.02)` outperformed depth-scaled `1/sqrt(2 * d_model * layer_idx)` because gradient norms positively correlated with `sqrt(d_model)` across widths ([olmo2_technical_report.md#L361](../../../../docs/sources/full/reports/olmo2_technical_report.md#L361), [L416](../../../../docs/sources/full/reports/olmo2_technical_report.md#L416)).

### 1.5 Data-induced spikes (repeated n-grams) & delayed triggers

**Check:** When a grad or loss spike hits, inspect batches across dozens of steps *preceding* the spike, not just step `t-1`, and scan for long repeated n-gram sequences.

> Data can be a cause of both gradient norm and loss spikes. When investigating training batches at which spikes occurred, we found a high prevalence of instances containing long, repeated n-gram sequences.
> — OLMo 2 ([olmo2_technical_report.md#L340](../../../../docs/sources/full/reports/olmo2_technical_report.md#L340); non-deterministic across scale/order at [L344](../../../../docs/sources/full/reports/olmo2_technical_report.md#L344))

> At data curation time (Section §2.4), we apply a filter that removes all documents with a sequence of 32 or more repeated n-grams, where an n-gram is any span of 1 to 13 tokens. We also implement an additional safeguard in the trainer that detects these sequences during data loading and masks them when computing the loss. Figure 3 shows the effect of masking the loss of input sequences containing repeated n-grams. This intervention results in a clear mitigation—though not complete elimination—of gradient spikes. It had no effect on the slow growth in gradient norm.
> — OLMo 2 ([olmo2_technical_report.md#L357](../../../../docs/sources/full/reports/olmo2_technical_report.md#L357))

> While one would suspect that the batch before the spike was the trigger, but if you were to study that batch's contents you are likely to find nothing unusual - quite often the problem starts developing many steps before and then most of the sudden it happens. But also it might not be easy to study the batch, since it could amount to a size of a book when the global batch size and the sequence lengths are huge.
> — Stas Bekman ([bekman_ml_engineering_instabilities.md#L158](../../../../docs/sources/full/debugging/bekman_ml_engineering_instabilities.md#L158))

### 1.6 Resume step-up spikes & BOS dataloader comparability

**Check:** If loss stays smoothly low after a checkpoint resume and then suddenly "steps up" to a permanently higher level, your dataloader restarted from step 0 and re-fed memorized batches.

> There was no real spike in the two earlier runs. The loss never went up in the first place. In both resumes it was under-reporting loss due to an exactly repeated data and then it reached data it hasn't seen before and started reporting correctly. In other words it was overfitting and reporting a false loss. The cause of the problem is data repetition, and since it clearly memorised some of it, it was reporting a better loss. The problem came from pytorch-lightning not handling resumes correctly wrt DataSampler automatically - basically every time you resume you start your data stream from scratch.
> — Stas Bekman ([bekman_ml_engineering_instabilities.md#L257-L261](../../../../docs/sources/full/debugging/bekman_ml_engineering_instabilities.md#L257-L261))

> Do note that switching to the BOS dataloader changes the validation loss and makes all previous experiments not comparable in absolute value of the loss, because we have a lot fewer "confusing" tokens in the train/val batches. All tokens can look back and find the BOS token and have the full context of that document to make predictions. Therefore, the loss appears lower but this is "fake" to some extent, and the expectation is that the vast majority of relative comparisons done so far would agree with those before and after this change.
> — Karpathy, `nanochat` ([karpathy_nanochat_experiments.md#L814](../../../../docs/sources/full/training/karpathy_nanochat_experiments.md#L814))

**Action:** Run a forced save-and-resume test before launch and assert the first post-resume batch token IDs match the next unseen batch of an uninterrupted run. Re-baseline val loss whenever packing or BOS alignment changes.

---

## 2. Low precision (FP8 / BF16) and distributed numerical failures

### 2.1 FP8 mixed precision: high-precision retention, tile scaling & Hopper accumulation

**Check:** Compare FP8 loss curve against a matched BF16 baseline (target `<0.25%` relative error). Watch for divergence at large inner dim (`K >= 4096`), around ~300B tokens under block-wise `Dgrad` quantization, or early spikes under `tensorwise`/`mxfp8`.

> For this reason, after careful investigations, we maintain the original precision (e.g., BF16 or FP32) for the following components: the embedding module, the output head, MoE gating modules, normalization operators, and attention operators. These targeted retentions of high precision ensure stable training dynamics for DeepSeek-V3. To further guarantee numerical stability, we store the master weights, weight gradients, and optimizer states in higher precision.
> — DeepSeek-V3 ([deepseek_v3_technical_report.md#L349](../../../../docs/sources/full/reports/deepseek_v3_technical_report.md#L349))

> However, we observe that the accumulation precision of FP8 GEMM on NVIDIA H800 GPUs is limited to retaining around 14 bits, which is significantly lower than FP32 accumulation precision. This problem will become more pronounced when the inner dimension K is large (Wortsman et al., 2023), a typical scenario in large-scale model training where the batch size and model width are increased. Taking GEMM operations of two random matrices with K = 4096 for example, in our preliminary test, the limited accumulation precision in Tensor Cores results in a maximum relative error of nearly 2%. Despite these problems, the limited accumulation precision is still the default option in a few FP8 frameworks (NVIDIA, 2024b), severely constraining the training accuracy.
> — DeepSeek-V3 ([deepseek_v3_technical_report.md#L369](../../../../docs/sources/full/reports/deepseek_v3_technical_report.md#L369); fix: promote partial sums to FP32 every `N_C=128` elements / 4 WGMMAs at [L373](../../../../docs/sources/full/reports/deepseek_v3_technical_report.md#L373), online `1x128` activation tile / `128x128` weight block scaling at [L361](../../../../docs/sources/full/reports/deepseek_v3_technical_report.md#L361) & [L381](../../../../docs/sources/full/reports/deepseek_v3_technical_report.md#L381))

> Specifically, block-wise quantization of activation gradients leads to model divergence on an MoE model comprising approximately 16B total parameters, trained for around 300B tokens. We hypothesize that this sensitivity arises because activation gradients are highly imbalanced among tokens, resulting in token-correlated outliers (Xi et al., 2023). These outliers cannot be effectively managed by a block-wise quantization approach.
> — DeepSeek-V3 ([deepseek_v3_technical_report.md#L1315](../../../../docs/sources/full/reports/deepseek_v3_technical_report.md#L1315))

Megatron-LM's FP8/FP4 escalation ladder ([megatron_lm_low_precision_training.md#L205-L209](../../../../docs/sources/full/training/documentation/megatron_lm_low_precision_training.md#L205-L209), [L331-L336](../../../../docs/sources/full/training/documentation/megatron_lm_low_precision_training.md#L331-L336)):

> - **Loss spikes early in training** — Enable `--first-last-layers-bf16`, bump `--num-layers-at-{start,end}-in-bf16`, and/or raise `--fp8-margin`. Switching from `tensorwise` / `mxfp8` to `delayed` provides a more conservative baseline.
> - **Slow convergence vs. BF16** — Verify your recipe matches the hardware table above; mismatched recipes silently fall back to slower paths.
> — NVIDIA Megatron-LM ([megatron_lm_low_precision_training.md#L331-L336](../../../../docs/sources/full/training/documentation/megatron_lm_low_precision_training.md#L331-L336); final fallback `--fp8-wgrad=False` at [L209](../../../../docs/sources/full/training/documentation/megatron_lm_low_precision_training.md#L209))

On Blackwell GPUs, full 4-bit (`NVFP4`) training hurts compute efficiency because backward passes are sensitive to quantization bias; keep backward passes in `MXFP8` with stochastic rounding and apply `NVFP4` to MoE forward passes and communication:

> In training Inkling 2 Small, we made the following decisions: NVFP4 precision in the expert layers for forward passes, bolstered by a dedicated kernel. MXFP8 precision for backward passes with re-quantization and stochastic rounding, techniques for reducing gradient bias. Quantization techniques for accelerating GPU communications, which alleviated a bottleneck that surfaced after we sped up computation. ... In our largest jobs, this recipe provides us with an 8% wall-clock speedup in pretraining and a 20% speedup in RL over full MXFP8 training. ... However, our initial experiments with full NVFP4 training resulted in very large hits to our model’s CE, degrading accuracy beyond what we were willing to accept.
> — Thinking Machines Lab, [*End-to-End 4-Bit Training*](https://thinkingmachines.ai/blog/end-to-end-4-bit-training/) (block-16 `NVFP4` with E4M3 scales + FP32 tensor scale)

On smaller PyTorch/`torchao` runs, `torch.compile` is mandatory (without it FP8 is 4× slower due to unfused scaling ops, [karpathy_nanochat_experiments.md#L357](../../../../docs/sources/full/training/karpathy_nanochat_experiments.md#L357)) and raw tok/s overstates real speedup once matched to equal loss (~17% tok/s became ~5% equal-loss speedup at `d24`, [L369](../../../../docs/sources/full/training/karpathy_nanochat_experiments.md#L369)). Prefer explicit casts over `torch.amp.autocast` when debugging precision ([L87](../../../../docs/sources/full/training/karpathy_nanochat_experiments.md#L87)).

### 2.2 Parallelism parity, local grad clipping & hardware stragglers

**Check:** Run a short loss-parity test across TP/PP/DP layouts. If not using DDP, verify gradient norm is all-reduced *before* clipping.

> By comparing training loss between different parallelism setups, we fixed several numerical issues that impact training stability. To ensure training convergence, we use FP32 gradient accumulation during backward computation over multiple micro-batches and also reduce-scatter gradients in FP32 across data parallel workers in FSDP. For intermediate tensors, e.g., vision encoder outputs, that are used multiple times in the forward computation, the backward gradients are also accumulated in FP32.
> — Llama 3 ([llama3_herd_technical_report.md#L388](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L388))

> **Bug Found:** Original implementation clipped local gradients before sync. Since this codebase doesn't use DDP (gradient sync is in the optimizers), each rank was clipping based on its own local norm. Fixed on the branch with proper distributed all-reduce.
> — Karpathy, `nanochat` ([karpathy_nanochat_experiments.md#L1094](../../../../docs/sources/full/training/karpathy_nanochat_experiments.md#L1094))

> Data transfer over NVLink typically occurs through load/store operations issued by CUDA kernels, and failures in either the remote GPU or NVLink connectivity often manifest as stalled load/store operations within CUDA kernels without returning a clear error code. ... Sometimes, hardware issues may cause still-functioning but slow stragglers that are hard to detect. Even a single straggler can slow down thousands of other GPUs, often appearing as functioning but slow communications.
> — Llama 3 ([llama3_herd_technical_report.md#L401](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L401); 78% of 466 unexpected interruptions were hardware-related)

Once crash restarts are automated, silent MFU degradation becomes the largest remaining goodput loss; alert on MFU drops even when the job keeps stepping, and keep a bitwise-deterministic mode (ordered reductions, disabling NVLink SHARP, [mai_thinking_1_technical_report.md#L735-L751](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L735-L751)) for isolating numerical regressions:

> MAI-Base-1 pre-training run reached 90.0% goodput at 8K GPUs, despite being larger than earlier pre-training runs. Total overhead dropped to 51 hours. Recomputation, the time spent reproducing previously-computed steps after falling back to a checkpoint, fell to 6.5 hours, only 15% of overhead. Non-stepping time dropped to 14 hours, or 27% indicating that the system became much better at staying alive, avoiding repeated rework, and recovering without long manual intervention. However, the final run also showed the next bottleneck clearly. MFU drop overhead became the largest single remaining category, at 18 hours and 35% of overhead. This was driven by checkpointing, network degradation, memory pressure, and hardware health transitions.
> — MAI-Thinking-1 ([mai_thinking_1_technical_report.md#L1423](../../../../docs/sources/full/reports/mai_thinking_1_technical_report.md#L1423))

---

## 3. Architecture decisions: MoE balancing & multi-token prediction

### 3.1 Auxiliary-loss-free & global-batch MoE load balancing

**Check:** Monitor per-expert token load across the *batch* alongside validation loss and per-domain expert specialization. Sequence-wise auxiliary loss suppresses domain specialization and trades off against perplexity.

> For MoE models, an unbalanced expert load will lead to routing collapse (Shazeer et al., 2017) and diminish computational efficiency in scenarios with expert parallelism. Conventional solutions usually rely on the auxiliary loss (Fedus et al., 2021; Lepikhin et al., 2021) to avoid unbalanced load. However, too large an auxiliary loss will impair the model performance (Wang et al., 2024a). To achieve a better trade-off between load balance and model performance, we pioneer an auxiliary-loss-free load balancing strategy (Wang et al., 2024a) to ensure load balance.
> — DeepSeek-V3 ([deepseek_v3_technical_report.md#L214](../../../../docs/sources/full/reports/deepseek_v3_technical_report.md#L214))

> Note that the bias term is only used for routing. The gating value, which will be multiplied with the FFN output, is still derived from the original affinity score s_{i,t}. During training, we keep monitoring the expert load on the whole batch of each training step. At the end of each step, we will decrease the bias term by \gamma if its corresponding expert is overloaded, and increase it by \gamma if its corresponding expert is underloaded, where \gamma is a hyper-parameter called bias update speed.
> — DeepSeek-V3 ([deepseek_v3_technical_report.md#L220](../../../../docs/sources/full/reports/deepseek_v3_technical_report.md#L220); `gamma=0.001` then `0.0` for final 500B tokens, with tiny sequence guardrail `alpha=1e-4` at [L491](../../../../docs/sources/full/reports/deepseek_v3_technical_report.md#L491); batch-wise vs sequence-wise specialization at [L595](../../../../docs/sources/full/reports/deepseek_v3_technical_report.md#L595))

Qwen3 likewise adopts global-batch load balancing loss without shared experts ([qwen3_technical_report.md#L39](../../../../docs/sources/full/reports/qwen3_technical_report.md#L39)). For multi-token prediction, DeepSeek-V3 predicts sequential additional tokens preserving the causal chain ([deepseek_v3_technical_report.md#L248](../../../../docs/sources/full/reports/deepseek_v3_technical_report.md#L248)). For trillion-scale MoE outlier spikes that recur after rollbacks, DeepSeek-V4 adds **Anticipatory Routing** (computing routing indices from historical weights $\theta_{t-\Delta t}$ while updating $\theta_t$ to break routing-outlier feedback loops) and **SwiGLU Clamping** ([DeepSeek-V4 §4.2.3](https://arxiv.org/html/2606.19348v1)); MAI-Base-2 adds global activation-gradient clipping alongside weight-gradient clipping.

### 3.2 Looped / recursive-depth transformers

**Check:** Report both unique active parameters (`N_act`) and effective active parameters across loops (`N_eff`), and compute FLOPs and MFU with `6 * N_eff * D`; omitting the loop multiplier distorts iso-FLOP and MFU comparisons by `1.5×–2×`. Log residual-stream norms per loop iteration to catch cross-loop drift, and verify KV-cache slots do not alias across passes during inference.

> Although not typically used in this way, looping, also known as recursive depth, provides a mechanism for model growth, by increasing the number of loops during training. Model growth, with and without shared weights, provides the biggest changes to the scaling exponents. In particular, a 7.4B model growth architecture matches GPT-3 13B on CORE with roughly 20× less compute, and has compute efficiency gains that increase with scale. Moreover, simply using a boundary operator in a vanilla transformer, which normalizes and injects an earlier block, also provides an exponent increase, although to a lesser extent.
> — Wilson et al., [*How Model Growth, Recursion, and Boundary Operators Influence Scaling Exponents*](https://arxiv.org/abs/2609.19107)

Open-weight prelude–loop–coda references across scales: ByteDance [Ouro (`arXiv:2510.25741`)](https://arxiv.org/abs/2510.25741) (1.4B/2.6B over 7.7T tokens, matching up to 12B baselines via "superior knowledge manipulation capabilities" rather than larger knowledge capacity), Thinking Machines [Inkling 2 Mini](https://thinkingmachines.ai/news/inkling-2-mini/) (24L with middle 12L×3 beat looping the last 12L on 27/28 evals at `1.51–1.91×` vs `1.24–1.36×` compute-equivalent gain, using gated cross-loop block residuals; looping improved reasoning without adding factual memory), and Zhipu `GLM-5.4` (26 prelude + 28×2 looped + 24 coda = 106 effective layers).

### 3.3 Residual topology (mHC) & hybrid sparse attention

**Check:** When replacing standard residual connections with widened multi-stream Hyper-Connections (HC), verify the residual-mixing matrix preserves identity mapping; unconstrained HC breaks identity mapping and causes late-run instability at scale.

> While yielding substantial performance gains, this diversification fundamentally compromises the identity mapping property intrinsic to the residual connection, which causes severe training instability and restricted scalability, and additionally incurs notable memory access overhead. To address these challenges, we propose Manifold-Constrained Hyper-Connections (mHC), a general framework that projects the residual connection space of HC onto a specific manifold to restore the identity mapping property, while incorporating rigorous infrastructure optimization to ensure efficiency.
> — DeepSeek-AI, [*mHC: Manifold-Constrained Hyper-Connections*](https://arxiv.org/abs/2512.24880)

For million-token context MoEs and hybrid linear+full attention architectures, check [DeepSeek-V4 (`arXiv:2606.19348`)](https://arxiv.org/abs/2606.19348) (Compressed Sparse Attention + Heavily Compressed Attention cutting 1M-context single-token FLOPs to 27% and KV cache to 10% of V3.2, combined with mHC and Muon across >32T tokens) and PyTorch [TorchTitan](https://github.com/pytorch/torchtitan) (FSDP2/TP/MoE reference implementations including Qwen3.5 hybrid GatedDeltaNet + full attention).

---

## 4. Optimizers, schedules & hyperparameter scaling

### 4.1 AdamW epsilon (`1e-8` vs `1e-5`)

**Check:** Verify your codebase did not silently default `eps=1e-5`; elevated early grad norms or late-run Adam divergence spikes point directly to `eps` being too large relative to second-moment estimates.

> Figure 9 shows the result of decreasing the AdamW ϵ from 10 −5 to 10 −8. 10 −8 is the default in PyTorch, but some popular LM training code bases come with a default of 10 −5. The lower value allows for larger updates early in training, and helps the model learn faster during a period where we’ve typically seen a lot of instability. As a result, the gradient norm settles much more quickly and remains permanently lower.
> — OLMo 2 ([olmo2_technical_report.md#L456](../../../../docs/sources/full/reports/olmo2_technical_report.md#L456); corroborated by time-domain correlation theory at [bekman_ml_engineering_instabilities.md#L90](../../../../docs/sources/full/debugging/bekman_ml_engineering_instabilities.md#L90))

### 4.2 μP scaling, coordinate checking & reverse-μTransfer

**Check:** Implementing μP by hand is as error-prone as implementing autograd by hand. Run a **coordinate check** across widths (e.g., 128 to 4096) for 5–10 steps: every layer's mean `|activation|` must stay flat `Θ(1)` with width.

> Definition 4.1. The Maximal Update Parametrization ( μP) for a Transformer is given by Table 3 and 1/d attention instead of 1/√d, i.e. the attention logit is calculated as q>k/d instead of q>k/ √d where query q and key k have dimension d.
> — Yang et al., *Tensor Programs V* ([yang_2022_mup_tp5.md#L244-L246](../../../../docs/sources/full/papers/yang_2022_mup_tp5.md#L244-L246))

> Even though μP is neatly encapsulated by Table 3, implementing it correctly can in practice be error-prone, just like how implementing autograd by hand can be error-prone even though the math behind is just chain-rule. In the case of autograd, gradient checking is a simple way of verifying implementation correctness; similarly, we propose coordinate checking to verify the correctness of μP implementation: Exemplified by Fig. 5, one calculates the average coordinate size of every (pre)activation vector in the network over a few steps of training, as width is varied over a large range. An incorrect implementation will see some activation vector blow up or shrink to zero with width (like in the top row of Fig. 5). In the mup package we release with this paper, we include an easy-to-use method for coordinate checking.
> — Yang et al., *Tensor Programs V* ([yang_2022_mup_tp5.md#L745](../../../../docs/sources/full/papers/yang_2022_mup_tp5.md#L745); reference: [microsoft/mup `coord_check.py`](https://github.com/microsoft/mup/blob/main/mup/coord_check.py))

> Practically, this reverse-μTransfer technique can be used to diagnose or debug training instability problems of large models. We offer two case studies toward this claim. 1) When training transformers of width 8192 on Wikitext-2, we found certain HP combinations caused divergence in the middle of training. We reverse-μTransferred one such HP combination to a model of width 256 and replicated this divergence. By analyzing this small model’s activations right before this divergence, we found that the cause is due to attention logits blowing up. Note this debugging session proceeded much more quickly than if we directly worked with the large model. Later we confirmed this is indeed the same cause of the width-8192 model’s divergence.
> — Yang et al., *Tensor Programs V* ([yang_2022_mup_tp5.md#L1184](../../../../docs/sources/full/papers/yang_2022_mup_tp5.md#L1184))

### 4.3 Power Lines: AdamW timescale, weight decay & batch size scaling

**Check:** Holding weight decay fixed (e.g. `λ = 0.1`) while changing batch size `B`, dataset size `D`, or tokens-per-parameter `TPP = D/N` degrades loss and systematically biases fitted `B_opt` and `B_crit`. Scaling LR `η` up with `B` hits an unrecoverable stability ceiling before `B_crit`.

> Finding 1 : The optimal τ remains stable as B scales; λopt scales linearly with B (Fig. 2). As B increases and λ is tuned, we find that τopt remains roughly constant—i.e., changes in B lead to commensurate changes in λopt (Fig. 2, middle )—but only up to a certain point, after which τopt begins to drift. The drift point corresponds to the critical batch size Bcrit , above which gradient information no longer scales linearly with B and diminishing returns set in (Sec. 3). If η is tuned instead, ηopt fails to scale with B up to Bcrit (Fig. 2, middle ); we observe instead a certain maximum η, above which training becomes unstable; above this, loss spikes occur from which training does not recover. Consequently, η has less flexibility to scale with B; training stability is more fundamental than timescale.
> — Bergsma et al., *Power Lines* ([bergsma_2025_power_lines.md#L167-L171](../../../../docs/sources/full/papers/bergsma_2025_power_lines.md#L167-L171); Finding 2 at [L173](../../../../docs/sources/full/papers/bergsma_2025_power_lines.md#L173): "With AdamW, we should adjust λ, not η, as B changes.")

> Key takeaway 1 : With AdamW, you can find τopt for a small N, D by tuning λ. From there, τopt scales ∝ (D/N )−0.5. At larger N , D, set λopt via Eq. (4) and enjoy well-tuned models.
> — Bergsma et al., *Power Lines* ([bergsma_2025_power_lines.md#L194-L196](../../../../docs/sources/full/papers/bergsma_2025_power_lines.md#L194-L196); $\tau_{\text{EMA}} = B/(\eta \lambda D)$)

> Finding 6 : Weight decay affects the accuracy of fitted batch size scaling laws. Prior work has typically held λ fixed when fitting batch-size scaling laws (Bi et al., 2024; Porian et al., 2024; Zhang et al., 2024). Doing so not only degrades loss (Sec. 2) but also reduces the accuracy and generality of the fitted scaling relationships. We demonstrate this in appendix Table 5: rather than tuning λ for each B, we train with several fixed λ values across all runs. As Table 5 shows, increasing λ systematically raises the estimated Bopt . This arises because the fundamental scaling variable is the AdamW timescale τ = B/ (ηλD ): when λ increases, the batch size that minimizes loss must increase proportionally to preserve the optimal τ .
> — Bergsma et al., *Power Lines* ([bergsma_2025_power_lines.md#L374-L376](../../../../docs/sources/full/papers/bergsma_2025_power_lines.md#L374-L376); Finding 5 at [L362-L368](../../../../docs/sources/full/papers/bergsma_2025_power_lines.md#L362-L368) and Key takeaway 2 at [L380](../../../../docs/sources/full/papers/bergsma_2025_power_lines.md#L380): `B_opt ∝ D^0.4` and `B_crit ∝ D^0.5`, independent of `N` and `L`)

**Action:** Keep `η` from μP, adjust `λ` linearly with `B` to maintain $\tau_{\text{opt}} \propto (D/N)^{-0.5}$, and scale `B_opt ∝ D^0.4` (implemented in [nanochat `base_train.py`](https://github.com/karpathy/nanochat/blob/master/scripts/base_train.py)). For early stability, ramp batch size up in stages (Llama 3: `4M → 8M → 16M` tokens, [llama3_herd_technical_report.md#L409](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L409)).

### 4.4 WSD river valley, false LR crossovers & decay-near-spike

**Check:** Do not abort a WSD run because its stable-phase loss sits above a cosine curve, do not pick peak LR from a <200B un-annealed sweep, and never launch the decay phase right after a loss spike.

> Empirically, WSD generates an intriguing, non-traditional loss curve: the loss remains elevated during the stable phase but sharply declines during the decay phase. Towards explaining this phenomenon, we conjecture that pretraining loss exhibits a river valley landscape ,which resembles a deep valley with a river at its bottom. Under this assumption, we show that during the stable phase, the iterate undergoes large oscillations due to the high learning rate, yet it progresses swiftly along the river. During the decay phase, the rapidly dropping learning rate minimizes the iterate’s oscillations, moving it closer to the river and revealing true optimization progress. Therefore, the sustained high learning rate phase and fast decaying phase are responsible for progress in the river and the mountain directions, respectively, and are both critical.
> — Wen et al., *WSD River Valley* ([wen_2024_wsd_river_valley.md#L59](../../../../docs/sources/full/papers/wen_2024_wsd_river_valley.md#L59))

> The final performance matches tightly within the range of 8% to 12% , showing small sensitivity to the choice of the decay portion. However, in our experiments, we observe that decaying near a loss spike can lead to a significant performance loss (Figure 13, right). With the large learning rate, the training runs tend to be very volatile and there are multiple loss spikes in the training (see Figure 10). If a decay happens closely after a loss spike and the loss has not yet decreased to its original level, it is typical that the final validation loss will be worse by 1e-2 or even more. We observe the same phenomenon for WSD , and when such a scenario happens, we suggest either running longer till the loss stabilizes or rolling back to a slightly earlier checkpoint before the loss spikes and decays from there.
> — Wen et al., *WSD River Valley* ([wen_2024_wsd_river_valley.md#L539](../../../../docs/sources/full/papers/wen_2024_wsd_river_valley.md#L539), [L554](../../../../docs/sources/full/papers/wen_2024_wsd_river_valley.md#L554))

> Looking purely at training loss, higher learning rates universally perform better early on (as long as they avoid loss spikes), but eventually the lower learning rate setting overtakes the others (Figure 11). Notably, when comparing 3 ⋅ 10 −4 and 6 ⋅ 10 −4, the cross-over point is well past 200B tokens. A shorter hyperparameter experiment might come to the wrong conclusion.
> — OLMo 2 ([olmo2_technical_report.md#L498](../../../../docs/sources/full/reports/olmo2_technical_report.md#L498))

### 4.5 Muon, `torch.compile` traps & small-proxy over-tuning

> In particular, we experimentally obtained the following practices:
> * Using Nesterov momentum inside the update, with orthogonalization applied after momentum.
> * Using a specifically quintic Newton-Schulz iteration as the method of orthogonalization.
> * Using non-convergent coefficients for the quintic polynomial in order to maximize slope at zero, and thereby minimize the number of necessary Newton-Schulz iterations. It turns out that the variance doesn't actually matter that much, so we end up with a quintic that rapidly converges to the range 0.68, 1.13 upon repeated application, rather than converging more slowly to 1.
> * Running the Newton-Schulz iteration in bfloat16 (whereas Shampoo implementations often depend on inverse-pth-roots run in fp32 or fp64).
> — Keller Jordan, `modded-nanogpt` ([kellerjordan_modded_nanogpt_readme.md#L403-L408](../../../../docs/sources/full/project-readmes/kellerjordan_modded_nanogpt_readme.md#L403-L408); ~1.5× sample efficiency and <2% wallclock overhead at [L394-L397](../../../../docs/sources/full/project-readmes/kellerjordan_modded_nanogpt_readme.md#L394-L397))

At trillion-parameter scale, raw Muon can trigger attention-logit spikes; Kimi K2 stabilizes Muon with `QK-Clip` (`MuonClip`):

> We introduce Kimi K2, a Mixture-of-Experts (MoE) large language model with 32 billion activated parameters and 1 trillion total parameters. We propose the MuonClip optimizer, which improves upon Muon with a novel QK-clip technique to address training instability while enjoying the advanced token efficiency of Muon. Based on MuonClip, K2 was pre-trained on 15.5 trillion tokens with zero loss spike.
> — Moonshot AI, [*Kimi K2*](https://arxiv.org/abs/2507.20534)

> 1. **Hyperparameters are scale-dependent.** What works at d12 doesn't transfer to d20. The elaborate fine-tuning that won at d12 actively hurts at d20.
> 2. **Improvement magnitude shrinks with scale.** ~0.002 at d12 → ~0.0007 at d20. The baseline is already better-tuned for larger models.
> 3. **Sharp cliffs exist.** x0_beta1=0.98 is catastrophic while 0.96 is optimal.
> 4. **Don't over-tune on small proxies.** Validate at target scale before shipping.
> — Karpathy, `nanochat` ([karpathy_nanochat_experiments.md#L594-L600](../../../../docs/sources/full/training/karpathy_nanochat_experiments.md#L594-L600); `@torch.compile` scalar-float recompilation trap at [L1047](../../../../docs/sources/full/training/karpathy_nanochat_experiments.md#L1047))

---

## 5. Data curation, deduplication, tokenization & small-scale evals

### 5.1 Global vs per-dump MinHash deduplication pitfall

**Check:** Always inspect *both* kept and removed documents after changing deduplication rules. Iterative global MinHash across snapshots can remove 90% of older crawls and leave behind unique ads and junk.

> Our first approach was to apply MinHash deduplication globally to the entire dataset (all 96 snapshots). We did this in an iterative manner: starting with the most recent snapshot (2023-50, at the time the experiment was run) and proceeding chronologically until we reached the oldest snapshot. When applied to the oldest snapshots, this process removed as much as 90% of the original base filtered data, as they were deduplicated against a large number of other snapshots. Deduplicating the entire dataset in this manner resulted in 4 trillion tokens of data. However, when training on a randomly sampled 350 billion tokens subset, our ablation models showed little improvement over a model trained on the non-deduplicated data, scoring far below RefinedWeb on our aggregate of tasks, as shown in Fig. 3. This challenged our initial assumption that global deduplication would inevitably result in higher benchmark scores. ... They show that, for this older crawl taken in isolation , the data from it that was kept (10% of the original data) was actually of worse quality than the 90% of data that was removed. We confirmed this by visual inspection: originally kept data contains more ads, incoherent lists of keywords and generally badly formatted text than originally removed data . We therefore tried an alternative approach: individually deduplicating each snapshot (independently from the others), using the same parameters as before. This resulted in 20 trillion tokens of data. When training on a random sample from this dataset (with data sampled from all snapshots) it matched RefinedWeb’s performance, as per Fig. 5.
> — Penedo et al., *FineWeb* ([penedo_2024_fineweb.md#L79](../../../../docs/sources/full/papers/penedo_2024_fineweb.md#L79); WARC + `trafilatura` vs WET boilerplate at [L59](../../../../docs/sources/full/papers/penedo_2024_fineweb.md#L59))

OLMo 3 explains when global dedup *does* work: only if you follow it with explicit classifier-based quality upsampling to recover the quality signal discarded by removing duplicates ([olmo3_technical_report.md#L942](../../../../docs/sources/full/reports/olmo3_technical_report.md#L942)).

### 5.2 Classifier filtering (FineWeb-Edu), markdown removal & live data-bottleneck debugging

> We explored several prompt formats to automatically extract an educational score using an LLM and found that the additive scale used in previous work Yuan et al. [63] worked best. It allows the LLM to evaluate each criterion and build the score step-by-step, unlike the single-rating scale [64] which assigns a fixed score based on predefined categories. To avoid having the LLM favor highly technical pages like arXiv abstracts and submissions, we prompted it to focus on grade-school and middle-school level knowledge.
> — Penedo et al., *FineWeb* ([penedo_2024_fineweb.md#L120](../../../../docs/sources/full/papers/penedo_2024_fineweb.md#L120); 10× token efficiency on MMLU at [L128](../../../../docs/sources/full/papers/penedo_2024_fineweb.md#L128); broad-web perplexity trade-off vs FineWeb at [L136](../../../../docs/sources/full/papers/penedo_2024_fineweb.md#L136))

> We carefully process HTML pages with mathematics and code content to preserve the structure of that content. We maintain the image alt attribute text since mathematical content is often represented as pre-rendered images where the math is also provided in the alt attribute. We experimentally evaluate different cleaning configurations. We find markdown is harmful to the performance of a model that is primarily trained on web data compared to plain text, so we remove all markdown markers.
> — Llama 3 ([llama3_herd_technical_report.md#L141](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L141))

> FineMath4+ achieves a 2x improvement on GSM8K and a 6x improvement on MATH compared to InfiMM-WebMath, demonstrating the importance of retaining high-quality mathematical content with reasoning. Additionally, Infi-WebMath4+ outperforms InfiMM-WebMath, but plateaus after 80B tokens (roughly 10 epochs), likely due to data repetition, a trend not seen in FineMath4+.
> — SmolLM2 ([smollm2_technical_report.md#L78](../../../../docs/sources/full/reports/smollm2_technical_report.md#L78); keeping most datasets near the 4–5 epoch threshold at [L109](../../../../docs/sources/full/reports/smollm2_technical_report.md#L109))

### 5.3 Tokenizer compression & high-SNR small-scale evaluation

**Check:** Small ablation models sit at random-chance noise on discrete benchmarks, binary tasks oscillate, and a single noisy benchmark flips macro-averages. Switch to continuous **bits-per-byte (BPB)** on gold answers and prune low-SNR tasks.

> Compared to the Llama 2 tokenizer, our new tokenizer improves compression rates on a sample of English data from 3.17 to 3.94 characters per token. This enables the model to “read” more text for the same amount of training compute. We also found that adding 28K tokens from select non-English languages improved both compression ratios and downstream performance, with no impact on English tokenization.
> — Llama 3 ([llama3_herd_technical_report.md#L219](../../../../docs/sources/full/reports/llama3_herd_technical_report.md#L219))

> However, while many tasks appear emergent, continuous proxy metrics have been shown to be a better decision-making tool for model performance before we exit the noise floor (Schaeffer et al., 2023; Huang et al., 2024b; Magnusson et al., 2025). We propose a Base Easy task suite which measures bits-per-byte (BPB) over tasks from the Base Main suite that have gold labels or human-written answers, calculated as the negative log-likelihood of the answer divided by the number of UTF-8 bytes in the answer string, as described in Gao et al. (2020).
> — OLMo 3 ([olmo3_technical_report.md#L805](../../../../docs/sources/full/reports/olmo3_technical_report.md#L805))

> From our findings, we transition from using 1K instance subsets to full evaluation sets when available. We remove some benchmarks from our evaluation suite entirely, particularly binary benchmarks such as BoolQ (Clark et al., 2019), as we found that models usually oscillate between predicting the majority and minority class. We repeat the same analysis for midtraining, instead using intermediate checkpoints from 5 preliminary pretraining runs. One important finding was to separate some benchmarks from the macro-average, like CruxEval (Gu et al., 2024a), which measures a relevant and unique capability (code input/output prediction) but would introduce too much noise into the macro-average.
> — OLMo 3 ([olmo3_technical_report.md#L864](../../../../docs/sources/full/reports/olmo3_technical_report.md#L864); FineWeb's monotonic low-variance benchmark selection criteria at [penedo_2024_fineweb.md#L53](../../../../docs/sources/full/papers/penedo_2024_fineweb.md#L53))

### 5.4 When your implementation disagrees with a paper

> The transferable part is the decision order, stated three ways above: when your code disagrees with the paper, first check whether the paper or its pseudocode is wrong, then whether the deviation is a constraint that does not apply to you, then whether the result is a scale artefact. He names which of the three he is in, and asks for evidence when he does not know.
> — Phil Wang issue replies ([lucidrains_issue_replies.md#L57](../../../../docs/sources/excerpts/lucidrains_issue_replies.md#L57), grounded in [L9](../../../../docs/sources/excerpts/lucidrains_issue_replies.md#L9), [L23-L27](../../../../docs/sources/excerpts/lucidrains_issue_replies.md#L23-L27), [L35](../../../../docs/sources/excerpts/lucidrains_issue_replies.md#L35))
