Source: https://arxiv.org/pdf/2410.05192 (arXiv:2410.05192)
Title: Understanding Warmup-Stable-Decay Learning Rates: A River Valley Loss Landscape Perspective
Fetched-via: curl https://r.jina.ai/https://arxiv.org/pdf/2410.05192, 2026-12-20
Fetch-status: verbatim full text (2612 lines; check equations/tables against original PDF)

Title: 2410.05192v3.pdf

URL Source: https://arxiv.org/pdf/2410.05192

Published Time: Sat, 12 Dec 2026 05:39:56 GMT

Number of Pages: 45

Markdown Content:
# UNDERSTANDING WARMUP -S TABLE -D ECAY 

# LEARNING RATES : A R IVER VALLEY LOSS 

# LANDSCAPE PERSPECTIVE 

Kaiyue Wen 

Stanford University 

kaiyuew@stanford.edu 

Zhiyuan Li 

TTIC 

zhiyuanli@ttic.edu 

Jason Wang 

Stanford University 

jsywang@stanford.edu 

David Hall 

Stanford University 

dlwh@cs.stanford.edu 

Percy Liang 

Stanford University 

pliang@cs.stanford.edu 

Tengyu Ma 

Stanford University 

tengyuma@cs.stanford.edu 

## ABSTRACT 

Training language models currently requires pre-determining a fixed compute bud-get because the typical cosine learning rate schedule depends on the total number of steps. In contrast, the Warmup-Stable-Decay ( WSD ) schedule uses a constant learning rate to produce a main branch of iterates that can in principle continue indefinitely without a pre-specified compute budget. Then, given any compute budget, one can branch out from the main branch at a proper time with a rapidly decaying learning rate to produce a strong model. Empirically, WSD generates an intriguing, non-traditional loss curve: the loss remains elevated during the stable phase but sharply declines during the decay phase. Towards explaining this phenomenon, we conjecture that pretraining loss exhibits a river valley landscape ,which resembles a deep valley with a river at its bottom. Under this assumption, we show that during the stable phase, the iterate undergoes large oscillations due to the high learning rate, yet it progresses swiftly along the river. During the decay phase, the rapidly dropping learning rate minimizes the iterate’s oscillations, moving it closer to the river and revealing true optimization progress. Therefore, the sustained high learning rate phase and fast decaying phase are responsible for progress in the river and the mountain directions, respectively, and are both critical. Our analysis predicts phenomenons consistent with empirical observations and shows that this landscape can naturally emerge from pretraining on a simple bi-gram dataset. Inspired by the theory, we introduce WSD-S , a variant of WSD that reuses previous checkpoints’ decay phases and keeps only one main branch, where we resume from a decayed checkpoint. WSD-S empirically outperforms WSD and 

Cyclic-Cosine in obtaining multiple pretrained language model checkpoints across various compute budgets in a single run for parameters scaling from 0.1B to 1.2B. 

## 1 INTRODUCTION 

Pre-training large language models (LLMs) typically involves following a learning rate schedule that decreases over a pre-determined number of steps, such as a cosine schedule (Loshchilov & Hutter, 2017; Touvron et al., 2023), where the learning rate starts high and gradually decreases in a smooth curve following the shape of a cosine function. This inflexible approach makes it difficult to adapt to additional compute or data, as the learning rate schedule for all the data is not a natural continuation of the schedule used with past data. Additionally, fitting scaling laws is costly because each compute budget requires retraining to adjust the learning rate schedule (Hoffmann et al., 2022). In contrast to the cosine learning rate, recent work Hu et al. (2024) introduces the warmup-stable-decay ( WSD ) schedule, which does not require committing to a pre-specified total compute budget. After a standard warm-up period, the WSD schedule maintains a main “branch” using a constant learning rate indefinitely and branch off using a fast-decaying learning rate schedule to obtain 1

> arXiv:2410.05192v3 [cs.LG] 2 Dec 2024

# 𝑤𝑤 (a) River Valley Landscape min peak   

> WSD-S
> min peak
> Learning Rate
> WSD
> min peak
> Cosine Init Intermediate Checkpoint 1 Intermediate Checkpoint 2 Intermediate Checkpoint 3 min peak Cyclic Cosine

(b) Learning rate schedules 

Figure 2: We theoretically analyze the Warmup-Stable-Decay ( WSD ) schedule and demonstrate a river valley loss lanscape model to explain its effectiveness (demonstrated in Figure 2a). The stable phase adopts a large learning rate and the iterate will progress along the river while oscillating between the sharp hillsides. Due to the large oscillation caused by the large learning rate, the run will potentially show a higher loss compared to a run using smaller learning rate in this phase. During the decay phase, the learning rate is dropped rapidly to ease the oscillation of the iterates, driving it closer to the river, revealing the optimization progress. Based on our theory, we propose WSD-S implified (WSD-S ), an effective simplification of the WSD schedule in continual learning, where we start directly using a high learning rate from previous intermediate checkpoints. We visualize the learning rate schedule in Figure 2b. The arrow in the second row of Figure 2b indicates WSD reinitializes the checkpoint from the last checkpoint from the constant learning rate phase instead. intermediate checkpoints (see the second row of Figure 2b). Using the WSD schedule, one can continue training from a checkpoint in the main branch by resuming with the same constant learning rate and can obtain training losses for multiple compute budgets with a single run. Empirically, the WSD schedule produces a non-traditional loss curve (see Figure 1): during the constant learning rate phase, the loss remains higher than the loss using other schedules like the cosine schedule; but during the decay phase, it drops sharply, often leading to a better final performance compared to the cosine schedule. This raises the main question the paper aims to address: 0 10000 20000 30000 40000 50000  

> Step
> 2.1 2.2 2.3
> Loss  Stable Decay WSD Cosine

Figure 1: The Distinctive Loss Curve produced by WSD . A constant learning rate phase, characterized by slow loss improvements, eventually leads to better validation loss after learning rate decay. 

Why does WSD work, especially with such a non-traditional loss curve? Specifically, why does a constant learning rate phase, characterized by slow loss improve-ments, eventually lead to superior performance? 

The first contribution of this paper is a theoretical frame-work to explain the underlying mechanism of WSD . We characterize a type of loss landscape, called the river val-ley landscape (Definition 3.1), and theoretically show that 

WSD has superior performance on such loss landscapes. We show that the river valley landscape can provide mul-tiple theoretical prediction matching the empirical obser-vations and hence can serve as a useful conceptual picture for understanding the pretraining optimization process. As the name suggests, a river valley landscape intuitively features steeply sloping hillsides with a river winding through the bottom of the gorge (see Figure 2a). Dur-ing the stochastic gradient-based optimization process, the iterate bounces between the hillsides as it slowly and implicitly progresses along the river direction. 2The loss in this landscape can be decomposed into two components: the river component , which represents the primary loss along the river at the bottom of the hills, and the hill component , which accounts for the additional loss caused by deviations in height from the river’s course. Progress is determined primarily by the river component in the long run. We demonstrate that when the loss function exhibits this type of landscape, a learning rate schedule should satisfy the following two key properties to effectively minimize the loss. 1. Sustained high learning rate. It is advantageous to maintain a large learning rate for as long as possible during training, even at the cost of less reduction in the loss. A large learning rate yields larger bouncing due to the stochasticity of the gradient, increasing the hill component of the loss, but it also makes faster progress in the river direction. In contrast, a small learning rate results in less bouncing, keeping the iterate close to the river, but progress along the river direction is slower. Therefore, a larger learning rate leads to faster fundamental progress minimizing the river component, which is obscured by the oscillation in the hill component. This progress will be revealed by the decay phase discussed below. 2. Final low learning rate. As training nears completion, it becomes essential to reduce the learning rate. This decay minimizes the oscillations in the mountain direction to decrease the hill component and ensures that the iterates converge to a point close to the river, which has a lower loss than any nearby points up the mountain. In Section 3, we provide formal theoretical statements analyzing the trajectories of (stochastic) gradient descent on the river valley landscape, fleshing out the intuitions above. Among our synthetic and real-world studies supporting the river valley landscape hypothesis, an intriguing observation in language model pretraining is that the loss on the linear interpolation of two checkpoints in the stable phase exhibits a convex and unimodal shape, resembling a valley, whereas between two checkpoints in the decay phase, the loss shows a smooth monotone decay. All the theoretical results above assume a river valley landscape. How likely does the next-token prediction loss follow this pattern, and why? We hypothesize the river valley landscape can naturally arise from the heterogeneity in the stochasticity of different tokens: highly deterministic tokens (which often involve facts and knowledge) contribute to the "river" direction, while uncertain tokens (which often involve flexibility and ambiguity in the language) create the steep hillsides. We demonstrate this insight by showing in Section 4 that under a bigram toy model, indeed the loss has a river valley landscape, and empirically, most properties of the loss curves under various learning rates on the real datasets are still seen in this toy model. We further show that the stable learning rate phase learns the deterministic tokens whereas the decay phase learns better the stochastic tokens. Finally, we discuss the limitations of WSD within our framework and how to go beyond it. In WSD ,once an intermediate checkpoint is reached, the model and optimizer are rolled back to the end of the stable phase before resuming training with a constant learning rate. However, our theory suggests that the decay phase also contributes to progress along the river direction, so discarding this part of the progress is unnecessary. Moreover, when an organization pretrains an LLM with WSD , it needs to release the last checkpoint in a stable-phase to facilitate continual pretraining for another party, adding extra complexity. To overcome this limitation, we propose a simplified and improved version of WSD , called WSD-S ,for continual learning. Specifically, WSD-S resumes training immediately from the intermediate checkpoint using a high constant learning rate, avoiding the need to roll back to a previous checkpoint. We evaluate the effectiveness of WSD-S with extensive experiments on LLMs from 0.1B to 1.2B parameters in a continual learning setting with 50B, 100B, and 200B tokens as the three target compute budgets. We empirically show that WSD-S has performance comparable with independent oracle runs with cosine learning rate schedules optimally tuned on each of the three budgets. Furthermore, 

WSD-S leads to a better validation loss than WSD under the same compute budgets due to the re-use of the decay period. We also show through ablation studies that the performance is relatively insensitive to the precise fraction of time spent decaying as long as it is near 10% and the decay does not start shortly after a coincidental loss spike. 

## 2 RELATED WORK 

Learning Rate Schedules. Learning rate schedules are crucial in deep learning, with previous studies exploring various options. Smith (2017) was the first to propose a cyclic triangular learning rate schedule that interleaves decreasing and increasing learning rates. Loshchilov & Hutter (2017) 3extended the idea to a cyclic cosine learning rate schedule. He et al. (2015) introduced the notion of warmup, which gradually increases the learning rate in the earlier training phase. Goyal et al. (2018); Hoffer et al. (2018); You et al. (2020) concluded that the learning rate should scale linearly with the batch size, which is further theoretically examined in Smith et al. (2020); Li et al. (2021); Malladi et al. (2023). You et al. (2019) performed an analysis on why learning rate schedules are helpful and suspected that the large learning rate at the beginning phase is mostly useful for avoiding memorization of noisy data, which is consistent with our analysis in Section 4. In the LLM era, works including Hoffmann et al. (2022); DeepSeek-AI et al. (2024); Hu et al. (2024) examined how to choose learning rate schedules for pretraining. In particular, Hu et al. (2024) introduced a learning rate schedule called Warmup-Stable-Decay ( WSD ) that remains constant for the majority of the runs before decaying in language model pretraining, which were studied independently in Zhai et al. (2022); Ibrahim et al. (2024); Hägele et al. (2024). Raffel et al. (2023); Ibrahim et al. (2024) explored another possibility of using an inverse square root schedule to pretrain the language models. Defazio et al. (2023) proposes to use linear decay for the entire training run. Defazio et al. (2024) shows that with appropriate iterate averaging, a constant learning rate schedule can reach better performance than the cosine learning rate schedule. Rae et al. (2022); Gupta et al. (2023); Hu et al. (2024); Ibrahim et al. (2024) examined how to choose a learning rate schedule in a continual learning setting and verified that rewarming-up cosine learning rate brings performance drops that are costly to recover. A common belief is that the performance drop is due to the sudden increase in learning rate during rewarming-up. However, our work shows that increasing the learning rate after a short decay in WSD does not cause a similar performance drop as seen with the cosine learning rate, challenging the previous hypothesis. Instead, we suggest that the performance loss associated with rewarming-up cosine learning rate is due to the implicit damage it causes to the model, making it unsuitable for continual training. On the contrast, WSD avoids such damage by maintaining a high learning rate during the stable phase, hence the sudden increase in learning rate does not lead to performance drops in continual training. 

Continual Learning. Continual learning, the process of updating the model with newly collected data, can improve the models’ knowledge and capability. Previous continual learning research (Aljundi et al., 2019; Veniat et al., 2021; Cossu et al., 2022; Dyer et al., 2022; Harun et al., 2023; Mehta et al., 2023) assumed significant domain shift and aimed to avoid forgetting old knowledge while learning new knowledge. Recent works including Hernandez et al. (2021); Lesort et al. (2023) suggested that optimizers including SGD and Adam have a knowledge accumulation effect and the effect of catastrophic forgetting may be less significant than expected, especially when replay is applied. Our work mainly focuses on continual pre-training without necessarily a strong domain shift and hence does not touch upon the effect of covariance shift. Continual learning is also extensively employed in large language models such as LLaMA to extend their capabilities, such as handling longer contexts (e.g., see Tworkowski et al. (2023); Peng et al. (2023); Chen et al. (2023); Dubey et al. (2024) and references therein) or dealing with new languages and domains (e.g., see Azerbayev et al. (2024); Rozière et al. (2024); Cui et al. (2024) and references therein). 

Theoretical Understanding on Loss Landscape. A long line of research aims to better understand the loss landscape in deep learning (e.g., see Freeman & Bruna (2017); Garipov et al. (2018); Li et al. (2020) and references therein). We will highlight several phenomena that are related to our findings. (1) Ill-conditioned directional sharpness and heavy-tailed noise: Zhang et al. (2020a;b) examined the gradient noise in language modeling and observed that the noise is heavy-tailed in multiple dimensions. Pan & Li (2023); Liu et al. (2024) showed that the loss has vastly different curvatures in different dimensions. Pan et al. (2022) analyzes optimizing a quadratic function with skewed curvature theoretically. Our river valley landscape is consistent with these findings. (2) Benefit of large learning rates: Large learning rates have a provable regularizing effect in finding flatter minima (Kong & Tao, 2020; Wang et al., 2022), and flatter minima typically have a better generalization effect, even in the pretraining setting (Jiang et al., 2019; Blanc et al., 2020; Liu et al., 2022; Li et al., 2022; Ma et al., 2022; Lyu et al., 2023; Andriushchenko et al., 2023). (3) Connecting loss landscape with feature learning: Some recent works (Nakkiran et al., 2019; Rosenfeld & Risteski, 2023) tried to understand how the loss landscape is formed through the lens of feature learning. Rosenfeld & Risteski (2023) showed that a large learning rate will cause oscillation in learning subtle classification rules while continuing to learn other more deterministic 4features. Wang et al. (2024) studied how to improve generalization and convergence by amplifying the update provided by the optimizer in the flat direction of the loss landscape. Wu et al. (2024); Cai et al. (2024) studied gradient descent dynamics on logistic regression, showing that a large learning rate will cause oscillation in the earlier phase but will lead to higher progress later in training. Pagliardini et al. (2024) developed a modification of the Adam optimizer based on optimization analysis on the Rosenbrock function, which is a special case of the river valley landscape. Song et al. (2024) shows that when SGD update is projected to the dominant subspace of the Hessian, the model’s optimization progress slows down and they conjecture the existence of ill-conditioned valley in the landscape, which can be viewed as a similar and simpler version of the river valley landscape discussed in this paper. (4) Ravines in the Loss Landscape. Concurrently with our work, Davis et al. (2024) identified the existence of a ravine in the loss landscape—a manifold where every point has a vanishing gradient within the sharp eigenspace of the Hessian. This feature appears in any smooth loss function exhibiting fourth-order growth near minimizers. They also demonstrate the advantages of using adaptive step sizes in this context. The concept of a ravine aligns closely with the river structure described in our paper and can be considered a specific instance of it. 

## 3 THEORETICAL ANALYSIS WITH RIVER VALLEY LOSS LANDSCAPES 𝐀 

> Large LR SGD Small LR SGD GD

Figure 3: A River Valley Loss Landscape and the Optimization Dynamics with Various Learn-ing Rates. 

Intuition and Outline. As illustrated in Figure 3, we will analyze the dynamics of different optimization algorithm on the river valley loss landscape. (1) The gradient descent (GD) iterates will quickly converge to the river and track the river afterward (Theorem 3.3). This holds for the continuous limit of GD, gradient flow, as well (Theorem 3.2). (2) Stochastic gradient descent (SGD) algorithm on a river valley loss landscape will bounce between the hillsides due to the noise instead of converging to the river, while still gradually progressing along the river over time (Theorem 3.4). A large learning rate results in significant oscillations but also facilitates rapid advancement in the river’s direction (the blue trajectory). Conversely, a small learning rate keeps the iterates closer to the river’s course but leads to slower movement along it (the yellow trajectory). While the oscillations in the mountain direction can cause a higher loss for a large learning rate in the short term, the large learning rate leads to faster fundamental progress along the river. (3) Finally, reducing the learning rate before termination (the cyan trajectory) helps mitigate these oscillations and reveal the underlying fundamental progress in the river’s direction (Theorem 3.5). In this scenario, the WSD algorithm is preferred: the stable phase allows for substantial progress along the river, and the final decay phase reduces oscillations, ensuring that the iterates terminate near the river’s course. 3.1 SETTING AND ASSUMPTIONS 

We will now formally present our theory. We use w ∈ Rd to denote the parameters and L to denote the loss. Further, we use λk (H) and vk (H) to denote the k-th largest eigenvalue and eigenvector of a matrix H, respectively. The “river” in the river valley is a 1-dimensional manifold M formalized below. 

Assumption 1. We assume the existence of a “river”, which is a 1-dimensional manifold M such that any point w ∈ M has a gradient ∇L(w) that is in the same direction as the minimal eigenvector direction of the Hessian, vd

∇2L(w).x1

> x2

Figure 4: Illustration of the Definition of the River. Under this assumption, at every point on the river, the gradient 

∇L(w) will align with the locally flattest direction, vd

∇2L(w),which we refer to as the river direction . All other directions orthog-onal to the river direction are considered as the mountain directions ,corresponding to the steep hillsides in our conceptual picture. This definition is illustrated in the 2-dimensional loss landscape shown in Figure 4. In this figure, the red line represents the top eigenvector 5(the sharpest direction), while the black line represents the smallest eigenvector (the flattest direction) at each point. Along the blue curve, which represents the river, the orange negative gradient aligns with the river direction. For a point on the hillside, the negative gradient pulls the point downward along the hillside towards the river, while also while also moving it along the river. This intuition will be rigorously formalized in the theorems that follow. To analyze the optimization dynamics, we will consider a neighborhood U of the river M. Inside this neighborhood, we will impose several technical assumptions. For example, we will assume that the Hessian has an eigengap between the smallest and the second smallest eigenvalues, so that the river direction is well-defined in U . We will also assume that the last eigenvector of the Hessian vd

changes slowly, which implies that the river direction does not change rapidly during optimization. We summarize these assumptions below. 

Assumption 2 (Regularity Assumption) . There exists an open set U containing M satisfying the following assumptions: 1. Analyticity. L(w) is analytic with respect to w.2. Bounded Hessian. There exists a constant γmax > 0, such that ∀w ∈ U, ∥∇ 2L(w)∥op ≤ γmax .

3. Existence of Eigengap. There exist constants γflat , γ > 0, such that 

∀w ∈ U, λ d−1

∇2L(w) > γ + 4 γflat , |λd

∇2L(w) | < γ flat .

4. Slow Spinning of vd. There exist constants ∆ > 0, κ ∈ [0 , 0.01) , such that 

∀w ∈ U, ∆min < ∥∇ L(w)∥2 ≤ ∆, and ∥∇ vd

∇2L(w) ∥op ≤ κγ/ (2∆) .

This means that the river direction vd changes slowly during optimization. 5. Uniqueness of M. For any point w ∈ U − M , the gradient ∇L(w) is not parallel to vd(∇2L(w)) .6. Conservation of Gradient Flows. There exists an open subset V ⊂ U and a constant r > 10∆  

> γ

for 

γ defined in Assumption 2.3 such that ∀w ∈ V , the r-neighborhood of the gradient flow starting from w stays in U for continuous time Tmax ≥ 10 log(2∆ /(κ∆min )) /γ .

Throughout the analysis, κ should be treated as a small dimensionless constant, indicating the river spins slowly. We can now define the river valley landscape. 

Definition 3.1 (River Valley Landscape) . If a loss function L satisfies Assumptions 1 and 2, then we will claim that the loss function is a river valley. 

One simple example of a river valley landscape is the quadratic loss L(x1, x 2) = γx 21 

> 2

− x2 with κ

equals to 0. In this case, the river is simply the line x2 = 0 . However, the river valley landscape can also be more complex and non-convex, see Figure 3 for an illustration. We will demonstrate that when the loss function is a river valley, the optimization trajectory of (stochastic) gradient descent will track the river. In fact, we can even prove that the iterates will follow the river with a predictable pace, which is characterized by the reference flow defined below. 

Reference Flow. We introduce a Riemannian gradient flow constrained to the river M, serving as a reference in the following theorems. This flow intuitively represents the dynamics of iterates during a gradient flow on the loss constrained by the river. We will denote the projection to the tangential space of the river as PM(w) for w ∈ M and choose an arbitrary starting point x0 on the river. The reference flow is defined as 

dx (t) = −PM (x (t)) ∇L(x(t)) dt, x(0) = x0. (1) Here, we use x to represent a point on the river, distinguishing it from w, which denotes a weight in the original space. t refers to the continuous time variable. 3.2 GRADIENT FLOW DYNAMICS 

In this section, we will consider gradient flow in the river valley landscape starting from a point 

w ∈ V , with V defined in Assumption 2.6: 

dw (t) = −∇ L(w(t)) dt, w(0) = w ∈ V. (2) 60 1 2 3 4 5 6

> x1
> 1.0
> 0.5
> 0.0 0.5 1.0 1.5
> x2
> Gradient Flows River

(a) Gradient Flow Dynamics 0 1 2 3 4 5 6         

> x1
> -1.0 -0.5 0.0 0.5 1.0 1.5
> x2
> GD Iterates w(k)
> Projections x(T0+t)
> Steps k
> Progress  T0+t
> k

(b) Gradient Descent Dynamics 0 1 2 3 4 5 6 

> x1
> 1.0
> 0.5
> 0.0 0.5 1.0 1.5
> x2
> SGD w/ large lr SGD w/ small lr

(c) Stochastic Gradient Descent 

Figure 5: Illustration of Theory. We validate our theory using a 2D example. The blue curve represents the "river", where the gradient aligns with the minimal eigenvector of the Hessian. (Left) Randomly initialized gradient flows converge near the river and follow it closely thereafter. (Middle) Discrete step-size gradient descent shows similar behavior: after initial oscillations, the gradient descent iterates align closely with their projections on the river. (Right) Stochastic gradient descent (SGD) also tracks the river. In contrast to the discrete-step gradient descent, the iterates oscillate around the river rather than staying on it. The trajectory with a larger learning rate exhibits faster progress and greater oscillations than trajectory with a smaller learning rate. We prove in the theorem below that the gradient flow starting from w will eventually converge near the river and remain close to it. Subsequently, if we project the iterate w(t) onto the river, the projection will move along the river at a pace similar to the reference flow x(·) (eq. (1)). This phenomenon is visualized on Figure 5a. 

Theorem 3.2. If a loss L is a river valley (Definition 3.1), for the gradient flow w(t) defined in Equation (2) , the iterate will obey the following dynamics: 1. The iterate will first converge to a neighborhood of the river. The distance betweeen the iterate and the river is bounded after a constant converge time Tconverge = 2 log(2∆ /(κ∆min )) /γ .

dist( w(Tconverge ), M) = min t∥x(t) − w(Tconverge )∥2 ≤ 2κ∆/γ. 

2. After convergence, the iterate will track the river closely with the same pace as the reference flow. There exists a time shift T0 depending on w(Tconverge ), such that for any t ∈ [Tconverge , T max ] for 

Tmax defined in Assumption 2.6, there exists a ˜t ∈ [(1 − ϵ)T, (1 + ϵ)T ] satisfying that, 

∥x(T0 + ˜ t) − w(t)∥2 ≤ 2κ∆/γ, 

for ϵ = 30 κ.

The proof is deferred to Appendix A.4. In this theorem, the lower bound on T represents the time required for the iterate to converge near the river. Here x(T0 + ˜ t) can be viewed as a projection of 

w(t) onto the river. As both the geometric error ( 2κ∆/γ ) and the time-alignment error ( ϵ) vanish when κ is small, this projection is not only close to w(t) but also moves at nearly the same rate as the reference flow. Here the term T0 acts as a shift, reflecting the dependency on the initialization, as optimization trajectories starting from different initial points will enter the river at distinct locations. The term ˜t represents the progress made along the river. This interpretation will remain consistent in the subsequent sections. 

Proof Sketch. The proof of Theorem 3.2 relies heavily on the structure of the Hessian matrix. The eigengap assumption (Assumption 2.3) ensures that the loss constrained to the mountain dimensions is steep and convex enough to guarantee convergence to the river. The slow spinning assumption (Assumption 2.4) ensures that the river direction does not change rapidly, allowing the iterate to follow the river closely after convergence. 3.3 GRADIENT DESCENT DYNAMICS 

We will now analyze gradient descent with a discrete learning rate. This process is inherently discrete, differentiating it from the continuous gradient flow analyzed above. Similar to the continuous case, an iterate far from the river will converge to the river (as visualized in the first few steps of Figure 5b). 7To ease our analysis, we will skip the convergence analysis and assume the starting point w lies on the course of the river. 

wη (k + 1) − wη (k) = −η∇L(wη (k)) , wη (0) = w ∈ M . (3) Here we use k to denote the discrete time step, in contrast to the continuous time variable t used in the previous section. When the learning rate η is small, despite the discretization error, gradient descent will still track the river closely at approximately the same pace as the reference flow similar to gradient flow. In this case, the progress over k steps will be approximately ηk , as shown in the following theorem. 

Theorem 3.3. If a loss L is a river valley (Definition 3.1), when η < γ

> 2γ2max

, for the gradient descent 

wη (k) defined in Equation (3) with initialization w on the river, there exists a time shift T0 depending on w and η, satisfying that for any ηk ≤ Tmax , there exists a ˜t ∈ [(1 − ϵ)ηk, (1 + ϵ)ηk ] satisfying that, 

∥x(T0 + ˜ t) − wη (k)∥2 ≤ 10 κ∆/γ , 

for ϵ = 30 κ + 4 ηγ flat .

The proof is deferred to Appendix A.5. We observe that the distance of the iterates from the river remains on the same order as in Theorem 3.2. However, the learning rate will affect the pace of the iterates, introducing the additional error term ηγ flat in time-alignment error ( ϵ). This term is unavoidable, as the discretization inherent in gradient descent introduces a slight deviation from the continuous gradient flow, even in the absence of the hill component of the loss. Finally, the Theorem 3.3 predicts that a larger learning rate η will induce higher progress ηk down the river given the same number of steps k.We illustrate Theorem 3.3 in Figure 5b. Here the red points correspond to gradient descent iterates and green points are the corresponding predicted projected points on the river. As the theory predicts, the distance between the iterates and projections diminishes after a few steps. Finally, the inset indicates that the projected points traverse the reference flow on the river at a rate proportional to the learning rate η.3.4 STOCHASTIC GRADIENT DESCENT DYNAMICS 

The above analysis holds for deterministic dynamics and we will now proceed to model the stochas-ticity in the optimization process. This stochasticity will stop the iterate from fully converging to the river and lead to oscillation in the mountain direction. To simplify the analysis, we will consider a special case where the river direction is a constant and the river reduces to a straight line. We conjecture that the results below can be generalized to a more general setup and leave the detailed analysis to future work. 

Assumption 3 (Straight River) . For U in Assumption 2, ∀w ∈ U, ∥∇ vd(∇2L(w)) ∥2 = 0 . In this case, the river is a straight line parallel to the direction of vd(∇2L(w)) .

Under Assumption 3, vd(∇2L(w)) is a constant vector for w ∈ U and we will use vd to denote this vector. We will also assume that the update is deterministic in the direction of the river, which simplifies our proof while still capturing the essential dynamics of SGD. Consequently, we can express the SGD update as follows: 

˜w(k + 1) = ˜ wk − ηk∇L ( ˜ w (k)) + ηkgk, gk ∼ N 0, σ 2 Id − vdvTd

 , ˜w(0) = w ∈ M .

(4) Here N (μ, Σ) indicates the normal distribution with mean μ and covariance Σ. Compared to deterministic gradient descent, the introduced noise gk causes the iterates to deviate from the river instead of fully converging to it (see the difference between Figure 5b and Figure 5c). Consequently, we need to impose additional assumptions on the loss landscape to analyze the dynamics of SGD. 

Assumption 4 (Regularity Assumption for SGD) . In the setting of Assumptions 2, we assume in addition the following: 

81. Bounded Hessian. There exists a constant τ > 0, such that for any weight w ∈ U , the nuclear norm of the Hessian is bounded. 

∥∇ 2L(w)∥∗ =

> d

X

> i=1

|λi

∇2L(w) | ≤ τ. 

2. Bounded Third Order Gradient. There exist constants ρ > 0, κ ′ ∈ [0 , 0.01] , such that, 

∥∇ 3L(w)∥op ≤ ρ, ∆ρ ≤ κ′γ2.

3. Bounded Loss. There exists a constant M > 0 such that ∀w, L (w) < M .

In this assumption, we treat κ′ as a small constant, indicating that the influence of the third-order gradient is minimal. This suggests that the overall shape of the loss landscape is predominantly governed by the first and second-order information. We will now analyze the dynamics of SGD in two phases: the stable phase and the decay phase. In both phases, the iterates will track the reference flow with progress linear to the sum of the learning rates. At the same time, the iterates will also incur a loss due to the noise, which will be linear with respect to the learning rate on the last step. 3.4.1 STABLE PHASE 

We start with the stable phase, where the learning rate ηk = η remains constant. Similar to the deterministic case, we will demonstrate that the expected loss of the iterate E[L( ˜ w(t))] closely follows the loss along the reference flow L(x(T )) , with T ≈ ηt . However, the stochasticity in the updates introduces an additional term, ησ 2, into the loss. This provides a formal basis for decomposing the loss into its river and hill components, that is, L(x(T )) and ησ 2, respectively. 

Theorem 3.4. Suppose a loss L is a river valley (Definition 3.1) and satisfies Assumptions 3 and 4. Then, for any constants δ ∈ (0 , 1) , for sufficiently small learning rate η depending on the regularity constants, 1, there exists a time shift T0 depending on w and η, the SGD iterates (defined in Equation (4) ) with ηk = η satisfies that for any integer k ∈ [1 /ηγ, T max /η ], there exists a 

˜t ∈ [(1 − ϵt)ηk, (1 + ϵt)ηk ] satisfying that, 

E[L ( ˜ w(k))] − L(x(T0 + ˜ t)) = ( d − 1) ησ 2/2 + ϵL

where ϵt = 4 ηγ flat and |ϵL| ≤ τ η 2σ2 +ρ(Cdησ 2/γ )3/2 +Cκ ′dησ 2 +δ(2 M +ησ 2d) ≪ (d−1) ησ 2

with C = 200 log(64 γT /δ ).

The proof is deferred to Appendix A.6. In Theorem 3.4, the error term in the approximation of the pace of the projection remains the same as in the deterministic case (Theorem 3.3). However, the stochasticity introduces an additional hill component (d − 1) ησ 2/2 to the expected loss at the iterate. The hill component increases linearly with the learning rate. The error term in loss term ϵL can be decomposed into three parts: (1) τ η 2σ2 + ρ(Cησ 2/γ )3/2 are higher order discretization effects of learning rate η; (2) Cκ ′dησ 2 is caused by the change of the Hessian in the valley dimensions and will diminish when κ′ is small; (3) δ(2 M + ησ 2d) accounts for the small chances that the iterate will escape the neighborhood of the river due to the stochastic updates. While the theorem only considers the case where vd is a constant vector, we conjecture that the theorem can be extended to a general setting and verify this conjecture on a toy loss (see Figure 5c). 3.4.2 DECAY PHASE 

Finally, we will consider the decay phase in training and will show that a proper decaying schedule can reduce the hill component of the loss rapidly. We will first define our decaying schedule, starting from step ks = ⌈T /η ⌉:

ηk = η

2 + ( k − ks)ηγ , ks ≤ t ≤ 1.1ks. (5) We choose this schedule to maximize the loss decrease rate on a quadratic function (see Appendix A.2) because we perform quadratic approximations of the loss near the river in our analysis. Our theorem predicts that the hill component of the loss will decrease linearly with the learning rate under this learning rate schedule, consistent with the empirical findings in Hu et al. (2024). 

> 1Deferred to Assumption 7 in Appendix.

9Theorem 3.5. Under the setting of Theorem 3.4, the SGD iterates (defined in Equation (4) ) with the learning rate schedule defined in Equation (5) satisfies that for any integer k ∈ [ks, 1.1ks], there exists a ˜t ∈ [(1 − ϵt)T (k), (1 + ϵt)T (k)] satisfying that, 

E[L ( ˜ w(k))] − L(x(T0 + ˜ t)) ≤ (d − 1) ηkσ2/2 + ϵL

with T (k) = T + kP

> i=ks

ηi.Lr Decay Iteration Predicted Loss  WSD Small LR 

Figure 6: Predicted Loss Curve of SGD By Theorems 3.4 and 3.5 on Loss L(x1, x 2) = γx 22/2 − x1.The formal proof is deferred to Appendix A.7. Compared with Theorem A.30, the hill component is now dominated by 

(d − 1) ηkσ2/2, scaling linearly with the decaying learning rate. When the oscillation level σ is large compared to the loss changes along the river, the loss decrease can then appear faster in the decay phase than in stable phases (see Figure 6). Further, the decaying phase also makes progress along the river, which corresponds to the term kP

> i=ks

ηi in the theorem. Finally, the terms used in our theorem match the scaling law formulation in the concurrent work (Tissue et al., 2024). 3.5 FUTURE EXTENSIONS 

We only consider a 1-dimensional river in the theoretical analysis above. However, it is possible to extend our assumptions to a generalized k-dimensional river, where the gradient lies in the flattest 

k-dimensional subspace for every point on the river. 

Assumption 5. We assume the existence of a “generalized river”, which is a p-dimensional manifold 

M such that any point w ∈ M has a gradient ∇L(w) lies in the eigenspace spanned by the last k

eigenvectors’ direction of the Hessian, {vi

∇2L(w) | i ∈ [d − p + 1 , d ]}.

Based on this assumption, we can define generalized river valley Structure . We believe that under some appropriate assumptions, there will be a similar coupling between the dynamics in the original river valley landscape and the dynamics constrained on the generalized river, and leave this for future work. There are several other potential technical improvements to our theory that could be explored in future works. First, the analysis of the stochastic setting may be extended to include a river that is not a straight line. Second, the multiplicative constant of 4 in the eigengap condition (Assumption 2.3) might be eliminated through more refined analysis. Lastly, the upper bound on the learning rate in Theorem 3.3 (currently γ/ 2γ2max ) could potentially be improved to Θ(1 /γ max ) through more fine-grained analysis, which is the maximal learning rate in the quadratic case. 3.6 VISUALIZING THE RIVER VALLEY 

We use a direct probing method to verify our theory. Our theory suggests that when the learning rate is large, the model will bounce back and forth between the sharp valleys. However, in the decay phase, the model will move downwards the hillside to approach the river. This suggests that if we connect two checkpoints in the stable phase, we should expect to see a projection of the valley, and if we connect two checkpoints in the decay phase, we should expect to see smooth decreasing curves. To verify this, we pretrain a 124M GPT-2 model on OpenWebText. In the first run, we train the model with a constant learning rate for 25B tokens and interpolate between two checkpoints at 20B and 25B tokens (Figure 7a). In the second run, we branch off from the first run at 20B tokens and decay the learning rate for 5B tokens, and we interpolate between two checkpoints at 20B and 25B tokens (Figure 7b). The interpolation results closely resembles our theory. This observation is also consistent with Sanyal et al. (2023) which shows weight averaging improves model performance in the earlier part of the cosine training runs, where the learning rates are higher. Additionally, the smooth decreasing curves we observed when connecting two checkpoints in the decay phase are consistent with the findings in Hägele et al. (2024). 10 0.0 0.2 0.4 0.6 0.8 1.0 t3.00 3.02 3.04 Loss     

> tW 0+ (1 t)W1
> W0: 20B-tokens ckpt
> W1: 25B-tokens ckpt

(a) Stable Phase 0.0 0.2 0.4 0.6 0.8 1.0 t3.02 2.96 2.92 Loss  tW 0 + (1 t)W1   

> W0: 20B-tokens ckpt
> W1: 25B-tokens ckpt

(b) Decay Phase 

Figure 7: Probing Loss Landscape. 

We validate the river valley analogy by interpolating stable and decay phases in GPT-2 pretraining experi-ments. We observe that loss resem-bles a valley when constrained on the segment connecting two models during the stable phase and smoothly decreases when connecting two mod-els during the decay phase. 

## 4 UNCERTAINTY VARIATION IN DATA DISTRIBUTION SHAPES THE RIVER 

## VALLEY LANDSCAPE 

What causes the loss landscape to resemble a river valley structure? In this section, we propose and validate the hypothesis that variations in next-token uncertainty shape the loss landscape. When predicting a deterministic fact, a large learning rate can boost the model’s confidence, accelerating learning. However, when the next token is inherently ambiguous—such as the continuation of a phrase like "I am"—the model must learn a calibrated distribution, which may necessitate a smaller step size. This variation in uncertainty leads to differences in sharpness across the loss landscape, resulting in the river valley structure. 

A Toy Bigram Language. We formalize this intuition using a synthetic language composed of cities and names, where each city corresponds to a unique distribution of its citizens’ names. For instance, one city might have a highly deterministic distribution, with most residents named "Ken“, while another city may have a more diverse distribution of names. This synthetic language follows the structure in Allen-Zhu & Li (2024). The goal is to learn the distribution of names conditioned on each city. We show that cities with more deterministic name distributions align with flatter regions in the loss landscape (the "river"). In contrast, cities with more diverse name distributions correspond to sharper regions (the "hillsides"). Stochastic 

> Deterministic
> Ken
> Bob
> Alex
> 0.9
> 0.1
> 0.3
> 0.4
> 0.3

Figure 8: Visualization of Toy Bi-gram Language. We design a syn-thetic dataset where each city has a unique name distribution. The left shows the name distributions for two cities, one deterministic and one stochastic. Formally, let the set of cities be represented by {1, . . . , n } and the set of names by {1, . . . , m }. Data is generated by first se-lecting a city i uniformly at random, then sampling a name 

j according to the city’s name distribution. The name distri-bution for city i is parameterized by a categorical distribution 

Categorical([ Pi,j ]mj=1 ), where Pi,j represents the probability of selecting name j in city i, and each Pi,j > 0. To quantify the uncertainty in each city’s name distribution, we compute the Gini impurity of the distribution as: 

Ui = I G(name | city = i) = 1 −

> m

X

> j=1

P 2 

> i,j

∈



0, 1 − 1

m



.

The value of Ui reflects the uncertainty of city i’s name distribution. When the distribution is close to deterministic—i.e., there exists a j such that Pi,j is near 1— Ui approaches its lower bound of 0. Conversely, for a nearly uniform distribution, Ui approaches its upper bound of 1 − 1 

> m

. Given this setup, we parameterize our model with Θ ∈ Rn×m, where each row corresponds to a city and each column to a name. The model estimates the probability of name j for city i using the softmax function exp(Θ i,j )Pmk=1 exp(Θ i,k ) .We use sampled data to train this model. Specifically, for each sampled city i, a name j is drawn according to the true distribution Pi,j . The model’s task is to predict the correct name based on the sampled city, minimizing the negative log-likelihood (NLL) over the sampled data. The population 11 loss is given by: 

L(Θ) = 1

n

> n

X

> i=1

ℓi(Θ i, :), ℓi(Θ i, :) = −

> m

X

> j=1

Pi,j log exp(Θ i,j )

Pmk=1 exp(Θ i,k ) . (6) This loss is separable across different cities, meaning that the contribution from each city is inde-pendent. The loss component ℓi(Θ i, :) captures the contribution from city i, and different name distributions across cities lead to different forms of ℓi. Considering a parameter Θ∗ that mini-mizes the loss L, we will show that cities with more stochastic name distributions correspond to sharper components in the loss landscape, as reflected by the average-direction sharpness of ℓi

(Tr( ∇2ℓi(θ)) |θ=Θ ∗ 

> i, :

). 

Lemma 4.1. The average-direction sharpness of loss component ℓi at Θ∗ equals the uncertainty of the name distribution ( Ui). Tr( ∇2ℓi(θ)) |θ=Θ ∗ 

> i, :

= Ui.

Lemma 4.1 demonstrates that at the global minimum, the sharpness associated with a city decreases as the city’s name distribution becomes more deterministic. This aligns with the intuition that a deterministic token corresponds to a flatter loss direction. In a generalized river valley landscape, the hillsides represent the sharper components of the loss, which in this context correspond to cities with more stochastic name distributions. Conversely, the river corresponds to cities with more deterministic name distributions. We can further establish the existence of a generalized river (Assumption 5) in this loss landscape under appropriate assumptions about P (see Theorem A.33). Along the river, the gradient remains nonzero only for the cities with more deterministic name distributions, reinforcing the connection between determinism and flatness in the loss landscape. 800 1000 1200 Steps 1.20 1.25 1.30 Loss Decay Stable Cosine 10 1 0 10 1

> Decrease in Loss 050 100 150 200 Density Deterministic Stochastic

Figure 9: Loss Curves and Relative Loss Decrease Distribution. The left figure reproduces the non-traditional loss curve of WSD on the synthetic language, showing that the loss remains elevated during the stable phase but sharply declines during the decay phase. The right figure displays the distribution of the relative loss difference from the two different distributions comparing the stable phase and the decay phase. We can observe that the loss decrease over the stochastic distribution is much larger than the decrease in the deterministic distribution. 

Empirical Verification. We empirically verify that the loss curve of WSD can be reproduced in our synthetic setting. The dataset used contains two types of cities: (1) a deterministic type with name distribution’s entropy less than 0.2, and (2) a stochastic type with name distribution’s entropy greater than 1. Each type contains 1.8k cities and there are 10 possible names. We first train a toy model on this synthetic data and successfully replicate the non-traditional loss curve of WSD (Figure 9,left). Next, we convert the data into a synthetic language in the format "The resident of [CITY]: [NAME]" and fine-tune a GPT-2 model, pretrained on OpenWebText, using this synthetic data. We experiment with two different learning rate schedules: a constant schedule (stable) and a decaying schedule (decay). We then calculate the difference in loss between the two models’ predictions for the first token of "[NAME]". A significant Spearman correlation of 0.388 (Figure 9,right) is observed between the loss difference and the ground truth entropy per city. This correlation indicates that the loss decrease is greater during the decay phase for more stochastic populations. Furthermore, although 12 0 25000 50000 Step 2.1 2.2 2.3 2.4 Loss 0.1B Parameters WSD-S Cosine 0 25000 50000 Step 2.0 2.1 2.2 2.3 Loss 0.3B Parameters WSD-S Cosine 0 25000 50000 Step 1.8 1.9 2.0 2.1 Loss 0.6B Parameters WSD-S Cosine 0 25000 50000 Step 1.8 1.9 2.0 2.1 Loss 1.2B Parameters WSD-S Cosine 0 10000 20000 30000 40000 50000 Step 0min peak Learning Rate WSD-S cosine Figure 10: Comparison with the Cosine Oracles. We show that the WSD-S schedule can perform similarly to the Cosine schedules in a single run. The ⋆ in the graphs visualize the terminating validation loss of different Cosine runs. The largest validation loss gap between the WSD-S and the Cosine schedules is 6e-3. The lower right figure plots the learning rate curves used in this experiment. the decay phase achieves a lower overall loss, the mean loss for the deterministic sub-population is slightly higher than in the stable run, suggesting that the stable run better learns the deterministic sub-population. 

## 5 WSD -S: A S IMPLIFICATION OF THE WSD SCHEDULE 

5.1 METHOD 

The goal of continual pretraining is to generate checkpoints that exhibit good performance at multiple compute budgets in one run. Formally, our goal is to achieve multiple intermediate checkpoints θTk ,each corresponding to a computing budget (number of steps) Tk for k ∈ { 1, . . . , K }.A strong baseline to measure the performance of θTk would be running cosine learning rates (Fig-ure 10, lower right) for each budget Tk separately, decays the learning rate linearly to the cosine function between [0 , π ]. We will dub this oracle method as Cosine-Oracle . However, Cosine-Oracle 

can’t be done in a single run and will incur a high total compute budgets P 

> k

Tk. A simple modifi-cation to Cosine-Oracle is to use multiple consecutive cosine learning rates between Tk−1 and Tk

(Figure 2b, last row), which we will dub as Cyclic-Cosine . Cyclic-Cosine only requires a total com-pute budgets TK . However, it leads to non-negligible performance lost compared to Cosine-Oracle 

(Hu et al. (2024)). Warmup-Stable-Decay ( WSD ) address this issue by maintaining a main branch that keep using a constant learning rate after warmup process and branch off using a decaying learning rate to achieve intermediate checkpoints. One can then continue pretrain from a checkpoint in the main branch by resuming with the same constant learning rate. Formally, WSD introduce decay starting points D1, . . . , D k such that Ti−1 < D i < T i. WSD will then correspond to the following process (Figure 2b, second row): 1. Get a main branch of checkpoints θmain by running a constant learning rate schedule for DK

steps. 2. For each k, run a decaying learning rate schedule for Tk − Dk steps starting from θmain  

> Dk

to get 

θTk .The above process reutilizes the main branch of checkpoints θmain for each Tk and hence reduces the total compute budget to TK + P

> k

(Tk − Dk). Recall that in the river valley landscape model, the Warmup-Stable-Decay ( WSD ) algorithm can be viewed as a combination of a large learning rate phase to speed up progress down the river and a rapid learning rate drop at the end to reduce the oscillation. Because the decay phase also makes progress along the river (see Theorem 3.5), we proprose a simplified version of WSD , called Warmup-Stable-Decay-Simplified ( WSD-S ), that 13 min peak Cyclic-Cosine     

> min peak
> Learning Rate  Cosine-WSD
> min peak WSD-Cosine Init Intermediate Checkpoint 1 Intermediate Checkpoint 2
> min peak WSD-S Init Intermediate Checkpoint 1 Intermediate Checkpoint 2 1.9 2.0 2.1 2.2 Loss Cyclic-Cosine Cosine-WSD WSD-Cosine WSD-S

Figure 11: Cosine Learning Rate Implicitly Hurts the Models for Future Continual Learning. 

We show that while WSD and the cosine learning rate schedule may produce similar validation loss in a single run, a model trained with the cosine learning rate schedule is implicitly hurt compared to the model trained with WSD for future Continual learning. On the 0.6B models, after training the models for 50B tokens using both WSD-S and the cosine learning rate schedule, we continually train two models for another 50B tokens using both learning rates. We observe that the model trained with 

WSD-S consistently outperforms the model trained with the cosine learning rate when used as the starting point for further training. continues with another stable phase leaving off of the end of the previous decay phase (see the first row of Figure 2b) without separating the training process into two branches. Formally, the WSD-S 

learning rate schedule is defined as follows: 

ηk =

decay (Ti − Di, η max , η min )[ t − Di] if ∃i, D i < t ≤ Ti;

ηmax otherwise. (7) The key difference from our methods is the choice of initialization point when retraining starts. In 

WSD , the second stable phase uses the model before the decay phase, whereas we use the model after it. This process is more convenient to implement because it does not require rolling back to the main branch after each decay phase. Here the learning rate decay function decay can take many forms that decay the learning rate from ηmax to ηmin over Ti − Di steps. In this paper, we will use the inverse proportional decay function as defined in Equation (8) for all experiments (visualized in Figure 2b, first two rows). 

1

decay (T, η min , η max ) =

"

tT

1

ηmin 

+



1 − tT

 1

ηmax 

t ∈ { 0, 1, . . . , T }

#

. (8) This function is motivated by the analysis on quadratic functions in Theorem 3.5. The reciprocal of the learning rate linearly interpolates from the reciprocal of maximal to the reciprocal of minimal learning rate. 5.2 EXPERIMENTS 

5.2.1 SETUP 

Architecture and data. We adopt the LLaMA architecture from Touvron et al. (2023), adjusting the hyperparameters to create four model sizes: 0.1B, 0.3B, 0.6B, and 1.2B. The exact hyperparameters are deferred to Appendix B. These models are trained on the Pile dataset (Gao et al., 2020) with a context length of 4096 and a batch size of 4M tokens. 

Implementation. We set the batch size to 1024 and fixed the peak learning rate for the same model size for all the methods. For the 0.1B and 0.3B models, we use a peak learning rate of 6e-4, and for 14 0 25000 50000 Step 2.1 2.2 2.3 2.4 2.5 Loss 0.1B Parameters WSD WSD-S 0 25000 50000 Step 2.0 2.1 2.2 2.3 2.4 Loss 0.3B Parameters WSD WSD-S 0 25000 50000 Step 1.8 1.9 2.0 2.1 2.2 Loss 0.6B Parameters WSD WSD-S 0 25000 50000 Step 1.8 1.9 2.0 2.1 2.2 Loss 1.2B Parameters WSD WSD-S Figure 12: Comparison With WSD . We show that WSD-S performs favorably compared with WSD 

when the total computes is fixed, achieving a consistent improvement over WSD on all the model sizes when trained for approximately 200B tokens. the 0.6B and 1.2B models, we use a peak learning rate of 4e-4. These values are chosen following current empirical practice (e.g. see Groeneveld et al. (2024)). We set the minimal learning rate to 0.1 of the peak learning rate. We use a TPU v3-256 model to train the model with the Levanter framework in Jax (Bradbury et al., 2018; CRFM, 2024). The fraction of time spent decaying is chosen to be 10% .The only exception is that when running WSD on the 0.3B models, we encounter a loss spike after training for 22.5B tokens and decay at the checkpoint trained for 22B tokens instead. This change is in favor of WSD in our comparison between WSD-S and WSD . The detailed hyperparameters are deferred to Appendix B. 5.2.2 RESULTS 

WSD-S performs competitively with Cosine-Oracle . The three endpoints of WSD-S are set at 50B, 100B, and 200B tokens for all models. As shown in Figure 10, WSD-S delivers competitive results compared to Cosine-Oracle in a single run. 

WSD-S significantly outperforms Cyclic-Cosine . We compare the Cyclic-Cosine and the WSD-S on 0.6B models with a total token budget of 100B tokens. Both schedules reduce to a minimal learning rate at 50B tokens to obtain an intermediate checkpoint. Our results show that WSD-S outperforms 

Cyclic-Cosine with a significant performance gap of 4e-2 (Figure 11). A common belief is that loss spiking after increasing the learning rate is the main cause of the performance loss in Cyclic-Cosine .However, this belief does not explain the advantage of WSD-S . We hypothesize that a model trained with a small learning rate for too long, as with Cosine, is implicitly hurt compared to a model trained with a large learning rate for the majority of the run, as with WSD or WSD-S .To show that the model trained with WSD is more suitable for continual training, we conducted ablation studies by interchanging the schedules in the latter half of the runs to create two new learning rates (Cosine-WSD and WSD -Cosine). Among the four runs, the model trained using WSD for the first half consistently achieved lower loss in continual learning, indicating that WSD produces models more suitable for continual learning, even after learning rate decay. 

WSD-S matches (and slightly outperforms) WSD given the same total compute. For WSD ,we adopt the following comparison methodology: assuming a 10 % decay portion, to get three checkpoints at 12.5k, 25k, and 50k steps, WSD then requires corresponding total steps of 12.5k, 26.25k, and 53.75k. Hence, we examine whether WSD-S can output three models of matching or better performance in the same corresponding steps (see Figure 12). Our results suggest that WSD-S 

consistently outperforms WSD when trained on 200B tokens and underperforms WSD only on the smallest scale experiments when we trained 0.1B models for 25k steps. As this is the smallest scale experiment, we conclude that WSD-S has a slight advantage over WSD when the total compute is fixed. This matches our intuition that WSD-S can reuse the decay phases of previous checkpoints, leading to a more efficient use of the total compute. As a simpler version of WSD , WSD-S is more user-friendly for open-source pretrained models, allowing users to continue training the final checkpoint without needing intermediate ones given that the pretrained models are trained with WSD or WSD-S .

WSD and WSD-S is not sensitive to the fraction of time spent decaying We conclude with an ablation study on the fraction of time spent decaying, and the result is shown in Figure 13. The final performance matches tightly within the range of 8% to 12% , showing small sensitivity to the choice of the decay portion. However, in our experiments, we observe that decaying near a loss spike can lead to a significant performance loss (Figure 13, right).With the large learning rate, the training runs tend to be very volatile and there are multiple loss spikes in the training (see Figure 10). If a decay happens closely 15 12% 10% 8% 6% 4% Decay Phase / Total Steps 1.858 1.860 1.862 Loss 

> WSD-S

(a) 1.2B Models on 200B to-kens 14% 12% 10% 8% 6% Decay Phase / Total Steps 2.198 2.201 2.204 Loss 

> Loss spike
> WSD-S

(b) 0.1B Models on 100B to-kens 23000 24000 25000 Step 2.1 2.3 2.5 Loss Decay at 23000 Steps Decay at 23500 Steps 

(c) 0.1B Models on 100B Tokens. Decay Near a Loss Spike (6%) 

Figure 13: Ablation Study on the Sensitivity of Fraction of Time Decaying . This study examines two settings: a smaller scale with 0.1B parameters trained on 100B tokens (middle figure) and a larger scale with 0.6B parameters trained on 200B tokens (left figure). The results indicate that the final performance is similar when the decay phase is 8%-12% of the total training steps. However, the right figure demonstrates a significant performance loss when decaying near a loss spike. It compares two training loss curves with decay phases of 8% and 6% of the total compute on the 0.lB models, where the latter starts immediately after a loss spike, leading to a validation loss increase of 2e-2. 

after a loss spike and the loss has not yet decreased to its original level, it is typical that the final validation loss will be worse by 1e-2 or even more. We observe the same phenomenon for WSD , and when such a scenario happens, we suggest either running longer till the loss stabilizes or rolling back to a slightly earlier checkpoint before the loss spikes and decays from there. 

## 6 CONCLUSION 

In this work, we propose a river valley landscape metaphor to explain why large learning rates can make implicit progress in training that can only be revealed when the learning rate is decayed. Further, we propose a simple data model that can generate the river valley landscape, attributing the difference of sharpness in different directions to the difference in uncertainty between different tokens. Based on our theory, we propose a learning rate schedule called WSD-S that can produce multiple intermediate checkpoints in a single-consecutive run as good as if we prespecified the individual budgets and used a tuned cosine learning rate. The learning rate schedule involves rapidly decaying to a minimal learning rate level at these budgets and resuming to a high constant learning rate immediately afterward and keeping the learning rate constant in the rest of the runs. From training language models from 0.1B to 1.2B parameters, we show WSD-S performs competitively with cosine learning rate and outperforms other compute-agnostic learning rates including WSD and cyclic-cosine learning rate fixing the total compute budget. 

## ACKNOWLEDGEMENT 

The authors would like to thank the support of NSF 2211780 and also would like to thank the Google TPU Research Cloud for the computing resources that enabled these experiments 16 REFERENCES 

Rahaf Aljundi, Lucas Caccia, Eugene Belilovsky, Massimo Caccia, Min Lin, Laurent Charlin, and Tinne Tuytelaars. Online continual learning with maximally interfered retrieval, 2019. Zeyuan Allen-Zhu and Yuanzhi Li. Physics of language models: Part 3.3, knowledge capacity scaling laws, 2024. URL https://arxiv.org/abs/2404.05405 .Maksym Andriushchenko, Aditya Varre, Loucas Pillaud-Vivien, and Nicolas Flammarion. Sgd with large step sizes learns sparse features, 2023. URL https://arxiv.org/abs/2210.05337 .Zhangir Azerbayev, Hailey Schoelkopf, Keiran Paster, Marco Dos Santos, Stephen McAleer, Albert Q. Jiang, Jia Deng, Stella Biderman, and Sean Welleck. Llemma: An open language model for mathematics, 2024. URL https://arxiv.org/abs/2310.10631 .Guy Blanc, Neha Gupta, Gregory Valiant, and Paul Valiant. Implicit regularization for deep neural networks driven by an ornstein-uhlenbeck like process, 2020. James Bradbury, Roy Frostig, Peter Hawkins, Matthew James Johnson, Chris Leary, Dougal Maclaurin, George Necula, Adam Paszke, Jake VanderPlas, Skye Wanderman-Milne, and Qiao Zhang. JAX: composable transformations of Python+NumPy programs, 2018. URL 

http://github.com/google/jax .Yuhang Cai, Jingfeng Wu, Song Mei, Michael Lindsey, and Peter L. Bartlett. Large stepsize gradient descent for non-homogeneous two-layer networks: Margin improvement and fast optimization, 2024. URL https://arxiv.org/abs/2406.08654 .Shouyuan Chen, Sherman Wong, Liangjian Chen, and Yuandong Tian. Extending context window of large language models via positional interpolation, 2023. URL https://arxiv.org/abs/ 2306.15595 .Andrea Cossu, Tinne Tuytelaars, Antonio Carta, Lucia Passaro, Vincenzo Lomonaco, and Davide Bacciu. Continual pre-training mitigates forgetting in language and vision, 2022. Stanford CRFM. Levanter. https://github.com/stanford-crfm/levanter , 2024. Yiming Cui, Ziqing Yang, and Xin Yao. Efficient and effective text encoding for chinese llama and alpaca, 2024. URL https://arxiv.org/abs/2304.08177 .Damek Davis, Dmitriy Drusvyatskiy, and Liwei Jiang. Gradient descent with adaptive stepsize converges (nearly) linearly under fourth-order growth, 2024. URL https://arxiv.org/ abs/2409.19791 .DeepSeek-AI, :, Xiao Bi, Deli Chen, Guanting Chen, Shanhuang Chen, Damai Dai, Chengqi Deng, Honghui Ding, Kai Dong, Qiushi Du, Zhe Fu, Huazuo Gao, Kaige Gao, Wenjun Gao, Ruiqi Ge, Kang Guan, Daya Guo, Jianzhong Guo, Guangbo Hao, Zhewen Hao, Ying He, Wenjie Hu, Panpan Huang, Erhang Li, Guowei Li, Jiashi Li, Yao Li, Y. K. Li, Wenfeng Liang, Fangyun Lin, A. X. Liu, Bo Liu, Wen Liu, Xiaodong Liu, Xin Liu, Yiyuan Liu, Haoyu Lu, Shanghao Lu, Fuli Luo, Shirong Ma, Xiaotao Nie, Tian Pei, Yishi Piao, Junjie Qiu, Hui Qu, Tongzheng Ren, Zehui Ren, Chong Ruan, Zhangli Sha, Zhihong Shao, Junxiao Song, Xuecheng Su, Jingxiang Sun, Yaofeng Sun, Minghui Tang, Bingxuan Wang, Peiyi Wang, Shiyu Wang, Yaohui Wang, Yongji Wang, Tong Wu, Y. Wu, Xin Xie, Zhenda Xie, Ziwei Xie, Yiliang Xiong, Hanwei Xu, R. X. Xu, Yanhong Xu, Dejian Yang, Yuxiang You, Shuiping Yu, Xingkai Yu, B. Zhang, Haowei Zhang, Lecong Zhang, Liyue Zhang, Mingchuan Zhang, Minghua Zhang, Wentao Zhang, Yichao Zhang, Chenggang Zhao, Yao Zhao, Shangyan Zhou, Shunfeng Zhou, Qihao Zhu, and Yuheng Zou. Deepseek llm: Scaling open-source language models with longtermism, 2024. Aaron Defazio, Ashok Cutkosky, Harsh Mehta, and Konstantin Mishchenko. When, why and how much? adaptive learning rate scheduling by refinement, 2023. URL https://arxiv.org/ abs/2310.07831 .Aaron Defazio, Xingyu Alice Yang, Harsh Mehta, Konstantin Mishchenko, Ahmed Khaled, and Ashok Cutkosky. The road less scheduled, 2024. URL https://arxiv.org/abs/2405. 15682 .17 Abhimanyu Dubey, Abhinav Jauhri, Abhinav Pandey, Abhishek Kadian, Ahmad Al-Dahle, Aiesha Letman, Akhil Mathur, Alan Schelten, Amy Yang, Angela Fan, Anirudh Goyal, Anthony Hartshorn, Aobo Yang, Archi Mitra, Archie Sravankumar, Artem Korenev, Arthur Hinsvark, Arun Rao, Aston Zhang, Aurelien Rodriguez, Austen Gregerson, Ava Spataru, Baptiste Roziere, Bethany Biron, Binh Tang, Bobbie Chern, Charlotte Caucheteux, Chaya Nayak, Chloe Bi, Chris Marra, Chris McConnell, Christian Keller, Christophe Touret, Chunyang Wu, Corinne Wong, Cristian Canton Ferrer, Cyrus Nikolaidis, Damien Allonsius, Daniel Song, Danielle Pintz, Danny Livshits, David Esiobu, Dhruv Choudhary, Dhruv Mahajan, Diego Garcia-Olano, Diego Perino, Dieuwke Hupkes, Egor Lakomkin, Ehab AlBadawy, Elina Lobanova, Emily Dinan, Eric Michael Smith, Filip Radenovic, Frank Zhang, Gabriel Synnaeve, Gabrielle Lee, Georgia Lewis Anderson, Graeme Nail, Gregoire Mialon, Guan Pang, Guillem Cucurell, Hailey Nguyen, Hannah Korevaar, Hu Xu, Hugo Touvron, Iliyan Zarov, Imanol Arrieta Ibarra, Isabel Kloumann, Ishan Misra, Ivan Evtimov, Jade Copet, Jaewon Lee, Jan Geffert, Jana Vranes, Jason Park, Jay Mahadeokar, Jeet Shah, Jelmer van der Linde, Jennifer Billock, Jenny Hong, Jenya Lee, Jeremy Fu, Jianfeng Chi, Jianyu Huang, Jiawen Liu, Jie Wang, Jiecao Yu, Joanna Bitton, Joe Spisak, Jongsoo Park, Joseph Rocca, Joshua Johnstun, Joshua Saxe, Junteng Jia, Kalyan Vasuden Alwala, Kartikeya Upasani, Kate Plawiak, Ke Li, Kenneth Heafield, Kevin Stone, Khalid El-Arini, Krithika Iyer, Kshitiz Malik, Kuenley Chiu, Kunal Bhalla, Lauren Rantala-Yeary, Laurens van der Maaten, Lawrence Chen, Liang Tan, Liz Jenkins, Louis Martin, Lovish Madaan, Lubo Malo, Lukas Blecher, Lukas Landzaat, Luke de Oliveira, Madeline Muzzi, Mahesh Pasupuleti, Mannat Singh, Manohar Paluri, Marcin Kardas, Mathew Oldham, Mathieu Rita, Maya Pavlova, Melanie Kambadur, Mike Lewis, Min Si, Mitesh Kumar Singh, Mona Hassan, Naman Goyal, Narjes Torabi, Nikolay Bashlykov, Nikolay Bogoychev, Niladri Chatterji, Olivier Duchenne, Onur Çelebi, Patrick Alrassy, Pengchuan Zhang, Pengwei Li, Petar Vasic, Peter Weng, Prajjwal Bhargava, Pratik Dubal, Praveen Krishnan, Punit Singh Koura, Puxin Xu, Qing He, Qingxiao Dong, Ragavan Srinivasan, Raj Ganapathy, Ramon Calderer, Ricardo Silveira Cabral, Robert Stojnic, Roberta Raileanu, Rohit Girdhar, Rohit Patel, Romain Sauvestre, Ronnie Polidoro, Roshan Sumbaly, Ross Taylor, Ruan Silva, Rui Hou, Rui Wang, Saghar Hosseini, Sahana Chennabasappa, Sanjay Singh, Sean Bell, Seohyun Sonia Kim, Sergey Edunov, Shaoliang Nie, Sharan Narang, Sharath Raparthy, Sheng Shen, Shengye Wan, Shruti Bhosale, Shun Zhang, Simon Vandenhende, Soumya Batra, Spencer Whitman, Sten Sootla, Stephane Collot, Suchin Gururangan, Sydney Borodinsky, Tamar Herman, Tara Fowler, Tarek Sheasha, Thomas Georgiou, Thomas Scialom, Tobias Speckbacher, Todor Mihaylov, Tong Xiao, Ujjwal Karn, Vedanuj Goswami, Vibhor Gupta, Vignesh Ramanathan, Viktor Kerkez, Vincent Gonguet, Virginie Do, Vish Vogeti, Vladan Petrovic, Weiwei Chu, Wenhan Xiong, Wenyin Fu, Whitney Meers, Xavier Martinet, Xiaodong Wang, Xiaoqing Ellen Tan, Xinfeng Xie, Xuchao Jia, Xuewei Wang, Yaelle Goldschlag, Yashesh Gaur, Yasmine Babaei, Yi Wen, Yiwen Song, Yuchen Zhang, Yue Li, Yuning Mao, Zacharie Delpierre Coudert, Zheng Yan, Zhengxing Chen, Zoe Papakipos, Aaditya Singh, Aaron Grattafiori, Abha Jain, Adam Kelsey, Adam Shajnfeld, Adithya Gangidi, Adolfo Victoria, Ahuva Goldstand, Ajay Menon, Ajay Sharma, Alex Boesenberg, Alex Vaughan, Alexei Baevski, Allie Feinstein, Amanda Kallet, Amit Sangani, Anam Yunus, Andrei Lupu, Andres Alvarado, Andrew Caples, Andrew Gu, Andrew Ho, Andrew Poulton, Andrew Ryan, Ankit Ramchandani, Annie Franco, Aparajita Saraf, Arkabandhu Chowdhury, Ashley Gabriel, Ashwin Bharambe, Assaf Eisenman, Azadeh Yazdan, Beau James, Ben Maurer, Benjamin Leonhardi, Bernie Huang, Beth Loyd, Beto De Paola, Bhargavi Paranjape, Bing Liu, Bo Wu, Boyu Ni, Braden Hancock, Bram Wasti, Brandon Spence, Brani Stojkovic, Brian Gamido, Britt Montalvo, Carl Parker, Carly Burton, Catalina Mejia, Changhan Wang, Changkyu Kim, Chao Zhou, Chester Hu, Ching-Hsiang Chu, Chris Cai, Chris Tindal, Christoph Feichtenhofer, Damon Civin, Dana Beaty, Daniel Kreymer, Daniel Li, Danny Wyatt, David Adkins, David Xu, Davide Testuggine, Delia David, Devi Parikh, Diana Liskovich, Didem Foss, Dingkang Wang, Duc Le, Dustin Holland, Edward Dowling, Eissa Jamil, Elaine Montgomery, Eleonora Presani, Emily Hahn, Emily Wood, Erik Brinkman, Esteban Arcaute, Evan Dunbar, Evan Smothers, Fei Sun, Felix Kreuk, Feng Tian, Firat Ozgenel, Francesco Caggioni, Francisco Guzmán, Frank Kanayet, Frank Seide, Gabriela Medina Florez, Gabriella Schwarz, Gada Badeer, Georgia Swee, Gil Halpern, Govind Thattai, Grant Herman, Grigory Sizov, Guangyi, Zhang, Guna Lakshminarayanan, Hamid Shojanazeri, Han Zou, Hannah Wang, Hanwen Zha, Haroun Habeeb, Harrison Rudolph, Helen Suk, Henry Aspegren, Hunter Goldman, Ibrahim Damlaj, Igor Molybog, Igor Tufanov, Irina-Elena Veliche, Itai Gat, Jake Weissman, James Geboski, James Kohli, Japhet Asher, Jean-Baptiste Gaya, Jeff Marcus, Jeff Tang, Jennifer Chan, Jenny Zhen, Jeremy Reizenstein, Jeremy Teboul, Jessica Zhong, Jian Jin, Jingyi Yang, Joe Cummings, Jon Carvill, Jon Shepard, Jonathan McPhie, 18 Jonathan Torres, Josh Ginsburg, Junjie Wang, Kai Wu, Kam Hou U, Karan Saxena, Karthik Prasad, Kartikay Khandelwal, Katayoun Zand, Kathy Matosich, Kaushik Veeraraghavan, Kelly Michelena, Keqian Li, Kun Huang, Kunal Chawla, Kushal Lakhotia, Kyle Huang, Lailin Chen, Lakshya Garg, Lavender A, Leandro Silva, Lee Bell, Lei Zhang, Liangpeng Guo, Licheng Yu, Liron Moshkovich, Luca Wehrstedt, Madian Khabsa, Manav Avalani, Manish Bhatt, Maria Tsimpoukelli, Martynas Mankus, Matan Hasson, Matthew Lennie, Matthias Reso, Maxim Groshev, Maxim Naumov, Maya Lathi, Meghan Keneally, Michael L. Seltzer, Michal Valko, Michelle Restrepo, Mihir Patel, Mik Vyatskov, Mikayel Samvelyan, Mike Clark, Mike Macey, Mike Wang, Miquel Jubert Hermoso, Mo Metanat, Mohammad Rastegari, Munish Bansal, Nandhini Santhanam, Natascha Parks, Natasha White, Navyata Bawa, Nayan Singhal, Nick Egebo, Nicolas Usunier, Nikolay Pavlovich Laptev, Ning Dong, Ning Zhang, Norman Cheng, Oleg Chernoguz, Olivia Hart, Omkar Salpekar, Ozlem Kalinli, Parkin Kent, Parth Parekh, Paul Saab, Pavan Balaji, Pedro Rittner, Philip Bontrager, Pierre Roux, Piotr Dollar, Polina Zvyagina, Prashant Ratanchandani, Pritish Yuvraj, Qian Liang, Rachad Alao, Rachel Rodriguez, Rafi Ayub, Raghotham Murthy, Raghu Nayani, Rahul Mitra, Raymond Li, Rebekkah Hogan, Robin Battey, Rocky Wang, Rohan Maheswari, Russ Howes, Ruty Rinott, Sai Jayesh Bondu, Samyak Datta, Sara Chugh, Sara Hunt, Sargun Dhillon, Sasha Sidorov, Satadru Pan, Saurabh Verma, Seiji Yamamoto, Sharadh Ramaswamy, Shaun Lindsay, Shaun Lindsay, Sheng Feng, Shenghao Lin, Shengxin Cindy Zha, Shiva Shankar, Shuqiang Zhang, Shuqiang Zhang, Sinong Wang, Sneha Agarwal, Soji Sajuyigbe, Soumith Chintala, Stephanie Max, Stephen Chen, Steve Kehoe, Steve Satterfield, Sudarshan Govindaprasad, Sumit Gupta, Sungmin Cho, Sunny Virk, Suraj Subramanian, Sy Choudhury, Sydney Goldman, Tal Remez, Tamar Glaser, Tamara Best, Thilo Kohler, Thomas Robinson, Tianhe Li, Tianjun Zhang, Tim Matthews, Timothy Chou, Tzook Shaked, Varun Vontimitta, Victoria Ajayi, Victoria Montanez, Vijai Mohan, Vinay Satish Kumar, Vishal Mangla, Vítor Albiero, Vlad Ionescu, Vlad Poenaru, Vlad Tiberiu Mihailescu, Vladimir Ivanov, Wei Li, Wenchen Wang, Wenwen Jiang, Wes Bouaziz, Will Constable, Xiaocheng Tang, Xiaofang Wang, Xiaojian Wu, Xiaolan Wang, Xide Xia, Xilun Wu, Xinbo Gao, Yanjun Chen, Ye Hu, Ye Jia, Ye Qi, Yenda Li, Yilin Zhang, Ying Zhang, Yossi Adi, Youngjin Nam, Yu, Wang, Yuchen Hao, Yundi Qian, Yuzi He, Zach Rait, Zachary DeVito, Zef Rosnbrick, Zhaoduo Wen, Zhenyu Yang, and Zhiwei Zhao. The llama 3 herd of models, 2024. URL https://arxiv.org/abs/2407.21783 .Ethan Dyer, Aitor Lewkowycz, and Vinay Ramasesh. Effect of scale on catastrophic forgetting in neural networks. In ICLR , 2022. URL https://openreview.net/forum?id=GhVS8_ yPeEa .K. J. Falconer. Differentiation of the limit mapping in a dynamical system. Journal of the London Mathematical Society , s2-27(2):356–372, 1983. doi: 10.1112/jlms/s2-27.2.356. URL https: //academic.oup.com/jlms/article-abstract/s2-27/2/356/814475 .C. Daniel Freeman and Joan Bruna. Topology and geometry of half-rectified network optimization, 2017. URL https://arxiv.org/abs/1611.01540 .Leo Gao, Stella Biderman, Sid Black, Laurence Golding, Travis Hoppe, Charles Foster, Jason Phang, Horace He, Anish Thite, Noa Nabeshima, Shawn Presser, and Connor Leahy. The pile: An 800gb dataset of diverse text for language modeling, 2020. Timur Garipov, Pavel Izmailov, Dmitrii Podoprikhin, Dmitry Vetrov, and Andrew Gordon Wilson. Loss surfaces, mode connectivity, and fast ensembling of dnns, 2018. URL https://arxiv. org/abs/1802.10026 .Priya Goyal, Piotr Dollár, Ross Girshick, Pieter Noordhuis, Lukasz Wesolowski, Aapo Kyrola, Andrew Tulloch, Yangqing Jia, and Kaiming He. Accurate, large minibatch sgd: Training imagenet in 1 hour, 2018. Dirk Groeneveld, Iz Beltagy, Pete Walsh, Akshita Bhagia, Rodney Kinney, Oyvind Tafjord, Ananya Harsh Jha, Hamish Ivison, Ian Magnusson, Yizhong Wang, Shane Arora, David Atkinson, Russell Authur, Khyathi Raghavi Chandu, Arman Cohan, Jennifer Dumas, Yanai Elazar, Yuling Gu, Jack Hessel, Tushar Khot, William Merrill, Jacob Morrison, Niklas Muennighoff, Aakanksha Naik, Crystal Nam, Matthew E. Peters, Valentina Pyatkin, Abhilasha Ravichander, Dustin Schwenk, Saurabh Shah, Will Smith, Emma Strubell, Nishant Subramani, Mitchell Wortsman, Pradeep 19 Dasigi, Nathan Lambert, Kyle Richardson, Luke Zettlemoyer, Jesse Dodge, Kyle Lo, Luca Sol-daini, Noah A. Smith, and Hannaneh Hajishirzi. Olmo: Accelerating the science of language models, 2024. URL https://arxiv.org/abs/2402.00838 .Kshitij Gupta, Benjamin Thérien, Adam Ibrahim, Mats L. Richter, Quentin Anthony, Eugene Belilovsky, Irina Rish, and Timothée Lesort. Continual pre-training of large language models: How to (re)warm your model?, 2023. Md Yousuf Harun, Jhair Gallardo, Tyler L. Hayes, Ronald Kemker, and Christopher Kanan. Siesta: Efficient online continual learning with sleep, 2023. Kaiming He, Xiangyu Zhang, Shaoqing Ren, and Jian Sun. Deep residual learning for image recognition, 2015. Danny Hernandez, Jared Kaplan, Tom Henighan, and Sam McCandlish. Scaling laws for transfer, 2021. Elad Hoffer, Itay Hubara, and Daniel Soudry. Train longer, generalize better: closing the generaliza-tion gap in large batch training of neural networks, 2018. Jordan Hoffmann, Sebastian Borgeaud, Arthur Mensch, Elena Buchatskaya, Trevor Cai, Eliza Rutherford, Diego de Las Casas, Lisa Anne Hendricks, Johannes Welbl, Aidan Clark, Tom Hennigan, Eric Noland, Katie Millican, George van den Driessche, Bogdan Damoc, Aurelia Guy, Simon Osindero, Karen Simonyan, Erich Elsen, Jack W. Rae, Oriol Vinyals, and Laurent Sifre. Training compute-optimal large language models, 2022. Shengding Hu, Yuge Tu, Xu Han, Chaoqun He, Ganqu Cui, Xiang Long, Zhi Zheng, Yewei Fang, Yuxiang Huang, Weilin Zhao, Xinrong Zhang, Zheng Leng Thai, Kaihuo Zhang, Chongyi Wang, Yuan Yao, Chenyang Zhao, Jie Zhou, Jie Cai, Zhongwu Zhai, Ning Ding, Chao Jia, Guoyang Zeng, Dahai Li, Zhiyuan Liu, and Maosong Sun. Minicpm: Unveiling the potential of small language models with scalable training strategies, 2024. Alexander Hägele, Elie Bakouch, Atli Kosson, Loubna Ben Allal, Leandro Von Werra, and Martin Jaggi. Scaling laws and compute-optimal training beyond fixed training durations, 2024. URL 

https://arxiv.org/abs/2405.18392 .Adam Ibrahim, Benjamin Thérien, Kshitij Gupta, Mats L. Richter, Quentin Anthony, Timothée Lesort, Eugene Belilovsky, and Irina Rish. Simple and scalable strategies to continually pre-train large language models, 2024. Yiding Jiang, Behnam Neyshabur, Hossein Mobahi, Dilip Krishnan, and Samy Bengio. Fantastic generalization measures and where to find them, 2019. Tosio Kato. Perturbation Theory for Linear Operators . Classics in Mathematics. Springer, Berlin, Heidelberg, 2nd edition, 1995. Lingkai Kong and Molei Tao. Stochasticity of deterministic gradient descent: Large learning rate for multiscale objective function, 2020. Timothée Lesort, Oleksiy Ostapenko, Diganta Misra, Md Rifat Arefin, Pau Rodríguez, Laurent Charlin, and Irina Rish. Challenging common assumptions about catastrophic forgetting, 2023. Yuanzhi Li, Colin Wei, and Tengyu Ma. Towards explaining the regularization effect of initial large learning rate in training neural networks, 2020. Zhiyuan Li, Sadhika Malladi, and Sanjeev Arora. On the validity of modeling sgd with stochastic differential equations (sdes), 2021. Zhiyuan Li, Tianhao Wang, and Sanjeev Arora. What happens after sgd reaches zero loss? –a mathematical framework, 2022. Hong Liu, Sang Michael Xie, Zhiyuan Li, and Tengyu Ma. Same pre-training loss, better downstream: Implicit bias matters for language models, 2022. 20 Hong Liu, Zhiyuan Li, David Hall, Percy Liang, and Tengyu Ma. Sophia: A scalable stochastic second-order optimizer for language model pre-training, 2024. Ilya Loshchilov and Frank Hutter. Sgdr: Stochastic gradient descent with warm restarts, 2017. Kaifeng Lyu, Zhiyuan Li, and Sanjeev Arora. Understanding the generalization benefit of normaliza-tion layers: Sharpness reduction, 2023. Chao Ma, Daniel Kunin, Lei Wu, and Lexing Ying. Beyond the quadratic approximation: the multiscale structure of neural network loss landscapes, 2022. Sadhika Malladi, Kaifeng Lyu, Abhishek Panigrahi, and Sanjeev Arora. On the sdes and scaling rules for adaptive gradient algorithms, 2023. Sanket Vaibhav Mehta, Darshan Patil, Sarath Chandar, and Emma Strubell. An empirical investigation of the role of pre-training in lifelong learning, 2023. Preetum Nakkiran, Gal Kaplun, Dimitris Kalimeris, Tristan Yang, Benjamin L. Edelman, Fred Zhang, and Boaz Barak. Sgd on neural networks learns functions of increasing complexity, 2019. Matteo Pagliardini, Pierre Ablin, and David Grangier. The ademamix optimizer: Better, faster, older, 2024. URL https://arxiv.org/abs/2409.03137 .Rui Pan, Haishan Ye, and Tong Zhang. Eigencurve: Optimal learning rate schedule for sgd on quadratic objectives with skewed hessian spectrums, 2022. URL https://arxiv.org/abs/ 2110.14109 .Yan Pan and Yuanzhi Li. Toward understanding why adam converges faster than sgd for transformers, 2023. Bowen Peng, Jeffrey Quesnelle, Honglu Fan, and Enrico Shippole. Yarn: Efficient context window extension of large language models, 2023. URL https://arxiv.org/abs/2309.00071 .Jack W. Rae, Sebastian Borgeaud, Trevor Cai, Katie Millican, Jordan Hoffmann, Francis Song, John Aslanides, Sarah Henderson, Roman Ring, Susannah Young, Eliza Rutherford, Tom Hennigan, Jacob Menick, Albin Cassirer, Richard Powell, George van den Driessche, Lisa Anne Hendricks, Maribeth Rauh, Po-Sen Huang, Amelia Glaese, Johannes Welbl, Sumanth Dathathri, Saffron Huang, Jonathan Uesato, John Mellor, Irina Higgins, Antonia Creswell, Nat McAleese, Amy Wu, Erich Elsen, Siddhant Jayakumar, Elena Buchatskaya, David Budden, Esme Sutherland, Karen Simonyan, Michela Paganini, Laurent Sifre, Lena Martens, Xiang Lorraine Li, Adhiguna Kuncoro, Aida Nematzadeh, Elena Gribovskaya, Domenic Donato, Angeliki Lazaridou, Arthur Mensch, Jean-Baptiste Lespiau, Maria Tsimpoukelli, Nikolai Grigorev, Doug Fritz, Thibault Sottiaux, Mantas Pajarskas, Toby Pohlen, Zhitao Gong, Daniel Toyama, Cyprien de Masson d’Autume, Yujia Li, Tayfun Terzi, Vladimir Mikulik, Igor Babuschkin, Aidan Clark, Diego de Las Casas, Aurelia Guy, Chris Jones, James Bradbury, Matthew Johnson, Blake Hechtman, Laura Weidinger, Iason Gabriel, William Isaac, Ed Lockhart, Simon Osindero, Laura Rimell, Chris Dyer, Oriol Vinyals, Kareem Ayoub, Jeff Stanway, Lorrayne Bennett, Demis Hassabis, Koray Kavukcuoglu, and Geoffrey Irving. Scaling language models: Methods, analysis & insights from training gopher, 2022. Colin Raffel, Noam Shazeer, Adam Roberts, Katherine Lee, Sharan Narang, Michael Matena, Yanqi Zhou, Wei Li, and Peter J. Liu. Exploring the limits of transfer learning with a unified text-to-text transformer, 2023. Elan Rosenfeld and Andrej Risteski. Outliers with opposing signals have an outsized effect on neural network optimization, 2023. Baptiste Rozière, Jonas Gehring, Fabian Gloeckle, Sten Sootla, Itai Gat, Xiaoqing Ellen Tan, Yossi Adi, Jingyu Liu, Romain Sauvestre, Tal Remez, Jérémy Rapin, Artyom Kozhevnikov, Ivan Evtimov, Joanna Bitton, Manish Bhatt, Cristian Canton Ferrer, Aaron Grattafiori, Wenhan Xiong, Alexandre Défossez, Jade Copet, Faisal Azhar, Hugo Touvron, Louis Martin, Nicolas Usunier, Thomas Scialom, and Gabriel Synnaeve. Code llama: Open foundation models for code, 2024. URL 

https://arxiv.org/abs/2308.12950 .21 Sunny Sanyal, Atula Neerkaje, Jean Kaddour, Abhishek Kumar, and Sujay Sanghavi. Early weight averaging meets high learning rates for llm pre-training, 2023. Leslie N. Smith. Cyclical learning rates for training neural networks, 2017. Samuel L. Smith, Erich Elsen, and Soham De. On the generalization benefit of noise in stochastic gradient descent, 2020. Minhak Song, Kwangjun Ahn, and Chulhee Yun. Does sgd really happen in tiny subspaces?, 2024. URL https://arxiv.org/abs/2405.16002 .Howe Tissue, Venus Wang, and Lu Wang. Scaling law with learning rate annealing, 2024. URL 

https://arxiv.org/abs/2408.11029 .Hugo Touvron, Louis Martin, Kevin Stone, Peter Albert, Amjad Almahairi, Yasmine Babaei, Nikolay Bashlykov, Soumya Batra, Prajjwal Bhargava, Shruti Bhosale, Dan Bikel, Lukas Blecher, Cris-tian Canton Ferrer, Moya Chen, Guillem Cucurull, David Esiobu, Jude Fernandes, Jeremy Fu, Wenyin Fu, Brian Fuller, Cynthia Gao, Vedanuj Goswami, Naman Goyal, Anthony Hartshorn, Saghar Hosseini, Rui Hou, Hakan Inan, Marcin Kardas, Viktor Kerkez, Madian Khabsa, Isabel Kloumann, Artem Korenev, Punit Singh Koura, Marie-Anne Lachaux, Thibaut Lavril, Jenya Lee, Diana Liskovich, Yinghai Lu, Yuning Mao, Xavier Martinet, Todor Mihaylov, Pushkar Mishra, Igor Molybog, Yixin Nie, Andrew Poulton, Jeremy Reizenstein, Rashi Rungta, Kalyan Saladi, Alan Schelten, Ruan Silva, Eric Michael Smith, Ranjan Subramanian, Xiaoqing Ellen Tan, Binh Tang, Ross Taylor, Adina Williams, Jian Xiang Kuan, Puxin Xu, Zheng Yan, Iliyan Zarov, Yuchen Zhang, Angela Fan, Melanie Kambadur, Sharan Narang, Aurelien Rodriguez, Robert Stojnic, Sergey Edunov, and Thomas Scialom. Llama 2: Open foundation and fine-tuned chat models, 2023. Szymon Tworkowski, Konrad Staniszewski, Mikołaj Pacek, Yuhuai Wu, Henryk Michalewski, and Piotr Miło´ s. Focused transformer: Contrastive training for context scaling, 2023. Tom Veniat, Ludovic Denoyer, and Marc’Aurelio Ranzato. Efficient continual learning with modular networks and task-driven priors, 2021. Mingze Wang, Jinbo Wang, Haotian He, Zilin Wang, Guanhua Huang, Feiyu Xiong, Zhiyu Li, Weinan E, and Lei Wu. Improving generalization and convergence by enhancing implicit regularization, 2024. URL https://arxiv.org/abs/2405.20763 .Yuqing Wang, Minshuo Chen, Tuo Zhao, and Molei Tao. Large learning rate tames homogeneity: Convergence and balancing effect, 2022. Jingfeng Wu, Peter L. Bartlett, Matus Telgarsky, and Bin Yu. Large stepsize gradient descent for logistic loss: Non-monotonicity of the loss improves optimization efficiency, 2024. URL 

https://arxiv.org/abs/2402.15926 .Kaichao You, Mingsheng Long, Jianmin Wang, and Michael I. Jordan. How does learning rate decay help modern neural networks?, 2019. Yang You, Jing Li, Sashank Reddi, Jonathan Hseu, Sanjiv Kumar, Srinadh Bhojanapalli, Xiaodan Song, James Demmel, Kurt Keutzer, and Cho-Jui Hsieh. Large batch optimization for deep learning: Training bert in 76 minutes, 2020. Xiaohua Zhai, Alexander Kolesnikov, Neil Houlsby, and Lucas Beyer. Scaling vision transformers, 2022. Jingzhao Zhang, Tianxing He, Suvrit Sra, and Ali Jadbabaie. Why gradient clipping accelerates training: A theoretical justification for adaptivity, 2020a. Jingzhao Zhang, Sai Praneeth Karimireddy, Andreas Veit, Seungyeon Kim, Sashank Reddi, San-jiv Kumar, and Suvrit Sra. Why are adaptive methods good for attention models? In H. Larochelle, M. Ranzato, R. Hadsell, M.F. Balcan, and H. Lin (eds.), Advances in Neu-ral Information Processing Systems , volume 33, pp. 15383–15393. Curran Associates, Inc., 2020b. URL https://proceedings.neurips.cc/paper_files/paper/2020/ file/b05b57f6add810d3b7490866d74c0053-Paper.pdf .22 A OMITTED PROOFS 

A.1 NOTATION .To denote aT b for two vectors, we will ⟨a, b ⟩. We will use the following function to denote the directional derivative of a mapping F : Rd → Rm:

∇F (x)[ v] = lim 

> α→0

F (x + αv ) − F (x)

α .

A.2 A WARMUP ON THE QUADRATIC FUNCTION 

We will first motivate the decaying function we choose Equation (8) using a simple example on quadratic function. 

Lemma A.1. Assuming that we are considering the following gradient descent 

yk+1 = yk − ηk∇(γy 2

> k

/2) − ηg k, g k ∈ N (0 , σ 2I).

Suppose η0 = ηmax and y0 follows a normal distribution N (0 , η max σ2 

> 2γ−ηmax γ2

). Then the following two statements hold, 1. If ∀t, η k = η0, yk will follow the same distribution as y0.2. Consider all the learning rate schedule ηk, the following is the optimal 

∀t ≥ 1, η ∗ 

> k

= 1

γ(k − 1) + 2

> ηmax

in the sense that it yields the fastest expected loss decrease. Suppose η∗ 

> k

corresponds to iterates variables y∗

> k

, for any ηk and its corresponding iterates variables yk,

E[γy 2

> k

/2] ≥ E[γ(y∗

> k

)2/2] = σ2

γ η∗

> k

.

Proof. We will denote σk = E[y2

> k

] and assume WLOG we start decayping at step 0. Then we will have 

σk = (1 − ηkγ)2σk−1 + η2

> k

σ2.

If we choose all ηk = ηmax , we can directly verify that σk = σ.If we choose ηk = σk−1γσk−1γ2+σ2 to minimize the right hand side, we will have that 

σk = σk−1σ2

σk−1γ2 + σ2 .

⇐⇒ 1

σk

= 1

σk−1

+ γ2

σ2 = 1

σ0

+ γ2kσ2 .

This implies σk = 1  

> 1
> σ0+γ2kσ2

and plugging into ηk = σk−1γσk−1γ2+σ2 we have that 

η∗ 

> k

= γγ2 + σ2

> σk−1

= γγ2k + σ2

> σ0

= γσ2 σk.

The optimality of η∗ 

> k

can be easily inferred from the proof. A.3 LANDSCAPE ANALYSIS 

We will parameterize PF (x) as vd(x)vd(x)T and PS (x) to denote I − PF (x). Throughout this section, we will assume vd(x) is continuous and pointing towards the direction of the gradient for all the x on the river. The following technical lemmas will be used repetitively in the proof. 23 Lemma A.2. Under Assumptions 1 and 2, the directional derivative of PS (x) and PF (x) exist and satisfied that 

∇PF (x)[ v] = −∇ PS (x)[ v] = ∇vd(x)[ v]vd(x)T + vd(x)∇vd(x)[ v]T .

Further 

∇PS (x)[ v]PS a = ⟨∇ vd(x)[ v], P S a⟩vd(x),

∇PS (x)[ v]PF a = ⟨vd, P F a⟩∇ vd(x)[ v].

∥∇ PS (x)[ v]∥2 ≤ γϵ 

∆ ∥v∥2.

Proof. As γflat is an unique eigenvalue of ∇2L(x + vt ) and ∇2L(x + vt ) is analytical with respect to t, by Theorem 6.1 of Kato (1995), we know that vd(x + vt ) is analytical with respect to t. Hence, the directional derivative exists. The proof is by applying the chain rule and noticing that ⟨vd(x), ∇vd(x)[ v]⟩ = 0 because vd(x) is always a unit vector. We will now define the projection of iterate to the river as the progress measure of the optimization dynamics. 

Definition A.3. For U in Assumption 2 and any w ∈ U , we define the following ODE as the projection flow: 

ϕ(w, 0) = w, dϕ (w, t ) = −PS (w)∇L (ϕ(w, t )) dt. (9) 

When lim t→∞ ϕ(w, t ) is well defined, we will define Φ( w) = lim t→∞ ϕ(w, t ) as the projection of w

to the river. 

The following lemma ensures that the projection function is well-defined and is close to w:

Lemma A.4. Under Assumptions 1 and 2, for any w satisfying that B(w, 2∆  

> γ

) ⊂ U , Φ( w) ∈ M 

exists and ∥w − Φ( w)∥2 ≤ 2∥PS (w)∇L(w)∥2 

> γ+2 γflat

. Moreover, movement along the projection flow decays exponentially, ∥PS (ϕ(w, t )) ∇L(ϕ(w, t )) ∥2 ≤ exp( −γt/ 2) ∥PS (w)∇L(w)∥2.Proof. We will track ∥PS (ϕ(w, t )) ∇L(ϕ(w, t )) ∥22 along the projection flow before ϕ(w, t ) leaves U ,

d∥PS (ϕ(w, t )) ∇L(ϕ(w, t )) ∥22

dt 

=2 ⟨PS (ϕ(w, t )) ∇L(ϕ(w, t )) , dP S (ϕ(w, t )) 

dt ∇L(ϕ(w, t )) + PS (ϕ(w, t )) d∇L(ϕ(w, t )) 

dt ⟩.

By Lemma A.2 and assumption 2, the first term can be bounded as 

⟨PS (ϕ(w, t )) ∇L(ϕ(w, t )) , dP S (ϕ(w, t )) 

dt ∇L(ϕ(w, t )) ⟩

= − ⟨ PS (ϕ(w, t )) ∇L(ϕ(w, t )) , ∇PS (ϕ(w, t ))[ PS (ϕ(w, t )) ∇L(ϕ(w, t ))] ∇L(ϕ(w, t )) ⟩

= − ⟨ PS (ϕ(w, t )) ∇L(ϕ(w, t )) , ∇vd(x)[ PS (ϕ(w, t )) ∇L(ϕ(w, t ))] ⟩⟨ vd, P F (ϕ(x, t )) ∇L(ϕ(x, t )) ⟩≤∥∇ L(ϕ(w, t )) ∥∥ PS (ϕ(w, t )) ∇L(ϕ(w, t )) ∥2 κγ 

∆ ≤ κγ ∥PS (ϕ(w, t )) ∇L(ϕ(w, t )) ∥2.

The second term is always negative 

⟨PS (ϕ(w, t )) ∇L(ϕ(w, t )) , P S (ϕ(w, t )) d∇L(ϕ(w, t )) 

dt ⟩

= − ⟨ PS (ϕ(w, t )) ∇L(ϕ(w, t )) , P S (ϕ(w, t )) ∇2L(ϕ(x, t )) PS (ϕ(w, t )) ∇L(ϕ(w, t )) ⟩≤ − (γ + 4 γflat )∥PS (ϕ(w, t )) ∇L(ϕ(w, t )) ∥2.

Summing up the two terms, 

d∥PS (ϕ(w, t )) ∇L(ϕ(w, t )) ∥22

dt ≤ − (γ + 2 γflat )∥PS (ϕ(w, t )) ∇L(ϕ(w, t )) ∥2.

24 By Lemma A.34, we have ∥PS (ϕ(w, t )) ∇L(ϕ(w, t )) ∥22 ≤ exp( −(γ + 2 γflat )t)∥PS (w)∇L(w)∥22.Hence ∀t > 0,

∥ϕ(w, t ) − w∥2 ≤

Z ∞

> 0

∥PS (ϕ(w, τ )) ∇L(ϕ(w, τ )) ∥2dτ 

≤ ∥ PS (w)∇L(w)∥2

Z ∞

> 0

exp( −(γ + 2 γflat )t/ 2) 

≤ 2∥PS (w)∇L(w)∥2

(γ + 2 γflat ) .

As B(w, ∆2γ ) ⊂ U , the analysis hold along the trajectory and this shows that Φ( w) = lim  

> t→∞

ϕ(w, t )

exists and that ∥Φ( w) − w∥2 ≤ 2∥PS (w)∇L(w)∥2 

> (γ+2 γflat )

.Further Φ( w) satisfies that PS (Φ( w)) ∇L(Φ( w)) = 0 , and by Assumption 2, Φ( w) ∈ M .The following lemmas focus on the properties of ∂Φ.

Lemma A.5. Under Assumptions 1 and 2, for any w satisfying that B(w, 2∆  

> γ

) ⊂ U , ∂Φ( w) is well-defined. Proof. Recall that Φ( w) = lim  

> n→∞

(ϕ ◦ ϕ ◦ . . . ϕ )

| {z } 

> ntimes

(w), as ϕ is differentiable (Lemma A.2) and M is the fixed point of Φ, by Theorem 5.1 of Falconer (1983), we have that ∂Φ( w) is well-defined. 

Lemma A.6. Under Assumptions 1 and 2, for any w satisfying that B(w, 2∆  

> γ

) ⊂ U , it holds that ∂Φ( w)PS (w)∇L(w) = 0 . Further for any w = x(t) ∈ M , it holds that ∂Φ( w)PS (w) = 0, ∂ Φ( w) dx (t) 

> dt

= dx (t) 

> dt

and that for any v, ∂Φ( w)v aligns with dx (t) 

> dt

.Proof. According to Lemmas A.4 and A.6, Φ, ∂ Φ is well-defined when B(w, 2∆  

> γ

) ⊂ U . Based on Definition A.3, we have that 

∀t, Φ( ϕ(w, t )) = Φ( w).

Hence, 

dΦ( ϕ(w, t )) 

dt |t=0 = 0 ,

Therefore, 

0 = ∂Φ( w) dϕ (w, t )

dt |t=0 = −∂Φ( w)PS (w)∇L(w).

For any w ∈ M and any v ∈ Rd, it holds that 

0 = d∂ Φ( w + αv )PS (w + αv )∇L(w + αv )

dα |α=0 

= ∂2Φ( w)[ v]PS (w)∇L(w) + ∂Φ( w)

h

∂P S (w)[ v]∇L(w) + PS (w)∇2L(w)v

i

= ∂Φ( w)

h

∂P S (w)[ v]∇L(w) + PS (w)∇2L(w)v

i

. (10) Define Jw(v) as the projection from v to ∂P S (w)[ v]∇L(w) + PS (w)∇2L(w)v.

Lemma A.7. Jw(v) is a linear projection and the range of Jw is the range of PS .Proof. Based on Lemma A.2, PS ∂P S (w)[ v]∇L(w) = ∂P S (w)[ v]∇L(w). Hence the range of Jw is a subspace of the range of PS . When v = PS (w)u̸ = 0 , based on Assumption 2, 

∥Jw(v)∥2 ≥ ∥ PS ∇2L(w)PS (w)u∥2 − ∥ ∂P S (w)[ PS (w)u]∇L(w)∥2 ≥ γ∥u∥2 − γκ ∥u∥2 > 0.

Hence the range of Jw has a dimension no smaller than the dimension of the range of PS (w). This concludes that the range of Jw is the range of PS (w).25 Hence by Equation (10) and lemma A.7, it holds that for w ∈ M , ∂Φ( w)PS (w) = 0 . This shows that the range of ∂Φ( w) has dimension 1.Finally for any w ∈ M , Φ( w) = w. Hence, 

dΦ( x(t)) − dx (t)

dt = 0 .∂Φ( x(t)) dx (t)

dt = dx (t)

dt .

Hence the range of ∂Φ( w) contains dx (t) 

> dt

, this concludes the proof. 

Lemma A.8. Under Assumptions 1 and 2, for any w satisfying that B(w, 2∆  

> γ

) ⊂ U , it holds that 

∥PF [Φ( w)] ∂Φ( w)∇L(w) − PF (w)∇L(w)∥2

∥PF (w)∇L(w)∥2

≤ 5κ, 

∥PS [Φ( w)] ∂Φ( w)∇L(w)∥2

∥PF (w)∇L(w)∥2

≤ 5κ. 

Proof. First, by Lemma A.6, it holds that ∂Φ( w)∇L(w) = ∂Φ( w)PF (w)∇L(w). Define 

v = PF (w)∇L(w)/∥PF (w)∇L(w)∥2,s(t) = PS (ϕ(w, t )) ∂ϕ (w, t )[ v],f (t) = PF (ϕ(w, t )) ∂ϕ (w, t )[ v],

it holds that s(0) = 0 and f (0) = v as ϕ(w, 0) = w.We will bound the changes of s(t) and f (t). We will begin with calculating the time derivative of 

∂ϕ (w, t )[ v].

d∂ϕ (w, t )[ v]

dt =∂

 dϕ (w, t )

dt 



[v]= − ∂ (PS (ϕ(w, t )) ∇L(ϕ(w, t ))) [ v]= − ∂P S (ϕ(w, t ))[ ∂ϕ (w, t )[ v]] ∇L(ϕ(w, t )) 

− PS (ϕ(w, t )) ∇2L(ϕ(w, t )) ∂ϕ (w, t )[ v]= − ∂P S (ϕ(w, t ))[ ∂ϕ (w, t )[ v]] ∇L(ϕ(w, t )) 

− PS (ϕ(w, t )) ∇2L(ϕ(w, t )) s(t). (11) We will now bound d∥s(t)∥2 

> dt

,

d∥s(t)∥22

dt =2 ⟨s(t), ds (t)

dt ⟩

=2 ⟨s(t), ∇PS (ϕ(w, t ))[ dϕ (w, t )

dt ]∂ϕ (w, t )[ v] + PS (ϕ(w, t )) d∂ϕ (w, t )[ v]

dt ⟩

= − 2⟨s(t), ∇PS (ϕ(w, t ))[ PS (ϕ(w, t )) ∇L(ϕ(w, t ))] ∂ϕ (w, t )[ v]⟩− 2⟨s(t), P S (ϕ(w, t )) d∂ϕ (w, t )[ v]

dt ⟩.

By Lemmas A.2 and A.4 and assumption 2, the first term satisfies that, 

⟨s(t), ∇PS (ϕ(w, t ))[ PS (ϕ(w, t )) ∇L(ϕ(w, t ))] ∂ϕ (w, t )[ v]⟩ ≤ γκ ∥s(t)∥2∥s(t) + f (t)∥2.

By Equation (11) and assumption 2, the second term satisfies that, 

⟨s(t), P S (ϕ(w, t )) d∂ϕ (w, t )[ v]

dt ⟩

= − ⟨ s(t), ∂P S (ϕ(w, t ))[ ∂ϕ (w, t )[ v]] ∇L(ϕ(w, t )) ⟩− ⟨ s(t), P S (ϕ(w, t )) ∇2L(ϕ(w, t )) s(t)⟩≤γκ ∥s(t)∥2∥s(t) + f (t)∥2 − γ∥s(t)∥22.

26 Hence 2∥s(t)∥2 d∥s(t)∥2 

> dt

= d∥s(t)∥22 

> dt

≤ − 2γ∥s(t)∥22 +4 γκ ∥s(t)∥2∥s(t)+ f (t)∥2 and we can conclude that 

d∥s(t)∥2

dt ≤ − γ∥s(t)∥2/2 + 2 γκ ∥f (t)∥2. (12) Similarly, we can provide a bound for ∥ df (t) 

> dt

∥2,

∥ df (t)

dt ∥ =2 ∥∇ PF (ϕ(w, t ))[ dϕ (w, t )

dt ]∂ϕ (w, t )[ v] + PF (ϕ(w, t )) d∂ϕ (w, t )[ v]

dt ∥2

= − 2∥∇ PF (ϕ(w, t ))[ PS (ϕ(w, t )) ∇L(ϕ(w, t ))] ∂ϕ (w, t )[ v]+ PF (ϕ(w, t )) d∂ϕ (w, t )[ v]

dt ∥2.

By Lemmas A.2 and A.4 and assumption 2, the first term satisfies that, 

∥∇ PF (ϕ(w, t ))[ PS (ϕ(w, t )) ∇L(ϕ(w, t ))] ∂ϕ (w, t )[ v]∥

=∥∇ PS (ϕ(w, t ))[ PS (ϕ(w, t )) ∇L(ϕ(w, t ))] ∂ϕ (w, t )[ v]∥≤γκ exp( −γt/ 2) ∥f (t)∥2∥s(t) + f (t)∥2.

By Lemmas A.2 and A.4 and assumption 2, the second term satisfies that, 

∥PF (ϕ(w, t )) d∂ϕ (w, t )[ v]

dt ∥

=∥PF (ϕ(w, t )) ∂P F (ϕ(w, t ))[ ∂ϕ (w, t )[ v]] ∇L(ϕ(w, t )) ⟩∥ 

=∥PF (ϕ(w, t )) ∂P F (ϕ(w, t ))[ ∂ϕ (w, t )[ v]] PS (ϕ(w, t )) ∇L(ϕ(w, t )) ⟩∥ ≤γκ exp( −γt/ 2) ∥f (t)∥2∥s(t) + f (t)∥2.

Hence we can conclude that 

∥ df (t)

dt ∥2 ≤ 2γκ exp( −γt/ 2)( ∥f (t)∥2 + ∥s(t)∥2). (13) By Equation (12), it holds that 

d(exp( γt/ 2) ∥s(t)∥2)

dt = γ exp( γt/ 2) ∥s(t)∥2/2 + exp( γt/ 2) d∥s(t)∥2

dt ≤ 2γκ exp( γt/ 2) ∥f (t)∥2.

Integrating the above equation from 0 to t, and we have 

∥s(t)∥2 ≤ 2γκ 

Z t

> 0

exp( γ(τ − t)/2) ∥f (τ )∥2dτ. (14) By Equations (13) and (14), we have that 

d∥f (t)∥2

dt ≤ 2γκ exp( −γt/ 2) ∥f (t)∥2 + 4 γ2κ2

Z t

> 0

exp( γ(τ − 2t)/2) f (τ )dτ. 

This suggests that 

∥f (T )∥2 ≤ 1 + 2 γκ 

Z T

> 0

exp( −γt/ 2) ∥f (t)∥2dt + 4 γ2κ2

Z T

> 0

Z t

> 0

exp( γ(τ − 2t)/2) f (τ )dτ dt. 

Define M (t) = sup 0≤τ ≤t f (t), then it holds that 

∥M (T )∥2 ≤ 1 + ∥M (T )∥2 2γκ 

Z T

> 0

exp( −γt/ 2) dt + 4 γ2κ2

Z T

> 0

exp( −γt/ 2) 

Z t

> 0

exp( γ(τ − t)/2) dτ dt 

!

.

≤ 1 + ∥M (T )∥2

4κ + 16 κ2 .

27 This implies that ∀t, ∥f (t)∥2 ≤ ∥ M (t)∥2 ≤ 11−4κ−16 κ2 ≤ 1 + 5 κ. By Equation (14), this suggests that ∥s(t)∥2 ≤ 4κ(1 + 5 κ) ≤ 5κ. Finally, returning to Equation (13), we have that 

∥ f (t)

dt ∥2 ≤ 2γκ exp( −γt/ 2)( ∥f (t)∥2 + ∥s(t)∥2)

≤ 2γκ exp( −γt/ 2)(1 + 10 κ).

Hence ∥f (t) − f (0) ∥2 ≤ 2 R ∞ 

> 0

2γκ exp( −γt/ 2)(1 + 10 κ) ≤ 2κ(1 + 10 κ) ≤ 5κ.We have that 

∥PF [Φ( w)] ∂Φ( w)∇L(w) − PF (w)∇L(w)∥2

∥PF (w)∇L(w)∥2

= lim  

> t→∞

∥f (t) − f (0) ∥2 ∈ [0 , 5κ],

and 

∥PS [Φ( w)] ∂Φ( w)∇L(w)∥2

∥PF (w)∇L(w)∥2

= lim  

> t→∞

∥s(t)∥2 ∈ [0 , 5κ],

The proof is then complete. The following lemma generalizes Lemma A.8 to general direction instead of ∇L(w).

Lemma A.9. Under Assumptions 1 and 2, for any w satisfying that B(w, 2∆  

> γ

) ⊂ U , it holds that 

∥PF [Φ( w)] ∂Φ( w)u − PF (w)u∥2

∥PF (w)∇L(w)∥2

≤ 5κ, 

∥PS [Φ( w)] ∂Φ( w)u∥2

∥PF (w)u∥2

≤ 5κ. 

Proof. We only need to notice that PF (w)u aligns with vd(∇2L(w)) . Hence, it always holds that 

PF (w)u = PF (w)∇L(w) ⟨PF (w)∇L(w), P F (w)u⟩∥PF (w)∇L(w)∥22

,∂Φ( w)u = ∂Φ( w)PF (w)u = ∂Φ( w)∇L(w) ⟨PF (w)∇L(w), P F (w)u⟩∥PF (w)∇L(w)∥22

.

The proof is then complete. The following lemma states that the angle between the gradient and the tangent direction is small for any point on the river. 

Lemma A.10. For any w ∈ M , it holds that 

∥PM(w)∇L(w) − ∇ L(w)∥2 ≤ 4κ∥PM(w)∇L(w)∥2.

Proof. Assume w = x(T ), we will denote PM(w)∇L(w) by v.It holds that 

∇PS (w)∇L(w)[v] = 0 ,

which can be simplified to 

PS (w)∇2L(w)v + ∇PS (w)[ v]∇L(w) = 0 .

The first term satisfies that ∥PS (w)∇2L(w)v∥2 ≥ γ∥PS (w)v∥ and the second term satisfies that 

∥∇ PS (w)[ v]∇L(w)∥2 ≤ γκ ∥v∥. This then suggests ∥PS (w)v∥2 ≤ κ∥v∥2.Therefore ∥PF (w)v∥2 ≥ (1 − κ)∥v∥2. As 

v = dx (t)

dt |t=T = −PM (w) ∇L(w)

28 We know that v⊤ 

> d

PM(w)vd ≥ (1 − κ)∥PM (w) vd∥2, which suggests that v⊤ 

> dPM(w)vd
> ∥PM(w)vd∥2

≥

(1 − κ). Hence we can conclude that ∥PM(w)vd∥2 ≥ (1 − κ). Hence, we know that 

∥v + ∇L(w)∥2 ≤ p1 − (1 − κ)2∥∇ L(w)∥2 ≤ 2κ∥∇ L(w)∥2 ≤ 2κ

1 − κ ∥v∥2 ≤ 4κ∥v∥2.

This concludes the proof. The next lemma states that PF (w)∇L(w) and ∇L(Φ( w)) is always close. 

Lemma A.11. Under Assumptions 1 and 2, for any w satisfying that B(w, 2∆  

> γ

) ⊂ U , it holds that 

∥PF (w)∇L(w) − ∇ L(Φ( w)) ∥2 ≤ (γκ + γflat )∥w − Φ( w)∥2.

Proof. By Lemma A.4, the line segment from Φ( w) to w lies in U . By Assumption 2 and lemma A.4, 

∥PF (w)∇L(w) − PF (Φ( w)) ∇L(Φ( w)) ∥2

=∥

Z 10

∇PF (Φ ( w) + t (w − Φ ( w))) [ w − Φ( w)] ∇L(Φ ( w) + t (w − Φ ( w))) dt 

+

Z 10

PF (Φ ( w) + t (w − Φ ( w))) ∇2L(Φ ( w) + t (w − Φ ( w)))( w − Φ( w)) dt ∥2

≤(γκ + γflat )∥w − Φ( w)∥2.

This concludes the proof. The final theorem states that when w is near the river, the movement of its projection has a similar value as the inherent speed at the river. 

Lemma A.12. Under Assumptions 1 and 2, when ∥w − Φ( w)∥2 ≤ 10 κ∥PF (w(t)) ∇L(w(t)) ∥2 

> γ+γflat

,

∥PF (w)∇L(w) + dx (τ )

dτ |τ =T ∥2 ≤ 16 κ∥ dx (τ )

dτ |τ =T ∥2.

∥∂Φ( w)∇L(w) + dx (τ )

dτ |τ =T ∥2 ≤ 30 κ∥ dx (τ )

dτ |τ =T ∥2.

Proof. By Lemma A.8 

∥∂Φ( w)∇L(w) − PF (w)∇L(w)∥2 ≤ 10 κ∥PF (w)∇L(w)∥2.

Combining Lemma A.11 and ∥w − Φ( w)∥2 ≤ 10 κ∥PF (w(t)) ∇L(w(t)) ∥2 

> γ+γflat

, we have that 

∥PF (w)∇L(w) − ∇ L(Φ( w)) ∥2 ≤ (γκ + γflat )∥w − Φ( w)∥ ≤ 10 κ∥PF (w)∇L(w)∥2.

By Lemma A.10, let v = dx (τ ) 

> dτ

|τ =T ,

∥v + ∇L(Φ( w)) ∥2 ≤ 4κ∥v∥2.

Combining the three inequalities, we have that 

∥PF (w)∇L(w) − ∇ L(Φ( w)) ∥2 ≤ 10 κ

1 − 10 κ ∥∇ L(Φ( w)) ∥2 ≤ 1 + 4 κ

1 − 10 κ 10 κ∥v∥2 ≤ 12 κ∥v∥2.

This suggests that 

∥PF (w)∇L(w) − v∥2 ≤ | PF (w)∇L(w) − ∇ L(Φ( w)) ∥2 + ∥v + ∇L(Φ( w)) ∥2 ≤ 16 κ∥v∥2.

Hence 

∥v + ∂Φ( w)∇L(w)∥2

≤∥ PF (w)∇L(w) − v∥2 + ∥PF (w)∇L(w) − ∇ L(Φ( w)) ∥2

≤16 κ∥v∥2 + 10 κ∥PF (w)∇L(w)∥2

≤30 κ∥v∥2.

This concludes the proof. 29 A.4 PROOF OF THEOREM 3.2 We will consider the following gradient flow: 

dw (t) = −∇ L(w(t)) dt, w (0) ∈ V. (15) We will first prove that along the gradient flow trajectory, it holds that ∥PS (w)∇L(w)∥2 is bounded. 

Lemma A.13. Under Assumptions 1 and 2, along the gradient flow Equation (15) , it holds that for 

t ≥ 2 log(2∆ /(κ∆min )) /γ , ∥PS (w(t)) ∇L(w(t)) ∥2 ≤ 2κ∥PF (w(t)) ∇L(w(t)) ∥2.Proof. We will first compute how fast ∥PS (w(t)) ∇L(w(t)) ∥2 can change 

d∥PS (w(t)) ∇L(w(t)) ∥22

dt = − 2⟨PS (w(t)) ∇L(w(t)) , ∂P S (w(t))[ ∇L(w(t))] ∇L(w(t)) ⟩− 2⟨PS (w(t)) ∇L(w(t)) , P S (w(t)) ∇2L(w(t)) ∇L(w(t)) ⟩

By Lemma A.2 and assumption 2, the first term satisfies, 

− 2⟨PS (w(t)) ∇L(w(t)) , ∂P S (w(t))[ ∇L(w(t))] ∇L(w(t)) ⟩

= − 2⟨PS (w(t)) ∇L(w(t)) , ∂P S (w(t))[ ∇L(w(t))] PF L(w(t)) ∇L(w(t)) ⟩≤2κγ ∥PS (w(t)) ∇L(w(t)) ∥2∥PF (w(t)) ∇L(w(t)) ∥2

By Assumption 2, the second term satisfies, 

− 2⟨PS (w(t)) ∇L(w(t)) , P S (w(t)) ∇2L(w(t)) ∇L(w(t)) ⟩≤ − 2( γ + γflat )∥PS (w(t)) ∇L(w(t)) ∥22.

Hence, 

d∥PS (w(t)) ∇L(w(t)) ∥2

dt ≤ κγ ∥PF (w(t)) ∇L(w(t)) ∥2 − (γ + γflat )∥PS (w(t)) ∇L(w(t)) ∥2.

(16) We then consider the corresponding PF (w(t)) ∇L(w(t)) .

d∥PF (w(t)) ∇L(w(t)) ∥22

dt = − 2⟨PF (w(t)) ∇L(w(t)) , ∂P F (w(t))[ ∇L(w(t))] ∇L(w(t)) ⟩− 2⟨PF (w(t)) ∇L(w(t)) , P F (w(t)) ∇2L(w(t)) ∇L(w(t)) ⟩

By Lemma A.2 and assumption 2, the first term satisfies, 

− 2⟨PF (w(t)) ∇L(w(t)) , ∂P F (w(t))[ ∇L(w(t))] ∇L(w(t)) ⟩

= − 2⟨PF (w(t)) ∇L(w(t)) , ∂P F (w(t))[ ∇L(w(t))] PS L(w(t)) ∇L(w(t)) ⟩≤2κγ ∥PS (w(t)) ∇L(w(t)) ∥2∥PS (w(t)) ∇L(w(t)) ∥2

By Assumption 2, the second term satisfies, 

− 2⟨PF (w(t)) ∇L(w(t)) , P F (w(t)) ∇2L(w(t)) ∇L(w(t)) ⟩≤ 2γflat ∥PF (w(t)) ∇L(w(t)) ∥22.

Hence, we have that 

d∥PF (w(t)) ∇L(w(t)) ∥2

dt ≤ κγ ∥PS (w(t)) ∇L(w(t)) ∥2 + γflat ∥PF (w(t)) ∇L(w(t)) ∥2. (17) Choose ακ = 1−√1−4κ2 

> 2κ

< 1.5κ as the solution to the quadratic equation κα 2 − α + κ = 0 .30 Then combining Equations (16) and (17), it holds that 

d (∥PS (w(t)) ∇L(w(t)) ∥2 − ακ∥PF (w(t)) ∇L(w(t)) ∥2)

dt 

≤γ(−1 + κα κ)∥PS (w(t)) ∇L(w(t)) ∥2 + κγ ∥PF ∥2

− γflat (|PS (w(t)) ∇L(w(t)) ∥2 − ακ∥PF (w(t)) ∇L(w(t)) ∥2) .

Notice that 

(−1 + κα κ)

κ = −1

ακ

Hence, 

d (∥PS (w(t)) ∇L(w(t)) ∥2 − ακ∥PF (w(t)) ∇L(w(t)) ∥2)

dt 

≤ − (γ(1 − κα κ) + γflat ) ( ∥PS (w(t)) ∇L(w(t)) ∥2 − ακ∥PF (w(t)) ∇L(w(t)) ∥2) .

By Lemma A.34, this suggests that 

∥PS (w(t)) ∇L(w(t)) ∥2 − ακ∥PF (w(t)) ∇L(w(t)) ∥2

≤ exp( −(γ(1 − κα κ) + γflat )t) ( ∥PS (w(0)) ∇L(w(0)) ∥2)

≤ exp( −γt/ 2) ∥PS (w(0)) ∇L(w(0)) ∥2.

Hence, 

∥PS (w(t)) ∇L(w(t)) ∥2 ≤ 1.5κ∥PF (w(t)) ∇L(w(t)) ∥2 + exp( −γt/ 2) ( ∥PS (w(0)) ∇L(w(0)) ∥2) .

Lemma A.14. Under Assumptions 1 and 2, along the gradient flow Equation (15) , it holds that 

w(t) ∈ U and ∥w(t) − Φ( w(t)) ∥2 ≤ 4κ∥PF (w(t)) ∇L(w(t)) ∥2+2 exp( −γt/ 2)∆  

> γ+γflat

.Proof. This is a direct combination of Lemmas A.4 and A.13. 

Lemma A.15. Under Assumptions 1 and 2, along the gradient flow Equation (15) , if T (t) satisfies 

x(T (t)) = Φ( w(t)) , then 

dT (t)

dt ∈ [1 − 30 κ, 1 + 30 κ].

Proof. As T (t) satisfies x(T (t)) = Φ( w(t)) , taking derivative on both sides yield, 

dT (t)

dt dx (τ )

dτ |τ =T (t)= −∂Φ( w(t)) ∇L(w(t)) .

By Lemmas A.11 and A.14, it holds that 

∥∂Φ( w(t)) ∇L(w(t)) − dx (τ )

dτ |τ =T (t) ∥2 ≤ 30 κ dx (τ )

dτ |τ =T (t) .

We then have that 

| dT (t)

dt − 1| ≤ 30 κ, 

which concludes the proof. 

Proof of Theorem 3.2. The proof is a direct combination of Lemmas A.14 and A.15. 31 A.5 PROOF OF THEOREM 3.3 We will consider the following gradient descent: 

wk+1 − wk = −η∇L(wk), w 0 ∈ M . (18) We will track the changes of PF (wk)∇L(wk) and PS (wk)∇L(wk), for simplicity, we will denote them us f g (k) and sg (k). Further, we will use the following denotation 

wk,τ = (1 − τ )wk + τ w k+1 

We will first prove some lemmas bounding the difference between gradient and projections at different points. 

Lemma A.16. Under Assumptions 1 and 2, when wk ∈ V , ∀τ ∈ (0 , 1) , wk,τ ∈ U .Proof. It holds that, 

∥wk − wk,τ ∥2 ≤ η∆ ≤ ∆2γ .

Lemma A.17. Under Assumptions 1 and 2, when wk ∈ V , ∀τ, τ ′ ∈ [0 , 1] , it holds that 

∥PS (wk,τ ) − PS (wk,τ ′ )∥2 ≤ ηγκ. 

Proof. According to Lemma A.16, it holds that wk,τ , w k,τ ′ ∈ U . Assume without loss of generality 

τ > τ ′,

∥PS (wk,τ ) − PS (wk,τ ′ )∥ =∥

Z τ ′

> τ

∇PS (wk,τ ′′ )[ η∇L(w)] dτ ′′ ∥2

≤

Z ττ ′

∥∇ PS (wk,τ ′′ )[ η∇L(w)] ∥2dτ ′′ 

≤ηγκ. 

Lemma A.18. Under Assumptions 1 and 2, when wk ∈ V , ∀τ ∈ (0 , 1) , it holds that 

∥PS (wk,τ )∇L(wk,τ ) − PS (wk,τ )∇L(wk)∥2 ≤ ηγ max ∥sg (k)∥2 + 2 η2γmax γκ ∥∇ L(wk)∥2.

Proof. According to Lemma A.16, it holds that wk,τ , w k,τ ′ ∈ U . Define g(τ ′) =

∥PS (wk,τ )∇L(wk,τ ′ ) − PS (wk,τ )∇L(wk)∥2, then by Lagrange’s Mean Value Theorem, there exists 

τ ′, such that 

∥PS (wk,τ )∇L(wk,τ ) − PS (wk,τ )∇L(wk)∥2 = g(τ ) − g(0) =τ g ′(τ ′) = τ d∥PS (wk,τ )∇L(wk,τ ′ ) − PS (wk,τ )∇L(wk)∥2

dτ ′

≤∥ dP S (wk,τ )∇L(wk,τ ′ ) − PS (wk,τ )∇L(wk)

dτ ′ ∥2

=η∥PS (wk,τ )∇2L(wk,τ ′ )∇L(wk)∥2

≤η∥PS (wk,τ )∇2L(wk,τ ′ )PS (wk,τ ′ )∇L(wk)∥2 + η∥PS (wk,τ )∇2L(wk,τ ′ )PF (wk,τ ′ )∇L(wk)∥2

≤ηγ max ∥PS (wk,τ ′ )∇L(wk)∥2 + η∥(PS (wk,τ ) − PS (wk,τ ′ )) ∇2L(wk,τ ′ )PF (wk,τ ′ )∇L(wk)∥2.

By Lemma A.17, it holds that 

γmax ∥PS (wk,τ ′ )∇L(wk)∥2 ≤ γmax ∥sg (k)∥2 + ηγ max γκ ∥∇ L(wk)∥2.

∥(PS (wk,τ ) − PS (wk,τ ′ )∇2L(wk,τ ′ )PF (wk,τ ′ )∇L(wk)∥2 ≤ ηγγ flat κ∥∇ L(wk)∥2.

Summing up and the proof is complete. 32 Lemma A.19. ∀τ ∈ (0 , 1) , it holds that 

∥PS (wk,τ )∇L(wk,τ ) − sg (k)∥2 ≤ ∥ sg (k)∥2 + 3 ηγκ ∥∇ L(wk)∥2.

Proof. This is a direct combination of Lemmas A.17 and A.18, with 

∥PS (wk,τ )∇L(wk,τ ) − PS (wk)∇L(wk)∥2

≤∥ PS (wk,τ )∇L(wk,τ ) − PS (wk,τ )∇L(wk)∥2 + ∥(PS (wk,τ ) − PS (wk)) ∇L(wk)∥2.

The proof is then complete. 

Lemma A.20. ∀τ ∈ (0 , 1) , it holds that 

∥PF (wk,τ )∇L(wk,τ ) − PF (wk,τ )∇L(wk)∥2 ≤ ηγ flat ∥f g (k)∥2 + 2 η2γmax γκ ∥∇ L(wk)∥2.

Proof. Define g(τ ′) = ∥PF (wk,τ )∇L(wk,τ ′ ) − PF (wk,τ )∇L(wk)∥2, then by Lagrange’s Mean Value Theorem, there exists τ ′, such that 

∥PF (wk,τ )∇L(wk,τ ) − PF (wk,τ )∇L(wk)∥2 = g(τ ) − g(0) =τ g ′(τ ′) = τ d∥PF (wk,τ )∇L(wk,τ ′ ) − PF (wk,τ )∇L(wk)∥2

dτ ′

≤∥ dP F (wk,τ )∇L(wk,τ ′ ) − PF (wk,τ )∇L(wk)

dτ ′ ∥2

=η∥PF (wk,τ )∇2L(wk,τ ′ )∇L(wk)∥2

≤η∥PF (wk,τ )∇2L(wk,τ ′ )PF (wk,τ ′ )∇L(wk)∥2 + η∥PF (wk,τ )∇2L(wk,τ ′ )PS (wk,τ ′ )∇L(wk)∥2

≤ηγ flat ∥PF (wk,τ ′ )∇L(wk)∥2 + η∥(PF (wk,τ ) − PF (wk,τ ′ )) ∇2L(wk,τ ′ )PS (wk,τ ′ )∇L(wk)∥2.

By Lemma A.17, it holds that 

γflat ∥PF (wk,τ ′ )∇L(wk)∥2 ≤ γflat ∥f g (k)∥2 + ηγ flat γκ ∥∇ L(wk)∥2.

∥(PF (wk,τ ) − PF (wk,τ ′ )∇2L(wk,τ ′ )PF (wk,τ ′ )∇L(wk)∥2 ≤ ηγγ max κ∥∇ L(wk)∥2.

Summing up and the proof is complete. 

Lemma A.21. ∀τ ∈ (0 , 1) , it holds that 

∥PF (wk,τ )∇L(wk,τ ) − f g (k)∥2 ≤ ∥ f g (k)∥2 + 3 ηγκ ∥∇ L(wk)∥2.

Proof. This is a direct combination of Lemmas A.17 and A.20, with 

∥PF (wk,τ )∇L(wk,τ ) − PF (wk)∇L(wk)∥2

≤∥ PF (wk,τ )∇L(wk,τ ) − PF (wk,τ )∇L(wk)∥2 + ∥(PF (wk,τ ) − PF (wk)) ∇L(wk)∥2.

The proof is then complete. We will prove a discrete version of Lemma A.13. 

Lemma A.22. Under Assumptions 1 and 2, when η < 1/γ max , along the gradient flow Equation (18) ,it holds that ∥PS (wk)∇L(wk)∥2 ≤ 10 κ∥PF (wk)∇L(wk)∥2 as long as w(τ ) ∈ U, ∀τ ≤ k.Proof. We will first consider sg (k), By Lagrange’s Mean Value Theorem, there exists τ , such that, 

∥sg (k + 1) ∥22 − ∥ sg (k)∥22

=∥PS (wk, 1)∇L(wk, 1)∥22 − ∥ PS (wk, 0)∇L(wk, 0)∥22 = d∥PS (wk,τ )∇L(wk,τ )∥22

dτ 

= − η⟨PS (wk,τ )∇L(wk,τ ), ∂P S (wk,τ )[ ∇L(wk)] ∇L(wk,τ ) + PS (wk,τ )∇2L(wk,τ )∇L(w)⟩

33 The first term satisfies that 

− η⟨PS (wk,τ )∇L(wk,τ ), ∂P S (wk,τ )[ ∇L(wk)] ∇L(wk,τ )⟩≤ηγκ ∥∇ L(wk)∥2∥PS (wk,τ )∇L(wk,τ )∥2

≤ηγκ ∥∇ L(wk)∥2(2 ∥sg (k)∥2 + 3 ηγκ ∥∇ L(wk)∥2).

The second term satisfies that 

− η⟨PS (wk,τ )∇L(wk,τ ), P S (wk,τ )∇2L(wk,τ )∇L(wk)⟩

= −η⟨PS (wk,τ )∇L(wk), P S (wk,τ )∇2L(wk,τ )∇L(wk)⟩ + ⟨PS (wk,τ )( ∇L(wk) − ∇ L(wk,τ )) , ∇2L(wk,τ )∇L(wk)⟩≤ − η(γ + 4 γflat )∥PS (wk,τ )∇L(wk)∥22 + ηγ max ∥PS (wk,τ )∇L(wk)∥2∥PS (wk,τ )( ∇L(wk) − ∇ L(wk,τ )) ∥2

As we have that ∥a − b∥2 ≥ ∥a∥2 

> 2

− 4∥b∥2, by Lemma A.17, it holds that 

− ∥ PS (wk,τ )∇L(wk)∥22

= − ∥ PS (wk)∇L(wk) + ( PS (wk,τ ) − PS (wk)) ∇L(wk)∥22

≤ − ∥PS (wk)∇L(wk)∥22

2 + 4 ∥ (PS (wk,τ ) − PS (wk)) ∇L(wk)∥22

≤ − ∥PS (wk)∇L(wk)∥22

2 + 4( ηγκ ∥∇ L(wk)∥)2.

= − ∥PS (wk)∇L(wk)∥22

2 + 4( ηγ )2(κ∥∇ L(wk)∥)2.

≤ − ∥ sg (k)∥22 + 2 ηγκ 2∥∇ L(wk)∥2

Hence 

− η(γ + 4 γflat )∥PS (wk,τ )∇L(wk)∥22

≤ − η(γ + 4 γflat )∥sg (k)∥22 + 2 η2(γ + 4 γflat )γκ 2∥∇ L(wk)∥2

≤ − η(γ + 4 γflat )∥sg (k)∥22 + 2 ηγκ 2∥∇ L(wk)∥2

By Lemmas A.17 and A.18 and ηγ 2max ≤ γ/ 2, it holds that 

ηγ max ∥PS (wk,τ )∇L(wk)∥2∥PS (wk,τ )( ∇L(wk) − ∇ L(wk,τ )) ∥2

≤η2γ2max (∥sg (k)∥2 + ηγκ ∥∇ L(wk)∥2)( ∥sg (k)∥2 + 2 ηγκ ∥∇ L(wk)∥2)

≤ηγ (∥sg (k)∥2 + κ∥∇ L(wk)∥2/2)( ∥sg (k)∥2 + κ∥∇ L(wk)∥2)/2.

Hence, we can conclude that 

∥sg (k + 1) ∥22 − ∥ sg (k)∥22

− η(( γ + 4 γflat )∥sg (k)∥22 + 4 ηγκ 2∥∇ L(wk)∥2

+ ηγ (∥sg (k)∥2 + κ∥∇ L(wk)∥2/2)( ∥sg (k)∥2 + κ∥∇ L(wk)∥2)/2

Let b = κ∥∇ L(wk)∥2 and a = sg (k), as b(2 a + 3 b/ 2) − a2 + 4 b2 + 12 (a + b 

> 2

)( a + b) ≤ − a2 

> 4

+ 10 b2,it holds that 

∥sg (k + 1) ∥22 − ∥ sg (k)∥22 ≤ − ηγ ∥sg (k)∥22

4 + 10 ηγκ 2∥∇ L(wk)∥2 − 4ηγ flat ∥sg (k)∥22 (19) Similarly, we can control the f g (k) changes. By Lagrange’s Mean Value Theorem, there exists τ ′,such that, 

∥f g (k + 1) ∥22 − ∥ f g (k)∥22

=∥PF (wk, 1)∇L(wk, 1)∥22 − ∥ PF (wk, 0)∇L(wk, 0)∥22 = d∥PF (wk,τ )∇L(wk,τ )∥22

dτ 

= − η⟨PF (wk,τ )∇L(wk,τ ), ∂P F (wk,τ )[ ∇L(wk)] ∇L(wk,τ ) + PF (wk,τ )∇2L(wk,τ )∇L(w)⟩

34 The first term satisfies that 

η⟨PF (wk,τ )∇L(wk,τ ), ∂P F (wk,τ )[ ∇L(wk)] ∇L(wk,τ )⟩≤γηκ ∥∇ L(wk)∥2∥PF (wk,τ )∇L(wk,τ )∥2.

≤γηκ ∥∇ L(wk)∥2(∥f g (k)∥2 + ηγ flat ∥f g (k)∥2 + 2 η2γmax γκ ∥∇ L(wk)∥2).

≤4γηκ ∥∇ L(wk)∥22.

Similarly, the second term satisfies that 

η⟨PF (wk,τ )∇L(wk,τ ), P F (wk,τ )∇2L(wk,τ )∇L(w)⟩≤ηγ flat ∥PF (wk,τ )∇L(wk)∥2∥PF (wk,τ )∇L(wk,τ )∥2

≤ηγ flat (∥f g (k)∥2 + ηγκ ∥∇ L(wk)∥2)( ∥f g (k)∥2 + ηγ flat ∥f g (k)∥2 + 2 η2γmax γκ ∥∇ L(wk)∥2)

≤2ηγ flat (∥f g (k)∥2 + ηγκ ∥∇ L(wk)∥2)2

≤4ηγ flat ∥f g (k)∥22 + 4 η2γ2κ2∥∇ L(wk)∥22

Summarizing and we have 

∥f g (k + 1) ∥22 − ∥ f g (k)∥22 ≥ − 5γηκ ∥∇ L(wk)∥22 − 4ηγ flat ∥f g (k)∥22 (20) Let aκ be the smaller positive solution of 

5κa 2 + (10 κ2 + 5 κ − 14 )a + 10 κ2 = 0 .

Then aκ = (−10 κ2−5κ+ 14 )−√(−10 κ2−5κ+ 14 )2−200 κ3 

> 10 κ

< 100 κ2.Then combining Equations (19) and (20) 

∥sg (k + 1) ∥22 − aκ∥f g (k + 1) ∥22

≤(1 − 4ηγ flat )( ∥sg (k)∥22 − aκ∥f g (k + 1) ∥22) − ηγ ( 14 + 10 κ2 − 5κa κ)∥sg (k)2∥2 + ηγ (10 κ2 + 5 κa κ)∥f g (k)2∥2

=(1 − 4ηγ flat − ηγ ( 14 + 10 κ2 − 5κa κ))( ∥sg (k)∥22 − aκ∥f g (k)∥22).

As ∥sg (0) ∥22 − aκ∥f g (0) ∥22 < 0, we have that ∥sg (k)∥22 < a κ∥f g (k + 1) ∥22 < 100 κ2∥f g (k)∥22 for all the t.Then we can show that gradient descent will also track the river closely. 

Lemma A.23. Under Assumptions 1 and 2, along the gradient descent Equation (18) , it holds that 

wk ∈ U and ∥wk − Φ( wk)∥2 ≤ 10 κ∥PF (wk )∇L(wk )∥2 

> γ+γflat

.Proof. This is a direct combination of Lemmas A.4 and A.22. Finally, we will show that the movement of the projection of the gradient flow moves approximately at the same rate as the river, a discrete version of Lemma A.14. 

Lemma A.24. Under Assumptions 1 and 2, along the gradient flow Equation (15) , along the gradient descent Equation (18) , if T (t) satisfies x(T (t)) = Φ( w[t],t −[t]) where [t] is the integer part of t, then for any t that is not integer 

dT (t)

dt ∈ [η − (30 κ + 4 ηγ flat )η, η + (30 κ + 4 ηγ flat )η].

Proof. Let [t] = k, t − [t] = τ , as T (t) satisfies x(T (t)) = Φ( w(k, t − [t])) , let v = dx (τ ) 

> dτ

|τ =T (t),taking derivative on both sides yield, 

dT (t)

dt v = −η∂ Φ( wk,τ )∇L(wk).

35 As the proof of Lemma A.20, there exists τ ′

∥PF (wk,τ )∇L(wk) − PF (wk,τ )∇L(wk,τ )∥2

≤η∥PF (wk,τ )∇2L(wk,τ ′ )PF (wk,τ ′ )∇L(wk)∥2 + η∥PF (wk,τ )∇2L(wk,τ ′ )PS (wk,τ ′ )∇L(wk)∥2

≤ηγ flat ∥PF (wk,τ ′ )∇L(wk)∥2 + η2γκγ max ∥∇ L(wk)∥2

By Lemma A.17, it holds that 

∥PF (wk,τ )∇L(wk) − PF (wk,τ )∇L(wk,τ )∥2

≤ηγ flat ∥PF (wk,τ )∇L(wk)∥2 + 2 η2γγ max κ∥∇ L(wk)∥2

≤ηγ flat ∥PF (wk,τ )∇L(wk)∥2 + κ∥∇ L(wk)∥2 (21) By Lemma A.22, 

∥∇ L(wk)∥2 ≤ 11 − 10 κ ∥PF (wk)∇L(wk)∥2

≤ 11 − 10 κ (∥PF (wk,τ )∇L(wk)∥2 + ηγκ ∥∇ L(wk)∥2)

This shows that 

∥∇ L(wk)∥2 ≤ 11 − 10 κ − ηγκ ∥PF (wk,τ )∇L(wk)∥2 ≤ (1 + 12 κ)∥PF (wk,τ )∇L(wk)∥2

Combining with Equation (21), we have that 

∥PF (wk,τ )∇L(wk) − PF (wk,τ )∇L(wk,τ )∥2

≤ηγ flat ∥PF (wk,τ )∇L(wk)∥2 + κ(1 + 12 κ)∥PF (wk,τ )∇L(wk)∥2

≤(ηγ flat + 2 κ)∥PF (wk,τ )∇L(wk)∥2

This shows that 

∥PF (wk,τ )∇L(wk) − PF (wk,τ )∇L(wk,τ )∥2 ≤ (ηγ flat + 2 κ)1 − (ηγ flat + 2 κ) ∥PF (wk,τ )∇L(wk,τ )∥2

≤(2 ηγ flat + 3 κ)∥PF (wk,τ )∇L(wk)∥2 (22) By Lemma A.12 

∥PF (wk,τ )∇L(wk,τ ) + v∥2 ≤ 16 κ∥v∥2 (23) Combining Equations (22) and (23), 

∥PF (wk,τ )∇L(wk) + v∥2

≤∥ PF (wk,τ )∇L(wk) − − PF (wk,τ )∇L(wk,τ )∥2 + ∥PF (wk,τ )∇L(wk,τ ) + v∥2

≤(2 ηγ flat + 3 κ)∥PF (wk,τ )∇L(wk)∥2 + 16 κ∥v∥2

≤((2 ηγ flat + 3 κ)(1 + 16 κ) + 16 κ)∥v∥2

≤(19 κ + 3 ηγ flat )∥v∥2. (24) By Lemma A.9 

∥∂Φ( wk,τ )∇L(wk) − PF (wk,τ )∇L(wk)∥2 ≤ 10 κ∥PF (wk,τ )∇L(wk)∥2. (25) Combining Equations (24) and (25), it holds that 

∥∂Φ( wk,τ )∇L(wk) + v∥2

≤∥ ∂Φ( wk,τ )∇L(wk) − PF (wk,τ )∇L(wk)∥2 + ∥PF (wk,τ )∇L(wk) + v∥2

≤10 κ∥PF (wk,τ )∇L(wk)∥2 + (19 κ + 3 ηγ flat )∥v∥2

≤(30 κ + 4 ηγ flat )∥v∥2.

Hence 

dT (t)

dt ∈ [η − (30 κ + 4 ηγ flat )η, η + (30 κ + 4 ηγ flat )η].

This concludes the proof. 

Proof of Theorem 3.3. The proof is a direct combination of Lemmas A.23 and A.24. 36 A.6 PROOF OF THEOREM 3.4 We will first show that under Assumption 3, the loss is separable within U .

Lemma A.25. Under Assumptions 1 to 3, the river is a straight line parallel to vd.Proof. In this case, the κ in Assumption 2 is 0 and this is a direct corollary of of Lemma A.12. 

Lemma A.26. Under Assumptions 1 to 3, there exists functions g and h, such that for any w ∈ U

satisfying that B(w, 2∆  

> γ

) ⊂ U , it holds that 

L(w) = g(Φ( w)) + h(w − Φ( w)) .

Furthermore, h is a γ-strongly convex function when constrained on the range of PS .Proof. We will choose g as the constraint of L on M. Now w − Φ( w) will always fall in the range of PS . Consider any y in the range of PS and as ∇vd(w)[ v] = 0 , we have that 

yT ∇2L(w)vd = 0 .

This then suggest that 

∇[⟨∇ L(w), y ⟩][ vd] = 0 .

We then have for any a ∈ M , by Lemma A.25, 

L(w) − L(Φ( w)) = 

Z 10

⟨(w − Φ( w)) , ∇L(Φ( w) + τ (w − Φ( w))) ⟩dτ 

=

Z 10

⟨(w − Φ( w)) , ∇L(a + τ (w − Φ( w))) ⟩dτ. 

We will then define h(w − Φ( w)) = R 10 ⟨(w − Φ( w)) , ∇L(a + τ (w − Φ( w))) ⟩dτ . and this concludes the proof. Now, as h(w − Φ( w)) = L(w) − L(Φ( w)) , ∇2h(y) when constrained on the range of PS has an eigenvalue greater than γ.We will first consider the mixing dynamics of the current SGD iterates on a strongly convex loss h

with a minimizer at 0.

y(k + 1) = yk − η∇h(yk) − ηg k, y (0) = 0 , g k ∼ N (0 , σ 2I) (26) We will define a coupling process ˜yk as 

˜y(k + 1) = ˜ yk − ηH ˜yk − ηg k, w (0) = 0 , g k ∼ N (0 , σ 2I), ˜y(0) = 0 . (27) Here H = ∇2h(0) is positive definite. 

Assumption 6 (Regularity of h). We will assume the following for the function h, constant δ ∈ (0 , 1] ,learning rate η.1. The smallest eigenvalue of ∇2h(y) within B(0 , r ) is at least γ > 0 and the largest eigenvalue for H is at most γmax .2. ∀y, h (y) ∈ [0 , M ].3. ∀y ∈ B (0 , r ), ∥∇ h(y)∥2 ≤ ∆, ∥∇ 3h(y)∥2 ≤ ρ.4. T > 1/γ .5. η < 1/(2 γmax ).6. ηρ 2σ2 ≤ γ3/(1600 d log(8 γT /δ )) .7. 10 √ησ 

> √γ

pd log(8 γT /δ ) + 400 ηρσ 2d log(8 γT /δ )/γ 2 ≤ r.

37 We will first show that ˜yk will be bounded with a high probability for T /η steps. 

Lemma A.27. For any δ ∈ (0 , 1] , with probability 1 − δ, for ˜yk defined in Equation (27) , under As-sumption 6, it holds that for any k ≤ T /η ,

∥˜yk∥2 ≤ 10 √ησ 

√γ

pd log(8 γT /δ ).

Proof. For integer I = ⌈γT ⌉. We first have that for i ≤ I

˜yi⌈ 1  

> ηγ ⌉

= (1 − ηγ )⌈ 1  

> ηγ ⌉

˜y(i−1) ⌈ 1  

> ηγ ⌉

+ η  

> ⌈1
> ηγ ⌉

X 

> τ=0

(1 − ηγ )⌈ 1 

> ηγ ⌉− t

g(i−1) ⌈ 1  

> ηγ ⌉+τ

.

Denote ¯gk = η P⌈ 1   

> ηγ ⌉
> τ=0

(1 − ηγ )⌈ 1 

> ηγ ⌉− t

g(i−1) ⌈ 1  

> ηγ ⌉+τ

, then gk is a normal vector with variance 

η2  

> ⌈1
> ηγ ⌉

X 

> τ=0

(1 − ηγ )2( ⌈ 1 

> ηγ ⌉− t)

σ2I ≤ ησ 2

2γ − ηγ 2 ≤ ησ 2

γ .

Further, denote Yi = yi⌈ 1  

> ηγ ⌉

and eγ = (1 − ηγ )⌈ 1  

> ηγ ⌉

< 1 

> e

, then 

Yi = eγ Yi−1 + ¯ gi−1 = X

> j≤i−1

ej−1 

> γ

gi−j

Then each variable Yi is also a Gaussian variable with variance smaller than 

X

> j≤i−1

e2( j−1)  

> γ

E[¯ gTi−j ¯gi−j ] ≤ 11 − 1/e 2

ησ 2

γ I ≤ 2ησ 2

γ I.

Hence, by Lemma A.35, for each i, it holds that 

P( Yi > 2√ησ 

√γ

pd log(4 I/δ ))) < δ/ 2I. 

Using union bound, 

P(∃i ≤ I, Yi > 2√ησ 

√γ

pd log(4 I/δ )) < δ/ 2.

We now proceed to bound the distance of yk compared with close Yi, without loss of generality, considering i = 0 , we will define a new process called mk satisfying that 

mk = X

> j≤k

(1 − ηγ )⌈ 1  

> ηγ ⌉− j

gj .

Then mk is a martingale and each mk is a Gaussian vector. In particular, m⌈ 1  

> ηγ ⌉

= ¯ g1. This further suggests that ∥mk∥2 is a super martingale 

E[∥mk∥22 | mk−1] ≥ ∥ mk−1∥22.

By Doob’s lemma (Lemma A.36) 

P( sup   

> k≤⌈ 1
> ηγ ⌉

∥mk∥22 > C 2) ≤ P( sup   

> k≤⌈ 1
> ηγ ⌉

exp( λ∥mk∥22) > exp( λC 2)) 

≤ E[exp( λ∥m⌈ 1 

> ηγ ⌉

∥22 − λC 2)] = E[exp( λ∥¯g1∥22 − λC 2)] .

38 Following the same line of proof as Lemma A.35, we have that 

P( sup   

> k≤⌈ 1
> ηγ ⌉

∥mk∥2 > 2√ησ 

√γ

pd log(4 K/δ )) ≤ δ/ 2K

We further note that yk − Y0 ≤ (1 − ηγ )−⌈ 1 

> ηγ ⌉

mk ≤ 4mk. We have that for any k < K 

P( sup   

> k≤⌈ 1
> ηγ ⌉

∥yk − Y0∥2 > 8√ησ 

√γ

pd log(4 K/δ )) ≤ δ/ 2K

Combining with the bound on Yk, we have that 

P( sup 

> 0≤k≤T

|yk| > 10 √ησ 

√γ

pd log(8 γT /δ ))) ≤ δ. 

The proof is then complete. The following lemma states that yk and ˜yk are close with high probability. 

Lemma A.28. Assume function h(y) is γ-strong convex in B(0 , r ) and has a minimizer at 0,then for 

δ ∈ (0 , 1) , under Assumption 6, it holds that with probability 1 − δ,

∀k < T /η, ∥˜yk − yk∥2 ≤ 400 ηρσ 2d log(8 γT /δ )/γ 2,y k ∈ B (0 , r ), ˜yk ∈ B (0 , r )

Proof. By Lemma A.27, with probability 1 − δ,

∀k < T /η, ∥˜yk∥22 ≤ 100 ησ 2

γ d log(8 γT /δ )

We will use C as a shorthand for 100 d log(8 γT /δ ). Under such scenario, define νk = ˜ yk − yk, we will prove by induction for k ≤ T /η that 

∥νk∥2 ≤ 4ηρσ 2C/γ 2, y k ∈ B (0 , r ). (28) Clearly ν0 = 0 , satisfies the induction hypothesis. Assuming Equation (28) hold for t, then 

y(k + 1) = yk − η∇L(yk) − ηg k

= yk − η∇2L(0) yk + ek − ηg k

= ˜ yk(1 − η∇2L(0)) − ηg k + νk(1 − η∇2L(0)) + ek.

Here ∥ek∥ = ∥ − η(∇L(yk) − η∇2L(0) yk)∥2 ≤ ηρ ∥yk∥22 ≤ 2ηρ (∥˜yk∥22 + ∥νk∥22). Hence we have that 

∥νk+1 ∥2 ≤ (1 − ηγ )∥νk∥2 + 2 ηρ (∥˜yk∥22 + ∥νk∥22).

As ∥νk∥ ≤ 4 ηρσ 2Cγ2 ≤ γ 

> 4ρ

, we have that 2ρ∥νk∥22 ≤ ηγ ∥νk∥22/2.Hence 

∥νk+1 ∥2 ≤ (1 − ηγ/ 2) ∥νk∥2 + 2 ηρ ησ 2Cγ

= (1 − ηγ/ 2) ∥νk∥2 + 2 η2ρσ 2Cγ

By induction ∥νk∥2 ≤ 4ηρσ 2C/γ 2. It is then easy to check ∥νk+1 ∥2 ≤ 4ηρσ 2C/γ 2.The following lemma tracks the changes of E[h(yk)] .39 Lemma A.29. Assume function h(y) is γ-strong convex in B(0 , r ) and has a minimizer at 0,then for 

δ ∈ (0 , 1) , denote 100 log(8 γT /δ ) as C, under Assumption 6, it holds that ∀t ∈ [1 /ηγ, T /η ],

E[h(˜ yk)] − ησ 2d/ 2 ≤ η2σ2Tr( H) + ∆ρC γ2 dησ 2 + ρ

 dησ 2Cγ

3/2

+ 2 δM + δησ 2d/ 2

Proof. By Lemma A.28, with probability 1 − δ,

∥˜yk − yk∥2 ≤ 4ηρdσ 2C/γ 2, y k ∈ B (0 , r ), ˜yk ∈ B (0 , r ).

Define this event as E1.Hence 

E[h(yk)] − E[h(˜ yk)] 

≤ E[h(˜ yk) − h(yk) | E 1]P(E1) + E[h(˜ yk) − h(yk) | E c 

> 1

]P(Ec 

> 1

)

≤4 ∆ρC γ2 ηdσ 2 + δM. 

For ∥y∥2 < r , it holds that 

∥h(y) − yT ∇2h(0) y∥2 ≤ ρ∥y∥32.

By Lemma A.27, with probability 1 − δ, for η < 1/γ max , it holds that for any k ≤ T /η ,

∥˜yk∥22 ≤ dησ 2Cγ < r 2.

Define this event as E2.Denote H = ∇2h(0) , we have that, 

E[h(˜ yk)] − E[(˜ yk)T H ˜yk]

= E[h(˜ yk) | E 2]P(E2) − E[(˜ yk)T H ˜yk] + E[h(˜ yk) | E c 

> 2

]P(Ec 

> 2

)

≤δM + E[h(˜ yk) | E 2]P(E2) − E[(˜ yk)T H ˜yk]

≤δM + ρ

 ηdσ 2Cγ

3/2

+ E[(˜ yk)T H ˜yk | E c 

> 2

]

Combining the both and we have that 

E[h(yk)] − E[(˜ yk)T H ˜yk] ≤ 4 ∆ρC γ2 ηdσ 2 + ρ

 ηdσ 2Cγ

3/2

+ 2 δM + E[(˜ yk)T H ˜yk | E c 

> 2

].

Here the covariance of ˜yk, denoted as Σk satisfies that 

Σk+1 = ( I − ηH )2Σk + σ2η2I.

Therefore 

Σk − ησ 2(2 ηH − η2H2)−1 = ( I − ηH )2(Σ k−1 − ησ 2(2 ηH − η2H2)−1).

Σk = σ2(2 H − ηH 2)−1(I − (I − ηH )2k).

Hence assuming the eigenvalues of H is γ1, . . . , γ d

E[(˜ yk)T H ˜yk] = Tr(Σ kH) = ησ 2

> d

X

> i=1

12 − ηγ i

(1 − (1 − ηγ i)2k).

40 When t ≥ 1 

> ηγ i

, ηγ i < 1/2, it holds that 

ησ 2 12 − ηγ i

(1 − (1 − ηγ i)2k) − ησ 2/2

=ησ 2 (1 − (1 − ηγ i)2k)2 − ηγ i

− ησ 2/2

≤ησ 2

 12 − ηγ i

− 12



≤η2σ2γi/2.

Hence 

E[(˜ yk)T H ˜yk] − dησ 2/2 ≤ Tr( H)η2σ2/2.

Further, let uk = Σ −1/2 

> k

˜yk, under Ec 

> 2

, we have that 

∥uk∥22 ≥ λmin (Σ −1 

> k

)∥˜yk∥22 = λmin 

(2 H − ηH 2)( I − (I − ηH )2k)−1 ∥˜yk∥22/σ 2 ≥ dσ 2C. 

As uk is isometric Gaussian, 

E[(˜ yk)T H ˜yk | E c 

> 2

] ≤ E[uTk (Σ 1/2 

> k

)T HΣ1/2 

> k

uk | ∥ uk∥22 ≥ dσ 2C]= E[uTk (Σ 1/2 

> k

)T HΣ1/2 

> k

uk] E[∥uk∥22 | ∥ uk∥22 ≥ dσ 2C]

E[∥uk∥2]

≤ dησ 2 E[∥uk∥22 | ∥ uk∥22 ≥ dσ 2C]

E[∥uk∥2]

Plugging in the density function of ∥uk∥2, we have that 

E[∥uk∥22 | ∥ uk∥22 ≥ dσ 2C]

E[∥uk∥22] =

R ∞√dCσ rd+1 e−r2/(2 σ2)dr 

R ∞ 

> 0

rd+1 e−r2/(2 σ2)dr 

Let r′ =

q dd+1 r, then 

Z ∞√dCσ 

rd+1 e−r2/σ 2

dr = ( d + 1 

d ) d+2 2

Z ∞

> dσ 2C

r′d+1 e−(r′)2(d+1) /(2 dσ 2)dr ′

≤ 4

Z ∞√dCσ 

r′d+1 e−(r′)2/(2 σ2)e−(r′)2/(2 dσ 2)dr ′

≤ 4e−C/ 2

Z ∞

> 0

rd+1 e−r2/(2 σ2)dr. 

Hence, we have that 

E[(˜ yk)T H ˜yk | E c 

> 2

] ≤ 4e−C/ 2dησ 2 ≤ δdησ 2/2.

Putting together, we have that, 

E[h(˜ yk)] − ησ 2d/ 2 ≤ η2σ2Tr( H) + ∆ρC γ2 dησ 2 + ρ

 dησ 2Cγ

3/2

+ 2 δM + δησ 2d/ 2.

The proof is then complete. We will now state the complete version of Theorem 3.4. 

Assumption 7 (Sufficient Small Learning Rate) . We will assume the following for constant δ ∈ (0 , 1] 

and learning rate η:

41 1. η < 1/(2 γmax ).2. η ≤ γ3/(1600 ρ2σ2d log(8 γT /δ )) .3. 10 √ησ 

> √γ

pd log(8 γT /δ ) + 400 ηρσ 2d log(8 γT /δ )/γ 2 ≤ r.

Theorem A.30 (Complete version of Theorem 3.4) . If a loss L is a river valley (Definition 3.1) and satisfies Assumptions 3 and 4, for any constants δ ∈ (0 , 1) and T > 1/γ , for sufficiently small learning rate η satisfying Assumption 7, there exists a time shift T0 depending on w and η, the SGD iterates (defined in Equation (4) ) with ηk = η satisfies that for any integer k ∈ [1 /ηγ, T max /η ], there exists a ˜t ∈ [(1 − ϵt)ηk, (1 + ϵt)ηk ] satisfying that, 

E[L ( ˜ w(k))] − L(x(T0 + ˜ t)) = ( d − 1) ησ 2/2 + ϵL

where ϵt = 4 ηγ flat and |ϵL| ≤ τ η 2σ2 +ρ(Cdησ 2/γ )3/2 +Cκ ′dησ 2 +δ(2 M +ησ 2d) ≪ (d−1) ησ 2

with C = 200 log(64 γT /δ ).Proof. By Lemma A.26, we can write 

L(w) = h(w − Φ( w)) + L(Φ( w)) .

Hence we can separate the dynamics of Equation (4) into two parts, namely w = Φ( w) + ( w − Φ( w)) .It is easy to check that when constrained on range of PS , h(y) satisfies Assumption 6. Hence, we can use Lemma A.29 to control h(wk − Φ( wk)) . For Φ( wk), the iterates is running a gradient descent with learning rate η on M and we can use proof analogous to the proof of Theorem 3.3 to show that if Φ( wk) = x( ˜T (k, η )) , then there exists T0, such that 

˜T (k, η ) ∈ [T0 + (1 − 4ηγ flat )ηk, T 0 + (1 + 4 ηγ flat )ηk ].

This completes the proof. A.7 PROOF OF THEOREM 3.5 We will first state the complete version of Theorem 3.5. 

Theorem A.31. Under the setting of Theorem A.30, the SGD iterates (defined in Equation (4) ) with the learning rate schedule defined in Equation (5) satisfies that for any integer k ∈ [ks, 1.1ks], there exists a ˜t ∈ [(1 − ϵt)T (t), (1 + ϵt)T (t)] satisfying that, 

E[L ( ˜ w(k))] − L(x(T0 + ˜ t)) ≤ (d − 1) ηkσ2/2 + ϵL

with T (t) = T + kP

> i=ks

ηi.Proof. The proof is analogous to Theorem A.30 and Lemma A.29. We will omit the detail derivation and only focus on deriving the variance of corresponding ˜yk.

˜y(k + 1) = ˜ yk − ηkH ˜yk − ηkgk, w (0) = 0 , gk ∼ N (0 , σ 2I), ˜y(0) = 0 .

Here the covariance of ˜yk, denoted as Σk satisfies that 

Σk+1 = ( I − ηkH)2Σk + σ2η2

> k

I.

If we consider i-th eigenvector of H as vi, and denote σk,i = v⊤ 

> i

Σvi.Analogous to the proof of Theorem A.30, σks,i − ησ 2 

> γi

≤ 4η2σ2 

> γi

.We further have that 

σks+r+1 ,i = (1 − η

2 + rηγ γi)2σks+r,i + σ2 η2

(2 + rηγ )2 .

Then by induction, we can prove that for r ≥ 0

σks+r+1 ,i ≤ σ2

γi

η

2 + rηγ + 4η2σ2

γi

= σ2

γi

ηts+r+1 + 4η2σ2

γi

.

The rest follows the proof of Theorem A.30. 42 A.8 PROOF OF LEMMA 4.1 AND THEOREM A.33 In this section, we will denote exp(Θ i,j )Pmj=1 exp(Θ i,j ) as Qi,j 

Lemma A.32. The loss defined L in Equation (6) satisfies that 

(∇L(Θ)) (i,j ) = Pi,j − Q i,j .

(∇2L(Θ)) (i,j ),(i′,j ′) = 1(i = i′)( Qi,j 1(j = j′) − Q i,j Qi,j ′ ).

Proof. The loss satisfies that 

L(Θ) = 

> n

X

> i=1

(

> m

X

> j=1

Pi,j Θi,j ) − log( 

> m

X

> j′=1

Pi,j ′ ).

Hence, 

(∇L(Θ)) (i,j ) = Pi,j − Q i,j .

Taking differentiation for another time yields the desired result. 

Proof of Lemma 4.1. This can be done by directly summing diagonal entries in Lemma A.32. 

Assumption 8. We will assume there exists constant γ and positive integer n′ < n such that P

satisfies the following assumption, 1. For any i ≤ n′, ∀j, Pi,j > 8γ.2. For any i > n ′, there exists ji, Pi,j ′ > 1 − γ.

Theorem A.33. Under Assumption 8, a generalized river with dimension n′m + ( n − n′) exists in the loss landscape defined by L in Equation (6) .Proof. According to Lemma A.32, the Hessian for L is block-diagonal. Now fixing a city i, we will analyze the eigenvalue distribution in this block. Let q = [ Qi,j ′ ]j′∈[m]), then this block is 

diag( q) − qq T .For all non-zero eigenvalue λ for this block, there exists v such that 

diag( q)v − qT vq = λv. 

Hence, we have that 

vj = qj qT vqj − λ

This implies Pmj=1   

> q2
> j
> qj−c

= 1 . We then have λ ≥ 0 and there exists only one eigenvector correspond-ing to λ = 0 . For the rest nonzero eigenvalue, we have that λ > min qi.Now if we consider the manifold M defined as 

M = {Θ | ∀ i ≤ n′, Qi,j = Pi,j ; ∀i ≥ n′, Qi,j i > 1 − γ}.

Then for all Θ ∈ M , we have that the gradient is zero for all dimensions (i, j ) with i ≤ n′.Further, we know all the nonzero eigenvalues for these dimensions are at least 8γ by Assumption 8. For the rest of dimensions (i, j ) with i > n ′, by Lemma 4.1, the largest eigenvalue is bounded by 1 − (1 − γ)2 < 2γ. This shows that the gradient falls in the eigenspace spanned by the last 

n′m + ( n − n′) eigenvectors, which concludes the proof. 43 A.9 TECHNICAL LEMMA 

Lemma A.34. If a function F (t) satisfies that 

dF (t)

dt ≤ − AF (t),

then F (t) ≤ e−At F (0) .Proof of Lemma A.34. Consider G(t) = F (t)eAt , then 

dG (t) = eAt dF (t) + Ae At F (t) ≤ 0.

Hence G(t) ≤ G(0) .

Lemma A.35. If a random vector g ∼ N (0 , Σ) and δ ∈ (0 , 1) , then it holds that 

P(∥g∥2 ≥ 2pTr(Σ) plog(2 /δ )) ≤ δ

Proof of Lemma A.35. Assume Σ = QΛ2QT with Q being an orthonormal matrix and Λ being diagonal with diagonal λi for i ∈ [d], further let g′ being a standard gaussian random vector, then g

follows the same distribution as that of ΛQT g′, which is further identical to Λg′.

P(∥g∥2 ≥ C)=P(∥Λg′∥2 ≥ C)=P(

> d

X

> i=1

Λ2 

> i

(g′

> i

)2 ≥ C2)

≤E[exp( t

> d

X

> i=1

Λ2 

> i

(g′

> i

)2 − tC 2)] .

It is well known that the moment-generating function of (g′

> i

)2 is 

E[exp( tΛ2 

> i

(g′

> i

)2)] = 1

p1 − 2tΛ2

> i

.

Hence 

P(∥g∥2 ≥ C) ≤e−tC 2

> d

Y

> i=1

1

p1 − 2tΛ2

> i

≤ e−tC 2

p1 − 2tTr(Σ) .

With t = 14Tr(Σ) , it holds that 

P(∥g∥2 ≥ C) ≤2e− C24Tr(Σ) .

This concludes the proof. 

Lemma A.36 (Doob’s Inequality) . Let X1, . . . , X n as a positive submartingale adapted to filtration 

F1, . . . , Fn, which means Xi ≤ E[Xi+1 | F i], then 

P(sup 

> i≤n

Xi > C ) ≤ E[Xn]

C .

44 Model Hidden Dim Intermediate Dim Num Layers Num Heads Peak LR 

0.1B LLaMa 768 3072 12 12 6e-4 0.3B LLaMa 1024 2048 24 16 6e-4 0.6B LLaMa 1536 6144 24 32 4e-4 1.2B LLaMa 2048 8096 16 32 4e-4 0.1B GPT-2 768 3072 12 12 6e-4 Table 1: Specifications for Different Sizes of LLaMa Models 

## B OMITTED EXPERIMENTS DETAILS 

We train LLaMA models with 4 parameter sizes using the Levanter framework for our study on 

WSD-S . For our theoretical study, we pretrain a 124M GPT-2 using the nanoGPT framework with a learning rate 6e-4 and train it with a batch size of 0.5M for 100k steps with warmup steps of 2k. We hereby provide all the hyperparameters we used for the LLaMA and GPT-2 models training. We decay the model for the last 10% of the training runs with one exception for 0.3B model using 

WSD method near 25k steps to avoid loss spikes. We outline the decaying and resuming point (the unit is 1k steps) we choose here: 

Model 1st Decay Starts/Resume 2nd Decay Starts/Resume 3rd Decay Starts 

0.1B LLaMa 11.25 / 12.5 22.5 / 25 48.75/ 53.75 0.3B LLaMa 11.25 / 12.5 22.5 / 25 48.75/ 53.75 0.6B LLaMa 11.25 / 12.5 22.5 / 25 48.75/ 53.75 1.2B LLaMa 11.25 /12.5 22.5 / 25 48.75/ 53.75 Table 2: Specifications for Decaying Steps for WSD-S Method 

Model 1st Decay Starts/Ends 2nd Decay Starts/Ends 3rd Decay Starts Total Steps 

0.1B LLaMa 11.25 / 12.5 22.5 / 25 45/ 50 53.75 0.3B LLaMa 11.25 / 12.5 22 / 25 45/ 50 54 0.6B LLaMa 11.25 / 12.5 22.5 / 25 45/ 50 53.75 1.2B LLaMa 11.25 /12.5 22.5 / 25 45/ 50 53.75 Table 3: Specifications for Decaying Steps for WSD Method 45
