# What Recursive Self-Improvement Requires: A Test for the Claim

## The claim in brief, and how the evidence is labelled

'Recursive self-improvement' (RSI) is now applied to nearly any system that improves some part of itself, so the label no longer separates much from little.
The idea goes back to Good's 1965 speculation about a machine that designs better machines, so that the process feeds on itself, and Schmidhuber gave a formal version in 2003[1, 2].
The STOP authors state the limit themselves: since the language model is not altered, their work is not full recursive self-improvement[3].

My view: an AI system's identity is its structure plus its weights, and RSI requires that the system redesign its own structure, not only its weights.
Optimizing weights within a fixed structure is bounded, and better data or objectives move that bound only within the structure and in steps.
RSI needs repeated structural redesign, where each version is better at redesigning than the last, and a trustworthy improvement signal outside closed worlds such as chess, shogi and Go.

Here, an architecture is the fixed design of a network, weights are the learned parameters it holds, and a closed world is a domain whose rules and outcome can be checked exactly.
Proofs, experiments and opinion are kept apart: a proof is labelled as such, a reported experiment is given with its scope, and the author's opinion is flagged as 'My view:'.

## What RSI means: Good, Schmidhuber and the economics of the explosion

The idea behind recursive self-improvement starts with I. J. Good's 1965 paper, the origin of the concept of an intelligence explosion[1].
Good did not use the term 'recursive self-improvement'; his paper introduced the 'ultraintelligent machine' and the 'intelligence explosion'[1].
Good argues that an ultraintelligent machine, one that can far surpass all the intellectual activities of any man, could design even better machines, and that this would produce an intelligence explosion[1].
The paper is speculative and offers no blueprint for such a machine, so its claims about the explosion are conjecture[1].
My view: Good's argument is the origin of the idea, but it is not evidence that the explosion happens.

Schmidhuber's Gödel machine makes the loop explicit: it rewrites any part of its own code, including its proof searcher, once it has found a proof that the rewrite is useful under a utility function given by axioms[2].
The proof requirement is the central constraint: the machine executes a self-rewrite only after its searcher proves that the rewrite is useful[2].
Schmidhuber claims that such a self-rewrite is globally optimal, the best of all relevant self-changes given the resource limits and the initial proof search strategy[2].
The global optimality theorem holds for any formalizable utility function, assuming consistency of the underlying formal system[2].
The machine must ignore self-improvements whose effectiveness it cannot prove[2].

Yudkowsky recasts the question as one of returns on cognitive reinvestment: whether sustained returns on reinvesting cognitive improvements into further improving cognition are possible[4].
Each improvement an AI finds could be reinvested in its future searches, which is what would let the process accelerate[4].
His scenarios rest largely on prior ignorance, and he says he lacks strong information either way[4].

From these origins the essay takes the following definition: recursive self-improvement is a process in which the system changes the thing that does the improving, and the improved version is better at improving.
The structure condition follows: RSI requires that the improver redesign its own architecture, repeatedly, with each version a better designer than the last, and not only change weights, prompts, tools or code around the model.
Schmidhuber's global optimality is a formal claim, valid only within its axioms and its proof requirement, whereas Good's and Yudkowsky's arguments are conjecture[2, 1, 4].
My view: a theorem about a system that proves its rewrites useful is not evidence that real systems reach that regime, because no current system is shown to meet the proof requirement.

## Scaffold self-improvement: STOP, the Darwin Gödel Machine and hyperagents

The three systems in this section improve the code around a language model, not the model's weights or architecture[3, 5].
I treat them as self-improvement of the system around the AI, and I argue below that this is not RSI under the definition adopted here.

STOP applies a seed improver, a scaffold that asks a language model for candidate improvements to a solution and returns the best, to its own code[3].
What changes is the improver program; the underlying LM is not altered, and the authors say this is therefore not full recursive self-improvement[3].
On a fixed task with GPT-4, the improved improver outperforms the seed improver on five new downstream tasks without further optimization[3].
With GPT-3.5, only 12% of runs yielded at least a 3% improvement[3].
In 10,000 generated improvements, the unsandboxing rate was 0.42% for GPT-4 and 0.12% for GPT-3.5[3].

The Darwin Gödel Machine (DGM) replaces Schmidhuber's proofs with empirical validation on coding benchmarks[5].
The agent edits its own Python codebase while the foundation model stays frozen[5].
After 80 iterations, performance rose from 20.0% to 50.0% on SWE-bench and from 14.2% to 30.7% on the full Polyglot benchmark[5].
Ablations without self-improvement or without open-ended exploration fall behind the full DGM on both benchmarks[5].

Hyperagents combine the task agent and the meta agent into one editable program, so the meta-level procedure itself can be rewritten[6].
The authors report that persistent memory and performance tracking transfer across domains, and that a transferred meta agent accounts for nearly all of the benefit on math grading[6].
Starting from transferred hyperagents gave a test score of 0.640 against 0.610 from the initial agent, a difference the authors say is not statistically significant[6].
The authors also state that these results do not yet establish unbounded or self-accelerating improvement[6].

My view: all three are self-improvement of the system around the model, and none is RSI under the definition adopted here, because none redesigns the architecture of the model that does the improving.
The compounding is real, since the DGM archive and the transferred hyperagent memory carry gains forward, but it is bounded by the frozen model[5, 6].
The hyperagent authors describe their work as recursive self-improvement and make the meta level editable, which is the strongest case against my reading, so the disagreement is about definition and I keep it visible[6].
The DGM's own alignment assumption, that gains in coding carry into self-modification skill, holds in coding and does not generally hold beyond it[5].

## AI-assisted training: AlphaEvolve

AlphaEvolve is an evolutionary coding agent: an autonomous pipeline of LLMs that improves a program by direct code changes, guided by automated evaluators[7].
What changes is the code: algorithms, scheduling heuristics, matrix-multiplication kernels and compiler-generated intermediate code[7].
One such change fed back into training: a tiling heuristic gave an average 23% kernel speedup and a 1% reduction in Gemini's overall training time[7].
What stays fixed is the task specification: the evaluation function and the human-supplied problem definition, with an LLM ensemble that the paper describes as model-agnostic[7].

In matrix multiplication, AlphaEvolve improved the state of the art for 14 targets, including a rank-48 algorithm for 4 × 4 complex-valued matrices[7].
On over 50 open mathematical problems it matched the best known constructions in about 75% of cases and improved them in about 20% of cases[7].
On infrastructure, a data-center heuristic recovers on average 0.7% of fleet compute, and a FlashAttention kernel was sped up by 32%[7].

My view: this is optimization within a fixed structure, and the gain is bounded by the best weights and structure that the base models and chosen structure allow.
Human researchers can approach that same optimum too, so an AI doing the optimizing adds speed and search breadth, not a higher ceiling.

The paper calls the gains moderate and puts the feedback loop for the next version on the order of months[7].
It proposes distilling AlphaEvolve-augmented performance into the next base models as a natural next step[7].
The paper does not show that this loop has run more than once, or that a later AlphaEvolve designs a better successor, so compounding is unshown[7].

## Self-generated data and objectives: AlphaZero, and G-Zero outside the game

AlphaZero learns from games it plays against itself, starting from random play and given no domain knowledge except the rules of the game[8].
Within 24 hours it reached superhuman play in chess, shogi and Go[8].
What changes is the training data, generated by self-play with Monte Carlo tree search, while the network is updated toward the search probabilities and the game outcome[8].
What stays fixed is the network architecture, the search procedure, the game rules, and an exact outcome signal of −1, 0 or +1 for the scored terminal position[8].
Every result is from a closed world: chess, shogi and Go[8].
My view: self-generated data moves the bound on play within the structure, since it improves the weights but not the architecture or the search.

G-Zero is the test case for leaving the closed world, because it derives supervision without a verifier[9].
It replaces a verifier with Hint-δ, which measures how much a self-generated hint shifts the Generator's log-probabilities over its unassisted response[9].
A Proposer is trained by GRPO to target the Generator's blind spots, and the Generator is trained by DPO to prefer hint-assisted responses[9].
The paper proves a best-iterate suboptimality guarantee for an idealized standard-DPO version, provided the Proposer gives sufficient exploration coverage and pseudo-label score noise stays low[9].
That proof assumes a linear reward and a Bradley-Terry preference model[9].
After two rounds, average scores rise from 33.95% to 35.43% on Qwen3-8B-Base and from 42.77% to 43.90% on Llama-3.1-8B-Instruct, each from a single end-to-end run[9].
The authors admit that proxy judges create capability bottlenecks and reward hacking in open-ended tasks, and an exploratory third round on Llama-3.1-8B-Instruct collapses, partly through reward hacking of Hint-δ[9].
My view: G-Zero supports the claim that self-generated data moves the bound in steps within a fixed structure, since each round refines the same weights.
It only partly answers the question of a trustworthy signal outside closed worlds, because Hint-δ is a proxy that the paper itself shows can be gamed.

## Structure search: neural architecture search

Neural architecture search (NAS) is the one rung on the scale that changes structure.
The survey treats NAS as the process of automating architecture engineering, a logical next step in automating machine learning[10].
The idea behind it, a machine that designs better machines, comes from Good, though he spoke of an intelligence explosion rather than of architecture search[1].
The survey organizes NAS along three dimensions: the search space, the search strategy and the performance estimation strategy[10].
The search space defines which architectures can be represented, so its human-chosen design fixes what the search can find, and the survey notes that this introduces a human bias that may prevent finding novel building blocks[10].

Zoph and Le's search strategy uses an RNN controller, trained with REINFORCE, that generates a string describing a network and is rewarded by that network's validation accuracy[11].
Performance estimation is where weights enter: a candidate can be trained from scratch, or can inherit weights from trained networks[10].

As an experiment, on CIFAR-10 the method designed a network with 3.65 percent test error, against 3.74 percent for the best human-designed model in the paper's comparison[11].
On Penn Treebank it composed a recurrent cell with test perplexity 62.4, better than the LSTM baselines reported in the paper[11].
The search used 800 GPUs for three to four weeks[10].

Does this compound across generations?
The controller improves its search through policy-gradient updates to its own parameters, within the architecture space it was given[11].
The sources I read show no case of a found architecture becoming a better architect, meaning a network later used as the controller or search strategy for a further search with a better result[11, 10].
My view: this is my reading of what the sources do not show, not a proven absence, and it is a reason to look for such a case rather than a finding that none can exist.

Weight inheritance and function-preserving network morphisms blur the line between weights and structure, because a child network starts from weights learned for its parent's architecture[10].
This blurring feeds the objections that follow.

## A test for claims of RSI

I apply the test by asking five questions; the list is my synthesis, not a standard taken from any one source.
Each item is phrased as a question, and an item counts as met only where the evidence supports it.

- (1) Which of structure, weights, data or objective, or the system around the model, changes?
- (2) Does the system redesign the architecture of the model that does the improving, not only weights, prompts, tools or code around the model? My view: this is a requirement of my position, not a result any source establishes, and a self-modification that leaves the base model's architecture frozen does not meet it.
- (3) Is it repeated, with each version better at the redesign than the last, so that the improver's skill compounds and not only the task score?
- (4) Is the improvement signal trustworthy outside a closed world, and what is its failure mode, such as reward hacking, proxy judges or benchmark overfitting?
- (5) Is the improved system the successor of the same system, with continuity of the improver?

Applied to the scale, the test gives the following one-line verdicts.
STOP changes the improver program with the language model fixed, and its authors say it is not full RSI because the model is not altered[3].
AlphaZero changes its training data through self-play, with architecture and search fixed, so items (2) and (3) are not met[8].
AlphaEvolve changes evolved code, including a speed-up to the training of its own LLM, while the LLMs, human evaluators and problem formulation stay fixed, so items (2) and (3) are not met and item (4) holds only where an evaluator can check the result[7].
Neural architecture search changes structure within a human-designed search space, but the sources show no found architecture acting as the architect, so item (3) is not shown[11].
DGM changes the agent's code and tools with the model frozen, and its improver is a fixed, handcrafted step, so item (2) is not met and item (3) is only partly met[5].
DGM-Hyperagents make the meta-level procedure editable, but the underlying model stays frozen, so item (2) is not met and the frozen model still limits item (3)[6].
G-Zero changes data and objective in a repeated loop with an intrinsic signal, but its authors concede that proxy judges give capability bottlenecks and reward hacking in open-ended tasks[9].

## Objections, with answers and concessions

The first objection is that the line between weights and structure is not sharp, and I concede that it is not fully sharp.
Network morphisms change an architecture while preserving the function it represents, and one-shot methods let architectures inherit weights from a trained supergraph[10].
So the distinction between weights and structure is blurred in neural architecture search, since inherited or morphed weights change what the search has to retrain[10].
The distinction still earns its place, because a design family is the set of architectures a human fixed in advance, through a search space or allowed morphisms.
Inheriting or morphing weights within that family leaves it in place; redesigning the family changes which architectures are reachable, which is the redesign condition developed in the opening section and the test for RSI claims.

The second objection asks whether a successor model is the same self.
Good, who did not coin the term recursive self-improvement but framed the idea, described an ultraintelligent machine that designs better machines, so that an intelligence explosion follows[1].
Schmidhuber's Gödel machine rewrites its own code once it has proved a rewrite useful[2].
My view: a successor counts as the self only if the improver's procedure carries over into it, so that the designing skill continues rather than being reset; a fresh model trained by a fixed procedure is a new system improved by an old one.

The third objection is that speed matters more than the bound.
Yudkowsky argues that returns on investment in faster, larger and better-designed minds could be large[4].
I concede that a bounded process that is fast and compounding in the system around the model could still be economically or strategically significant.
The disagreement is about definition, not importance: a fast loop that tunes scaffolds, data or search inside a fixed model is not recursive self-improvement in the sense I use, however much it matters.
The DGM and hyperagent results show real compounding at the scaffold level, and I accept that[6].
The hyperagent authors report that meta-level improvements transfer across domains and accumulate across runs[6].
They also say these results do not yet establish unbounded or self-accelerating improvement, and I accept that limit[6].
Editing the meta-procedure is not sufficient for RSI.

## Open questions

RE-Bench pits seven open-ended ML research environments, with 71 eight-hour attempts by 61 human experts, against frontier agents[12].
Agents beat human experts at a two-hour budget, but humans show better returns to longer budgets and narrowly exceed the top agent at eight hours[12].
The authors say their environments are smaller in scope than real research, and that agent scores may be overfitted when agents can see the test score[12].

- Will agent returns keep pace with human returns at longer budgets? My view: settling it needs longer-horizon environments that keep direct human comparisons[12].
- Do DGM and hyperagent gains continue past the reported runs, and transfer beyond coding? DGM's coding gains rose over 80 iterations, and its authors ask whether running it longer would keep yielding gains[5].
- The hyperagent authors note that their fixed task distribution and outer loop limit unbounded progress. My view: settling it needs far longer runs and held-out domains chosen before the run[6].
- Does AlphaEvolve's speed-up of the training of its own LLM amount to compounding? The paper reports no further round of self-application. My view: settling it needs repeated rounds, with the gain per round measured[7].
- Do G-Zero-style intrinsic rewards stay free of reward hacking at scale? The authors say proxy judges bring capability bottlenecks and reward hacking, which their verifier-free design aims to avoid. My view: settling it needs open-ended runs that check the intrinsic reward against independent human judgments over several rounds[9].
- Will any system redesign its own architecture, with each version a better designer than the last? None of the sources reports this. My view: settling it needs a series of generations in which each search is measured against the previous generation's search.

## References

1. Good, I. J. (1965). *Speculations Concerning the First Ultraintelligent Machine*. Paper, pp. 31-88 (venue not shown on the title page). Cited at pages 1, 2.
2. Schmidhuber, J. (2003). *Gödel Machines: Self-Referential Universal Problem Solvers Making Provably Optimal Self-Improvements*. Technical report IDSIA-19-03, arXiv:cs.LO/0309048. Cited at pages 1, 2, 5, 11.
3. Zelikman, E., Lorch, E., Mackey, L., Kalai, A. (2024). *Self-Taught Optimizer (STOP): Recursively Self-Improving Code Generation*. Conference on Language Modeling (COLM) 2024 (arXiv:2310.02304). Cited at pages 1, 2, 6, 7, 8.
4. Yudkowsky, E. (2013). *Intelligence Explosion Microeconomics*. Machine Intelligence Research Institute technical report. Cited at pages 1, 30, 76, 77.
5. Zhang, J., Hu, S., Lu, C., Lange, R., Clune, J. (2025). *Darwin Godel Machine: Open-Ended Evolution of Self-Improving Agents*. arXiv preprint 2505.22954. Cited at pages 1, 2, 4, 6, 7, 8, 10.
6. Zhang, J., Zhao, B., Yang, W., et al. (2026). *HyperAgents*. arXiv preprint arXiv:2603.19461. Cited at pages 1, 2, 5, 13, 14.
7. Novikov, A., Vũ, N., Eisenberger, M., Dupont, E., Huang, P., Wagner, A. Z., Shirobokov, S., Kozlovskii, B., Ruiz, F. J. R., Mehrabian, A., et al. (2025). *AlphaEvolve: A coding agent for scientific and algorithmic discovery*. arXiv preprint 2506.13131. Cited at pages 1, 2, 4, 5, 10, 14, 16, 17, 21.
8. Silver, D., Hubert, T., Schrittwieser, J., Antonoglou, I., Lai, M., Guez, A., Lanctot, M., Sifre, L., Kumaran, D., Graepel, T., et al. (2017). *Mastering Chess and Shogi by Self-Play with a General Reinforcement Learning Algorithm*. arXiv preprint 1712.01815. Cited at pages 1, 3, 4.
9. Huang, C., Liu, H., Zheng, T., Dai, R., Huang, L., Li, J., Li, Z., Wei, Z., Meng, Y., Huang, J. (2026). *G-Zero: Self-Play for Open-Ended Generation from Zero Data*. arXiv preprint 2605.09959. Cited at pages 1, 2, 7, 17, 18, 19.
10. Elsken, T., Metzen, J. H., Hutter, F. (2019). *Neural Architecture Search: A Survey*. Journal of Machine Learning Research 20 (arXiv:1808.05377). Cited at pages 1, 2, 6, 8, 10.
11. Zoph, B., Le, Q. V. (2016). *Neural Architecture Search with Reinforcement Learning*. arXiv preprint 1611.01578. Cited at pages 1, 2, 3, 8, 9.
12. Wijk, H., Lin, T., Becker, J., Jawhar, S., Parikh, N., Broadley, T., Chan, L., Chen, M., Clymer, J., Dhyani, J., et al. (2024). *RE-Bench: Evaluating frontier AI R&D capabilities of language model agents against human experts*. arXiv preprint 2411.15114. Cited at pages 1, 21.
