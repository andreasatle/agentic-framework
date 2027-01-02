# Open Language Models That Reason in Hidden States by Looping Blocks, and How to Fine-Tune Them

## What looping is, and what 'open' means here

A looped (recurrent-depth) model applies the same block of layers to a token's hidden state several times, so its effective depth, the number of layer applications per token, grows without adding parameters[1].
Such models are often described with a prelude that embeds the input, a recurrent core applied repeatedly, and a coda that produces the output[2].
Latent reasoning means the extra computation happens in hidden states rather than in generated tokens[1].
This document uses one inclusion test: a model is open when its weights can be downloaded and its license is stated.
Huginn-0125 has downloadable weights and is released under the Apache-2.0 license[2].
GLM-5.4 is open under this test, because its weights are published under a license of its own, the GLM-5.4 License[3].

![Left-to-right flow: input tokens, prelude, recurrent core with a loop arrow back to itself labelled 'same weights, applied several times', coda, output. A note says effective depth equals layer applications per token.](https://atle.dev/static/agentswarm/open-latent-models/prelude-core-coda.svg)
*Figure 1. The core block is applied repeatedly to the hidden state, so layer applications grow while stored parameters stay the same.*

## The open looped models trained from scratch, one by one

Huginn-0125, from the University of Maryland group (tomg-group-umd), is a 3.5B-parameter model trained on 800B tokens and released under Apache-2.0[2].
Its prelude, core and coda contain 2, 4 and 2 layers, and the core block is the part that repeats[4].
Training samples a random number of loop rounds per input from a log-normal Poisson distribution, and the initial latent state is random, which the authors say stabilizes the recurrence so that it converges to a steady state regardless of initialization (they call this path independence)[4].
Because the model was trained over a range of round counts, the number of rounds is chosen at inference with the num_steps argument, and benchmarks improve up to about 64 steps[2].
Its pretraining was done on the authors' own cluster, and the model card says the data and pretraining code are public[2].

Ouro 1.4B and 2.6B, from ByteDance Seed, repeat a weight-tied stack for 4 recurrent steps and were trained on 7.7T tokens[5].
A learned exit gate lets the model stop early: at each loop it outputs an exit probability, and the cumulative probability decides when to stop[5].
The gate is trained with an entropy-regularized objective, because without it the exit distribution tends to collapse onto the deepest loop[5].

Nanbeige4.2-3B, from the Nanbeige LLM Lab, has 3B non-embedding parameters and was pretrained from scratch on 28T tokens with a looped stack[6].
The number of rounds is fixed at two, and the authors report that two passes gave the best trade-off in their experiments[6].
After pretraining it received supervised fine-tuning followed by reinforcement learning stages[6].
Nanbeige4.3-3B is built on Nanbeige4.2-3B with 22 stored layers and 2 loops, is released under Apache-2.0, and was distilled from a 33B teacher[7].

Loopie-20B-A2B and Loopie-6B-A0.6B, from IQuest Research, are Mixture-of-Experts models with 20B and 6B total parameters and 2B and 0.6B active parameters[8].
Each Loopie model is trained with two loop steps[8].
The sources do not state whether Loopie's two rounds can be changed at inference.
Unlike Ouro and Huginn, Loopie repeats each layer in turn (layer-loop) rather than the whole stack, and the source describes this as better for scaling than whole-stack looping[8].
Its ablations compare it with a non-recurrent 30B-A3B reference at matched pre-training cost[8].

## Looped models made by converting a base model: GLM-5.4 and the other open conversions

GLM-5.4 is Z.ai's first flagship built on a Loop Transformer, announced on 23 November 2026[9, 10].
It is built from the GLM-5 base, which has 744B total parameters and about 40B active per token[11, 12].
Layers 27-54 of its 78 stored layers, after a 26-layer prelude and before a 24-layer coda, run twice, giving 106 layer passes per token[11].
The number of rounds is fixed at two[9].
Z.ai continued training from the GLM-5 base rather than training from scratch, because it says weight-shared models trained from scratch still lag unshared ones at equal pretraining compute[9].
Per-token gates set how much each round writes back, and the second round reuses the first round's sparse-attention indices and key-value cache while adding a sliding window of its own[9].
In a 30B model with the same architecture, the looped version gained with about 10% more training compute and 10-14% shorter average outputs[9].
These numbers come only from Z.ai, and no full-model benchmark table or independent evaluation appeared in the sources reviewed[11, 12].
Z.ai's blog said it planned to release the weights after safety hardening, with no date, so the model was not open under this document's definition when the blog was written[9].
Later coverage reports that the weights were released on Hugging Face and ModelScope under a custom GLM-5.4 License, and that providers of Model as a Service with combined revenue above 1 billion US dollars must pass a security review[3].
The model is about 754B parameters in the main MXFP8 repository, and the sources disagree on size, with 750B in most reports and 700B in one[3, 10].
The sources also disagree on context length, with 1M tokens in Z.ai's documentation and 200K in some media reports[10].
Looping saves weight memory but not compute, because each reuse is a full execution[11].
At this size the model does not fit a 24 GB machine.
Other conversions in this survey are the retrofit models described in the later section on adding a loop to an ordinary pretrained model.

![A bar of 78 stored layers split into prelude (26), looped core (28) with a 'run twice' loop arrow, and coda (24), above an execution bar of 26 + 28 + 28 + 24 = 106 layer passes.](https://atle.dev/static/agentswarm/open-latent-models/glm-layer-layout.svg)
*Figure 2. Stored layers versus layers actually executed: only the middle block is repeated, which saves weight memory but not compute.*

## Makers' numbers versus independent tests

Three kinds of evidence need to be kept apart: the makers' own benchmarks, third-party tests, and reviews that re-read reported results under a stated matching rule.
Ouro's maker claims its 1.4B and 2.6B models match models of up to 12B parameters[13].
Nanbeige4.2's maker claims it beats Qwen3.5-9B and Gemma4-12B on agentic benchmarks[13].
Loopie's maker claims frontier-level reasoning after post-training[8].
Z.ai's '2T-3T-level' claim for GLM-5.4 comes from its own announcement[10].
TechTimes reports that Z.ai's strongest evidence is a 30-billion-parameter ablation, not the full model[11].

For third-party evidence, HoneyHive reports an Artificial Analysis Intelligence Index score of 15 for Nanbeige4.3-3B, against a class median of 4[7].
A Hugging Face user obtained about 0.5 for Ouro-1.4B and 0.6 for Ouro-2.6B on 50 GSM8K examples, using three-shot prompts and float32 precision[14].
A reply warned that 50 examples introduce high variance, and said that on the full dataset it reproduced the paper's results[14].
That test is small and uses a few-shot setup and reduced precision, so it is a caution rather than a refutation.
Huang's review sorts comparisons by what they hold equal, and finds the largest gains in comparisons that leave compute free[13].
Modest gains of about 1 to 3 benchmark points appear when parameters and per-token compute are both matched, all in mixture-of-experts backbones, while the evidence for dense models at matched compute is mostly negative[13].

![Three stacked rows: compute left free with the largest gains; parameters and per-token compute both matched with modest gains of about 1 to 3 benchmark points, all in mixture-of-experts backbones; dense models at matched compute with mostly negative evidence. A downward arrow beside them shows gains shrinking.](https://atle.dev/static/agentswarm/open-latent-models/matched-compute-ladder.svg)
*Figure 3. Reading down, the more a comparison holds equal, the smaller the gain from looping.*

No independent evaluation of GLM-5.4 appears in the sources, and TechTimes states that no benchmark scores for the full-scale model have been published[11].
The sources contain little independent testing of Loopie and Huginn.

## What runs on one 24 GB machine, and what software supports it

Weight memory is a derived estimate, not a measurement: stored parameters times bytes per parameter, before runtime overhead.
The published Ouro-2.6B GGUF files are 5.3 GB at F16, 2.8 GB at Q8_0 and 1.65 GB at Q4_K_M, and the page recommends Q8_0, saying it was lossless within noise on the 1.4B model[15].
Huginn-0125 is listed at 3.5B parameters, but its card gives the materialized parameter count as num_steps times 1.5B plus 2B, so the count depends on the rounds used[2].
Looping raises compute per token, but it does not raise weight memory; the Huginn card says the model stores its own KV-cache implementation per recurrent call unless cache sharing is used, and that cache sharing reduces cache memory by letting later iterations overwrite earlier caches[2].
Nanbeige4.2-3B has 3B non-embedding parameters and 4B total, and its community GGUF files run from 1.76 GB at Q2_K to 4.43 GB at Q8_0 and 8.34 GB at F16, with Q4_K_M at 2.57 GB recommended by that page[16].
Nanbeige4.3-3B has about 3.88B total parameters, and its community GGUF files run from 2.57 GB at Q4_K_M and 2.99 GB at Q5_K_M to 6.30 GB at Q8_K_XL and 8.34 GB at F16[17].
Loopie-20B-A2B stores about 20B parameters, so its F16 weights alone would take about 40 GB (derived), more than a 24 GB machine holds; quantization or offloading is therefore needed, which is our reasoning and not a tested result[8].
GLM-5.4 is far too large for a 24 GB machine, and no source reports a run on a machine of that size.

![Bar chart of F16 weight size (GB). Ouro-2.6B: 5.3 GB; Nanbeige4.2-3B: 8.34 GB; Nanbeige4.3-3B: 8.34 GB; Loopie-20B-A2B (derived estimate): 40 GB.](https://atle.dev/static/agentswarm/open-latent-models/weight-memory-vs-24gb.svg)
*Figure 4. F16 weights of the three small looped models are 5.3 to 8.34 GB, well under the 24 GB a machine holds, while Loopie-20B-A2B's would take about 40 GB. The Loopie figure is a derived estimate (about 20B parameters at F16), not a measurement.*

Hugging Face transformers loads Huginn and Ouro with trust_remote_code=True, and Huginn takes a num_steps argument that sets the rounds at inference[2, 14].
The Ouro model page lists vLLM and SGLang as serving options[14].
Nanbeige4.3-3B is loaded with Transformers using trust_remote_code=True, and its card lists SGLang and vLLM serving commands and a GGUF build for local runtimes[18].
The tinyopsec community GGUF page for Nanbeige4.2-3B says stock upstream llama.cpp does not support the nanbeige architecture at the time of publication, and that LM Studio needs the Nanbeige fork of llama.cpp[16].
Llama.cpp runs the Ouro GGUF files only through a patched build, because the ouro architecture was not yet upstream; stock llama.cpp, Ollama and LM Studio could not load them at the time[15].
The patched build was checked on the 1.4B model, and the 2.6B GGUF was not benchmarked end to end[15].
Loopie's release lists megatron-lm, transformers and vLLM code, and Huginn's pretraining code is published separately[8, 2].
No source reports a fine-tuning run or training memory for these models on a 24 GB machine, so that is unknown here.

## What changes when you fine-tune looped blocks

A looped model embeds the input into $h_0$ and applies a transformer block $F$ with shared parameters $W$ for $K$ loops, so that $h_t = F(h_{t-1}; W)$ for $t = 1, \ldots, K$[19].
LoRA writes the update for one frozen matrix as $\Delta = \alpha_r BA$, where $A \in \mathbb{R}^{r \times d_{in}}$, $B \in \mathbb{R}^{d_{out} \times r}$, and $r$ is the rank[19].
Adapting the loop gives the recursion $h_t = F(h_{t-1}; W + \Delta)$, so the same $\Delta$ acts on a different hidden state at each loop[19].
Training separate factors at each loop is an alternative that multiplies the adapter parameter count by $K$ at a fixed rank[19].
The survey describes per-loop or per-step adapters as a way to relax strict weight sharing, and reports that shared weights and per-step LoRA adapters perform within two points of each other in one conversion study[1].

![A chain h0 to hK through loop boxes F(·; W + Δ), all fed by one shared LoRA update Δ. Dashed backward arrows run from the loss ℒ, and each loop contributes one term to the sum that gives ∂ℒ/∂Δ.](https://atle.dev/static/agentswarm/open-latent-models/shared-adapter-loops.svg)
*Figure 5. The same $\Delta$ feeds every loop, so the loss gradient for $\Delta$ is a sum of one term per loop.*

Because $\Delta$ enters every loop, the gradient of the loss $\mathcal{L}$ with respect to the shared update is a sum of one term per loop, by the chain rule through the recursion (derived here, not measured by any source).
$$ \frac{\partial \mathcal{L}}{\partial \Delta} = \sum_{t=1}^{K} \frac{\partial \mathcal{L}}{\partial h_K}\,\frac{\partial h_K}{\partial h_t}\,\frac{\partial F(h_{t-1}; W + \Delta)}{\partial \Delta} $$
Huginn backpropagates through only the last $k$ iterations, with $k = 8$ in its main experiments, so that maximum activation memory and backward compute do not depend on the sampled recurrence count[4].
This truncation is presented as a pretraining technique, and the sources do not show it used in fine-tuning.

Gradient checkpointing stores only some activations and recomputes the rest in the backward pass, trading extra compute for lower memory.
This is reasoning from how the models work, since no source measures checkpointing cost for looped fine-tuning.

Huginn samples its iteration count randomly for each input sequence during training, so that the model can function when recurrent iterations are scaled at test time[4].
The retrofitting study raised the mean recurrence gradually during training, which it reports is efficient in data and compute[20].

Standard LoRA has a late-loop bias: on Ouro-1.4B fine-tuned on GSM8K, the adapter applied at loop 1 alone cut loss by 12%, against 32% at loop 4[19].
Randomly omitting adapter applications alone does not improve task performance, because it lowers the expected update strength during training while inference applies the full update[19].
Loop Dropout draws, for each loop $t$, a keep flag $b_t \sim \mathrm{Bernoulli}(q)$, where $q = 1 - p$ is the survival probability[19].
Without rescaling, the loop uses $b_t \Delta$, so its expected update is $q\Delta$, smaller than the $\Delta$ used at inference[19].
Inverse-survival rescaling uses the gate $g_t = b_t/q$, so $E[g_t] = 1$ and the expected update equals the full $\Delta$ used at inference (derived here)[19].
On Ouro-1.4B, unscaled masking reached 84.71% on GSM8K against 87.57% for Loop Dropout over three seeds, in an ablation that uses the same shared adapter and inference procedure[19].
The main comparison in Table 1 reports 86.53% for Loop Dropout on GSM8K, with the learning rate tuned separately for each method[19].
The source does not state why that main-table figure differs from the 87.57% ablation figure.

![Three rows over loops 1 to 4. Inference applies Δ in every loop. Masking without rescaling drops some loops and has expected update qΔ, smaller than inference. Loop Dropout gates kept loops with g\_t = b\_t/q, so the expected update is Δ. GSM8K: 84.71% unscaled vs 87.57% Loop Dropout.](https://atle.dev/static/agentswarm/open-latent-models/loop-dropout-rescaling.svg)
*Figure 6. Compare the expected update in each row: plain masking gives $q\Delta$, rescaling gives the $\Delta$ used at inference.*

## Fine-tuning suggestions: what is tested and what is only reasoned

Little is published on fine-tuning looped models, and nearly all of it comes from one paper, Loop Dropout, whose results are the authors' own and have not been replicated in the sources[19].
Each suggestion below carries a status tag: shown by experiment (with the named model, data and benchmark), the authors' hypothesis, or reasoned only.

What to train: a shared LoRA adapter with Loop Dropout is shown by experiment.
The authors used rank 16 with $\alpha/r=2$ on the seven projections of the recurrent block, trained for one epoch on 100k GSM-type examples with the MetaMathQA pipeline, and evaluated zero-shot on GSM8K and MATH-500[19].
On Ouro-1.4B, with three training seeds and development-selected learning rates, GSM8K accuracy rose from 85.34% to 86.53% and MATH-500 from 38.87% to 47.53%, and both gains held in every seed[19].
Loop Dropout also improved mathematical accuracy on Ouro-2.6B, LoopUS-Qwen3-4B and LoopCoder-V2[19].
Across adapter ranks from 4 to 128, it improved mean accuracy on both mathematical benchmarks at every rank[19].
On Ouro-1.4B, Loop Dropout's gain over LoRA on MATH-500 was 8.67 points with a shared rank-16 adapter, against 6.20 and 6.53 points for independent rank-4 and rank-16 adapters, each compared with its own LoRA baseline[19].

Data: the sources used GSM8K and MetaMath-style math data, and a 100k-example draw from the Tülu 2 instruction mixture[19].
On Tülu 2, Loop Dropout raised the six-benchmark average on Ouro-1.4B from 60.98 to 61.51[19].
The sources contain no agentic or tool-use fine-tuning studies on these looped models, so nothing is claimed for those tasks.

Choosing the number of rounds: an adapter trained at four loops was evaluated at six and eight loops on GSM8K without further fine-tuning[19].
At eight loops Loop Dropout reached 75.6% against 70.8% for LoRA, and it had higher mean accuracy in all nine training-evaluation depth pairs[19].
Huginn and Ouro let you pick the number of rounds at test time[19].
Sweeping rounds on a held-out set to choose a depth is untested advice, reasoned only.

How to tell whether it helped: compare against the untuned model and against a plain LoRA at matched rounds, over multiple training seeds (the paper uses three), with learning rates chosen on a development set[19].
Compare at matched compute as well as matched parameters, since a looped model run at more rounds spends more compute; this point is reasoned from the compute-accounted review[13].
Fine-tuning Huginn, Nanbeige or Loopie with adapters has no published test in the sources, and restricting the adapter to particular blocks is also untested, so both are reasoned only.

## The alternative: adding a loop to an ordinary pretrained model

Retrofitting means taking a dense, already pretrained model, choosing a block of its layers to loop, and adding a recurrence[20].
The main design choice is what is trained: a small addition such as an adapter or a single scalar, or all of the weights.
McLeish et al. converted TinyLlama-1.1B by dropping layers 4 to 9 and continuing to train the converted model's weights, with no distillation and no auxiliary adapter[20].
Retrofitting can also keep the weights frozen and add no training at all.
Azizi et al. call training-free looping the cheapest experiment and the least reliable one[1].
Naive repetition of a frozen model's layers degrades performance almost universally, though damped sub-stepping gave non-negative results in 87% of model–benchmark cells[1].
Azizi et al. conclude that frozen models tolerate reuse that is shallow, local and damped, but that deeper recurrence requires training[1].
One frozen-base case trains only a small added part: a zero-initialized bridge with 20.6M trainable parameters inside the recurrent block of a frozen Dory 2.0-4B, which is already a looped model[21].
That project trained for one epoch on two T4 GPUs with a distillation loss, and on five held-out validation slices its average rose from 83.3% to 85.5%, with the largest gain on HellaSwag (+6.2 points) and the largest loss on ARC-Challenge (−0.7 points, not significant)[21].
The slices were also used to choose the checkpoint, come from a single seed, and are not the canonical test splits[21].
A related frozen-base test on Qwen4-35B-A3B trained only five small bridges of 12.8M parameters between passes, with all base weights frozen[22].
On LiveCodeBench, the three-pass model scored 66.7% against 65.0% for the stock model, a difference the author reports as not statistically significant (p = 0.71)[22].
A third adapter-only study on Qwen3.5 and Qwen3.6 trained a looped LoRA adapter with a gate between passes on concise reasoning traces, and found it shortened thinking but did not raise accuracy on Qwen4 or the other six models tested[23].
Its gate was about 1% open after training, and closing the gate brought the long reasoning back[23].
McLeish et al. report that a curriculum of recurrences that raises effective depth during training preserves performance and cuts cost[20].
On about 50 billion tokens of math data, the converted TinyLlama and OLMo models beat their non-recurrent parents on GSM8K and MATH at the same training FLOP budget[20].
Marchenko et al. convert Qwen3-1.7B-Base by running the full decoder recurrently for three steps, mixing the original token embedding into each step with one learned scalar $w=\sigma(a)$, where $a$ is the only parameter the injection adds[24].
The conversion cost under 1% of the source model's pretraining compute[24].
Against a dense baseline continued on the same curated instruction data, the looped model improved on nine of eleven benchmarks, with gains above two standard errors on GSM8K, MATH and MMLU-Pro[24].
Azizi et al. list other conversions, such as one that loops four middle layers chosen by an angular-distance criterion at the cost of a re-run of a 50B-token mid-training stage[1].
Z.ai converted its GLM-5 base into GLM-5.4, looping 28 layers twice, because it says looped models trained from scratch still lag unshared models at the same pretraining compute[9, 10].
These GLM-5.4 figures are Z.ai's own claims, and the sources give no independent test of them.
Z.ai released the GLM-5.4 weights on Hugging Face on December 23, 2026, under a custom license[3].
The McLeish and Marchenko results are the authors' own experiments, and none of these results is independently replicated in the sources.

## The main approaches side by side

Looping increases core compute without increasing stored weights[13].

| Design | Stored parameters | Compute/token | Training cost | Rounds | 24 GB fit | Evidence |
|---|---|---|---|---|---|---|
| Dense | Depth-dependent | One pass | Baseline | Fixed | Size-dependent | Controlled baselines[24] |
| Looped, from scratch | Shared core | Repeated core | Full pretraining | Fixed/chosen | Size-dependent | Maker experiments[13, 24, 1] |
| Retrofitted, trained | May remove layers | Repeated core | Continued training | Curriculum/chosen | Size-dependent | Maker experiments[20] |
| Frozen + trained adapter/gate | Base + additions | Extra pass | Small-part tuning | Two | Size-dependent | Controlled: model-dependent shortening[23] |
| Frozen, training-free | Unchanged | Extra passes | None | Configuration-selected | Size-dependent | Reported gains/declines[13, 1] |
| Shared-adapter tuning | Base + adapter | Repeated adapted core | Adapter optimization | Validate depth | Estimate separately | Experimental: Loop Dropout/Ouro[19] |

Parameter-matched gains spend extra compute; the review finds dense looping mostly worse when compute is matched[13].

## When an ordinary model is the better choice

Evidence: Huang’s review finds dense looping mostly worse at matched compute across three independent studies; one estimates that $r$ repetitions are worth about $r^{0.46}$ unique blocks, where $r$ is the loop count[13].
It also reports worse closed-book question answering at equal effective depth, despite better synthetic reasoning[13].
Inference: favor an ordinary model when factual recall or compute per token matters more than weight memory.

Tooling evidence: Ouro’s GGUF card requires patched llama.cpp; stock llama.cpp, Ollama and LM Studio could not load it[15].
Practical inference: prefer an ordinary model if that tooling requirement blocks deployment.

Hardware inference: GLM-5.4 is far too large to fit wholly within 24 GB.

## Summary and questions to check understanding

A looped model applies the same block of layers to a token's hidden state several times, so compute grows while stored parameters do not[19].
Open looped models with published weights include Huginn (3.5B parameters, 800B tokens) and Ouro (1.4B and 2.6B, 7.7T tokens)[13].
GLM-5.4 was converted from an existing base model, and its makers first said they would release weights only after safety hardening[9].
Its weights were later released on Hugging Face and ModelScope on 23 December 2026, under a custom GLM-5.4 License, at about 754 billion total parameters[3].
The main repository is a download of roughly 780 GB in MXFP8 format[25].
At that size it does not fit a 24 GB machine, which is our own arithmetic from the stored size, not a measured result.
The largest published gains come from comparisons that leave compute free, such as a two-loop 7B code model raising SWE-bench Verified from 43.0 to 64.4 in a single run with an undescribed agent scaffold[13].
When parameters and per-token compute are matched jointly, the three studies that do so report modest gains, and all three use mixture-of-experts backbones[13].
Loop Dropout was tested by its authors on Ouro models, with math gains that carried over to instruction tuning and code[19].

Check your understanding with these questions, which the sections above answer:

- Why does one shared adapter see the gradient from every round?
- Why does plain random dropping of adapter applications fail, and what fixes it?
- Why does GLM-5.4 qualify as open under the document's definition following its December 2026 release, and how does its custom license fit that definition?
- Which comparison regime produced the largest published gains?
- Which fine-tuning suggestion is reasoned only?

## References

1. Azizi, S., Potraghloo, E. B., Pedram, M. (2026). [*Looped Language Models: A Survey and Meta-Analysis of Recurrent-Depth Transformers*](https://doi.org/10.20944/preprints202610.1404.v1). Preprints.org. Cited at pages 1, 5, 13, 31.
2. huggingface.co (n.d.). [*tomg-group-umd/huginn-0125 · Hugging Face*](https://huggingface.co/tomg-group-umd/huginn-0125). huggingface.co (official).
3. Pandaily (n.d.). [*Zhipu AI Releases Open Weights for GLM-5.4, a 754B Loop Transformer Flagship*](https://pandaily.com/zhipu-ai-glm-5-4-open-weights-754b-loop-transformer). pandaily.com (press).
4. Geiping, J., McLeish, S., Jain, N., Kirchenbauer, J., Singh, S., Bartoldson, B. R., Kailkhura, B., Bhatele, A., Goldstein, T. (2025). *Scaling up Test-Time Compute with Latent Reasoning: A Recurrent Depth Approach*. arXiv preprint 2502.05171. Cited at pages 3, 4, 5.
5. Zhu, R., Wang, Z., Hua, K., Zhang, T., Li, Z., Que, H., Wei, B., Wen, Z., Yin, F., Xing, H., et al. (2025). *Scaling Latent Reasoning via Looped Language Models*. arXiv preprint 2510.25741. Cited at pages 1, 5, 6.
6. Nanbeige Lab, :, Yang, C., Huang, C., Lan, F., Chen, H., Zhou, H., Song, H., Cao, J., Zhu, J., et al. (2026). [*Nanbeige4.2-3B: Unlocking Agentic Capabilities in a Compact Model*](https://ar5iv.labs.arxiv.org/html/2607.22083). ar5iv.labs.arxiv.org (scholarly). Cited at pages 1, 3, 7.
7. HoneyHive (2026). [*Nanbeige4.3-3B*](https://www.honeyhive.ai/learn/nanbeige4-3). honeyhive.ai (commercial).
8. Gao, Z., Chen, Y., Xiao, Y., Yang, X., Tao, R., Zhou, J., Dai, B. (2026). *Loop the Loopies!*. arXiv preprint 2607.16051. Cited at pages 1, 3, 4, 5, 7.
9. z.ai (n.d.). [*Toward Generalized Coding with Our First Loop Transformer*](https://z.ai/blog/glm-5.4). z.ai (official).
10. developer.aliyun.com (n.d.). [*GLM-5.4 发布：首个 Loop Transformer 旗舰模型，750B 参数如何实现 2T-3T 级别的性能-阿里云开发者社区*](https://developer.aliyun.com/article/1791955). developer.aliyun.com (commercial).
11. Rutherford, M. (2026). [*Z.ai Unveils GLM-5.4 AI Model: Rerunning 28 Layers Saves Memory, Not Compute; China Law Applies*](https://www.techtimes.com/articles/331387/20261124/zai-unveils-glm-54-ai-model-rerunning-28-layers-saves-memory-not-compute-china-law-applies.htm). techtimes.com (press).
12. yorozuipsc.com (2026). [*Z.ai「GLM-5.4」と「ループ型を初採用」の検証レポート*](https://yorozuipsc.com/uploads/1/3/2/5/132566344/6eefda44829657ceb867.pdf). yorozuipsc.com (blog).
13. Huang, F. (2026). [*Matched or Not? A Compute-Accounted Review of Looped Language Models*](https://doi.org/10.5281/zenodo.23245560). Zenodo (CERN European Organization for Nuclear Research). Cited at pages 1, 3, 8, 12, 13, 16, 17.
14. huggingface.co (n.d.). [*ByteDance/Ouro-2.6B · Lower evaluation results*](https://huggingface.co/ByteDance/Ouro-2.6B/discussions/2). huggingface.co (institutional).
15. huggingface.co (n.d.). [*BrandeisPatrick/Ouro-2.6B-GGUF · Hugging Face*](https://huggingface.co/BrandeisPatrick/Ouro-2.6B-GGUF). huggingface.co (blog).
16. huggingface.co (n.d.). [*tinyopsec/Nanbeige4.2-3B-GGUF · Hugging Face*](https://huggingface.co/tinyopsec/Nanbeige4.2-3B-GGUF). huggingface.co (blog).
17. huggingface.co (n.d.). [*ngquocvinh/Nanbeige4.3-3B-GGUF · Hugging Face*](https://huggingface.co/ngquocvinh/Nanbeige4.3-3B-GGUF). huggingface.co (blog).
18. huggingface.co (n.d.). [*README.md · Nanbeige/Nanbeige4.3-3B at dd72cb2*](https://huggingface.co/Nanbeige/Nanbeige4.3-3B/blob/dd72cb2a91a316ff9fee553de352cd0009d957bd/README.md). huggingface.co (official).
19. Zhu, Z., Xu, H., Zhao, X., Liu, Y., Ren, Y., Sarkar, K., Xu, K., You, Y. (2026). [*Loop Dropout: Regularizing Shared Updates in Looped Language Models*](https://arxiv.org/html/2609.34218). arxiv.org (scholarly). Cited at pages 1, 2, 3, 4, 5, 6, 8, 9, 10, 25.
20. McLeish, S., Li, A., Kirchenbauer, J., Kalra, D. S., Bartoldson, B. R., Kailkhura, B., Schwarzschild, A., Geiping, J., Goldstein, T., Goldblum, M. (2026). [*Teaching Pretrained Language Models to Think Deeper with Retrofitted Recurrence*](https://doi.org/10.52202/087202-0262). Cited at pages 1, 2, 3, 4, 7, 8.
21. JangYeongSil69420 (n.d.). [*Zero-initialized trained bridges inside the recurrent block of a frozen Dory 2.0-4B: 20.6M adapter params, identical to the base model at init, +2.2 points average on five held-out validation slices after one epoch on 2x T4. Research code, checkpoint and eval harness.*](https://github.com/JangYeongSil69420/dora-deep-on-recurrence-adapters). github.com (blog).
22. Titus, J. (2026). [*Did Looping Qwen 4 Actually Work? What Held Up (and What Didn’t) When We Re-Tested Properly*](https://blog.tiltastech.com/projects/looped-qwen4-controlled-reanalysis). blog.tiltastech.com (blog).
23. Li, B. (2026). [*Can a small looped adapter make a model think less? Yes for Qwen 3.5/3.6, no for Qwen4 and others*](https://01.me/en/2026/12/looped-adapter-qwen-think-less). 01.me (blog).
24. Marchenko, A., Bezrukov, V., Kashurin, O., Fedorova, I., Bocharov, D., Shakhvalieva, Y., Tikhonova, M., Ternovskii, V. (2026). *Closing the Loop: Practical Training Recipes for Looped Language Models*. arXiv. Cited at pages 5, 6, 7, 8.
25. huggingface.co (n.d.). [*zai-org/GLM-5.4 · CMF files: GLM-5.4 in Rust on one 96 GB card, 20 tok/s on CUDA*](https://huggingface.co/zai-org/GLM-5.4/discussions/8). huggingface.co (guide).
