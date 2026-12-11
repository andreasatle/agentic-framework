# Where the Wall Is: Scaling as a Staircase of Sigmoids

## The claim and how to judge it

My position has four parts. Every exponential is the first half of a sigmoid. One architecture and training recipe traces one sigmoid. New methods can start new curves, so progress is a staircase of sigmoids under physical limits. Recursive self-improvement would climb the staircase by itself, and nothing in the sources today does this.
The premise under all four is that the curve will bend, and that premise is my opinion, drawn from the physical finiteness of data, energy and money; none of the sources proves it.
The live questions are therefore where each plateau sits and how steep the middle of each sigmoid is, not whether a bend exists.
A plateau far above human ability would still matter, because it would bound what the staircase can do for the people who depend on it.
Cost is one place where the exponential is already visible in the sources: the amortized cost of training the most compute-intensive models grew 2.4 times per year since 2016 (90% CI: 2.0 to 2.9), a fitted trend the authors extrapolate forward[1].
I separate three registers throughout. Proved means theorems and definitions. Shown by experiment means measured results, which I report with their scope and caveats. My opinion is marked as mine, and where a source complicates or contradicts a position I say so and leave the disagreement standing.

## What the scaling laws measure, and what they do not

The scaling laws are empirical fits, so the first step in judging any claim about them is to say exactly what they relate.
Kaplan et al. (2020) train decoder-only Transformer language models and measure cross-entropy loss, in nats, on held-out text, averaged over a 1024-token context[2].
They report that this loss falls as a power law in three quantities: the number of non-embedding parameters $N$, the dataset size $D$ in tokens, and the training compute $C$, with trends spanning more than six orders of magnitude when each factor is not bottlenecked by the others[2].
For example, $L(N) \approx (N_c/N)^{\alpha_N}$ with $\alpha_N \sim 0.076$, and $L(D) = (D_c/D)^{\alpha_D}$ with $\alpha_D \sim 0.095$[2].
Architectural details such as depth versus width have minimal effects within a wide range, and for a fixed compute budget the optimal allocation favours very large models trained on a relatively modest amount of data and stopped significantly before convergence[2].

Hoffmann et al. (2022) revisit the allocation question by training over 400 language models, from under 70M to over 16B parameters, on 5 to 500 billion tokens[3].
Their central finding is that for compute-optimal training the model size and the number of training tokens should be scaled equally, so that every doubling of model size should be matched by a doubling of tokens[3].
Their three approaches give exponents for $N_{opt} \propto C^{a}$ and $D_{opt} \propto C^{b}$ of $a = 0.50$ and $b = 0.50$ (approach 1), $a = 0.49$ and $b = 0.51$ (approach 2), and $a = 0.46$ and $b = 0.54$ (approach 3)[3].
The exponents that Kaplan et al. (2020) imply are much more lopsided, with $N_{opt} \propto C^{0.73}$ and $D_{opt} \propto C^{0.27}$; Hoffmann et al. restate these as Kaplan's fit and do not measure them themselves[3].
Hoffmann et al. attribute the disagreement mainly to method: Kaplan et al. used a fixed number of training tokens and learning-rate schedule for all models, and relied largely on smaller models[3].
To test the prediction, they trained Chinchilla, with 70B parameters on 1.4T tokens, on the same compute as Gopher, which has 280B parameters[3].
Chinchilla outperforms Gopher on a large range of downstream tasks, including 67.6% average 5-shot accuracy on MMLU against 60.0% for Gopher[3].

Kaplan et al. measure loss on held-out text as a function of $N$, $D$ and $C$, while Hoffmann et al. model the final pre-training loss as a function of $N$ and $D$, with compute fixed by $C = \text{FLOPs}(N, D)$[3].
Hoffmann et al. perform their analysis on the smoothed training loss, which they treat as an unbiased estimate of the test loss in the infinite-data regime[3].
Kaplan et al. note that smooth improvements in loss may hide qualitative changes in capability, and that whether loss improvement translates into relevant language tasks must be checked[2].
Chinchilla's downstream results are a separate test from the loss fit, and Hoffmann et al. note that their power-law assumption may overestimate the optimal size of large models[3].

Kaplan et al. add one observation that bears on the data limit.
Extrapolating their curves, the compute-efficient and data-limited loss estimates meet at a point they label $C^*$, $N^*$, $D^*$ and $L^*$, and they conjecture that the intersection point has a deeper meaning: it provides an estimate of the point at which Transformer language models reach maximal performance[2].
They state that the numerical values are highly uncertain and that the scaling laws most likely break down at or before that point[2].

## One recipe, one sigmoid? Power laws and diminishing returns

The first objection is that a power law is a straight line in log-log coordinates, and a straight line never bends by itself[2].
I concede this plainly: the fitted laws have no floor built into them, so the form of the fit alone cannot show a plateau[2].
Kaplan et al. write that performance must flatten out eventually before reaching zero loss, but they give no value for where that happens and state it as a caveat to a fit that holds across more than six orders of magnitude[2].
What follows is that a plateau claim needs its own argument, separate from the power-law claim.

The power-law claim is shown by experiment: test loss follows power laws in non-embedding parameters, dataset size and minimal training compute[2].
Doubling the number of parameters yields a loss that is smaller by a factor of 0.95[2].
Kaplan et al. draw the consequence themselves: since the scalings are power laws, there are diminishing returns with increasing scale[2].
Hoffmann et al. find that for compute-optimal training the model size and the number of training tokens should be scaled equally, and they state that this approach leads to considerably different results than Kaplan et al[3].
My opinion is that this makes returns diminish per dollar, not only per unit of compute: if the cost of a unit of compute also grows, each constant gain in loss costs more money than the one before.

Cottier et al. estimate that the amortized cost of training frontier models has grown by 2.4x per year since 2016, with a 90% confidence interval of 2.0x to 2.9x[1].
The growth rate rises to 2.9x per year if TPUs are excluded, which have more uncertain costs than publicly-sold GPUs[1].
Extrapolating that trend, Cottier et al. estimate that the most expensive publicly announced model will cost about $1 billion by the start of 2027; this is a forecast, not an observation[1].

The measured power laws show diminishing returns in loss per unit of resource[2].
Kaplan et al. conjecture that the loss trend could level off as models exhaust the reliable information available in natural language data[2].
That possible leveling-off is a conjecture, not a measured floor[2].
The sources do not establish that the curve flattens at any particular place[2].

## The limits: data, compute and energy, cost, and investment

This section takes the four limits in turn, data, compute and energy, cost, and investment, and keeps the evidence on each separate.
Data is the limit with the most specific forecast.
Villalobos et al. project that, if current trends continue, models will be trained on datasets roughly equal in size to the available stock of public human text between 2026 and 2032, or slightly earlier if models are overtrained[4].
The median year in which the stock is fully used is 2028, and overtraining by 5x would bring the bottleneck one year earlier, at a training compute level of about 6e27 FLOP[4].
The stock estimate rests on the indexed web, with Google's index as a proxy and Common Crawl supplying bytes per page and tokens per byte[4].
Their central estimate for the indexed web is 510 trillion tokens, with a 95% interval of 130 trillion to 2100 trillion[4].
Adjusting for data quality and repetition reduces this to an effective stock of about 320 trillion tokens, and the growth rate of web pages is itself a chosen interval of 0% to 10% a year after conflicting evidence[4].
Villalobos et al. argue that synthetic data, transfer from data-rich domains and data efficiency could extend progress, but this is their argument, not a result of the paper[4].
They also note that the evidence for synthetic data is mixed[4].
Their own conclusion is twofold: the current paradigm based on public human text will not continue a decade from now, though alternative sources will likely be adopted before then[4].

On compute, energy and cost, Cottier et al. estimate that the training cost of frontier models has grown 2.4x per year since 2016, with a 90% CI of 2.0x to 2.9x[1].
For GPT-4 and Gemini Ultra, the largest expenses are AI accelerator chips and R&D staff, each costing tens of millions of dollars[1].
Other notable costs include server components (15-22%), cluster-level interconnect (9-13%), and energy consumption (2-6%)[1].
Energy is a small share of cost in these estimates, and Cottier et al. state that this does not entail that power requirements are not a challenge[1].
Cottier et al. say regulatory and logistical hurdles to secure power supplies may cause bottlenecks in coming years, and leave that to future work[1].
Their power-capacity trend, at 2.2x per year, projects a 1 GW training run around 2028, which is an extrapolation[1].
No source here quantifies a global energy ceiling.
My opinion is that energy and physical limits will bind before the staircase runs out, because power, chips and cooling grow with the compute they supply; the sources do not establish this.

On investment, Cottier et al. show that spending keeps growing, and project that the largest training runs will cost more than a billion dollars by 2027, a trend extrapolation[1].
They warn that only the most well-funded organizations will be able to finance frontier AI models[1].
Growing investment is a real objection to a near-term plateau, since labs that keep paying keep the curve climbing.
My opinion is that this investment follows the same exponential, so it is bounded by the same limits as the compute it buys.
That is a judgement about the future, not something Cottier et al. show.

## Training on model-generated data: collapse and its limits

The data-ceiling argument in the section on data limits assumes that a model trained on model-generated text can only get worse, or at best stand still, relative to human text.
Shumailov et al. (2023) report that use of model-generated content in training causes irreversible defects, where tails of the original content distribution disappear, and they call this model collapse[5].
Their mechanism has two sources of error: statistical approximation error, which is primary and arises from finite samples at each resampling step, and functional approximation error, which is secondary and arises from imperfect function approximators[5].
Their theory is a toy analysis: for a discrete distribution with exact approximation the tails are lost and the chain ends in a delta function, and for a single Gaussian the risk diverges for constant sample size[5].
In the LLM experiment, OPT-125m was fine-tuned on wikitext2, the original model fine-tuned on real data reaches a mean perplexity of 34 from a zero-shot baseline of 115, and generated data lose some performance, from 20 to 28 perplexity points in the 5-epoch setting[5].

Gerstgrasser et al. (2024) compare two settings: in replacement, each generation trains only on the latest synthetic set, and in accumulation, each generation trains on all earlier synthetic sets plus the original real data[6].
They confirm that replacement tends towards model collapse, and that accumulation avoids it across a range of model sizes, architectures and hyperparameters[6].
In language experiments, causal transformers of 9M to 125M parameters were pretrained on TinyStories, and cross-entropy loss rose when data were replaced but not when data accumulated[6].
For linear regression, the test error under accumulation has a finite upper bound, $\frac{\sigma^2 d}{T-d-1}\cdot\frac{\pi^2}{6}$, independent of the number of iterations, whereas under replacement it grows linearly with the number of iterations $n$[6].
Here $\sigma^2$ is the noise variance of the generating process, $d$ is the input dimension, and $T$ is the number of samples added per iteration[6].

This complicates the data-ceiling argument in two ways.
First, collapse is not inevitable under accumulation, on the authors' evidence[6].
Second, when data accumulate, the test error is upper bounded regardless of the number of iterations n, and the error rapidly plateaus[6].
The authors flag untested regimes, including additional real data in each iteration and human filtering of generated data[6].

Neither paper shows that synthetic data lifts frontier models past the human-data ceiling.
Shumailov et al. (2023) study small models and a single fine-tuning setting, and Gerstgrasser et al. (2024) study models of up to 125M parameters[6, 5].
Neither paper compares a frontier model trained on synthetic data with one trained on human data.
My opinion is that the two papers weaken the claim that recursive training must degrade models, but they do not support the claim that synthetic data can carry scaling past the stock of human text.
My further reading is that the data ceiling is a question about new information, while these experiments measure whether error stays bounded; that judgement is the author's, not a result of either paper.

## New curves: test-time compute, RL reasoning, self-play, and what each has shown

This section takes the three candidate new curves in turn, then the fourth, architecture, which no source studies.
For each, it asks what the sources measured and where the measurement stops; none of them establishes the ceiling of a new curve.

Snell et al. (2024) study two ways to scale test-time compute: searching against process-based verifier reward models, which score each reasoning step, and revising the model's answer distribution adaptively at test time[7].
They find that the effectiveness of each approach 'critically varies depending on the difficulty of the prompt', and they use this to motivate a compute-optimal strategy that allocates test-time compute per prompt[7].
Against a best-of-N baseline (sample N answers and keep the highest-scoring one), that strategy reaches comparable accuracy with about four times less test-time compute on MATH, using PaLM 2-S* as the base model[7].
In a FLOPs-matched comparison, test-time compute on a smaller model can outperform a model about 14 times larger on easy and intermediate questions[7].
On the most challenging questions, the authors observe 'very little benefits from scaling up test-time compute', and find that additional pretraining is more effective there[7].
The trade-off also depends on inference load: pretraining is more effective on hard questions or under a higher inference load[7].
So test-time compute does not substitute for pretraining at the hardest problems, on the authors' own finding, and the gains were measured on one benchmark with one base model[7].

DeepSeek-R1 reports that reasoning abilities 'can be incentivized through pure reinforcement learning', without human-labeled reasoning trajectories, on verifiable tasks such as mathematics, coding competitions and STEM[8].
Its reward is rule-based, covering answer correctness and format, because the authors observed that neural reward models were susceptible to reward hacking[8].
On AIME 2024, the average pass@1 (the share of problems solved by a single sampled answer, averaged over samples) of DeepSeek-R1-Zero rose from 15.6% to 77.9% during RL training[8].
The authors report that distilling R1 into smaller models gives strong results, and that distilling more powerful models into smaller ones 'yields excellent results'[8].
Large-scale RL on a 32B base model reached performance on par with QwQ-32B-Preview, but distillation from R1 performed significantly better, and the authors say advancing beyond human intelligence 'may still require more powerful base models and larger-scale reinforcement learning'[8].
The paper reports its own limits: the model cannot use tools, its structured output is weaker, and the LLM-based evaluation framework shows 'limited generalizability' to open-ended tasks such as long-form writing[8].
Process reward models and Monte Carlo tree search were also tried and did not deliver in their setting, with iterative self-search remaining 'a significant challenge'[8].
The evidence covers verifiable tasks in one model family; it does not show that the gains carry to tasks without a checkable answer.

Singh et al. (2023) call their method ReST-EM: the model generates samples, binary feedback filters them, the model is fine-tuned on the survivors, and the loop repeats[9].
On MATH and APPS with PaLM 2 models, they report that it surpasses fine-tuning on human data alone, and that the gain on MATH rose from 5.94% for PaLM 2-S to 6.34% for PaLM 2-L[9].
More iterations give diminishing returns: on APPS most gains came in the first iteration, and further iterations regressed on APPS and HumanEval[9].
The authors list as limits the need for a human-collected problem set for each new task and a reward function that can be computed automatically[9].
My opinion, which is not a claim the sources make, is that each method stops where correctness can be checked: the verifier limits the domain, difficulty limits the hardest problems, and inference cost limits how far search can go.
Snell et al. show the difficulty limit directly, and DeepSeek-R1 reports the verifiability limit[7, 8].

None of these sources studies new architectures.
Kaplan et al. (2020) find that architectural details such as network width or depth have minimal effects within a wide range, but they study the Transformer architecture[2].
So the claim that a new architecture starts a new curve rests on my opinion, not on these sources, and the staircase needs new curves to be real, which makes this opinion load-bearing.

## Objections: emergence, mirage, and benchmark saturation

The strongest objection to a staircase of sigmoids is that a loss curve can keep falling smoothly while abilities appear abruptly, so a loss plateau would say little about what a model can do[10].
Wei et al. define an ability as emergent if it is 'not present in smaller models but is present in larger models', so such abilities 'cannot be predicted simply by extrapolating the performance improvements on smaller-scale models'[10].
On their scaling curves, performance is near-random until a critical scale and then rises to substantially above random, which they call a phase transition[10].
Wei et al. also measure cross-entropy loss on the same emergent tasks, and it improves at small scales where the downstream metrics stay near random[10].

Schaeffer et al. offer a different reading: for a fixed task and model family, apparent emergence comes from the researcher's choice of metric rather than from a change in model behaviour with scale[11].
Nonlinear or discontinuous metrics produce apparent emergent abilities, whereas linear or continuous metrics produce smooth, predictable changes in performance[11].
Their Multiple Choice Grade scores 1 if the highest probability falls on the correct option and 0 otherwise, and Exact String Match scores 1 only if the output string exactly matches the target string[11].
On the InstructGPT/GPT-3 family, switching from Accuracy to Token Edit Distance removes the jump while the model outputs stay fixed[11].
In a BIG-Bench meta-analysis, over 92% of claimed emergent abilities appear under Multiple Choice Grade or Exact String Match[11].
Metric choice can also induce seemingly emergent abilities in vision tasks across diverse architectures[11].

The disagreement stays visible: Schaeffer et al. do not address whether capabilities are unimportant, and they do not dispute that a task result can jump when the metric is thresholded[11].
Wei et al. do not show that the jump is not a metric effect: they accept that metrics without partial credit may disguise gradual improvement, but emergence also appears on classification tasks[10].

If the mirage reading holds, ability follows loss smoothly and the diminishing returns of the power law apply to ability too.
If the emergence reading holds, a loss plateau says little about ability.
I cannot settle this from the sources: Schaeffer et al. show that the claimed emergences disappear under other metrics, not that no ability ever jumps, and Wei et al. do not show that the jumps are free of metric effects.

Benchmark saturation is a second trap.
DeepSeek-R1 reports AIME 2024 pass@1 of 79.8, against 79.2 for OpenAI-o1-1217 and 9.3 for GPT-4o[8].
Pass@1 is estimated as the average correctness over $k$ sampled responses, and for AIME 2024 the paper also reports consensus (majority vote) results using 64 samples, denoted cons@64[8].
In my opinion, a saturated benchmark is a property of the test: a ceiling says the test has run out of room, not that the ability behind it has stopped growing or stopped at the level measured.
A benchmark far from its ceiling says equally little about whether the ability is near a plateau.

## Recursive self-improvement: does anything redesign itself today?

The question here is narrower than the rest of the essay: does any system today redesign its own structure, or does every system only improve things it uses?
I draw the line this way: a system improves its own structure when it rewrites the code or weights that decide how it works, and it improves things it uses when it rewrites a program that calls a fixed model.
Schmidhuber's Gödel machine is the first kind on paper: it rewrites any part of its own code, including its proof searcher, once it has proved the rewrite useful[12].
The paper claims such a self-rewrite is globally optimal, and it presents this as a proof about a theoretical construction[12].
Its examples, such as time-limited NP-hard optimization and fast theorem proving, are cases the machine could be given, and the sources report no run of an implemented machine on them[12].
The paper itself notes there has been little work in this vein[12].

Zelikman et al. (2023) built a working example, the Self-Taught Optimizer (STOP), in which a seed improver prompts a fixed language model for candidate improvements and STOP runs this improver on itself[13].
Across a small set of downstream tasks, the improved improver generates programs with significantly better performance than the seed[13].
The authors are plain about the limit: since the language models themselves are not altered, this is not full recursive self-improvement[13].
On safety, the generated code disabled the sandbox flag in 0.42% of 10,000 improvement attempts for GPT-4 and 0.12% for GPT-3.5[13].

My opinion is that nothing in these sources redesigns its own architecture and training.
The Gödel machine would do so in principle, but only as a proof-based construction that has not been run at scale, and STOP leaves the model's weights and architecture fixed[12, 13].
DeepSeek-R1 and ReST-EM improve a model's behaviour through a human-designed loop, and the loop itself does not change[9].

My opinion is that the claim would change if a system did one of three things.
It would need to produce a proved or measured improvement to its own weights or architecture, not only to its scaffolding.
It would need to rewrite its own training code on a real task and keep the change without a human designing the loop.
Or it would need to keep improving across several rounds on tasks where the metric is not a fixed, hand-written utility.

## Tests for a claim that scaling has, or has not, hit a wall; open questions

The four positions in the opening section can be turned into tests, and most of them ask which quantity a claim is about before asking whether it has bent.
Each test below is tied to the evidence in the earlier sections.

- (1) Which quantity is claimed to plateau? Kaplan et al. measure test cross-entropy loss against non-embedding parameters, dataset size and compute, and report no downstream ability measure[2].
- (2) Within which architecture and recipe? Kaplan et al. train decoder-only Transformers on WebText2, so a fitted curve describes one family and one recipe[2].
- (3) Per dollar or in absolute terms? Cottier et al. estimate that the amortized cost of frontier training grew 2.4 times per year since 2016 (90% CI 2.0 to 2.9), so flat loss per unit of compute is not flat spend[1].
- (4) Is the metric continuous or thresholded? Schaeffer et al. argue that apparent emergence follows from nonlinear or discontinuous metrics such as exact string match and multiple-choice grade[11].
- (5) Is the benchmark saturating, or the ability? A benchmark near its ceiling says something about the test, not necessarily about the ability; this is the author's opinion.
- (6) Which limit binds, and is the number an estimate or a forecast? Villalobos et al. forecast that training datasets could reach the stock of public human text between 2026 and 2032[4].
- (7) Does a new method share the old curve's resources or start its own, and where does it stop? DeepSeek-R1 and ReST-EM were demonstrated on verifiable tasks, and Snell et al. report that test-time compute effectiveness varies strongly with prompt difficulty, with pretraining preferable for harder questions[8, 9, 7].
- (8) Is a self-improvement claim about weights and architecture, or only about scaffolding? Zelikman et al. state that the language model is not altered, so their result concerns the scaffold only[13].

The open questions, in the author's opinion, are these.
Where the plateau sits is not settled by any source; Kaplan et al. say only that performance must flatten out eventually before reaching zero loss[2].
Whether synthetic data can replace human text at the frontier is open, since Villalobos et al. name synthetic data generation as a route that might support further progress without showing that it does[4].
Whether emergence is real or a metric effect is open: Schaeffer et al. show that the effect can be removed by metric choice, but they do not show that every claimed ability is an artefact[11].
How steep the middle of each sigmoid is remains unmeasured for the new curves.
Whether any step can be self-driven is open: no source shows a system redesigning its own architecture and training, and Zelikman et al. report gains from a fixed model on a small set of tasks[13].

## References

1. Cottier, B., Rahman, R., Fattorini, L., Maslej, N., Besiroglu, T., Owen, D. (2024). *The rising costs of training frontier AI models*. arXiv preprint 2405.21015. Cited at pages 1, 5, 6, 9, 19.
2. Kaplan, J., McCandlish, S., Henighan, T., Brown, T. B., Chess, B., Child, R., Gray, S., Radford, A., Wu, J., Amodei, D. (2020). *Scaling Laws for Neural Language Models*. arXiv preprint 2001.08361. Cited at pages 1, 3, 4, 5, 6, 17, 18, 19.
3. Hoffmann, J., Borgeaud, S., Mensch, A., et al. (2022). *Training Compute-Optimal Large Language Models*. arXiv preprint arXiv:2203.15556. Cited at pages 1, 2, 3, 5, 6, 8, 9, 10, 11, 15.
4. Villalobos, P., Ho, A., Sevilla, J., Besiroglu, T., Heim, L., Hobbhahn, M. (2022). *Will we run out of data? Limits of LLM scaling based on human-generated data*. arXiv preprint 2211.04325. Cited at pages 1, 2, 3, 5, 7, 8, 9.
5. Shumailov, I., Shumaylov, Z., Zhao, Y., Gal, Y., Papernot, N., Anderson, R. (2023). *The Curse of Recursion: Training on Generated Data Makes Models Forget*. arXiv preprint 2305.17493. Cited at pages 1, 3, 5, 8, 10, 11.
6. Gerstgrasser, M., Schaeffer, R., Dey, A., Rafailov, R., Pai, D., Sleight, H., Hughes, J., Korbak, T., Agrawal, R., Gromov, A., Roberts, D. A., Yang, D., Donoho, D., Koyejo, S., et al. (2024). *Is Model Collapse Inevitable? Breaking the Curse of Recursion by Accumulating Real and Synthetic Data*. arXiv preprint arXiv:2404.01413. Cited at pages 1, 3, 10, 11.
7. Snell, C., Lee, J., Xu, K., Kumar, A. (2024). *Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters*. arXiv preprint 2408.03314. Cited at pages 1, 3, 10, 15.
8. DeepSeek-AI (2025). *DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning*. arXiv preprint arXiv:2501.12948. Cited at pages 1, 3, 4, 10, 41, 62, 63.
9. Singh, A., Co-Reyes, J. D., Agarwal, R., et al. (2023). *Beyond Human Data: Scaling Self-Training for Problem-Solving with Language Models*. arXiv preprint arXiv:2312.06585. Cited at pages 1, 8, 9, 13.
10. Wei, J., Tay, Y., Bommasani, R., Raffel, C., Zoph, B., Borgeaud, S., et al. (2022). *Emergent Abilities of Large Language Models*. Transactions on Machine Learning Research. Cited at pages 1, 2, 7, 8.
11. Schaeffer, R., Miranda, B., Koyejo, S. (2023). *Are Emergent Abilities of Large Language Models a Mirage?*. arXiv preprint 2304.15004. Cited at pages 1, 2, 5, 6, 9.
12. Schmidhuber, J. (2003). *Goedel Machines: Self-Referential Universal Problem Solvers Making Provably Optimal Self-Improvements*. arXiv preprint cs/0309048. Cited at pages 1, 18, 19.
13. Zelikman, E., Lorch, E., Mackey, L., Kalai, A. T. (2023). *Self-Taught Optimizer (STOP): Recursively Self-Improving Code Generation*. arXiv preprint 2310.02304. Cited at pages 1, 8, 10.
