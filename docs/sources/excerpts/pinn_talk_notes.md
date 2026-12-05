# Notes on Steve Brunton’s physics-informed ML talks

The [introductory talk transcript](../unconfirmed/pinn_intro_transcript.md) is separate. The summaries below are notes, not transcripts. <!-- PI/OpenAI -->

## Introductory talk

## Summary

The video provides a comprehensive introduction to Physics-Informed Neural Networks (PINNs), a powerful approach that combines traditional neural networks with physics constraints encoded in the loss function. The key innovation of PINNs is using automatic differentiation to compute derivatives needed for physical laws, and adding these as soft constraints during training.

> "it's based on a kind of neural network idea that also incorporates known physics in the form of a partial differential equation in the loss function"

> "what these authors did in this kind of classic now PINN paper is they extended this naive neural network picture... by computing things like partial derivatives of these output variables in terms of the input spatial and temporal variables... you can use that same idea in a modern language like PyTorch or JAX to compute these partial derivatives of the outputs with respect to the inputs"




> >> this paper um out of Michael Mahoney's uh kind of group and and collaboration on Co characterizing the actual failure modes in pins and I'm not going to expect you to read all of this you should download the paper and check it out because they have open source code and you can play with it yourself
>    ... a set of physics pde problems where they can show under certain parameter regimes the method fails to train um and then essentially they looked at you know adding how what if you balance that that pte loss term so you can crank that pte loss term up or down that's a hyperparameter of how important ...
>
>    28:54
>
>    ... increase that physics loss from from zero to you know some large value that's a very clever and kind of straightforward idea and then uh their second idea is posing the learning problem as a sequence to sequence learning task so two concrete ideas for how to actually uh fix these failure modes and all ...
## Key points

- PINNs combine neural networks with physics-based loss terms
  - > "it takes a standard kind of neural network representation of the field variables you want to predict... and it computes the partial derivatives that are relevant for the physics in this problem... from those computed partial derivatives you can create this additional loss term that tells you if this known physics is being violated or not"

- PINNs can work effectively with limited data by leveraging physics constraints
  - > "this works really well for systems where we know something about the physics... even if I only have pretty limited data here I can still test if my network is physical... I can evaluate that on test points that are not actually in my training data"

- Physics constraints are only enforced softly as part of the loss function
  - > "because the physics is added as a loss function that's a strength because it's very intuitive and easy but it also only suggests that your physics is being satisfied... you're almost never going to actually have this purple term here be exactly zero"

- PINNs excel at reconstruction from sparse measurements
  - > "it's really really good for estimating things like whole flow fields with fairly sparse sensor measurements... taking limited sensor data and inferring between the lines... of what the velocity field should look like to be consistent with your measurement data and to be consistent with your governing equations"

- PINNs may struggle with certain systems (discontinuities, chaotic flows)
  - > "this is going to have a harder time on systems that are discontinuous with things like shock waves or chaotic convecting flows... it's not going to probably be amazing at those kinds of flows"

- Training PINNs can be challenging and often requires careful tuning
  - > "These don't always train that well sometimes they're stiff sometimes they overfit there's issues"

## Technical terms
- **[[Physics-Informed Neural Networks (PINNs)]]**: Neural networks that incorporate physical laws as constraints in the loss function
  - > "it's based on a kind of neural network idea that also incorporates known physics in the form of a partial differential equation in the loss function"

- **[[Automatic differentiation]]**: The computational technique used to calculate derivatives in neural networks
  - > "you can compute these terms essentially using the same kind of auto differentiation automatic differentiation and back propagation that would you would normally use to train a neural network"

- **[[Fractional PINNs]]**: An extension of PINNs that can handle fractional derivatives and integral terms
  - > "one of the ones I think is really cool are fractional PINNs for partial differential equations that have things like fractional derivatives... often times you have these nasty integral differential equations with fractional derivatives in your physics"

- **[[Delta PINNs]]**: A PINN variant that incorporates knowledge about the geometry of the problem domain
  - > "if you have a geometry... where my PDE is living you can actually bake into the PINNs... the eigenfunctions of the Laplace-Beltrami operator on that geometry give you a very good natural coordinate system in which to represent solution functions of that PDE"

## Predictions

- Traditional simulation methods will increasingly be supplemented by PINNs for certain applications
  - > "in the past we used to use a method called 4D VAR... it was this horrific physics-based constrained optimization... now in PINNs is kind of abstracted from the human, it uses modern machine learning architectures and optimizations and it typically does as well in a lot of cases"

## Surprises

- PINNs can effectively reconstruct fields from visual data not just numerical measurements
  - > "you can take very limited information and sometimes information that is not even like a velocity field like a smoke visualization or some kind of movie and you can infer what the actual velocity field that is kind of closest to satisfying the Navier-Stokes equations"

- The physics loss in PINNs can actually make optimization more difficult in some cases
  - > "they found that the loss function by increasing or decreasing that PDE-based soft constraint actually makes it more complex to optimize and harder to find a good solution in some cases"

## Conclusion

Physics-Informed Neural Networks represent an elegant approach at the intersection of machine learning and physics, allowing physics knowledge to guide neural network training through differential constraints. They excel at reconstructing fields from sparse data but require careful implementation. The method has seen widespread adoption and numerous extensions due to its intuitive nature and the ability to work with limited training data, though training challenges remain an active research area.

# AI/ML+Physics Part 1: Choosing what to model [Physics Informed Machine Learning]

![Thumbnail](https://img.youtube.com/vi/ARMk955pGbg/maxresdefault.jpg)

👤 [Steve Brunton](https://www.youtube.com/channel/UCm5mt-A4w61lknZ9lCsZtBw)  🔗 [Watch video](https://www.youtube.com/watch?v=ARMk955pGbg&list=PLMrJAkhIeNNQ0BaKuBKY43k4xMo6NSbBa&index=2&t=1s&pp=iAQB)
## Summary

This lecture focuses on the critical first stage of physics-informed machine learning: deciding what problem to actually model. The speaker emphasizes that this is perhaps the most foundational and important step, requiring the same rigor as traditional scientific and engineering design processes. The lecture covers various applications where machine learning can benefit physics problems, from discovering new physics to accelerating expensive simulations, while cautioning against using machine learning as a default solution when simpler methods would suffice.

> "computers are useless they can only give you answers and it's kind of the exact same story with machine learning okay these datadriven models are useless they can only you know model your data you have to be the one to decide what is the right model what is the right Fidelity what would be a useful model and how are you going to use it Downstream that's a human endeavor"

## Key Points

- **Problem definition requires iterative refinement across all ML stages**
  > "sometimes I don't know exactly what the problem is I have a vague notion like I Want to Build a Better race car or I want to build a better you know a better wing and that's not really a specific enough problem... very often we find oursel going down uh this path even all the way down youve trained your model and you realize it doesn't do exactly what you wanted it to"

- **Four main reasons to use ML in physics applications**
  > "learning new physics there are many many systems where we have a pretty good understanding of how the system works... but there are tons of systems where we don't know the physics so if I think about um Neuroscience we don't actually have governing equations for the brain or an epidemiological system or even the climate system"

- **Automatic differentiability provides unique advantages for engineering design**
  > "machine learning models are often not always but often kind of inherently automatically differentiable... we might be able to use this automatic differentiation that we're already using to train things like neural networks we might be able to use that to do better faster cheaper uh design optimization"

- **Chaotic systems require different modeling approaches**
  > "because the system is chaotic if I have a small uncertainty in my initial Condition it's going to massively amplify uh in the future so getting a deterministic prediction of the behavior of the system forward in time might be too much to ask for maybe what I want is a probability of being at some location in a future time"

## Technical Terms

- **[[Reynolds Average Navier Stokes (RANS)]]**: A turbulence modeling approach where Reynolds stresses require closure models
  > "there's a turbulence model called Reynolds average nav Stokes... these Reynold dresses in yellow we don't have really really good models of those terms we have to approximate them that's the closure problem"

- **[[Digital Twin]]**: A digital representation of a physical asset comprising multiple model fidelities
  > "the digital twin uh comprises a hierarchy of models at different fidelities some will be you know really crude simulations... some will be uh High Fidelity models that are really really expensive and we might have these machine learning models kind of in the middle uh stitching together these different fidelities"

- **[[Super Resolution]]**: Technique for enhancing low-resolution data to high-resolution using statistical patterns
  > "super resolution is an idea from image Sciences where you have a low reses image uh and with kind of the statistical information you've collected over lots and lots of data you might be able to learn how to fill in that low reses image into a highres image"

## Predictions

- **Benchmark systems will become critical for physics-ML**
  > "we need to have uh Benchmark systems kind of like image net for you know image classification we need similar benchmark works for dynamical systems for engineering systems for Control Systems"

- **Multi-fidelity surrogate models will enable better design optimization**
  > "you would hope that your surrogate machine learning model can take all of that data and build a model that's a little bit of The Best of Both Worlds you know low cost lower cost and lower error"

## Surprises

- **Problem definition may be the most important stage despite seeming simple**
  > "at first I actually thought this was going to be the easiest video to make um because you know how complicated could it be... but it turns out I've actually been spending the last couple of hours thinking about this and every time I think I have uh figured it out there's something new I want to tell you because this is actually maybe the most important out of all of these stages"

- **Turbulence closure modeling hit a wall that ML could overcome**
  > "turbulence closure modeling Reynolds average Navy or Stokes modeling is something where you know we had a huge amount of progress up in until you know the 1970s and 80s... at some point researchers hit a wall because these are really nasty you know functions to approximate... that's the perfect example of what machine learning is good at"

- **The choice between learning differential equations vs. discrete time steppers is fundamental**
  > "even that is a is a choice you have to make and there's a huge uh difference between these so the entire resnet architecture lives over here and the neural OD architecture lives over here they're solving related but different problems"

## Conclusion

The lecture establishes that problem formulation in physics-informed machine learning requires the same rigor as traditional scientific inquiry. The speaker emphasizes that machine learning should be viewed as a tool to augment physics understanding rather than replace it, with specific applications in discovering new physics, accelerating expensive simulations, and enabling better design optimization through automatic differentiability. The key insight is that proper problem definition often determines success more than the choice of architecture or optimization method.

# AI/ML+Physics Part 2: Curating Training Data [Physics Informed Machine Learning]

![Thumbnail](https://img.youtube.com/vi/g-S0m2zcKUg/maxresdefault.jpg)

👤 [Steve Brunton](https://www.youtube.com/channel/UCm5mt-A4w61lknZ9lCsZtBw)  🔗 [Watch video](https://www.youtube.com/watch?v=g-S0m2zcKUg&list=PLMrJAkhIeNNQ0BaKuBKY43k4xMo6NSbBa&index=3&pp=iAQB)
## Summary

This video discusses the second stage of physics-informed machine learning: data curation. The speaker covers various aspects of incorporating physics knowledge into the data collection and preparation process, emphasizing that this approach can significantly reduce data requirements compared to traditional machine learning methods.

The speaker argues that while companies like Google and Microsoft can rely on massive datasets to implicitly learn physics, most engineering applications need explicit physics integration to work with limited, expensive data:

> "if we embed physics into our learning process we can often get away with a lot less data... if I can incorporate physics to constrain that neural network to reduce the search space in that neural network I can often get away with much less data"

## Key Points

- **Data augmentation through physics symmetries**
  - > "if I think that this fluid system that I'm trying to model is invariant to rotations like if I rotate things nothing should change then in principle I can augment my data to include rotated copies and that enriches my data"

- **Critical importance of coordinate systems**
  - > "the coordinate system in which you measure your data really really really really matters and that is an opportunity for your human expertise for your physical knowledge and intuition to play a huge role"
  - > "getting your measurements right and in the right coordinate system is a huge Head Start that you can give your machine learning model"

- **Simulation vs experimental data tradeoffs**
  - > "often times in simulations I have a lot more spatial information I have high resolution spatial fields that are very hard to get in experiments... whereas if I had a wind tunnel experiment I might not get the full fluid flow field but I can run this thing for hours and hours and hours"
  - > "experiments have the real nitty-gritty details that we don't understand... the gold standard is still building experiments because that's where you're going to see if your assumptions broke"

- **Design optimization requires extrapolation beyond training data**
  - > "for design optimization if I want to design something better than my training data then I need my models my machine learning models to generalize beyond my training data"
  - > "the way you get your machine learning model to generalize beyond the training data... is by baking in physics into those models"

- **Data bias and rare events challenges**
  - > "if I have training data of ocean waves you know 99.999% of them are not rogue waves... I can build an extremely accurate machine learning model just by focusing on this boring data here and just ignoring the existence of these rare events"

- **Hidden variables in physical systems**
  - > "most of the systems we interact with we don't have access to all of the variables that are important for that system and we have to build models on partial information"

## Technical Terms

- **[[Physics-informed machine learning]]**: Integration of physical knowledge and constraints into machine learning models to improve performance with limited data
  - > "this introductory series on physics informed machine learning where we're essentially looking at the different opportunities and subtleties of incorporating physics into the machine learning process"

- **[[Data augmentation]]**: Artificially expanding datasets by applying known physical transformations
  - > "I can augment my data with copies of the data that I pass through those different Transformations"

- **[[Digital twin]]**: Machine learning models of physical assets used for optimization and design
  - > "digital models of physical assets so we can do improved optimization and design and control"

- **[[Multi-fidelity data]]**: Combining data sources of different accuracy and computational cost
  - > "lots of kind of in between areas where you might have multi Fidelity data sources or data from simulations and experiments"

## Predictions

- **Future of complex system design**
  - > "this is increasingly going to be how we design really complex systems in the future... it's going to give us the best of both worlds lower cost and lower error"

- **Active learning integration with digital twins**
  - > "if it has a high uncertainty but the design is promising it can actually go back and collect more data and it can collect data at different fidelities based on its uncertainty"

## Surprises

- **Historical physics discoveries involved strategic data selection**
  - > "presumably Galileo picked two densities that were dense enough that this could be kind of neglected and that was a very strategic human guided decision not to drop a beach ball but to drop denser objects"
  - > "if you actually drop balls of different densities and you start to see these fluid effects you'll actually find that the more classic and incorrect model of Aristotle... actually fits the data better"

- **Small signals can contain fundamental physics**
  - > "Einstein's relativity is only required for capturing that tiny last little bit so if I'm training the machine learning model and it's just trying to minimize error or loss it's almost certainly going to pick Newton's second law"

- **Single measurements can reconstruct full system states**
  - > "from a single measurement a single scalar measurement of the x coordinate of this Lorent system we can start learning how to embed that through some neural network coordinate transformation in a way that we get a simple explanatory differential equation out"

## Conclusion

The speaker emphasizes that data curation in physics-informed ML is highly problem-dependent and requires careful consideration of coordinate systems, data sources, biases, and the ultimate application goals. The key insight is that incorporating physics knowledge at the data stage can dramatically reduce data requirements and improve model generalization, which is crucial for engineering applications where data is expensive and design objectives often lie outside the training distribution.

# AI/ML+Physics Part 3: Designing an Architecture [Physics Informed Machine Learning]

![Thumbnail](https://img.youtube.com/vi/fiX8c-4K0-Q/maxresdefault.jpg)

👤 [Steve Brunton](https://www.youtube.com/channel/UCm5mt-A4w61lknZ9lCsZtBw)  🔗 [Watch video](https://www.youtube.com/watch?v=fiX8c-4K0-Q&list=PLMrJAkhIeNNQ0BaKuBKY43k4xMo6NSbBa&index=4&pp=iAQB)
## Summary

This lecture introduces Stage 3 of physics-informed machine learning: designing architectures. The speaker defines physics in terms of interpretability, generalizability, parsimony/simplicity, and symmetries/invariances/conservation laws, then explores how neural network architectures can embed these physical principles. The discussion covers various architectures from ResNets to Physics-Informed Neural Networks (PINNs), emphasizing how architectural choices constrain the space of possible functions and can enforce physical properties like Galilean invariance or energy conservation.

> "architectures Define a space of functions we're searching over and we find the function we want by tuning these free parameters Theta"

## Key Points

- **Physics definition for ML context**: Physics is characterized by four key properties
  > "interpretable and generalizable interpretable in the sense that they're usually very very simple... and it's very generalizable because the same physics that describes this apple also describes you know the physics of launching a rocket uh from the Earth to the Moon"

- **Architecture as function space constraint**: ML architectures fundamentally constrain the space of possible functions
  > "what most machine learning architectures do is they constrain the space of possible functions that could describe this input output relationship through a choice of architecture"

- **Parsimony principle**: Simplicity as a core physics principle dating back millennia
  > "this principle of Simplicity or parsimony has been the gold standard in physics for 2,000 years from Aristotle to Einstein the models that are more beautiful more parsimonious as simple as possible and no simpler typically encapsulate the core bits of physics"

- **Architecture-loss function coupling**: Architectures and loss functions are inherently intertwined
  > "architectures usually have loss functions that are good uh to train those architectures... loss functions often rely on an architecture and architectures often have custom loss functions you use to train those models"

- **Galilean invariance through architecture**: Julia Ling's work shows how architectural choices can enforce physical symmetries
  > "through a choice of this architecture with this custom tenser layer enforces Galilean invariance by construction all of the models represented in this function space are Galilean invariant"

## Technical Terms

- **[[Galilean Invariance]]**: A fundamental physics principle where the laws of physics remain unchanged in any inertial reference frame
  > "the physics doesn't change in any inertial reference frame so if I have a box of turbulence here or I have a box of turbulence moving at a constant velocity the physics the the closure model terms the physics shouldn't change in any inertial frame"

- **[[Invariance vs Equivariance]]**: Two distinct mathematical concepts for handling symmetries in ML
  > "invariance means that we know that the notion of a dog shouldn't matter if that dog is translated in the image or rotated or scaled... equivariance means that if I take my data and I transform it through some symmetry like a rotation some symmetry operation and then I run both of those through my neural network then the output of my neural network is also run through uh that rotation or translation"

- **[[SINDY (Sparse Identification of Nonlinear Dynamics)]]**: A non-neural network architecture for discovering differential equations
  > "Cindy the sparse identification of nonlinear Dynamics importantly this is not a neural network this is a generalized linear regression to learn a differential equation from data"

- **[[Physics-Informed Neural Networks (PINNs)]]**: Networks that incorporate physical laws through automatic differentiation
  > "you can take a normal feed forward Network that you would use to kind of predict those quantities and then because of the automatic differentiability uh of these neural network uh environments like py torch and tensor flow and Jacks you can often compute these partial derivatives of these quantities without having to like hard code it"

## Predictions

- **Extensive lecture series ahead**: The speaker plans substantial content on each architecture type
  > "we're going to have hours and hours and hours of you know material and lectures on various architectures... I'm pretty sure I have like 5 hours of material on Cindy alone"

- **Neuroscience-ML convergence**: Increasing integration between neuroscience and machine learning architectures
  > "these two fields are definitely evolving and growing together uh both neuroscience and machine learning"

## Surprises

- **Non-neural architectures included**: SINDY is presented as an architecture despite being generalized linear regression
  > "Cindy the sparse identification of nonlinear Dynamics importantly this is not a neural network this is a generalized linear regression to learn a differential equation from data okay and this is an architecture"

- **Wikipedia physics definition inadequacy**: The speaker found the standard physics definition insufficient for ML contexts
  > "I was at um a NPS Workshop about a month ago and I was giving a talk about you know machine learning for scientific discovery and I decided I should probably you know Wikipedia what is the definition of physics before I say that we're doing physics inform formed machine learning... that's fine and good but I don't like that as a working definition"

- **Historical pattern of simplification**: Scientific progress consistently leads to simpler, not more complex descriptions
  > "every time we've made this huge kind of Leap Forward in our understanding of physics things have actually gotten simpler the descriptions have gotten simpler and more Universal"

## Conclusion

The lecture establishes architectures as a critical stage in physics-informed machine learning, where the choice of network structure inherently constrains the space of learnable functions. By carefully designing architectures that embed physical principles like symmetries, conservation laws, and parsimony, researchers can create models that require less training data and generalize better. The upcoming series promises deep dives into specific architectures, with particular emphasis on how symmetries and invariances can be built into machine learning models by construction rather than learned from data augmentation.

# AI/ML+Physics Part 4: Crafting a Loss Function [Physics Informed Machine Learning]

![Thumbnail](https://img.youtube.com/vi/3SNkQ8jhKXc/maxresdefault.jpg)

👤 [Steve Brunton](https://www.youtube.com/channel/UCm5mt-A4w61lknZ9lCsZtBw)  🔗 [Watch video](https://www.youtube.com/watch?v=3SNkQ8jhKXc&list=PLMrJAkhIeNNQ0BaKuBKY43k4xMo6NSbBa&index=5&pp=iAQB)
## Summary

This video covers physics-informed machine learning specifically focusing on how to craft loss functions that embed physical knowledge into machine learning models. The presenter explains this as the fourth stage in a five-step physics-informed ML pipeline, emphasizing that custom loss functions are one of the most accessible ways to make ML models more physical, improving their generalization, learning efficiency, and sample efficiency.

> "this is one of the areas that's kind of most commonly used and it's one of the easiest ways of baking physics into a machine learning model which should improve its generalization capabilities uh its learning rates and efficiency sample efficiency lots of benefits and it's a relatively simple straightforward thing you can do to your machine learning model to make it more physical"

## Key Points

- **Physics-Informed Neural Networks (PINNs) add physics constraints through dual loss functions**
  - > "what pins physics and form neural networks does that's very very clever is they add a second loss function so because of the automatic differentiability uh of these modern machine learning uh environments P torch Jacks uh tensorflow so on you can take these quantities UV WP and you can compute their partial derivatives with respect to space and time"

- **PINNs balance data fitting with physics equation satisfaction**
  - > "pins adds a loss function it adds an extra loss function here which essentially says how much is the governing physical equation the partial differential equation that governs the physics how accurate is it how much is it violated"

- **Architecture and loss function choices are deeply interconnected**
  - > "this is a point I'm going to make over and over again architectures and loss functions really go hand in hand so this is an architecture you you are learning a lran you know with these inputs that's an architecture but the thing that allows you to train this architecture and have it make sense and be lran is that you have this loss function"

- **L1 and L2 norms promote different types of physical behavior**
  - > "we can promote models that are more low dimensional with the two Norm uh and we'll show you how this goes into the loss function in a minute and we can promote models that are simpler have less terms describing them or are more sparse using the one Norm"

- **Physical models should follow the principle of parsimony**
  - > "your machine learning model should be made as simple as possible to describe the data and no simpler this has been the gold standard of what is physics uh for 2,000 years from Aristotle to Einstein"

## Technical Terms

- **[[Physics-Informed Neural Networks (PINNs)]]**: Neural networks that incorporate physical equations as additional loss terms
  - > "physics informed neural network or a pin PN uh developed by uh ryy paricus and carneia dois"

- **[[SINDy (Sparse Identification of Nonlinear Dynamics)]]**: Method for discovering governing equations from data using sparse regression
  - > "I might also want to learn the Dynamics in that Laten space I want to might learn how to those coordinates evolve in time in which case I might use something like the sparse identification of nonlinear Dynamics to find the fewest terms in a differential equation"

- **[[Lagrangian Neural Networks]]**: Networks that learn Lagrangian functions and enforce Euler-Lagrange equations
  - > "if you know that your system conserves energy like it's a mechanical system like your double pendulum um we know that it does that by either having some lran structure you know it satisfies the oiler lrange equations"

- **[[L1 and L2 Norms]]**: Mathematical measures used to promote sparsity (L1) and smoothness/low-dimensionality (L2)
  - > "the L2 Norm measures distance in a typical ukian way it's just like the distance between two points as the crow flies the L1 Norm is a little bit of a different uh measure of distance sometimes we call it the the Manhattan Norm or the taxi cab Norm"

## Predictions

- **PINNs will remain popular due to their simplicity**
  - > "it's probably one of the most popular uh physics and machine learning algorithms out there cuz all you have to do is add this loss function uh and your models become more physical"

## Surprises

- **PINNs never exactly satisfy physics constraints**
  - > "the downside is that by adding this physics as a term in the loss function is that you're never really going to exactly satisfy that this loss is zero so an actual physical system an actual fluid flow this purple loss should be exactly zero"

- **Complex loss functions require extensive trial and error**
  - > "this was not an easy loss function to to come up with this took like months of trial and error figuring out how to actually craft the loss function to quantify what we meant by physical in this in this context"

- **Standard least squares regression produces overly complex physics models**
  - > "I'm going to get a physics model x dot that has 81 terms in the differential equation Y Dot's going to have 81 terms Z dots going to have 81 terms you never open up a physics book and see you know a model that has 81 terms in the differential equation"

## Conclusion

The video demonstrates that crafting appropriate loss functions is crucial for embedding physical knowledge into machine learning models. While methods like PINNs offer accessible entry points, creating truly effective physics-informed loss functions often requires sophisticated understanding of both the underlying physics and optimization principles. The presenter emphasizes that the next stage - optimization - will provide even more rigorous ways of enforcing physical constraints, moving from promoting physics to actually enforcing it.

# AI/ML+Physics Part 5: Employing an Optimization Algorithm [Physics Informed Machine Learning]

![Thumbnail](https://img.youtube.com/vi/T4iJ10TAIMg/maxresdefault.jpg)

👤 [Steve Brunton](https://www.youtube.com/channel/UCm5mt-A4w61lknZ9lCsZtBw)  🔗 [Watch video](https://www.youtube.com/watch?v=T4iJ10TAIMg&list=PLMrJAkhIeNNQ0BaKuBKY43k4xMo6NSbBa&index=6&pp=iAQB)
## Summary


> https://www.youtube.com/playlist?list=PLMrJAkhIeNNQ0BaKuBKY43k4xMo6NSbBaThis lecture covers the fifth stage of physics-informed machine learning: optimization algorithms for training models. The speaker emphasizes that physics can be embedded directly into optimization procedures through constrained optimization, which enforces physics exactly rather than just promoting it through loss functions.

> "if we only added this as a term in the loss function these two terms would be battling each other and you might get a model that's not exactly energy conserving and and uh doesn't have great model error because they're going to be kind of fighting each other but when you do this constrained optimization procedure when you build it directly into the optimization procedure you are minimizing the error and exactly satisfying those constraints"

## Key Points

- **Constrained vs. Penalized Optimization**: Direct constraints in optimization are superior to adding physics terms to loss functions
  > "with a loss function you're not exactly satisfying your constraints with constrained optimization you are exactly satisfying your constraints"

- **Energy Conservation in Fluid Dynamics**: JC Loiseau showed that incompressible fluid flows have 10 constraint equations that must be satisfied for energy conservation
  > "because of the incompressibility of this fluid flow from first principles we can derive a set of constraint equations that have to be true for any model that we get of this in compressible fluid flow these 10 constraint equations should be satisfied for energy conservation to hold"

- **Physics-Informed DMD**: Peter Baddoo developed methods to constrain optimization to search over matrices with specific symmetries (Hermitian, self-adjoint, etc.)
  > "what Peter Badu's physics informed DMD does is it essentially changes the space of matrices that our algorithm is searching over and so this is a constrained optimization where we are essentially constraining our search to a particular manifold of matrices"

- **Sparsity and Low-Dimensionality**: Physics models should be "as simple as possible to describe the data and no simpler," requiring custom optimization algorithms
  > "physics models models that capture the essential physic of physics of a system tend to be as simple as possible at to describe the data and no simpler"

## Technical Terms

- **[[SINDy]]**: Sparse Identification of Nonlinear Dynamics - a procedure for discovering differential equations from data
  > "this Cindy sparse model identification procedure where we try to find the fewest Columns of theta that add up to equal x dot y Dot and Z dot"

- **[[KKT Constrained Least Squares]]**: Karush-Kuhn-Tucker optimization method for exactly satisfying equality constraints
  > "through this KK ke kkt constrainedly squares he's able to exactly satisfy the constraints and minimize this model error"

- **[[Procrustes Problem]]**: Mathematical optimization for restricting solutions to matrix manifolds
  > "the mathematical optimization problem that allows us to to restrict to these Matrix manifolds is called a procris problem"

- **[[SR3 Algorithm]]**: A new sparse optimization algorithm that finds solutions more efficiently than traditional methods
  > "using this new kind of sr3 algorithm you almost immediately go to the optimal solution and it's better conditioned"

## Predictions

- Custom optimization algorithms will become increasingly important for physics-informed ML
  > "sometimes you'll actually need custom algorithms to promote um... sometimes you're going to need custom algorithms to promote a certain type of constraint or to work with a certain type of loss function"

## Surprises

- Many constrained optimization problems have exact closed-form solutions, not just approximate ones
  > "often times submanifold constraints often also have Exact Solutions so it's not out of the question that you could solve both of these you know uh by designing an optimization algorithm to keep you on this submanifold or Subspace"

- Symbolic regression uses fundamentally different optimization (evolutionary algorithms) compared to typical ML
  > "this is a whole different set of optimization algorithms that is you know designed to guide this architecture to find the right model"

## Conclusion

The speaker argues that embedding physics directly into optimization algorithms through constrained optimization is the "gold standard" for physics-informed machine learning, though it requires more human effort than simply adding physics terms to loss functions. This approach guarantees exact satisfaction of physical constraints rather than just promoting them.