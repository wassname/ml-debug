# Deep Reinforcement Learning practical tips

Posted by **u/grupiotr** on 2018-01-22.

[Original thread](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/) · [Archived comment tree](https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=t3_7s8px9&limit=500)

I would be particularly grateful for pointers to things you don’t seem to be able to find in papers. Examples include:

- How to choose learning rate?
- Problems that work surprisingly well with high learning rates
- Problems that require surprisingly low learning rates
- Unhealthy-looking learning curves and what to do about them
- Q estimators deciding to always give low scores to a subset of actions effectively limiting their search space
- How to choose decay rate depending on the problem?
- How to design reward function? Rescale? If so, linearly or non-linearly? Introduce/remove bias?
- What to do when learning seems very inconsistent between runs?
- In general, how to estimate how low one should be expecting the loss to get?
- How to tell whether my learning is too low and I’m learning very slowly or too high and loss cannot be decreased further?

Thanks a lot for suggestions!

## Comments

**[u/gwern](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/dt33j43/)**

I've seen similar engineering details & folklore, but mostly in slides/talks: https://www.reddit.com/r/reinforcementlearning/comments/6vcvu1/icml_2017_tutorial_slides_levine_finn_deep/ https://www.reddit.com/r/reinforcementlearning/comments/75m5vd/deep_rl_bootcamp_2017_slides_and_talks/ https://www.reddit.com/r/reinforcementlearning/comments/5i67zh/deep_reinforcement_learning_through_policy/ https://www.reddit.com/r/reinforcementlearning/comments/5hereu/the_nuts_and_bolts_of_deep_rl_research_schulman/

> **[u/twkillian](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/dt33n11/)**
>
> I was about to post John Schulman's talk here as well. It's a great resource.

> **[u/wassname](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/dt5fk1r/)**
>
> Summarising the ones I haven't seen before (just from slides, there may be more in the videos):
>
> > https://www.reddit.com/r/reinforcementlearning/comments/5i67zh/deep_reinforcement_learning_through_policy/
>
> - fix the random seed to reduce variance while learning
> - think about step-size/sampling-ratem as RL is sensitive to it
> - RL can be sensitive to choice of optimizer (e.g. SGD, Adam)
>
> > https://www.reddit.com/r/reinforcementlearning/comments/6vcvu1/icml_2017_tutorial_slides_levine_finn_deep/
>
> - these slides focused more on algorithm choice and design, instead of application tips

**[u/maimaiml](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/dt3x10w/)**

Get some graduate students and give them lots of coffee.

> **[u/somewittyalias](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/dt49piw/)**
>
> Don't forget you'll also need some grants so you can buy them lots of hardware or computing time.

**[u/allliam](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/dt4iek2/)**

If you already have the necessary ML background, this coursera course (and these 3 videos on tuning in particular) give some good practical advice:

https://www.coursera.org/learn/competitive-data-science/lecture/giBKx/hyperparameter-tuning-i

> **[u/wassname](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/dt5dhod/)**
>
> I enjoyed Scikit-Optimize as library for bayesian hyperparameter tuning. But I found I had to find working hyperparameters manually first, before starting this process. Otherwise the process is too time consuming.

**[u/grupiotr](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/dt4x4r1/)**

Thanks a lot for all the suggestions - super useful stuff, I've had a look through most of it.

I think so far [John Schulman's talk](https://www.youtube.com/watch?v=8EcdaCk9KaQ) wins, some bits in particular:

* rescaling observations, rewards, targets and prediction targets

* using big replay buffers, bigger batch size and generally more iterations to start with

* always starting with a simple version of the task to get *signs of life*

* and many more...

> **[u/wassname](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/dt5cb1b/)**
>
> paging u/johnschulman, if you have time to visit this thread maybe you could give some more advice (please)

**[u/wassname](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/dt5bqlu/)**

*Resources:* I found these very usefull

- [Deep RL Bootcamp Lecture 6: Nuts and Bolts of Deep RL Experimentation](https://www.youtube.com/watch?v=8EcdaCk9KaQ) ([slides](https://drive.google.com/file/d/0BxXI_RttTZAhc2ZsblNvUHhGZDA/view)) [and a written summary](https://github.com/williamFalcon/DeepRLHacks)
- [The 3 NIPS2017 Learning to run write ups](https://www.reddit.com/r/reinforcementlearning/comments/7s3ear/p_learning_to_run_with_actorcritic_ensemble/dt1pv5p/) contain practical advice from a competition
- [Deep Reinforcement Learning that Matters](https://arxiv.org/abs/1709.06560) - this gives you an idea of what does and doesn't matter
- [General deep learning tips from Slav Ivanov](https://blog.slavv.com/37-reasons-why-your-neural-network-is-not-working-4020854bd607)

*Lessons learnt*:

- log everything with tensorboard/tensorboardX, this means policy and critic losses, advantages, ratio, actions (mean and std), states, noise. That way you can check values, check losses are decreasing etc.
- keep track of experiments with an experiments log (I prefer git commit messages with non-committed data or logs being stored by date)
- clip and clamp: these mistakes not be obvious as they can cause values to blow up instead of causing a NaN
  - clamp all values, logarithmic values should be clamped to `logvalue.clamp(-np.log(1e-5),np.log(1e-5))`
  - also watch out for dividing by a value `1/std` should be `1/(std+eps)` where eps=1e-5
  - clip gradients to using `grad_norm = torch.nn.utils.clip_grad(model.params, 20)`, then you can log grad norm
- normalise everything:
  - you can use running norms for state and reward ([example](https://github.com/ShangtongZhang/DeepRL/blob/master/utils/normalizer.py#L9)
  - [layer norms](https://arxiv.org/abs/1607.06450) help, and theres an example implementation [here](https://github.com/Scitator/Run-Skeleton-Run/blob/master/common/modules/LayerNorm.py))
- check everything. My normal spastic coding style doesn't work here so I plot and sanity check as many values as I can. Check: initial outputs, inits, distributions, action range etc. I've found so many killer mistakes this way, and not just my own.
- think about step-size/sampling-rate, as RL is sensitive to it (examples of when this helped are the "action repeat" and "frame skipping" tricks). Papers have often found skipping 4 Atari frames helped, or repeating 4 actions in "Learning to Run" helped.

*Curves:*

- in PPO the std should decrease as it learns
- in actor critic algorithms the critic loss should start converging them the actor loss should follow
- often it will find a local minima where it outputs a constant action, I always have a plot to watch for this
- I watch the gradients for actor and critic and if they are much lower than 20 or much larger than 100 I often run into problem until I change the learning rate. (20 and 40 are where project often clip the gradient norm)
- run your algorithm on cartpole or something and log the same curves to see an example of how healthy curves look

*Reward:*

- People talk about reward scaling in DDPG but in my opinion it's not the scaling factor that is important but the final value. Papers I've seen have gotten good results with a rewards between 100-1000. Just a random redditors unsubstantiated opinion though.

*Learning rate:*

- I'm also confused by this, but I use decaying learning rates, then I watch the loss curves to see when they begin to converge. In this [example](https://imgur.com/vtPsbMc) the loss_critic is only decreasing when lr_critic (learning rate) is 2e-3. So I probably need to increase it.
- The loss_actor will often initially increase while the critic is doing it's initial learning. This is because the value function is quickly changing and providing a moving target. The image example above shows this. So I focus on making sure I have the critic learning rate working first.
- critic learning rates are often set higher, and with larger batches (if possible). This can be worth trying.
- You could use the trick from cyclical learning rate paper where they slowly increase the learning rate to find the minimum value to where the model learns, and the max value where it still converges. Example of the resulting plots here [keras_lr_finder](https://github.com/surmenok/keras_lr_finder)

*My own questions:*

- how do you know if you've set exploration/variance too high or low? Is this possible?
- should you use a multi headed actor/critic? Or separate networks

> "What to do when learning seems very inconsistent between runs?"

I think this could possibly an init issue, I've found different inits can cause a problem here. I try to init so that it defaults to reasonable action values (even before training). The run-skeleton-run authors also found that init is [very important](https://github.com/Scitator/Run-Skeleton-Run/pull/4). Pytorch has an init module now!

**[u/Kaixhin](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/dtt17xi/)**

There's some great links and advice in here. After spending a fair bit of time trying to get things to work in RL, my first bit of advice is actually *don't do RL*.

Do you have to do RL? Do you *really* have to? Do you really want to put yourself through this mess?

If the answer is still yes, and if you're working with DRL, find some other useful task for the network to do, like predicting something. Get some nice supervised gradients flowing through your network, and you'll find it more amenable to the RL signal. Training "end-to-end" on purely an RL signal is impressive, but if you actually want to increase your chance of success then adding easier learning signals into the mix can potentially help a lot.

> **[u/wassname](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/dtt1my1/)**
>
> Totally agree. Hopefully there will be some breakthroughs this year that let us use auxiliary tasks or state prediction to add signal that makes it 10x better/stable. Fingers crossed

> **[u/grupiotr](https://old.reddit.com/r/reinforcementlearning/comments/7s8px9/deep_reinforcement_learning_practical_tips/dtuem8o/)**
>
> I don't think I would agree. I think there's always a trick or a bug. In my particular case I'm working on at the moment what turned out to be the game-changer (and as of tonight made my RL agents *actually learn something* :)) was **rescaling the reward from [-1, 1] to [0, 1]** as suggested in [this seemingly unrelated post](https://stackoverflow.com/questions/5105718/multi-layer-neural-network-wont-predict-negative-values) and, admittedly, several of the pointers mentioned above. Thanks again to everyone that contributed!
