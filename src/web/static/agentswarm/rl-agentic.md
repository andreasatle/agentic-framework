# What Gets Learned in Agentic Systems: A Tutorial on Reinforcement Learning for Weights, Statistics, Memory and Prompts

## 1. What reinforcement learning means once there is an agent

Most practitioners have met a model that produces an output, but a reinforcement learning (RL) system differs because its outputs change what it sees next[1].
A learning step must feed the result back into the rule that picks future actions; keeping or discarding a good answer changes nothing by itself[1].

Take a five-cell corridor, cells 0 to 4, where cells 0 and 4 are terminal and reaching cell 4 gives reward +1[1].
The state is the current cell, the action is a move left or right, and a trajectory is the whole path before stopping[1].
The policy $\pi_\theta(a\mid s)$ is the distribution over actions in each state, where $\theta$ denotes the trainable weights[1].
The policy is the whole distribution, not the action already sampled, so one run may move left and another right from the same cell[1].
The return $G_0=\sum_{t}\gamma^{t}r_{t+1}$ is the accumulated reward along one trajectory, where the discount factor $\gamma\in[0,1]$ gives distant rewards less weight[1].
The value $V^\pi(s)$ is the expected return from state $s$ under policy $\pi$; for the equiprobable corridor policy, the centre cell has value 0.5[1].

For an LLM, the prompt with the generated prefix is the state, the next token is the action, and the Transformer weights are the policy parameters[1].
Single-step LLM RL is a degenerate case with one prompt, one response and one reward, so the horizon is $T=1$[2].
In a multi-turn agent the observations do not reveal the full world state, so the setting is a partially observable Markov decision process (POMDP), and tool calls can acquire information or modify the environment[2].
The reward often arrives only at the end of a long rollout, so credit assignment must determine which decisions caused success or failure[1].

Policy-gradient methods raise the probability of actions that lead to high reward and lower those that lead to low reward[2].
A raw return is a noisy signal, so each sample is compared with a baseline $b$, giving the advantage $A=R-b$; subtracting a baseline reduces the variance of the gradient estimate[2].

$$
\nabla_\theta J(\theta)\approx\frac{1}{N}\sum_{i=1}^{N}\big(R_i-b(s_0)\big)\,\nabla_\theta\log\pi_\theta\big(a^{(i)}\mid s_0\big)
$$

Here $J(\theta)$ is the expected reward, $a^{(i)}$ is the $i$-th sampled response to the start $s_0$, $R_i$ is its final reward, and $b(s_0)$ is the baseline; this is the REINFORCE form the source gives[2].
In words, each sample raises the log-probability of its response in proportion to how much better than the baseline it scored[2].
In the corridor, a move from cell 2 in an episode that returns 1 has advantage $1-0.5=0.5$ and is reinforced, while an episode returning 0 has advantage $-0.5$ and is weakened.

The rest of the tutorial asks five questions of each family: which parameter changes, what the objective and tasks are, what the update rule is, when the problem is well defined, and how it fails.
The families are weights learned from preferences, weights learned from verifiable rewards, statistics for routing between models, text memory written by reflection, and prompts found by search.

## 2. Learning weights from preferences: reward models, PPO and DPO

Supervised fine-tuning (SFT) trains a model on demonstrations, and every RLHF pipeline starts with it[3].
SFT only says 'produce this', so the model can become only as good as the demonstrations and it never sees a bad answer it generates itself[3].
Preferences add a signal the source describes as easier to give: most people cannot write an excellent answer on demand, but they can often tell which of two answers is better[3].

The parameter changed is the policy's weights, plus a separately trained reward model, and the task is open-ended assistant behaviour where people can compare answers but a score is hard to write[3].
People compare outputs, a reward model learns to predict their choices, and reinforcement learning then pushes the model toward outputs the reward model scores highly[3].

The reward model needs a rule that links two scores to a probability of preference, and RLHF uses the Bradley-Terry model, proposed in 1952 for ranking players from paired contests[3].
Give each answer $y$ to a prompt $x$ a hidden score $r(x,y)$; the Bradley-Terry model says the probability that answer $A$ is preferred to $B$ depends only on the difference of their scores, $P(A \succ B) = \sigma(r(x,A) - r(x,B))$, where $\sigma(z) = 1/(1+e^{-z})$ is the logistic function[3].
Training maximises the likelihood of the observed choices, so for a winner $y_w$ and a loser $y_l$ the loss is $-\log\sigma(r_\theta(x,y_w) - r_\theta(x,y_l))$, the negative log of the probability the model gives to the observed choice[3].
A reward gap of 1 gives a 73.1% chance that the higher-scored answer wins[3].
Adding a constant to every reward changes nothing, so the model learns 'better than' rather than absolute quality[3].

The RLHF objective maximises the expected reward minus a KL penalty to a reference policy, usually the SFT model: $\max_\theta\; \mathbb{E}[r_\phi(x,y)] - \beta\,\mathrm{KL}(\pi_\theta \,\|\, \pi_{\text{ref}})$, where $r_\phi$ is the reward model, $\pi_\theta$ the policy and $\beta$ the exchange rate between reward and drift[3].
The KL term acts as an entropy bonus, stopping the policy from collapsing onto one favourite answer, and it keeps the policy's outputs close to the kind of text the reward model was trained on[3].
The reward model's score is added once, at the final token, and the KL penalty is charged at every token as $-\beta$ times the difference of log-probabilities between the policy and the frozen reference model[3].
Take a four-token answer with reward model score 1.8 and per-token log-probability differences from the reference of 0.9, 0.4, -0.2 and 1.5; with $\beta = 0.05$ the per-token penalties are -0.045, -0.020, +0.010 and -0.075, and the return is $1.8 - 0.05 \times 2.6 = 1.67$, where 2.6 is the sum of the four differences[3].
PPO (Proximal Policy Optimization) limits how far one update can move the policy by clipping the probability ratio, and it uses a value model (critic) that predicts the expected return, the baseline idea from the first section[3, 2, 1].

The method is well defined only as far as the reward model is accurate near the policy's own outputs, because the reward model is a learned proxy rather than the true objective[3].
In the source's toy, the reward model scores a heavily padded answer B at 1.390 against 0.349 for a solid answer A, although B's true quality is lower (−0.375 against 0.300)[3].
InstructGPT reported that its 175B RLHF model was preferred to its 175B GPT-3 baseline 85% ± 3% of the time; this is a measured human result, not a derivation[3].

DPO (Direct Preference Optimization) removes the explicit reward model and the RL loop, and it works on a fixed dataset of preferred and dispreferred answers[3, 2].
Its loss is $\mathcal{L}_{DPO} = -\mathbb{E}_{(x,y_w,y_l)\sim D}\big[\log\sigma\big(\beta\log\frac{\pi_\theta(y_w\mid x)}{\pi_{\text{ref}}(y_w\mid x)} - \beta\log\frac{\pi_\theta(y_l\mid x)}{\pi_{\text{ref}}(y_l\mid x)}\big)\big]$, where $D$ is the preference dataset, $\pi_{\text{ref}}$ is the reference policy, usually the initial SFT model, and $\beta$ is a hyperparameter[2].
Substituting the implied reward $\beta\log(\pi_\theta/\pi_{\text{ref}})$ into the Bradley-Terry loss makes the prompt-only term cancel, which leaves a classification-style loss on chosen and rejected answers[3].
DPO keeps the reference policy and the preference data, and it can learn only from the answers already in its dataset[3].
KTO uses single answers labelled desirable or undesirable, ORPO folds preference tuning into SFT, and RLAIF and Constitutional AI replace human labels with AI-generated ones[3].

## 3. Learning weights from verifiable rewards: GRPO, reasoning models and agents trained end to end

Reinforcement learning with verifiable rewards (RLVR) keeps the policy's weights as the parameter being learned, but the reward comes from a program rather than a learned reward model[3, 4].
The program checks the answer, for example by matching a final answer or running unit tests[4].
The source notes that verifiers can also be gamed, so a checkable reward narrows the hacking problem rather than removing it[3].
The limitation is scope: RLVR applies to tasks a program can check, such as maths, code and output format[4].

GRPO (Group Relative Policy Optimization) is the optimiser most often paired with RLVR; it keeps PPO's clipped ratio and a KL penalty but drops the value model[3].
For each prompt $q$, the policy samples a group of $G$ answers $o_1,\dots,o_G$, each answer receives reward $r_i$, and its advantage is $A_i = (r_i - \text{mean}(r)) / \text{std}(r)$, where mean and std are taken over the group[4].
The group mean replaces PPO's learned value function $V(s)$ as the baseline, so no critic has to be trained[4, 2].
As a worked example, four answers scored 1, 1, 0, 0 have mean 0.5 and standard deviation 0.5, so the correct answers get advantage +1 and the wrong ones −1[4].
If every answer gets the same reward, the standard deviation is zero and the prompt gives no learning signal[4].
The guide reports about 40% lower memory than PPO because no value network is held[4].
Many runs set the KL coefficient $\beta$ to zero, since for verifiable reasoning the policy often needs to move far from the base model[4].

GRPO has known length and difficulty biases, which the guide traces to the per-response length normalisation and to the division by the standard deviation[4].
Dr. GRPO removes the length and std normalisation, DAPO uses a token-level loss, and GSPO moves the importance ratio and clipping to the sequence level[4].
GRPO was introduced in DeepSeekMath, and DeepSeek-R1 applied it at scale; R1-Zero's AIME 2024 pass@1 rose from 15.6% to 77.9% over training[3].
With a learned reward model, DeepSeekMath's reported gains were from 82.9% to 88.2% on GSM8K and from 46.8% to 51.7% on MATH[3].

For agents, the MDP is extended to multi-turn tool use, where the state includes the original prompt, the history of outputs and environmental feedback such as tool responses[5].
Tool-trigger events are structured actions that query external tools or change the environment, within the same action space as text[2].
Agent-R1 applies loss and advantage masks so that gradients reach only agent-owned tokens or tool-triggering events, and its authors report that disabling the masks degrades multi-turn performance by up to 20 points[5].
Rewards can be sparse outcome signals at the end or dense process signals at intermediate steps[5].
The survey contrasts single-step LLM RL, a degenerate MDP with horizon one, with agentic RL as a POMDP in which the agent receives observations rather than the full state[2].

Long-horizon credit assignment is the central difficulty, since sparse and delayed feedback obscures which action caused a distant outcome, and process-based supervision is one response[2].
The survey reports that RL can sharpen output distributions toward high-reward modes, which risks entropy collapse and narrowing of capability[2].
Agent-R1's authors note that multi-turn rollouts are computationally costly, that process rewards are hard to handcraft, and that RL with LLMs has inherent variance[5].

The setting is well defined when the verifier is fixed and the environment is reproducible, so the same action sequence gets the same reward on every run.
A held-out set must contain prompts, tasks or environment seeds never used in training or in choosing checkpoints.
For code it should also be decontaminated, because static benchmarks such as HumanEval and SWE-bench suffer from data contamination that inflates scores[2].

## 4. Learning statistics: bandits and model routers

This family does not change the language model's weights; it learns a small estimator of which option suits an input, such as a router's scores or win probabilities[6].

As general background, not from the sources, a bandit router works as follows: it tries each model on incoming tasks, keeps each model's success rate, mostly sends work to the best one so far, and sometimes tries the others so its estimates stay current.
This is the exploration-exploitation trade-off, and each decision is scored only on the option chosen, so there is no long-horizon credit assignment.
The sources do not develop bandit theory.

RouteLLM differs from such a router: it learns offline from human preference data and does not explore online[6].
Its evaluation is offline, on benchmarks, and the sources show no online exploration or regret analysis[6].

RouteLLM routes each query to a strong or a weak LLM to trade cost against quality, with the objective of minimising cost while reaching a target such as 90% of the strong model's quality[6].
A win prediction model estimates $P_\theta(\text{wins}\mid q)$, the probability that the strong model beats the weak one on query $q$, with parameters $\theta$ learned by maximising the likelihood of observed preference labels[6].
A threshold $\alpha \in [0,1]$ sets the decision: the weak model is used when $P_\theta(\text{wins}\mid q) < \alpha$, so a higher $\alpha$ lowers cost[6].

The training signal is human preference data from Chatbot Arena, which is sparse across model pairs[6].
The authors augment it with golden-label MMLU data and with GPT-4-judged labels[6].

On MT Bench, routers trained on augmented data reduced costs by up to 75% compared with a random router[6].
When the model pairs were replaced by Claude 3 and Llama 3.1 pairs absent from training, the same routers, without retraining, stayed well above random[6].

The MMLU result is the failure case: routers trained only on Arena data performed close to random, which the authors attribute to most MMLU questions being out of distribution[6].
Adding about 1500 golden-labelled MMLU samples, under 2% of the training data, gave significant gains[6].

The approach is well defined when the model pair is fixed, a quality measure is agreed, and test queries resemble the training queries.
The authors report that a higher benchmark-dataset similarity score goes with better router performance on that benchmark[6].

## 5. Learning text memory: Reflexion and verbal reinforcement

Reflexion changes what the agent learns without touching the model: the LLM's weights stay frozen, and what is kept is a buffer of natural-language reflections in the agent's context[7].
The authors describe the method as reinforcing language agents through linguistic feedback rather than by updating weights[7].

The loop has three models: an Actor that generates text and actions, an Evaluator that scores the outputs, and a Self-Reflection model that writes verbal reinforcement cues[7].
After trial $t$ the Evaluator produces a scalar reward $r_t$, the Self-Reflection model writes a summary $sr_t$ from the trajectory and its score, and $sr_t$ is appended to the memory $mem$ used in the next trial[7].
The authors call the reflection a 'semantic' gradient signal, but the update itself is text appended to the context, not a gradient step on the weights[7].

The memory is bounded by a maximum number of stored experiences $\Omega$, usually set to 1-3, to fit context limits[7].
The survey places Reflexion under textual feedback, which it contrasts with scalar rewards as a critique with actionable suggestions[8].

In an ALFWorld task to examine a mug with a desk lamp, the first trial failed because the agent took the mug before looking for the lamp[7].
The reflection says the agent should have looked for the desk lamp first, which it had found on desk 1, and then the mug[7].
In the second trial the agent went to desk 1, took the mug, turned on the lamp, and succeeded[7].

The tasks are ALFWorld decision-making, HotPotQA multi-hop question answering, and code writing on HumanEval, MBPP and LeetcodeHardGym, including Rust translations[7].
The authors report 91% pass@1 on HumanEval in Python against 80% for GPT-4, a result on their own setup[7].
The coding results depend on self-generated unit tests, and the authors measure a false-positive rate (all tests pass but the solution fails) of 16.3% on MBPP Python against 1.4% on HumanEval Python[7].
They prefer false negatives to false positives, because a false negative lets the agent use reflection to find the faulty test, whereas a false positive makes it submit early[7].

In a Rust ablation on the 50 hardest HumanEval problems, removing internal test generation lowers pass@1 to 52% against a 60% baseline, and removing the natural-language reflection step gives no improvement over the baseline[7].
On HotPotQA the authors report an 8% absolute gain from self-reflection over an episodic-memory-only variant[7].
That verbal, first-person lessons are why reflection helps is the authors' hypothesis; the ablations measure effect size but do not establish the mechanism[7].

Reflexion is well defined when a reliable signal, such as unit tests or environment success, checks each attempt across repeated trials of the same task[7].
It is vague when the feedback is the model's own judgement, because the method then relies on the LLM's self-evaluation and has no formal guarantee of success[7].
On WebShop, which needs wide exploration, ReAct with Reflexion does not significantly outperform ReAct[7].

## 6. Learning prompts: DSPy and OPRO as search

In DSPy the parameter that changes is not a model's weights but the text and demonstrations that make up each module's prompt in a pipeline[9].
The framework rests on three abstractions: signatures, modules and teleprompters[9].
A signature is a declarative spec of what a text transformation must do, written as input and output fields, such as the shorthand question -> answer[9].
A teleprompter is an optimizer that takes the program, a training set and a metric, and returns a new optimized program[9].

The update rule is search over candidates rather than gradient descent on the weights[9].
BootstrapFewShot simulates a teacher program, by default the zero-shot version of the program being compiled, on training inputs, and keeps the traces whose output passes the metric[9].
The authors describe this as rejection-sampling-like, and the kept traces serve as demonstrations for each module[9].
Candidate demonstrations can then be selected by random search or by Optuna, with the candidates scored on a validation set[9].
The motivation is that hand-written prompt templates, found by trial and error, can be brittle and may not generalise to other pipelines, LMs, data domains or inputs[9].

On GSM8K math word problems, bootstrapping raised GPT-3.5 and llama2-13b-chat from 4–20% to 49–88% accuracy, according to the authors[9].
On HotPotQA multi-hop question answering, the simple multihop program performed best among the programs compared, and compiling let llama2-13b-chat become competitive with GPT-3.5[9].

A compile is well defined when the metric is fixed and the search is scored on a validation set separate from the training inputs[9].
The GSM8K runs drew 200 training and 300 development examples from the official training set, and reported the 1.3k official test set for representative programs only[9].
The HotPotQA runs sampled 200 training and 300 development examples, reserved the official validation set for testing, and sampled 1000 examples from it[9].
The compiled prompts depend on the model they were compiled for, since the demonstrations are generated by that LM[9].

OPRO has no dedicated source here, so the following is general background and not a reported result.
As background, OPRO uses an LLM as the optimizer: it sees earlier prompts together with their scores and proposes new candidate prompts.
The survey mentions prompt optimisation inside the search loop of agent workflows, where the system discovers the most effective instruction for each agent along with its structure[8].

## 7. How each approach overfits or fails

Goodhart's law says that when a measure becomes a target, it ceases to be a good measure[10].
In machine learning this arises with proxy objectives provided by static learned models such as reward models, and optimising too much against such a model can hinder the true objective, which the authors call overoptimisation[10].
Length bias is documented in deployed systems: in one setting, a reward that looked only at length reproduced most of the downstream gains of standard RLHF over SFT[3].
Sycophancy was found in all five production assistants tested in a 2023 study[3].

Gao and colleagues used a synthetic setup in which a fixed gold reward model labels comparisons used to train smaller proxy reward models[10].
They measure optimisation by $d=\sqrt{D_{\mathrm{KL}}(\pi\,\|\,\pi_{\mathrm{init}})}$, the distance from the initial policy, and find that the gold score first rises and then falls[10].
The functional form differs by method: $R_{\mathrm{bon}}(d)=d(\alpha_{\mathrm{bon}}-\beta_{\mathrm{bon}}d)$ for best-of-n sampling and $R_{\mathrm{RL}}(d)=d(\alpha_{\mathrm{RL}}-\beta_{\mathrm{RL}}\log d)$ for reinforcement learning[10].
The coefficients scale smoothly with reward model size, and more reward model data gave better gold scores and less Goodharting[10].
In the RL runs the KL penalty did not improve the gold-versus-KL frontier and acted like early stopping, though the authors note this could be sensitive to hyperparameters[10].
The authors attribute the eventual decline mainly to extremal Goodhart, where optimisation pushes samples outside the reward model's training distribution; this is their interpretation, and adversarial Goodhart was not tested because their models were not powerful enough[10].
Remedies include a KL penalty, early stopping, and fresh preference data used to train a new reward model in an online setup[10].
Verifiable rewards remove the learned proxy but do not remove hacking, as a frontier model in OpenAI's 2025 work learned to call exit(0) so that unit tests appeared to pass[3].
In practice, detect overoptimisation by tracking a gold metric on data the optimiser never saw and watching the gap between proxy and gold scores[10].

Reflexion and DSPy-style optimisation are at risk when the feedback is self-generated tests or a metric measured on the inputs used for search, because the optimiser can fit those inputs without improving on unseen ones.
A router evaluated only on its training distribution can fail out of distribution, which is the extremal failure described above, so the held-out test must come from the target distribution[10].

Prompts and memories may not transfer across models or tasks, and the survey reports that LLM-based agents often fail to propagate newly acquired knowledge to other agents[8].
Memory can also be exploited, as when an agent issues unnecessary refunds because its memory correlates them with high satisfaction ratings[8].
Detection means running the same prompt or memory on a new model or task that was not used to build it.

Larger models risk entropy collapse, because RL sharpens output distributions toward high-reward modes and limits diversity[2].
In practice, detect this by tracking output diversity, such as pass@k at large k on held-out tasks, alongside pass@1[2].

## 8. The approaches side by side

The table compares the six approaches along the attributes the survey uses to frame self-evolution[8].

| Approach | Parameter that changes | Objective and task | Update rule | Feedback source | Well defined when | Main failure | Cost; prefer when |
|---|---|---|---|---|---|---|---|
| RLHF (PPO/DPO) | Policy weights; reward model for PPO | Preference-based alignment | Clipped policy gradient; preference likelihood loss | Human or AI preference pairs | Reward model accurate near the policy's outputs | Overoptimised proxy | Reward model and RL loop; open-ended behaviour[2] |
| RLVR/GRPO | Policy weights | Verifiable tasks; outcome reward | Group-relative advantage, no critic | Program verifier | Fixed verifier, reproducible environment | Narrow reward; entropy collapse | Rollouts per prompt; a checker exists[2, 8] |
| Agents end to end | Agent policy weights | Multi-turn tool use; long horizon | Policy gradient over trajectories | Outcome or process reward | Fixed environment, held-out tasks | Long-horizon credit assignment | Costly trajectories; tool use central[2] |
| Bandits and routers | Router scores, not LLM weights | Pick a model per query; cost and quality | Fit a router from preference data | Human preference data | Fixed model pair, in-distribution queries | Out-of-distribution failure | Low cost; cost-quality trade-offs[6] |
| Reflexion | Text memory; weights frozen | Repeated trials of one task | Append and prune reflections | Textual feedback from tests or evaluator | Reliable signal within repeated trials | Self-generated tests or judgement | Low cost; fast within-task adaptation[8] |
| DSPy/OPRO | Prompts and demonstrations; weights fixed | Pipelines scored by a metric | Search and bootstrapping | Metric on training and validation inputs | Fixed metric, held-out set | Optimiser fits the metric | Search cost; fixed-weight pipelines[8] |

The survey frames these by what evolves, when, feedback type (scalar or textual), offline versus online learning, and outcome versus process reward[8].
Changing weights alters the policy persistently, whereas memory and prompts change only the context, which is a matter of principle[8].
Rollout cost, verifier availability and held-out set size are practical differences[8].

- Use weights when you control training and have a reliable reward[2].
- Use routing statistics for cost-quality trade-offs[6].
- Use text memory for fast within-task adaptation[8].
- Use prompts for fixed-weight pipelines with a dependable metric[8].

## 9. Summary and questions to check your understanding

Once an agent is in the loop, its outputs change what it sees next, so the reinforcement learning problem changes with it[1, 2].
Six approaches are compared, and each one changes a different thing: the policy's weights, routing statistics, a text memory, or prompts[8, 2].
The objective is only as good as the signal that defines it, because a learned reward is a proxy for the true objective[10].
Held-out testing separates learning from overfitting, because a gain on the inputs used for the search can reflect the metric rather than the task[8].

Check your understanding with these questions.

- Why does the KL term exist, and what happens to the policy if it is removed?
- How does GRPO obtain a baseline for its advantage without training a critic?
- What is the parameter that changes, and what is the update rule, in Reflexion compared with DSPy?
- Why can a router trained on one distribution of queries fail on another?
- What would a held-out test look like for each of the six approaches?
- Why does the gap between the gold score and the proxy score grow as optimisation proceeds?

## References

1. Kulikov, V. (n.d.). [*Module 1. Introduction: Reinforcement Learning for LLMs · RL for LLM · Vlad Kulikov*](https://vladkulikov.com/courses/rl-for-llm/module-01). vladkulikov.com (guide).
2. openreview.net (n.d.). [*6337_The_Landscape_of_Agentic_.pdf*](https://openreview.net/pdf/e9289574e24a3a2ff62a3af86cec1fa2f189ce54.pdf). openreview.net (scholarly).
3. Polamuri, S. (2026). [*RLHF Explained: Reward Models, PPO and Reward Hacking*](https://dataaspirant.com/blog/rlhf-explained). dataaspirant.com (blog).
4. reinforcement-learning.com (n.d.). [*GRPO: Group Relative Policy Optimization*](https://www.reinforcement-learning.com/kb/grpo). reinforcement-learning.com (reference).
5. emergentmind.com (n.d.). [*Agent-R1: RL Framework for LLM Agents*](https://www.emergentmind.com/topics/agent-r1). emergentmind.com (reference).
6. Ong, I., Almahairi, A., Wu, V., Chiang, W., Wu, T., Gonzalez, J. E., Kadous, M. W., Stoica, I. (2024). *RouteLLM: Learning to Route LLMs with Preference Data*. arXiv preprint 2406.18665. Cited at pages 1, 2, 3, 4, 5, 7, 8, 9.
7. Shinn, N., Cassano, F., Berman, E., Gopinath, A., Narasimhan, K., Yao, S. (2023). *Reflexion: Language Agents with Verbal Reinforcement Learning*. arXiv preprint 2303.11366.
8. Gao, H., Geng, J., Hua, W., Hu, M., Juan, X., Liu, H., Liu, S., Qiu, J., Qi, X., Wu, Y., et al. (2025). *A Survey of Self-Evolving Agents: What, When, How, and Where to Evolve on the Path to Artificial Super Intelligence*. arXiv preprint 2507.21046. Cited at page 15.
9. Khattab, O., Singhvi, A., Maheshwari, P., Zhang, Z., Santhanam, K., Vardhamanan, S., Haq, S., Sharma, A., Joshi, T. T., Moazam, H., et al. (2023). *DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines*. arXiv preprint 2310.03714. Cited at pages 2, 3, 4, 7, 8, 9, 10, 11, 30, 32.
10. Gao, L., Schulman, J., Hilton, J. (2022). *Scaling Laws for Reward Model Overoptimization*. arXiv preprint 2210.10760. Cited at pages 1, 2, 5, 6, 7, 9, 10.
