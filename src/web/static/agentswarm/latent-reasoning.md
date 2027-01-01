# Latent Reasoning: Letting a Language Model Think in Its Hidden States Instead of in Written Words

## Background: What a Reasoning Model Is, How It Is Trained, and Why Writing Out Steps Helps

A reasoning model is a language model trained to produce intermediate steps, called chain-of-thought (CoT), before its final answer[1].
Two training routes are in use.
The first is supervised training on human-annotated reasoning traces, which the DeepSeek-R1 authors say hinders scalability and introduces cognitive biases[2].
The second is reinforcement learning (RL) with verifiable rewards, where a program checks only the final answer, and behaviours such as self-reflection and verification appeared during training[2].
The authors report these behaviours as an empirical finding, not a guaranteed outcome.

Writing steps helps because each token gets a fixed amount of computation, and generated words are the only way information flows from later positions back to earlier layers, so a long chain can carry state forward through the text[1].
The authors argue that for sufficiently difficult tasks Transformers must use chain of thought as a working memory; this is their argument, not a proof for every task[1].

The costs are substantial.
Reasoning traces grow long: DeepSeek-R1-Zero generated hundreds to thousands of tokens per problem[2].
Many of these tokens maintain textual coherence rather than carrying reasoning, so each one costs computation without adding much reasoning[3].
A second cost is compounding errors: in a multi-step written chain, an early error propagates and can invalidate every downstream step that depends on it.

## The Core Idea: What Latent Reasoning Is and What Is Passed Between Steps

A chain-of-thought (CoT) model writes its reasoning as a sequence of word tokens before the final answer[3].
The authors argue that next-token prediction forces an LLM to generate its explicit reasoning in word tokens[3].
Latent reasoning keeps the intermediate state inside the network, in what the authors call an unrestricted latent space rather than a language space[3].

Latent methods differ in what they pass from step to step, and this section sorts them into three mechanisms: feeding a hidden state back as the next input, iterating a recurrent block on a latent state, and reasoning across the layers of one forward pass.
In Coconut (Chain of Continuous Thought), the last-layer hidden state, called a continuous thought, is fed back as the next input embedding without being mapped to a word[3].
In a recurrent block, the latent state $s_i$ is updated from the previous state $s_{i-1}$ and the embedded input $e$, and the block is repeated $r$ times, a number that can be chosen at test time[4].
Reasoning vertically means the computation runs across the layers of a fixed-depth model, with no words generated between steps[5].

![Two feedback loops. In the chain-of-thought loop the hidden state is sampled into a word token before becoming the next input embedding. In the Coconut loop the hidden state, called a continuous thought, goes directly back as the next input embedding.](https://atle.dev/static/agentswarm/latent-reasoning/written-versus-continuous-thought.svg)
*Figure 1. Top: a written step passes through a single sampled word. Bottom: Coconut skips that word and passes the full hidden state back as the next input.*

Sampling a word is an information bottleneck: it keeps one token and discards most of what the hidden state holds.
The authors argue that most word tokens serve only textual coherence, so a latent route can spend computation where reasoning needs it; this is their motivation, not a measured result[3].
A continuous vector can encode several candidate next steps at once, which the authors link to a breadth-first search over paths rather than an early commitment to one path[3].
Latent states are harder to read than words: the opacity of continuous thought vectors hinders their reliability and controllability, and their interpretability remains largely unverified[6].

## The Main Approaches and How Each Is Trained

Latent reasoning methods differ in what they feed back and where the extra computation happens.
This section groups them into three families and explains each by its mechanism, its training, and the limitation it addresses.
Family (a) feeds hidden states back into the same model as input embeddings, so a continuous thought takes the place of a written token.
Coconut (Chain of Continuous Thought) is the main example: at stage $k$ of the curriculum the first $k$ written steps are replaced by $k \times c$ continuous thoughts, where $c$ is the number of latent thoughts that replace one written step[3].
The loss is masked on questions and latent thoughts, so the objective does not force a latent thought to compress the removed step[3].
CODI (Continuous Chain-of-Thought via Self-Distillation) trains a teacher task on written steps and a student task that generates continuous thoughts, in one training step rather than a curriculum[7].
Its overall objective is $\mathcal{L} = \alpha \mathcal{L}_{\text{student}} + \beta \mathcal{L}_{\text{KD}} + \gamma \mathcal{L}_{\text{teacher}}$, where $\alpha$, $\beta$ and $\gamma$ are hyperparameters controlling the balance among the three objectives[7].
$\mathcal{L}_{\text{student}}$ is the cross-entropy loss of the student model predicting the answer tokens $y$ given the question $Q$ and the continuous thoughts $Z$[7].
$\mathcal{L}_{\text{teacher}}$ is the cross-entropy loss on the written steps $r=[c,y]$, with $c$ the reasoning tokens and $y$ the answer[7].
$\mathcal{L}_{\text{KD}}$ is an L1 distance between student and teacher hidden states at one token across all layers, with a stop-gradient on the teacher so that knowledge flows only from teacher to student[7].

Family (b) runs the same layers several times, with $k$ the number of layers in a block and $L$ the number of loops[8].
The authors argue that many reasoning problems need depth but not many parameters, and they prove that looped models can simulate $T$ chain-of-thought steps with $T$ loops[8].
The recurrent-depth model applies a core block $R$ repeatedly, each step being $s_i = R(e, s_{i-1})$, where $e$ is the embedded input and $s_i$ is the latent state after $i$ iterations[4].
Iteration counts are sampled randomly during training so that the model still works with more recurrences at test time[4].

Family (c) compresses written steps into fewer or hidden ones.
Implicit chain of thought by knowledge distillation trains an emulator to predict a teacher's hidden states from the input, so reasoning moves across layers instead of across words[5].
The emulator minimises $\sum_{l=1}^{L} \lVert z_l - \hat{z}_l \rVert_2^2$, where $z_l$ is the teacher's selected hidden state at layer $l$ and $\hat{z}_l$ is the emulator's prediction[5].
Token Assorted encodes chunks of written tokens into discrete latent tokens with a Vector-Quantised Variational Autoencoder (VQ-VAE), which maps each encoded vector to its nearest codebook entry, and fine-tunes the model on text with these latent tokens mixed in[9].
Because the vocabulary gains unseen latent tokens, the number of replaced text tokens is randomised per sample, which avoids a multi-stage curriculum[9].

Worked example: take a written chain of thought with four steps, $S_1$ to $S_4$, and one latent thought per step ($c=1$).
In stage 2 the model receives the question tokens, then two latent thoughts $h_1$ and $h_2$ in place of $S_1$ and $S_2$, then the written tokens of $S_3$, $S_4$ and the answer[3].
The latent thoughts $h_1$ and $h_2$ are not directly trained to match $S_1$ or $S_2$, because no loss touches them; they are shaped only by how well they help predict $S_3$, $S_4$ and the answer[3].

![Two rows of blocks. The top row shows a written chain: question, S1, S2, S3, S4, answer. The bottom row shows stage 2 of Coconut: question, two latent thoughts h1 and h2, then S3, S4 and answer. The question and latent thoughts are marked as having no loss; the later written tokens have loss.](https://atle.dev/static/agentswarm/latent-reasoning/coconut-stage-two-sequence.svg)
*Figure 2. Compare the two rows: h₁ and h₂ stand in for S₁ and S₂, and only the written tokens after them are trained directly.*

## Side-by-Side Comparison of the Approaches

The table compares the main approaches on the same attributes.

| Approach | Passed between steps | Extra compute from | Training and written-CoT data | Thinking varied at test time | What was shown | Main weakness |
|---|---|---|---|---|---|---|
| Coconut | Last hidden state, fed back as the next input embedding | Sequential forward passes, one per continuous thought | Multi-stage curriculum replacing written steps with latent ones; GPT-2 base model | Thought count padded to a constant length | GPT-2 on ProsQA, a synthetic logical dataset, where it beats written CoT | Multi-stage training; sequential passes resist parallelism[3] |
| Looped transformer | Latent state of a k-layer block, reused L times | Repeated computation: k layers looped L times approximates kL layers | Input-output pairs trained without chain-of-thought steps | Loop count L is a model setting | Synthetic tasks (addition, p-hop induction, i-GSM) and downstream reasoning tasks with a 1B-parameter language model, where the looped model was competitive with an iso-FLOP non-looped model on reasoning tasks but worse on perplexity and closed-book QA | Worse on perplexity and closed-book QA[8] |
| Recurrent depth | Latent state iterated by a recurrent block | Test-time recurrent iterations | Random iteration count on standard data; no written-CoT data | Yes, iterations raised at test time | 3.5B parameters trained on 800B tokens; benchmarks improve with more recurrence | Gains vary by task[4] |
| Implicit CoT (distillation) | Hidden states across layers; no words between steps | Layers within one forward pass | Teacher trained on written CoT; student distilled from it | Not studied | GPT-2 Small and Medium on multi-digit multiplication and GSM8K-Aug; 22% on GSM8K-Aug | Lags explicit CoT by a large margin[5] |
| CODI (self-distillation) | Last hidden state fed back; one token's activations aligned to the teacher | Six continuous thoughts | Single-stage joint training with a written-CoT teacher | Not studied; thought count fixed in training | GPT-2 and LLaMA 1B on GSM8K; GPT-2 reaches 99% of CoT accuracy | Depends on a written-CoT teacher[7] |
| Token Assorted (hybrid) | Discrete latent tokens mixed with text tokens | Shorter text reasoning traces | Fine-tuning on mixed traces; VQ-VAE trained separately | Not studied | Llama 1B to 8B on math; +4.1 points on GSM8K for the 3B model | Modest gains; still relies on written traces[9] |

Proven: the looped model can simulate T steps of chain-of-thought with T loops, a theoretical result the authors prove[8].
Measured only: the gains in the table come from experiments on the listed models and tasks, not from proofs.

## Benefits: Speed, Cost, Memory, and Whether a Hidden State Can Carry More Than a Word

The sources report one clear gain from latent reasoning, which is fewer generated tokens.
Coconut reaches higher accuracy than CoT on ProntoQA and ProsQA while generating fewer tokens[3].
The Coconut paper describes this as a better trade-off between accuracy and efficiency[3].
On GSM8K, Coconut does not surpass CoT in accuracy, so its gain there is in efficiency rather than accuracy[3].
Clock time was roughly proportional to the number of newly generated tokens; on ProntoQA, CoT took 0.85 seconds per question against 0.11 seconds for Coconut, measured on one A100 GPU at batch size 1[3].
For implicit CoT, the reported throughput on 5 × 5 multiplication with GPT-2 Medium is 73% of the no-CoT model's, against 14% for explicit CoT[5].
No source reviewed here measures memory or key-value cache use for these methods, so any memory benefit is not measured here.
Recurrent depth adds compute without adding parameters or context length, because the same block is iterated at test time[4].
Fewer tokens does not always mean less compute, because a looped block repeats the same layers many times[4].
Hao et al. argue that a continuous thought can encode multiple alternative next steps at once, which lets the model run breadth-first search over a graph instead of committing early to one path as CoT does[3].
Their probing on ProsQA, a logical reasoning dataset built on graph search, found that the first latent thought gave noticeable probability to several candidate nodes at once, and the second narrowed these gaps[3].
This superposition account is the authors' argument, not a proof.
The probing result comes from one synthetic task, so it does not show that latent thoughts search in general.

## Drawbacks: Harder to Train, Check and Debug, and Less Safe to Oversee

Training latent reasoning is harder than training written chain-of-thought, and the sources name several reasons.
The implicit chain-of-thought method of Deng et al. depends on a teacher that reasons in written steps, and its authors say it still relies heavily on that teacher's thought process as a starting point[5].
Coconut uses a curriculum that gradually swaps written steps for latent ones, which makes the recipe multi-stage[3].
In CODI, gradients reach the early latent tokens only from the end of the sequence, six or more steps away, which the authors suggest may cause optimisation problems on longer chains[7].

Continuous thoughts are opaque, because the intermediate steps are never written as tokens a reader can see.
Chang et al. report that latent vectors decode to readable intermediate content[6].
CODI decodes one-step intermediate results correctly 97.1% of the time, but accuracy falls to 75.0% for three steps, and its probe decodes only the first token of multi-token numbers[7].
In Deng et al., predicted components looked like the teacher's steps before an optimisation step, but afterwards they were no longer interpretable[5].
Chang et al.'s training-free interventions were tested only on models up to 8B parameters, so their effect on larger models is unknown[6].

Monitorability means how well a reader can use a model's reasoning to spot intent to misbehave, and it is the basis of the safety argument.
Korbak et al. argue that written chain-of-thought lets monitors watch for intent to misbehave, because on hard tasks the model must use it as working memory[1].
They argue that latent reasoning models might not verbalise their thoughts and would therefore lose this safety advantage[1].
They describe monitorability as fragile, because outcome-based reinforcement learning may stop rewarding legible reasoning[1].
This safety argument is the authors' position and a hypothesis, not a proven result.

## The Evidence: Where Latent Reasoning Wins, Where It Loses, and What Was Tested

The evidence is uneven: latent methods win on a few narrow, mostly synthetic tasks and trail written reasoning on grade-school math.
On ProsQA, a synthetic graph-search question set in which the model must find a valid path through a graph of invented concepts, Coconut with a GPT-2 base model reached 97.0% accuracy against 77.5% for CoT[3].
The authors' breadth-first-search reading of these results rests on one case study and a probing analysis, which is their interpretation rather than a proof[3].
On GSM8k, the reverse holds for Coconut: it reached 34.1% against 42.9% for CoT[3].
On GSM8k, Coconut raised Llama 3.2-3B from 26.0% to 31.7% and Llama 3-8B from 42.2% to 43.6% compared with no written steps, and the authors call these gains less pronounced than with GPT-2[3].
The authors' results for these two Llama models include no comparison with written chain-of-thought.
Looped models matched deeper non-looped models on synthetic tasks such as addition, where a k-layer block looped L times nearly matched a kL-layer non-looped model[8].
The recurrent-depth model, with 3.5B parameters trained on 800B tokens, improved on reasoning benchmarks as test-time recurrence rose[4].
Implicit CoT with GPT-2 Medium reached 96% on 5-by-5 multi-digit multiplication, where no-CoT training reached 2%[5].
On GSM8K-Aug, implicit CoT reached 22% against 17% for the best no-CoT GPT-2 model, while explicit CoT stayed far ahead[5].
The hybrid Token Assorted method reduced response length by about 17% on average compared with CoT while surpassing it in prediction accuracy[9].
The solid evidence is the ProsQA search results, the synthetic looped-model results and the multiplication result, all at GPT-2 scale or on synthetic tasks.
The evidence is thin for small open models: no broad set of benchmarks was tested across Llama models.
The recurrent-depth model's test-time gains are measured on its own training run, not against a matched written-CoT baseline.

![Grouped bar chart of accuracy. On ProsQA, CoT scores 77.5 percent and Coconut 97.0 percent. On GSM8k, CoT scores 42.9 percent and Coconut 34.1 percent.](https://atle.dev/static/agentswarm/latent-reasoning/coconut-versus-cot-accuracy.svg)
*Figure 3. The winner flips between the two tasks: Coconut is ahead on ProsQA and behind on GSM8k.*

## Boosting a Small Model: Latent Reasoning Versus Written CoT, Distillation and a Bigger Model

The question here is whether latent reasoning can make a small model reason better.
No source compares latent reasoning, written chain-of-thought (CoT), distillation and a larger model head to head on the same small model, so the comparison below is assembled from separate studies.
For models of 3B parameters or less, long CoT did not consistently help, and short CoT often did better[10].
Mixing long and short CoT gave Qwen2.5-3B-Instruct an average of 45.9 over five math benchmarks, against 40.3 for long CoT alone and 43.4 for short CoT[10].
Distillation, which here means fine-tuning a small student model on the outputs of a stronger teacher model, does not automatically help small students either[10].
DeepSeek-R1 reports that distillation was more effective than reinforcement learning alone for smaller models[2].

Latent reasoning on small models is evaluated mainly through CODI and Coconut[7].
CODI reached 90% of CoT-SFT accuracy on GSM8k with LLaMA-1b, where CoT-SFT means supervised fine-tuning on written CoT[7].
The interpretability-guided study applies training-free interventions, which edit continuous thoughts at inference time without updating parameters, to latent models on Llama-3.2-3B, Llama-3.1-8B and Qwen3-8B[6].
It reports gains of about one point on GSM8K for CODI on Llama-3.2-3B and Llama-3.1-8B[6].
Its benchmarks are GSM8K, GSM-Hard and SVAMP for math, and StrategyQA for commonsense reasoning[6].

The closest evidence to this question is a looped model.
A 6-layer language model looped 4 times scored 56.1 on reasoning primitives, against 24.1 for the same 6 layers without looping and 47.5 for a 24-layer model of 1B parameters[8].
The looped model was trained with loops from the start, so this result does not show that looping can be added to an existing small model.

![Bar chart of reasoning-primitives scores: 6 layers without looping 24.1, 24-layer 1B model 47.5, 6 layers looped 4 times 56.1.](https://atle.dev/static/agentswarm/latent-reasoning/looped-small-model-scores.svg)
*Figure 4. Looping the 6-layer model four times lifts its score from 24.1 to 56.1, above the 24-layer model's 47.5. The looped model was trained with loops from the start.*

Latent reasoning cannot fix missing knowledge, because extra depth or extra thinking steps do not add facts the model never learned.
The Small Model Learnability Gap study conjectures that limited in-domain knowledge of small models may hinder learning from strong teachers[10].
The latent evidence for small models is thin and comes mainly from narrow math benchmarks and a single commonsense set.
Distillation and scale are better supported than latent reasoning as ways to boost a small model.
The looped model's large reasoning gain is for a small model trained that way from the start, while the gains reported for existing small models are smaller and come from narrow tests.
Latent reasoning is therefore a promising research option rather than a proven way to boost a model one already has.

## In Practice: Can You Try It Today on One 24 GB Machine, and When Is It Worth It?

Huginn-0125 is the recurrent-depth model from the earlier sections, and it is the one latent model here with public weights you can run[11].
Its model card describes a latent recurrent-depth model with 3.5B parameters, trained on 800B tokens, as a proof of concept[11].
The authors say they have not yet experimented with quantisation, and a GGUF, exllama or GPTQ build would need new support for this custom architecture[12].
The memory need follows the 3.5B parameters, not the number of recurrences, because extra recurrences cost time rather than parameters[12].
No source here reports an actual run on a 24 GB card, so a fit is likely but unverified.

- Coconut's code is published at https://github.com/facebookresearch/coconut, as the Coconut paper states[3].
- The CODI paper states that its code is available at https://github.com/zhenyi4/codi[7].
- Latent reasoning is worth trying for search or planning-heavy tasks, where continuous thoughts can keep several candidate paths open[3].
- On GSM8k, Coconut with GPT-2 scored 34.1% against 42.9% for written CoT, so written CoT is more accurate, but Coconut generated far fewer tokens, 8.2 against 25.0 per answer[3].
- Distillation or a larger model is the safer bet than latent reasoning for grade-school maths.
- Latent reasoning trades away monitorability: written steps let people watch for intent to misbehave, and latent steps remove that view[1].

## Summary and Questions to Check Your Understanding

Coconut passes the last hidden state back as the next input embedding, a continuous thought, instead of decoding it into a word[3].
A looped model instead reruns the same block of layers, while a recurrent-depth model iterates its recurrent block more times at test time[8, 4].
A continuous thought can encode several candidate next steps, so the model can search breadth-first instead of committing early to one path[3].

- What is passed between steps in Coconut, and how does that differ from a looped model?
- Why can a continuous thought support breadth-first search, while a written step commits to one path?
- On which kind of task does latent reasoning lose to written chain-of-thought?
- Why can latent reasoning not add knowledge the model is missing?
- Why does latent reasoning threaten chain-of-thought monitorability?

## References

1. Korbak, T., Balesni, M., Barnes, E., Bengio, Y., Benton, J., Bloom, J., Chen, M., Cooney, A., Dafoe, A., Dragan, A., et al. (2025). *Chain of Thought Monitorability: A New and Fragile Opportunity for AI Safety*. arXiv preprint 2507.11473. Cited at pages 2, 3.
2. DeepSeek-AI, Guo, D., Yang, D., Zhang, H., Song, J., Wang, P., Zhu, Q., Xu, R., Zhang, R., Ma, S., et al. (2025). *DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning*. arXiv preprint 2501.12948. Cited at pages 1, 2, 5, 62.
3. Hao, S., Sukhbaatar, S., Su, D., Li, X., Hu, Z., Weston, J., Tian, Y. (2024). *Training Large Language Models to Reason in a Continuous Latent Space*. arXiv preprint 2412.06769. Cited at pages 1, 2, 4, 5, 6, 8, 9, 10, 17.
4. Geiping, J., McLeish, S., Jain, N., Kirchenbauer, J., Singh, S., Bartoldson, B. R., Kailkhura, B., Bhatele, A., Goldstein, T. (2025). *Scaling up Test-Time Compute with Latent Reasoning: A Recurrent Depth Approach*. arXiv preprint 2502.05171. Cited at pages 1, 2, 3, 4.
5. Deng, Y., Prasad, K., Fernandez, R., Smolensky, P., Chaudhary, V., Shieber, S. (2023). *Implicit Chain of Thought Reasoning via Knowledge Distillation*. arXiv preprint 2311.01460. Cited at pages 1, 6, 7, 8.
6. Chang, S., Bai, T., Zhang, X., Ma, Q., Liu, Q., Liao, Z., Miao, Y., Niu, L. (2026). [*Unlocking the Black Box of Latent Reasoning: An Interpretability-Guided Approach to Intervention*](https://doi.org/10.18653/v1/2026.acl-long.1568). Proceedings of the conference - Association for Computational Linguistics. Meeting. Cited at pages 1, 8.
7. Shen, Z., Yan, H., Zhang, L., Hu, Z., Du, Y., He, Y. (2025). [*CODI: Compressing Chain-of-Thought into Continuous Space via Self-Distillation*](https://doi.org/10.18653/v1/2025.emnlp-main.36). Conference on Empirical Methods in Natural Language Processing (EMNLP). Cited at pages 1, 2, 4, 5, 6, 7.
8. Saunshi, N., Dikkala, N., Li, Z., Kumar, S., Reddi, S. J. (2025). *Reasoning with Latent Thoughts: On the Power of Looped Transformers*. arXiv preprint 2502.17416. Cited at pages 1, 2, 3, 4, 6.
9. Su, D., Zhu, H., Xu, Y., Jiao, J., Tian, Y., Zheng, Q. (2025). *Token Assorted: Mixing Latent and Text Tokens for Improved Language Model Reasoning*. arXiv preprint 2502.03275. Cited at pages 2, 4, 6, 7.
10. Li, Y., Xiang, Y., Xu, Z., Jiang, F., Niu, L., Lin, B. Y., Ramasubramanian, B., Poovendran, R. (2025). [*Small Models Struggle to Learn from Strong Reasoners*](https://aclanthology.org/2025.findings-acl.1301.pdf). Findings of the Association for Computational Linguistics: ACL (Findings of ACL). Cited at pages 25366, 25368, 25369, 25370.
11. huggingface.co (n.d.). [*Update README.md · tomg-group-umd/huginn-0125 at 3ac7687*](https://huggingface.co/tomg-group-umd/huginn-0125/commit/3ac7687efef924f6102df540a59632db71542369). huggingface.co (institutional).
12. huggingface.co (n.d.). [*tomg-group-umd/huginn-0125 · Can we quantize the model to GGUF or GPTQ?*](https://huggingface.co/tomg-group-umd/huginn-0125/discussions/10). huggingface.co (official).
