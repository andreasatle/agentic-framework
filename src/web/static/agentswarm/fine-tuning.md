# Fine-Tuning and Adapting Large Language Models: Supervised Tuning, Low-Rank Adaptation and Preference Tuning, with a Worked Example

## The big picture: what adapting a pretrained model means

A pretrained language model is trained to predict the next token on text from the internet, and that objective differs from following a user's instructions helpfully and safely[1].
As a result, such models can make up facts, generate biased or toxic text, or simply not follow instructions[1].
Instruction tuning, which finetunes a pretrained model on tasks phrased as natural language instructions, substantially improves zero-shot performance on unseen tasks[2].
This document treats three levers: supervised fine-tuning (SFT) on demonstrations, preference tuning on human comparisons, and parameter-efficient training of either.
Two questions organize the rest: what signal do we train on, and which parameters do we update.
The roadmap covers instruction tuning, parameter-efficient methods, preference tuning, data needs, costs, and when fine-tuning beats prompting or retrieval.
Pretraining from scratch and reinforcement learning for agents are out of scope.
The LIMA authors state a Superficial Alignment Hypothesis: a model's knowledge and capabilities are learned almost entirely during pretraining, and alignment teaches it which format to use when interacting with users[3].
This is the authors' hypothesis, not a proven result; their experiments with 1,000 curated examples are consistent with it but do not establish it[3].

## Supervised fine-tuning and instruction tuning: how it differs from pretraining

Pretraining and supervised fine-tuning (SFT) both use next-token prediction, but differ in data and purpose[1, 4].
Predicting the next token on an internet webpage is not the same objective as following instructions helpfully and safely[1].
SFT trains on (instruction, response) pairs, usually computing loss only on response tokens[4].
Whether the instruction also receives loss is a design choice: in QLoRA's ablation using four instruction datasets, a 7B model and 52,000 examples per dataset, target-only training improved mean five-shot MMLU accuracy from 37.5% to 38.6%[4].
The authors did not evaluate this choice's effect on chatbot performance[4].

Instruction tuning applies the same idea across tasks[2].
Finetuned Language Net (FLAN) is a 137B-parameter pretrained model tuned on more than 60 natural language processing datasets verbalized through natural-language instruction templates[2].
Entire task clusters were excluded from tuning and used for zero-shot evaluation, testing generalization to unseen task types[2].
Experimentally, FLAN beat zero-shot GPT-3 175B on 20 of 25 datasets[2].
Ablations showed benefits from task diversity and sufficient model scale; removing natural-language instructions substantially worsened zero-shot performance[2].

InstructGPT's first stage fine-tunes GPT-3 on labeler demonstrations for API and labeler-written prompts[1].
Its SFT dataset contains about 13,000 training prompts, and training ran for 16 epochs[1].
Although validation loss indicated overfitting after one epoch, further training improved reward-model scores and human preference ratings[1].

For example, pair the instruction “Please translate this sentence to French: ‘The dog runs.’” with the response “Le chien court.” and compute loss on the response tokens[2, 4].
SFT changes how the model responds to instructions, not its basic language-model architecture, and instruction tuning does not improve every task: FLAN improved only three of seven sentence-completion-style commonsense and coreference tasks[2].

## Parameter-efficient fine-tuning: LoRA, adapters, prefix and prompt tuning

Full fine-tuning updates every parameter of the pretrained model, so each downstream task yields a new model with as many parameters as the original[5].
For GPT-3 175B, deploying independent fine-tuned copies is prohibitively expensive[5].
LoRA (Low-Rank Adaptation) freezes the pretrained weight matrix $W_0 \in \mathbb{R}^{d\times k}$ and represents its update as a low-rank product, $W_0 + \Delta W = W_0 + BA$, where $B \in \mathbb{R}^{d\times r}$, $A \in \mathbb{R}^{r\times k}$, and the rank $r \ll \min(d, k)$[5].
During training $W_0$ receives no gradient updates, the modified forward pass is $h = W_0 x + BAx$, and $A$ and $B$ hold the trainable parameters[5].
A is initialized with a random Gaussian and B with zero, so $\Delta W = BA$ is zero at the start of training[5].
The update $\Delta W x$ is scaled by $\alpha/r$, where $\alpha$ is a constant in $r$; the authors set $\alpha$ to the first $r$ they tried and did not tune it[5].
Counting the entries of $B$ ($d\cdot r$) and $A$ ($r\cdot k$), one matrix has $d\cdot r + r\cdot k$ trainable parameters, compared with $d\cdot k$ for a full update.
For a square $4096\times 4096$ matrix with $r=8$, a full update has $16{,}777{,}216$ parameters, while LoRA has $2\cdot 4096\cdot 8 = 65{,}536$, about 0.4% of the full count (this arithmetic is ours).
After training, $W = W_0 + BA$ can be computed and stored, so inference runs with no additional latency compared with a fully fine-tuned model[5].

![Diagram of LoRA. Input x goes into a frozen W0 block and, in parallel, into a small trainable A block then a small trainable B block. The two outputs are summed to give h.](https://atle.dev/static/agentswarm/fine-tuning/lora-frozen-plus-update.svg)
*Figure 1. Look at the two parallel paths: the wide frozen $W_0$ and the narrow trainable $B$ and $A$, whose outputs add to give $h$.*

The authors hypothesize that the weight change during adaptation has a low intrinsic rank; this is a hypothesis, not a proven result[5].
Their rank experiments on GPT-3 175B are empirical: adapting $W_q$ and $W_v$ with rank one performed competitively, and the top singular directions of the rank-8 and rank-64 updates overlapped[5].
The authors caution that a small rank is not expected to work for every task, such as one in a different language than pretraining[5].
On GPT-2 Medium, the best rank was between 4 and 16 depending on the metric[5].
In the paper's experiments LoRA is applied to the attention weights, mainly $W_q$ and $W_v$, with the multilayer perceptron (MLP) blocks frozen[5].

Bottleneck adapters insert small extra layers into each Transformer block; they are processed sequentially and add noticeable inference latency for GPT-2 Medium at batch size one[5].
Prefix tuning prepends trainable continuous tokens to the input, and the authors found it hard to optimize, with performance changing non-monotonically in the number of trainable parameters[5].
Prompt or embedding tuning learns the embeddings of special tokens, and adding more of them takes up sequence length[5].
BitFit trains only the bias vectors and freezes everything else[5].
On the General Language Understanding Evaluation (GLUE) benchmark with RoBERTa base (125M parameters), LoRA averaged 87.2 with 0.3M trainable parameters, against 86.4 for full fine-tuning[5].
On GPT-3 175B, LoRA matched or exceeded full fine-tuning on WikiSQL, MNLI-matched and SAMSum[5].
These results cover specific models and tasks and do not establish general superiority.

## QLoRA: fine-tuning on a quantized base model

LoRA reduces the number of trainable parameters, but the frozen base weights still take memory.
QLoRA backpropagates gradients through a frozen, 4-bit quantized pretrained model into Low Rank Adapters[4].
Quantization discretizes a value from a representation that holds more information to one with fewer bits, for example from 32-bit floats to 8-bit integers[4].
Blockwise quantization splits a tensor into contiguous blocks of size B, the blocksize, and gives each block its own quantization constant, so an outlier affects only its own block[4].

QLoRA has three ingredients.
4-bit NormalFloat (NF4) is a data type built from quantiles of a standard normal distribution, which the authors call information-theoretically optimal for zero-centered normally distributed data[4].
Double Quantization quantizes the quantization constants themselves, lowering the overhead from 0.5 to about 0.127 bits per parameter for a blocksize of 64[4].
Paged Optimizers use NVIDIA unified memory to move optimizer states between CPU and GPU when memory spikes occur during gradient checkpointing[4].

QLoRA has one low-precision storage data type, usually 4-bit, and one computation data type that is usually BFloat16[4].
In the forward pass, each 4-bit NF4 weight is dequantized to BFloat16 just before the matrix multiplication, and the LoRA term is added in 16-bit precision[4].
In the backward pass, gradients pass through the dequantized frozen weights to reach the adapters, but weight gradients are computed only for the 16-bit LoRA parameters[4].
The TRL documentation exposes these choices through BitsAndBytesConfig options such as load_in_4bit, nf4 and double quantization[6].

![Diagram with a forward path from a frozen 4-bit NF4 weight, dequantized to BFloat16, through a matrix multiplication with a 16-bit LoRA term added. A backward path sends gradients through the frozen weights to the 16-bit LoRA adapters, which are the only parameters updated.](https://atle.dev/static/agentswarm/fine-tuning/qlora-forward-backward.svg)
*Figure 2. Follow the forward arrows left to right and the gradient arrows back: the 4-bit weights are only passed through, and only the LoRA adapters are updated.*

On MMLU (Massively Multitask Language Understanding), 5-shot accuracy after finetuning LLaMA 7B to 65B on Alpaca and FLAN v2, NF4 with double quantization matched BFloat16 (53.1 versus 53.0 averaged over the table), while FP4 was about one point behind[4].
The paper reports that LoRA adapters reach full 16-bit finetuning performance on the academic benchmarks it tests, and leaves the tradeoffs of other parameter-efficient methods to future work[4].
The paper gives no hard measurements for paged optimizers, since paging occurs only on rare long mini-batches[4].

## Preference tuning I: RLHF and why it exists

The earlier section on supervised fine-tuning and instruction tuning showed that supervised fine-tuning (SFT) imitates labeler demonstrations, so the question here is what signal can capture preference[1].
Language models trained on the next-token objective are not aligned with user intent, because that objective differs from following instructions helpfully and safely[1].
Such models can express unintended behaviors, such as making up facts and generating toxic text[1].
InstructGPT adds a preference stage called reinforcement learning from human feedback (RLHF) after SFT, in three steps[1].

Step 2 needs a preference signal: a labeler sees several completions for one prompt $x$ and ranks them, which yields pairs $(x, y_w, y_l)$, with $y_w$ the preferred and $y_l$ the dispreferred completion[1].
A reward model $r_\theta(x,y)$, with parameters $\theta$, outputs a scalar reward for prompt $x$ and completion $y$, and is trained with the following loss, where $D$ is the comparison dataset and $\sigma$ the logistic function[1].

$$
\mathcal{L}(\theta) = -\frac{1}{\binom{K}{2}}\,\mathbb{E}_{(x,y_w,y_l)\sim D}\left[\log\sigma\left(r_\theta(x,y_w)-r_\theta(x,y_l)\right)\right]
$$

Here labelers ranked $K$ responses per prompt, with $K$ between 4 and 9, and the factor $1/\binom{K}{2}$ averages over the pairs per prompt[1].
This pairwise loss follows the Bradley-Terry preference model, in which the reward difference gives the log odds that one response is preferred to the other[1, 7].
Step 3 optimizes the policy $\pi_\phi^{RL}$, with parameters $\phi$, using PPO (proximal policy optimization) against the reward, with a per-token KL penalty to the SFT model[1].

![Flow diagram of three RLHF steps. Step 1, supervised fine-tuning gives the SFT model. Step 2, ranked completions train a reward model. Step 3, a PPO policy is optimized against the reward, with a KL penalty arrow linking it back to the SFT model.](https://atle.dev/static/agentswarm/fine-tuning/rlhf-three-steps.svg)
*Figure 3. Trace the flow from demonstrations to the SFT model, to the reward model trained on ranked pairs, to the PPO policy that is pulled back toward the SFT model by the KL penalty.*

$$
\mathbb{E}_{(x,y)\sim D_{\pi_\phi^{RL}}}\left[r_\theta(x,y)-\beta\log\frac{\pi_\phi^{RL}(y\mid x)}{\pi^{SFT}(y\mid x)}\right]+\gamma\,\mathbb{E}_{x\sim D_{pretrain}}\left[\log\pi_\phi^{RL}(x)\right]
$$

Here $\beta$ is the KL coefficient, $\gamma$ the pretraining loss coefficient and $D_{pretrain}$ the pretraining distribution[1].
Setting $\gamma$ to zero gives the PPO model, while the pretraining term gives PPO-ptx, which the paper calls InstructGPT by default[1].
Outputs from the 1.3B InstructGPT model were preferred to outputs from the 175B GPT-3, despite over 100x fewer parameters[1].
InstructGPT models show improvements in truthfulness over GPT-3[1].
RLHF caused performance regressions on public datasets such as SQuAD, DROP, HellaSwag and WMT 2015 French to English translation, an effect the authors call an alignment tax[1].
Mixing pretraining updates into PPO reduced these regressions, though the PPO-ptx model still lags GPT-3 on DROP, SQuADv2 and translation[1].
These are experimental results on the authors' own prompt distribution, with about 40 contractors as labelers[1].

The RLHF pipeline trains several models and samples from the policy during training, which makes it complex and computationally costly[7].
The DPO authors describe RLHF as complex and often unstable, which motivates DPO, a method that optimizes the same KL-constrained objective with a simple classification loss[7].

## Preference tuning II: DPO and its successors

DPO starts from the same KL-constrained reward maximization objective as RLHF: maximize $\mathbb{E}_{x\sim D,\,y\sim\pi_\theta(y|x)}[r(x,y)] - \beta\,\mathbb{D}_{KL}[\pi_\theta(y|x)\,\|\,\pi_{ref}(y|x)]$, where $r$ is a reward function, $\pi_\theta$ is the policy being trained, $\pi_{ref}$ is the reference policy (the SFT model) and $\beta$ controls the deviation from $\pi_{ref}$[7].
Its optimal policy has the closed form $\pi_r(y|x)=\frac{1}{Z(x)}\pi_{ref}(y|x)\exp\left(\frac{1}{\beta}r(x,y)\right)$, where $Z(x)$ is a partition function summing over responses $y$[7].
The paper notes that even with the maximum likelihood estimate of the reward, estimating $Z(x)$ is still expensive, which makes this representation hard to utilize in practice[7].
Taking logarithms and rearranging expresses the reward through its optimal policy and the reference policy, $r(x,y)=\beta\log\frac{\pi_r(y|x)}{\pi_{ref}(y|x)}+\beta\log Z(x)$, and because the Bradley-Terry model depends only on reward differences, $Z(x)$ cancels[7].
Substituting this into the Bradley-Terry preference probability $p^*(y_w\succ y_l|x)=\sigma(r^*(x,y_w)-r^*(x,y_l))$, where $y_w$ is the chosen response, $y_l$ the rejected one and $\sigma$ the logistic function, gives $\mathcal{L}_{DPO}(\pi_\theta;\pi_{ref})=-\mathbb{E}_{(x,y_w,y_l)\sim D}\left[\log\sigma\left(\beta\log\frac{\pi_\theta(y_w|x)}{\pi_{ref}(y_w|x)}-\beta\log\frac{\pi_\theta(y_l|x)}{\pi_{ref}(y_l|x)}\right)\right]$[7].
The term $\hat r_\theta(x,y)=\beta\log\frac{\pi_\theta(y|x)}{\pi_{ref}(y|x)}$ is the implicit reward, so the loss is a binary cross-entropy on implicit reward differences, with no explicit reward model and no RL loop[7].
The gradient raises the likelihood of $y_w$ and lowers that of $y_l$, weighted by how wrongly the implicit reward orders the pair, and the paper reports that a naive version without this weighting can make the model degenerate[7].
DPO was tested on controlled IMDb sentiment generation, where it gives the highest reward for each KL value[7].
On TL;DR summarization, GPT-4 judged win rates reached about 61% at temperature 0 for DPO versus 57% for PPO[7].
On single-turn dialogue from the Anthropic Helpful and Harmless data, DPO was the only computationally efficient method that improved over the preferred completions[7].
SimPO identifies two problems with DPO's implicit reward: it needs a reference model during training, and it mismatches the likelihood used at generation, since only about 50% of training triples satisfy the reward ranking together with the likelihood ranking[8].
SimPO replaces the reward with the length-normalized average log probability $r_{SimPO}(x,y)=\frac{\beta}{|y|}\sum_{i=1}^{|y|}\log\pi_\theta(y_i|x,y_{<i})$, where $|y|$ is the response length and $\beta$ scales the reward, so no reference model is needed[8].
Removing length normalization has the most negative impact in the paper's ablation[8].
SimPO adds a target reward margin $\gamma>0$ to the Bradley-Terry objective, $p(y_w\succ y_l|x)=\sigma(r(x,y_w)-r(x,y_l)-\gamma)$, which gives the loss $\mathcal{L}_{SimPO}(\pi_\theta)=-\mathbb{E}\left[\log\sigma\left(\frac{\beta}{|y_w|}\log\pi_\theta(y_w|x)-\frac{\beta}{|y_l|}\log\pi_\theta(y_l|x)-\gamma\right)\right]$[8].
The effect of $\gamma$ is empirical: reward accuracy rises with $\gamma$, while the AlpacaEval 2 win rate first increases and then decreases[8].
On AlpacaEval 2 and Arena-Hard, chat benchmarks, SimPO outperforms DPO by up to 6.4 and 7.5 points, respectively[8].
Against a vanilla DPO implementation in the Llama-3-Base setting, SimPO cuts run time by roughly 20% and GPU memory by about 10%[8].
The SimPO paper names IPO, KTO and ORPO among its baselines and describes each briefly: IPO formulates a target reward margin similar to SimPO, KTO learns from non-paired preference data, and ORPO uses a reference-free odds ratio term[8].

## What data each method needs: format, amount, and quality versus quantity

The data a method needs depends on the signal it trains on, and the sources give concrete formats and sizes for each.
Supervised fine-tuning uses instruction and response pairs, and the FLAN work verbalizes many tasks as natural-language instructions via templates, with ten templates per dataset in its ablations[2].
Preference methods need comparison data: for RLHF, a reward model is trained on rankings of several model outputs per prompt, and DPO takes triples of a prompt, a chosen response and a rejected response[1, 7].
For InstructGPT, the SFT set had 11,295 labeler-written and 1,430 customer training prompts, while the reward model set had 6,623 labeler and 26,584 customer training prompts, with K ranked outputs (4 to 9) per prompt[1].
The PPO (reinforcement learning) set had 31,144 training and 16,185 validation customer prompts, and the sources give no DPO-specific dataset sizes[1].

Quality versus quantity is the other axis, and the evidence here is experimental.
LIMA fine-tuned a 65B LLaMA model on 1,000 curated prompts and responses, and its responses were equivalent or preferred to GPT-4 in 43% of cases in a human study, on one model family and one evaluation setup[3].
In 7B ablations, filtered Stack Exchange data scored 3.83 against 3.49 for unfiltered data, and doubling the training set did not improve response quality[3].
QLoRA reports the same pattern: a 9k-sample dataset (OASST1) outperformed a 450k-sample dataset (FLAN v2, subsampled) on chatbot performance[4].
The LIMA authors hypothesize, as their Superficial Alignment Hypothesis, that knowledge is learned almost entirely during pretraining and that alignment mainly teaches the format for interacting with users[3].
This is their hypothesis, not a result the experiments prove.
The LIMA results are on chat-style evaluations, and the authors list costly example construction and lack of robustness to unlucky samples or adversarial prompts as limitations[3].

## What it costs: memory, hardware and time

Fine-tuning changes weights, and the memory that takes is the main practical cost.
Full fine-tuning updates every weight, so each task needs its own complete copy of the model[5].
On GPT-3 175B, LoRA cuts training VRAM from 1.2TB to 350GB, a roughly threefold reduction in GPU memory, and a rank-4 checkpoint adapting only the query and value projections shrinks from 350GB to 35MB[5].
Most of the memory footprint for LLM finetuning comes from activation gradients rather than from the learned LoRA parameters[4].
QLoRA stores the frozen base model in 4-bit precision and fine-tunes a 65B model on a single 48GB GPU, where regular 16-bit fine-tuning needs more than 780GB[4].
The Hugging Face documentation says that only adapter parameters are stored in GPU memory, with the base model weights loaded in lower precision, which makes fine-tuning on consumer GPUs practical[9].
A pre-trained model can be shared and used to build many small LoRA modules for different tasks, which reduces storage and task-switching overhead[5].
Merging the trainable matrices with the frozen weights at deployment introduces no inference latency, whereas adapter layers add latency[5].
RLHF needs several models and sampling from the policy during training, whereas DPO needs no sampling, and SimPO drops the reference model[7, 8].
None of these sources gives a dollar-cost calculation, so cost must be estimated from memory and training time for each specific setup.

![Bar chart of GPU memory for fine-tuning a 65B model (GB). 65B model fine-tuning memory: Regular 16-bit fine-tuning 780 GB, QLoRA 48 GB.](https://atle.dev/static/agentswarm/fine-tuning/memory-with-lora-qlora.svg)
*Figure 4. For a 65B model, regular 16-bit fine-tuning needs more than 780 GB of GPU memory, while QLoRA fits on a single 48 GB GPU. The 780 GB bar is a lower bound, since the section says "more than" 780 GB.*

## When fine-tuning beats prompting or retrieval, and when it does not

Fine-tuning is not always the right answer, and three questions help decide.
First, is the gap one of behavior or of knowledge?

Fine-tuning changes behavior, style and instruction-following: the FLAN model, instruction-tuned on over 60 NLP datasets, surpasses zero-shot 175B GPT-3 on 20 of 25 datasets[2].
InstructGPT's outputs from a 1.3B model were preferred to those of 175B GPT-3[1].
LIMA reached strong performance from 1,000 examples, and its authors read this through their Superficial Alignment Hypothesis, a hypothesis rather than a finding of these sources[3].

Second, how often does the information change?
The Fine-Tuning or Retrieval paper compares unsupervised fine-tuning with retrieval-augmented generation (RAG) on knowledge-intensive tasks across different topics[10].
RAG consistently outperformed unsupervised fine-tuning, both for existing knowledge encountered during training and for entirely new knowledge[10].
The same paper finds that LLMs struggle to learn new factual information through unsupervised fine-tuning, and that exposing them to numerous variations of the same fact could alleviate this (experimental)[10].

Third, how much data and compute do you have?
LIMA's 1,000 curated examples sufficed for a style-level change on one model family, whereas InstructGPT relied on labeler demonstrations and rankings from about 40 contractors[3, 1].
Prompting needs no training and is the cheapest first test; this is general practice, not a finding of these sources.

Fine-tuning carries risks to check before and after training.
InstructGPT showed performance regressions against GPT-3 on public datasets such as SQuAD, DROP and HellaSwag, which the authors called an alignment tax[1].
Mixing PPO updates with updates on the pretraining distribution (PPO-ptx) greatly reduced these regressions without compromising labeler preference scores[1].
On the CrowS bias dataset, Guanaco-65B follows the biased pattern of the LLaMA base model on several categories[4].
The QLoRA authors caution that benchmark results may not generalize, since performance likely depends on how similar the finetuning data is to the benchmark[4].

In short, fine-tune for behavior and format, retrieve for facts that change, and check regressions on held-out benchmarks either way.

## Side-by-side comparison of the main approaches

Full fine-tuning updates every weight, while LoRA, QLoRA, adapters and prefix or prompt tuning keep the base weights frozen and train a small added set[5, 4].
The first group of choices is which parameters change; the second is what signal trains them, and the two combine.

| Approach | Trained or changed | Signal and data | Memory / compute | Inference overhead | Strengths | Main limitation | Evidence status |
|---|---|---|---|---|---|---|---|
| Full fine-tuning | All weights | Any (usually SFT) | Highest | None | Maximum flexibility | Full model copy per task | Experimental[5] |
| LoRA | Low-rank update BA on frozen weights | Any (usually SFT) | Far fewer trainable parameters | None after merging | Matches or exceeds full fine-tuning on reported tasks | Assumes low intrinsic rank | Derived (method); experimental (results)[5] |
| QLoRA | LoRA on a 4-bit frozen base | SFT on instruction datasets | Lowest GPU memory of the LoRA family | Not stated | Matches 16-bit LoRA on reported benchmarks | Tested models and benchmarks only | Experimental[4] |
| Adapters | Added bottleneck layers | Any (usually SFT) | Small trainable set | Extra layers add latency | Modular per-task modules | Added latency | Experimental[5] |
| Prefix / prompt tuning | Continuous prefix or prompt vectors | Any (usually SFT) | Small trainable set | Added tokens use sequence length | Very few parameters | Drops with many special tokens | Experimental[5] |
| SFT / instruction tuning | Training objective, applied to any row above | Instruction and response pairs | Set by chosen parameters | Set by chosen parameters | Teaches instruction following | Imitates demonstrations | Experimental[1] |
| RLHF with PPO | Policy, against a learned reward with KL penalty | Demonstrations plus ranked comparisons | High: reward model, sampling, RL loop | None | Preference gains | Complex and unstable | Experimental[1, 7] |
| DPO | Policy, by classification loss on pairs | Prompt, chosen, rejected pairs | Lower: no reward model or sampling | None | Simple, RL-free | Reward mismatch with generation | Derived (loss); experimental (results)[7] |
| SimPO | Policy, by length-normalized reward with margin | Prompt, chosen, rejected pairs | Lower still: no reference model | None | Beats DPO on reported benchmarks | Chat benchmarks with a judge | Derived (objective); experimental (results)[8] |
| Prompting | Nothing; the input changes | Examples in context | Inference only | Longer prompts | No training | Limited by context length | General practice |
| Retrieval-augmented generation | Nothing; documents added at inference | Documents as context | Inference plus retrieval | Retrieval step per query | Better than unsupervised fine-tuning for new facts | Depends on retrieval quality | Experimental[10] |

QLoRA plus SFT and LoRA plus DPO are examples of such combinations.

## Worked example: a small LoRA fine-tune

This section is a first run you can execute on one GPU, using the TRL and PEFT libraries[6].
The TRL documentation's example uses Qwen2-0.5B and the trl-lib/Capybara dataset, and the commands below follow it[6].
The sources give no benchmark results for this exact example, so the steps and checks below are a plan, not a reported outcome.

```bash
pip install trl[peft]
pip install bitsandbytes   # only needed for QLoRA
```

The simplest run uses the TRL script with LoRA flags, and the learning rate is 2.0e-4, about 10 times the 2.0e-5 base rate for full SFT[6].
The rank is set to 32 and lora_alpha to 16, and the script writes the adapter to the output directory[6].

<!-- not run: needs a GPU and a download of the model and dataset, which the sandbox does not run -->
```bash
python trl/scripts/sft.py \
  --model_name_or_path Qwen/Qwen2-0.5B \
  --dataset_name trl-lib/Capybara \
  --learning_rate 2.0e-4 \
  --num_train_epochs 1 \
  --per_device_train_batch_size 2 \
  --gradient_accumulation_steps 8 \
  --use_peft \
  --lora_r 32 \
  --lora_alpha 16 \
  --output_dir Qwen2-0.5B-SFT-LoRA
```

The same run in Python passes a LoraConfig to the trainer and adds target_modules=["q_proj", "v_proj"], which the CLI run leaves at its default[6].
The rank r sets the dimension of the matrices B and A, so it sets how many parameters the update can use, and lora_alpha scales the update by alpha/r[5, 9].
Because B starts at zero, the adapted model begins as the base model[5].
The dropout of 0.05 is the documented default for lora_dropout, and task_type CAUSAL_LM is the documented value for language modeling[6].
Targeting the attention projections is the documented minimal choice, while "all-linear" applies LoRA to every linear layer and uses more memory[9, 6].

<!-- not run: needs a GPU and a download of the model and dataset, which the sandbox does not run -->
```python
from datasets import load_dataset
from peft import LoraConfig
from trl import SFTConfig, SFTTrainer

dataset = load_dataset("trl-lib/Capybara", split="train")

peft_config = LoraConfig(
    r=32,
    lora_alpha=16,
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM",
    target_modules=["q_proj", "v_proj"],
)
args = SFTConfig(learning_rate=2.0e-4, num_train_epochs=1,
                 per_device_train_batch_size=2, gradient_accumulation_steps=8,
                 output_dir="Qwen2-0.5B-SFT-LoRA")
trainer = SFTTrainer(model="Qwen/Qwen2-0.5B", args=args,
                     train_dataset=dataset, peft_config=peft_config)
trainer.train()
trainer.save_model("Qwen2-0.5B-SFT-LoRA")
```

To switch to QLoRA, load the base model in 4-bit NF4 with double quantization and keep the LoRA settings unchanged[6].
The 4-bit base weights stay frozen while only the adapters are trained, with bfloat16 compute[6, 4].

<!-- not run: needs bitsandbytes and a CUDA GPU -->
```python
import torch
from transformers import BitsAndBytesConfig

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
    bnb_4bit_use_double_quant=True,
)
# pass quantization_config=bnb_config to SFTTrainer, alongside peft_config
```

Watch the training loss: it should fall over the run, and a loss that stops falling or rises suggests a learning rate or data problem, which is general practice and not a documented finding.
After training, the adapter is saved as a few megabytes, and merge_and_unload folds it into the base weights for inference without extra latency[6, 9].
For evaluation, which the sources do not specify for this example, a general practice is to compare base and tuned outputs on held-out prompts, check standard benchmarks for regressions, and use pairwise judging, as the LIMA authors did with a human interface[3].
The QLoRA paper found chatbot benchmarks unreliable, so judge outputs on your own prompts as well[4].

## Summary and self-check questions

Supervised fine-tuning uses demonstrations; preference tuning uses response comparisons[7].
Parameter-efficient methods choose which weights to update, independently of the training objective[5].
LoRA freezes pretrained weights and learns low-rank updates, cutting trainable parameters about 10,000-fold for GPT-3 175B[5].
LIMA's 1,000-example results support its authors' hypothesis that most knowledge comes from pretraining[3].
DPO learns directly from preferences; SimPO uses a reference-free, length-normalized reward[7, 8].
Fine-tune for behavior; consider retrieval for new facts[3, 10].

- Why is $B$ initialized to zero in LoRA, and what does that guarantee at the start of training[5]?
- What does the DPO loss replace from the RLHF pipeline[7]?
- Why does DPO need a reference model while SimPO does not, and what does SimPO use instead for its reward[8]?
- How did diversity and quality affect LIMA's ablation results[3]?
- For a new fact, when would you pick retrieval over fine-tuning[10]?

## References

1. Ouyang, L., Wu, J., Jiang, X., Almeida, D., Wainwright, C. L., Mishkin, P., Zhang, C., Agarwal, S., Slama, K., Ray, A., et al. (2022). *Training language models to follow instructions with human feedback*. arXiv preprint 2203.02155. Cited at pages 1, 2, 3, 4, 7, 8, 9, 15.
2. Wei, J., Bosma, M., Zhao, V. Y., Guu, K., Yu, A. W., Lester, B., Du, N., Dai, A. M., Le, Q. V. (2021). *Finetuned Language Models Are Zero-Shot Learners*. arXiv preprint 2109.01652. Cited at pages 1, 2, 3, 4, 6, 7.
3. Zhou, C., Liu, P., Xu, P., Iyer, S., Sun, J., Mao, Y., Ma, X., Efrat, A., Yu, P., Yu, L., et al. (2023). *LIMA: Less Is More for Alignment*. arXiv preprint 2305.11206. Cited at pages 1, 2, 6.
4. Dettmers, T., Pagnoni, A., Holtzman, A., Zettlemoyer, L. (2023). *QLoRA: Efficient Finetuning of Quantized LLMs*. arXiv preprint 2305.14314. Cited at pages 1, 3, 4, 5, 6, 8, 14, 15, 16, 23, 24.
5. Hu, E. J., Shen, Y., Wallis, P., Allen-Zhu, Z., Li, Y., Wang, S., Wang, L., Chen, W. (2021). *LoRA: Low-Rank Adaptation of Large Language Models*. arXiv preprint 2106.09685. Cited at pages 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 26.
6. huggingface.co (n.d.). [*PEFT Integration · Hugging Face*](https://huggingface.co/docs/trl/peft_integration). huggingface.co (official).
7. Rafailov, R., Sharma, A., Mitchell, E., Ermon, S., Manning, C. D., Finn, C. (2023). *Direct Preference Optimization: Your Language Model is Secretly a Reward Model*. arXiv preprint 2305.18290. Cited at pages 1, 2, 3, 4, 5, 8, 9.
8. Meng, Y., Xia, M., Chen, D. (2024). *SimPO: Simple Preference Optimization with a Reference-Free Reward*. arXiv preprint 2405.14734. Cited at pages 1, 3, 4, 5, 7, 8, 10.
9. huggingface.co (n.d.). [*LoRA (Low-Rank Adaptation) · Hugging Face*](https://huggingface.co/learn/llm-course/en/chapter11/4). huggingface.co (official).
10. huggingface.co (n.d.). [*Paper page - Fine-Tuning or Retrieval? Comparing Knowledge Injection in LLMs*](https://huggingface.co/papers/2312.05934). huggingface.co (reference).
