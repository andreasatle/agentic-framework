# Prompt Engineering: A Tutorial on How It Evolved, What the Evidence Supports, and Where It Breaks

## What a prompt is and how to read this tutorial

Prompt engineering is the practice of steering a fixed, pretrained language model through the text it is given, without changing its weights[1].
Such a model outputs a probability distribution over the next token, so the prompt is the lever the user controls[2].
The running example is a sentiment prompt with two labelled inputs and one unlabelled input: "Input: Subpar acting. Sentiment: Negative", "Input: Beautiful film. Sentiment: Positive", and "Input: Amazing. Sentiment:"[2].
The model predicts whether "Positive" or "Negative" is the more likely next token[2].
The tutorial moves from prompting as task specification, to reasoning, to instruction-following, to tools and agents, and then to pitfalls.
Evidence is labelled at three levels: proven, experimental, and hypothesis.
The sources are thin on reasoning models and native structured-output APIs, so remarks on those are marked as outside the sources.

## How prompting began: few-shot and in-context learning

Before prompting, the usual way to apply a pretrained language model to a new task was pretrain-then-fine-tune, which updates the model's weights on a supervised dataset for that task[1].
That approach still requires task-specific fine-tuning datasets of thousands or tens of thousands of examples[1].
Humans, by contrast, can often perform a new task from a brief instruction or a few demonstrations[1].

Brown et al. define three settings by how many demonstrations appear in the context at inference time, using English-to-French translation as the example[1].
Zero-shot gives only a natural language instruction, one-shot adds a single demonstration, and few-shot adds K demonstrations, typically 10 to 100 within the 2048-token window[1].
A few-shot prompt for word-to-French translation might read "sea otter => loutre de mer, cheese => fromage, plush => ?", with the demonstrations supplied as text and no weights changed.

GPT-3 is an autoregressive model, which predicts each next token from the tokens before it, with 175 billion parameters[1].
It is applied to every task without gradient updates or fine-tuning, with tasks and demonstrations specified purely through text[1].
Across 42 accuracy-denominated benchmarks, zero-shot performance improves steadily with model size, while few-shot performance improves more rapidly[1].
The gap between zero-, one- and few-shot performance often grows with model capacity[1].

These are experimental findings about performance trends, not a proof of a mechanism.
The authors offer two hypotheses for in-context learning: the model may recognize a task seen during training, or it may learn the task from scratch at inference time[1].
They say it is unclear which holds, and that synthetic tasks such as word scrambling seem more likely to be learned de novo[1].

The paper reports several limits.
Few-shot GPT-3 remained behind fine-tuned models on many benchmarks, and on the adversarial ANLI dataset smaller models stayed near random chance[1].
Few-shot performance also lagged on tasks that compare two sentences, which the authors partly attribute to the autoregressive design[1].
Training-data contamination is a further threat, because a bug in the filtering left some benchmark overlaps in the training data[1].

## Reasoning prompts: chain of thought, self-consistency, and search over thoughts

Direct answers fail on multi-step problems, and the standard few-shot setting, which shows only question and answer pairs, works poorly on tasks that require reasoning and often does not improve much with model scale[3].
Chain-of-thought (CoT) prompting instead adds to each exemplar a series of intermediate reasoning steps that lead to the answer[3].
In the tennis-ball exemplar, the model first computes that 2 cans of 3 balls is 6 balls, then 5 + 6 = 11, before giving the answer[3].
The authors hypothesize that intermediate tokens let the model spend more computation on harder problems; a control that emitted only dots matched the baseline, which they read as evidence that the natural-language steps themselves matter (explanation, not proven)[3].
The gain is experimental and emerges only at scale: chain of thought did not help models below about 100B parameters, and with PaLM 540B on GSM8K it more than doubled accuracy for the largest models[3].
Zero-shot CoT, which appends a 'think step by step' trigger to the question, is not covered by the primary sources of this tutorial, so any claim about its performance is outside them.

Self-consistency samples several diverse reasoning paths at a nonzero temperature, which draws varied outputs rather than a single most likely path[4, 5].
It extracts each final answer and returns the most frequent one[4, 5].
Informally, correct reasoning can reach the same answer in several ways, while mistakes tend to scatter, so the majority is more often right[5].
The vote is over whole reasoning paths, not bare answers, since voting over direct answers only averages guesses[5].
The vote share can serve as a confidence signal, but agreement is not proof, because a systematic error can be unanimous[5].

![Diagram: a question branches into several sampled reasoning paths. Each path yields a final answer. Most agree, one differs, and a majority vote returns the most frequent answer.](https://atle.dev/static/agentswarm/prompt-engineering/self-consistency-vote.svg)
*Figure 1. Look at how the paths differ but most converge on one answer, which the vote returns.*

Tree of Thoughts (ToT) generalizes CoT into a search over a tree of partial solutions, where each thought is a coherent intermediate step and the model can look ahead, evaluate and backtrack[6].
Breadth is the number of partial solutions kept at each step: ToT with breadth 5 keeps the five most promising candidates per step[6].
Game of 24 asks the model to combine four numbers with basic arithmetic to reach 24[6].
On Game of 24, GPT-4 with chain-of-thought prompting solved 4% of tasks, while ToT with breadth 5 reached 74%, an experimental result on 100 games[6].
The cost is high: running ToT requires significantly more computation than CoT, and the authors say ToT may need 5 to 100 times more generated tokens than CoT[6].
The authors note that deliberate search such as ToT might not be necessary for many tasks GPT-4 already excels at[6].

Least-to-most prompting, a related method that first asks the model to list simpler sub-questions and then solves them in order, each answer feeding the next, is cited by a practitioner guide that also reports it helps when the problem has a natural order of sub-steps[5].
That guide is commentary, not primary evidence.

## Instruction tuning and RLHF: from completing text to following instructions

A raw pretrained model is trained to predict the next token on web text, which is not the same objective as following a user's instructions helpfully and safely[7].
Asked 'Why is it important to eat socks after meditating?', GPT-3 continues with more questions and an invented answer instead of addressing the intent[7].
The authors' baseline for GPT-3 is a few-shot prefix used to 'prompt' it into an instruction-following mode (GPT-3-prompted)[7].

InstructGPT is built in three steps[7].
First, labelers write demonstrations of the desired behavior, and GPT-3 is fine-tuned on them with supervised learning[7].
Second, labelers rank model outputs, and a reward model is trained to predict which output a labeler would prefer[7].
Third, the supervised model is fine-tuned with PPO to maximize the reward model's score[7].

![Three-step pipeline: supervised fine-tuning on labeler demonstrations, training a reward model from labeler rankings, and PPO fine-tuning of the supervised model against the reward model.](https://atle.dev/static/agentswarm/prompt-engineering/instructgpt-three-steps.svg)
*Figure 2. Follow the two arrows into step three: the supervised model is the policy being tuned, and the reward model supplies the score.*

The reward model is trained on pairwise comparisons: for each prompt, labelers ranked between K = 4 and K = 9 responses, and the authors train on all $\binom{K}{2}$ comparisons from one prompt as a single batch element[7].
Here $r_\theta(x,y)$ is the scalar reward for prompt $x$ and completion $y$ under parameters $\theta$, $y_w$ is the preferred completion, $y_l$ the rejected one, $D$ the dataset of human comparisons, and $\sigma$ the sigmoid function[7].

$$
\text{loss}(\theta) = -\frac{1}{\binom{K}{2}}\,\mathbb{E}_{(x,y_w,y_l)\sim D}\left[\log\left(\sigma\left(r_\theta(x,y_w)-r_\theta(x,y_l)\right)\right)\right]
$$

Minimizing this loss pushes the preferred completion's reward above the rejected one's[7].
In the RL step, the policy is optimized against the learned reward model, and the authors add a per-token KL penalty from the SFT model at each token to mitigate overoptimization of the reward model[7].
Mixing pretraining gradients into PPO, weighted by $\gamma$, fixes performance regressions on public NLP datasets such as SQuAD and DROP[7].

$$
\text{objective}(\phi) = \mathbb{E}_{(x,y)\sim D_{\pi_\phi^{RL}}}\left[r_\theta(x,y) - \beta \log\frac{\pi_\phi^{RL}(y\mid x)}{\pi^{SFT}(y\mid x)}\right] + \gamma\,\mathbb{E}_{x\sim D_{pretrain}}\left[\log \pi_\phi^{RL}(x)\right]
$$

Here $\pi_\phi^{RL}$ is the learned policy, $\pi^{SFT}$ the supervised model, $D_{pretrain}$ the pretraining distribution, and $\beta$ and $\gamma$ set the strengths of the KL penalty and pretraining gradients[7].
The 1.3B InstructGPT model's outputs are preferred to those of the 175B GPT-3, despite having over 100x fewer parameters[7].
InstructGPT also improves truthfulness and reduces toxic outputs, with small regressions on some public benchmarks[7].
For prompt writers, zero-shot instructions now work well, and few-shot examples matter less for format than before[7].
The authors note that the model aligns to the preferences of a specific group of labelers and researchers, and that it still makes simple mistakes[7].

## Tools, structured actions and agent prompts

A chain-of-thought prompt keeps its reasoning inside the model's own text, a static black box not grounded in the outside world, so it can hallucinate facts and propagate errors through its steps[8].
Language models also lack access to up-to-date information and precise arithmetic skills[9].

ReAct interleaves free-form thoughts with actions and the observations they return, so reasoning guides the next action and observations correct the reasoning[8].
On HotpotQA and FEVER, using a Wikipedia API with search and lookup actions, ReAct beat plain action generation and was competitive with CoT[8].
On the interactive ALFWorld benchmark, ReAct outperformed imitation and reinforcement learning methods by an absolute success rate of 34%, with one or two in-context examples[8].

Toolformer takes a different route: rather than prompting, it trains the model to insert API calls[9].
Each candidate call is executed and kept only if including its result lowers the loss on the following tokens by a threshold, and the model is then finetuned on the filtered text[9].

A tool-use prompt works by fixing a text convention that a program can parse, such as the tool-name-and-input format in the chat application studied by Greshake et al[10].
The following prompt is an illustration written for this tutorial, modelled on that convention, not a reproduction of the paper's prompt.

<!-- not run: Illustrative prompt written for this tutorial; not run, and the tool names are placeholders. -->
```text
You can use tools by replying in this format:
"$tool_name $tool_input"
Available tools:
- search $query: search the web
- fetch $url: fetch the contents of a URL
When you use a tool, output nothing else.
```

Because the output follows a fixed pattern, the calling program can parse each line, run the named tool, and return the result as an observation.
Native function-calling and JSON or structured-output modes are outside these sources, so they are described only by analogy: they constrain the output to a schema the program can parse.
Text a model retrieves can steer which tool calls it makes, the risk Greshake et al. demonstrate[10].

DSPy expresses such a prompt as a typed signature, a declared set of input and output fields, and a module such as Predict generates the prompt from it[11].
Because the program states its fields rather than their wording, the same signature can be recompiled into a new prompt for another model[11].

## Which techniques does the evidence support, and when?

The evidence does not support one reasoning technique for every task, so the choice starts with the kind of problem[12].
Few-shot examples are strongest for fixing output format and label space, but their results are sensitive to wording and example order, a brittleness covered in the section on why prompts are brittle[2, 13].
Across a meta-analysis of over 100 papers and experiments on 20 datasets and 14 models, chain of thought (CoT) gave strong benefits primarily on math or logic tasks, with much smaller gains elsewhere (experimental)[12].
Much of the CoT gain comes from symbolic execution, and a formal plan run by an external program outperforms CoT on the same problems[12].

Self-consistency samples several reasoning paths and returns the most common final answer[4].
It votes over reasoning paths rather than bare answers, since sampling direct answers and voting does little[5].
It needs answers that can be compared and costs k times as many samples; the vote share is a confidence signal, though a systematic error can be unanimous[5].
Tree of Thoughts adds exploration and backtracking over intermediate thoughts, and on Game of 24 it raised GPT-4's success from 4% with CoT to 74%[6].
The paper motivates search by the limits of left-to-right decoding on tasks needing exploration, strategic lookahead, or where initial decisions matter[6].

- Check whether the task is symbolic: if it can be written as equations or logic, a program or solver is usually better than CoT[12].
- Check whether answers can be voted on: for a number, date or label, sample three to five paths; for free text, voting does not apply[5].
- Check the token cost: outside symbolic tasks CoT gives little benefit, and cheaper strategies often perform similarly[12].

The Promptise and Prompting Guide pages are practitioner commentary, not primary evidence, so check their self-consistency claims against the original paper[5, 4].

## Why prompts are brittle: wording, example order and format

Prompt formatting looks like a cosmetic choice, but it can move accuracy a great deal[13].
Take a passage-classification task in which the model assigns a short passage to one of four stereotype types: gender, profession, race, or religion[13].
A one-shot prompt has one labelled example, then the new passage, with the label to be predicted after the last field[13].

```text
Passage: <one example passage>
Answer: <its stereotype type>
Passage: <new passage>
Answer:
```

The authors keep the content fixed and change only separators, spacing or casing, producing variants such as 'Passage <text>' with no colon, or 'PASSAGE:' and 'ANSWER:' in capitals[13].
For LLaMA-2-13B, accuracy differences between equivalent formats reach up to 76 points[13].
This sensitivity persists with larger models, more shots and instruction tuning, an experimental finding rather than a proof[13].
Example order matters too: in Zhao et al.'s SST-2 experiments, permuting four training examples moved GPT-3 2.7B from near chance (54.3%) to 93.4%[2].
The authors attribute this to majority label bias, recency bias and common token bias, an explanation they support with experiments rather than prove[2].
Each bias shifts the model's output distribution toward certain answers[2].

The correction is contextual calibration, which needs no labelled data[2].
First, feed the model the prompt with a content-free input such as 'N/A' and record its probabilities over the label names; call this vector $\hat{p}$, the bias estimate[2].
Second, for a test input, let $p$ be the model's probabilities over the same label names, which are shifted by the same biases that shape $\hat{p}$[2].
Third, rescale each label by dividing by its bias: with $W = \mathrm{diag}(\hat{p})^{-1}$, the calibrated scores are $Wp$, and the prediction is the argmax of $Wp$[2].
Dividing by $\hat{p}$ makes the content-free input come out uniform across labels, because that input carries no task signal, so any non-uniform score it receives is bias[2].
Zhao et al. report that this improves mean accuracy and reduces variance across training sets in most cases, though it does not remove the need to engineer prompts[2].

![Diagram of two paths through the same prompt: an N/A input yields a bias estimate, a test input yields label probabilities, and dividing one by the other gives calibrated scores whose argmax is the prediction.](https://atle.dev/static/agentswarm/prompt-engineering/contextual-calibration-steps.svg)
*Figure 3. The content-free input gives $\hat{p}$, which rescales the test input's $p$ into $Wp$.*

The practical lesson is to test a range of plausible formats and report the spread rather than a single number[13].

## Prompt injection and how to mitigate it

Prompt injection exists because a language model consumes one undifferentiated stream of text, so it cannot reliably tell instructions from data[14].
In direct injection the user is the attacker; in indirect injection the attacker plants instructions in content the application retrieves, and the user is an unwitting victim[14].
Greshake et al. show that prompts hidden in retrieved content such as web pages can steer an integrated model, with threats including data theft, worming, multi-stage payloads and manipulated outputs, demonstrated on Bing Chat and synthetic applications[10].
Adding 'avoid prompt injections' to the system prompt had only modest effects in Hines et al.'s experiments[14].

The first mitigation, spotlighting, transforms untrusted input so that its provenance is more salient to the model; it is a prompt-level technique, not a guarantee[14].
Spotlighting has three forms: delimiting marks the start and end of the input with special tokens, datamarking interleaves a marker token through the input's whitespace, and encoding transforms the input with a known encoding such as base64[14].
Attack success rate (ASR) is measured on the authors' synthetic corpus of 1000 documents[14].
On that corpus, datamarking reduced GPT-3.5-Turbo's ASR from about 50% to below 3%[14].
Using GPT-3.5-Turbo, encoding gave the lowest ASRs across tasks, reducing ASR to 0.0% in document summarization and to 1.8% in Q&A[14].
The authors recommend encoding only for high-capacity models such as GPT-4, and they do not recommend delimiting, which an attacker who knows the delimiters can bypass[14].
These results are experimental, and the authors admit they lack a clear understanding of why spotlighting helps[14].
Their telephone-signaling analogy suggests a separate control channel, but the authors note that this is not feasible in any straightforward way for current language models[14].

Beurer-Kellner et al. propose design patterns that constrain agents so that untrusted input cannot trigger consequential actions, aiming at provable resistance to prompt injection[15].
They present the patterns as a trade-off between agent utility and security, and note that heuristic defenses provide no guarantees[15].
In the action-selector pattern the LLM only chooses from predefined tool calls, and action results never feed back into the agent[15].
Plan-then-execute fixes a sequence of tool calls before untrusted data is read, though it does not prevent all prompt injections[15].
The dual LLM pattern separates a privileged LLM, which plans and uses tools but never processes untrusted data, from a quarantined LLM that processes text without tools[15].
A quarantined LLM can still produce attacker-controlled output, so these patterns are not a complete solution[15].

![Diagram with a privileged LLM connected to tools and never seeing untrusted data, and a quarantined LLM that reads untrusted data and has no tools, with a warning that its output can still be attacker-controlled.](https://atle.dev/static/agentswarm/prompt-engineering/dual-llm-pattern.svg)
*Figure 4. Untrusted data reaches only the quarantined model, and only the privileged model touches tools.*

## Why prompts overfit to one model and do not transfer

Format effects do not transfer cleanly between models.
Sclar et al. report that format performance only weakly correlates between models, which puts into question comparing models with one arbitrarily fixed prompt format[13].
Their experiments also show that formats yielding high performance for one model may not yield high performance for another[13].
Zhao et al. report that GPT-3's accuracy varies with prompt format, training examples and their order, and that the bias toward certain answers comes from majority label, recency and common token effects[2].
A plausible explanation, which is a hypothesis and not proven, is that each model has learned different surface associations from pretraining and tuning.

- Re-test prompts on every model or version upgrade, since a prompt validated on one model is not validated on another.
- Measure prompts across several plausible formats and report the range, rather than a single format[13].
- Prefer explicit instructions to phrasing that exploits a quirk of one model, since quirks are the most likely to break on transfer.
- Design for portability: a DSPy signature states what a module must do, and a pipeline is recompiled against a metric rather than rewritten by hand[11].

## Evaluating prompts and optimizing them automatically

Evaluation needs a metric that scores each output and a development split for comparing prompts, and the final number should come from a held-out test split[11].
The DSPy authors report extensive comparisons on the development set to avoid overfitting on the test set, and they evaluate only promising representatives on test[11].
Sclar et al. argue that a single prompt format is not enough, because meaning-preserving formatting choices can shift accuracy by large amounts, so results should be reported as a range across plausible formats[13].
Their method, FormatSpread, estimates that interval without access to model weights[13].
Benchmarks also need checking for contamination, since Brown et al. found several benchmarks overlapped heavily with their training data[1].

DSPy replaces hand-written prompt strings with modules, each defined by a signature such as "question -> answer", and a compiler that optimizes the pipeline against a metric[11].
The optimizer is called a teleprompter[11].
A teacher program is a run of the pipeline used to generate candidate demonstrations, and a trace is the recorded inputs and outputs of each module in one run[11].
The simplest teleprompter, BootstrapFewShot, runs a teacher program on training inputs and keeps only the traces that help the pipeline pass the metric, a rejection-sampling-like procedure[11].
The surviving traces become few-shot demonstrations, so labels are needed only for the final output that the metric checks[11].
The case for this over hand-written templates is that such strings can be brittle and unscalable, and recompiling a declarative program for a new pipeline avoids annotating new data[11].
The gains are shown on two case studies, math word problems with GSM8K and multi-hop question answering with HotPotQA, where bootstrapped pipelines outperformed standard few-shot prompting on GPT-3.5 and llama2-13b-chat[11].
These are demonstrations on a few tasks, not a general proof, and the method needs a metric and training inputs, which many applications lack.

## Does prompting still matter with reasoning models?

The primary papers say little about reasoning models, so this section separates what the sources support from commentary and inference.
Sprague et al. found that chain-of-thought helps mainly on math and symbolic reasoning, and that much of its gain comes from symbolic execution[12].
The Promptise guide, which is practitioner commentary and not primary evidence, argues that with reasoning models, raising reasoning effort is usually cheaper than sampling five calls for self-consistency[5].
The primary papers do not study o1-style models or extended thinking, so claims about them rest on that commentary alone.
Explicit step-by-step instructions, few-shot CoT exemplars and self-consistency voting therefore look less necessary and more costly for models that reason natively, which is our inference, not a tested result.
Clear task and constraint specification, output format, tool descriptions and evaluation remain necessary.
The Promptise guide notes that agreement is not correctness, so a vote share should be checked against an independent check such as code, a calculator or a lookup[5].
Agents that have ingested untrusted input must be constrained so that the input cannot trigger consequential actions, and general-purpose agents built on current language models are unlikely to offer reliable safety guarantees[15].

## Side-by-side comparison of the main approaches

The table compares the approaches on the attributes that matter in practice, and its evidence column matters most.
The design patterns for securing agents are presented as design arguments with case studies, not as experiments[15].

| Approach | Problem it addresses | How it works | Evidence level | Cost | Where it helps | Where it fails or is brittle |
|---|---|---|---|---|---|---|
| Zero/few-shot prompting | Thousands of labelled examples per task | Instruction plus demonstrations in context, no weight updates | Experimental (GPT-3) | Prompt tokens | Tasks given a few examples | Far behind fine-tuning on some tasks[1] |
| Self-consistency | A single reasoning path can err | Sample several chains of thought, take the majority final answer | Experimental | Multiple sampled chains | Tasks with a limited output space | Needs a limited output space to vote over[6] |
| Chain of thought | Direct answers fail on multi-step problems | Exemplars include intermediate reasoning steps | Experimental (PaLM 540B) | More output tokens | Math word problems | Gain appears only near 100B parameters[3] |
| Tree of Thoughts | Left-to-right decoding cannot explore or backtrack | Search over thoughts with self-evaluation | Experimental (GPT-4, three tasks) | Many more model calls | Search tasks such as Game of 24 | Costly; not needed for many tasks[6] |
| Instruction tuning and RLHF | Pretrained models continue text rather than follow intent | Supervised tuning, reward model, then PPO against the reward | Experimental (InstructGPT) | Training cost; cheap zero-shot use | Zero-shot instructions, truthfulness | Follows one labeler group; simple mistakes[7] |
| ReAct and tool use | Hallucination, no fresh facts | Interleaved Thought, Action and Observation steps | Experimental (PaLM 540B) | Extra environment calls | Knowledge-intensive QA, interactive tasks | Unhelpful search derails reasoning[8] |
| DSPy compilation | Hand-written prompt templates are brittle | Signatures compiled against a metric by bootstrapping demonstrations | Experimental (case studies) | Compile-time LM calls | Math word problems, multi-hop QA | Needs a metric and training inputs[11] |
| Spotlighting (defense) | Model cannot tell instructions from data | Delimit, datamark or encode untrusted text in the prompt | Experimental (GPT family) | Low; prompt-level change | Sharp attack-success cuts in tests | Not a guarantee; encoding fails on weaker models[14] |
| Design patterns (defense) | Untrusted data steering actions | Constrain agent: action-selector, plan-then-execute, dual LLM | Design argument, not experiments | Lost utility, more architecture | Agents with tools and untrusted input | Does not stop all user-prompt injections[15] |

Spotlighting lowers risk empirically, whereas the design patterns limit what injected text can cause[14, 15].

## Summary and questions to check your understanding

The arc runs from specifying a task in a prompt, to asking for reasoning, to relying on instruction-tuned models, to giving models tools and defending them against injected text[1, 3, 7, 10].
Several lessons follow from the evidence.
Use chain-of-thought prompting selectively, since its gains are concentrated on math and symbolic tasks[12].
Evaluate each prompt across several formats and report the spread, because format changes can shift accuracy greatly[13].
Separate untrusted data from control flow, since the design patterns for agents constrain what injected text can cause[15].

- Why does few-shot ordering change accuracy, and how does contextual calibration help[2]?
- When would chain of thought not help[12]?
- Why does self-consistency vote over reasoning paths rather than over bare answers[4, 5]?
- What stops an instruction hidden in a web page from controlling an agent[14, 15]?
- Why might a prompt tuned on one model fail on another[13, 11]?
- Which techniques are least necessary with reasoning models[5, 12]?

## References

1. Brown, T. B., Mann, B., Ryder, N., Subbiah, M., Kaplan, J., Dhariwal, P., Neelakantan, A., Shyam, P., Sastry, G., Askell, A., et al. (2020). *Language Models are Few-Shot Learners*. arXiv preprint 2005.14165. Cited at pages 1, 3, 5, 6, 9, 21, 33, 34.
2. Zhao, T. Z., Wallace, E., Feng, S., Klein, D., Singh, S. (2021). *Calibrate Before Use: Improving Few-Shot Performance of Language Models*. arXiv preprint 2102.09690. Cited at pages 1, 3, 4, 5, 7.
3. Wei, J., Wang, X., Schuurmans, D., Bosma, M., Ichter, B., Xia, F., Chi, E., Le, Q., Zhou, D. (2022). *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models*. arXiv preprint 2201.11903. Cited at pages 1, 2, 4, 5, 6.
4. promptingguide.ai (n.d.). [*Self-Consistency*](https://www.promptingguide.ai/techniques/consistency). promptingguide.ai (guide).
5. Promptise Team (2025). [*Self-Consistency and Least-to-Most Prompting*](https://www.promptise.com/guides/view/chain-of-thought-evolved-self-consistency-and-least-to-most). promptise.com (guide).
6. proceedings.neurips.cc (2023). [*Tree of Thoughts: Deliberate Problem Solving*](https://proceedings.neurips.cc/paper/2023/file/271db9922b8d1f4dd7aaef84ed5ac703-Paper-Conference.pdf). proceedings.neurips.cc (scholarly). Cited at pages 1, 2.
7. Ouyang, L., Wu, J., Jiang, X., Almeida, D., Wainwright, C. L., Mishkin, P., Zhang, C., Agarwal, S., Slama, K., Ray, A., et al. (2022). *Training language models to follow instructions with human feedback*. arXiv preprint 2203.02155. Cited at pages 1, 2, 3, 8, 9, 16.
8. Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., Cao, Y. (2022). *ReAct: Synergizing Reasoning and Acting in Language Models*. arXiv preprint 2210.03629. Cited at pages 1, 2, 3.
9. Schick, T., Dwivedi-Yu, J., Dessì, R., Răileanu, R., Lomelí, M., Hambro, E., Zettlemoyer, L., Cancedda, N., Scialom, T. (2023). [*Toolformer: Language Models Can Teach Themselves to Use Tools*](https://proceedings.neurips.cc/paper_files/paper/2023/file/d842425e4bf79ba039352da0f658a906-Paper-Conference.pdf). neural information processing systems.
10. Greshake, K., Abdelnabi, S., Mishra, S., Endres, C., Holz, T., Fritz, M. (2023). *Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection*. arXiv preprint 2302.12173.
11. Khattab, O., Singhvi, A., Maheshwari, P., Zhang, Z., Santhanam, K., Vardhamanan, S., Haq, S., Sharma, A., Joshi, T. T., Moazam, H., et al. (2023). *DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines*. arXiv preprint 2310.03714.
12. Sprague, Z., Yin, F., Rodriguez, J. D., Jiang, D., Wadhwa, M., Singhal, P., Zhao, X., Ye, X., Mahowald, K., Durrett, G. (2024). *To CoT or not to CoT? Chain-of-thought helps mainly on math and symbolic reasoning*. arXiv preprint 2409.12183. Cited at pages 1, 2, 9.
13. Sclar, M., Choi, Y., Tsvetkov, Y., Suhr, A. (2023). *Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design or: How I learned to start worrying about prompt formatting*. arXiv preprint 2310.11324. Cited at pages 1, 2.
14. Hines, K., Lopez, G., Hall, M., Zarfati, F., Zunger, Y., Kiciman, E. (2024). *Defending Against Indirect Prompt Injection Attacks With Spotlighting*. arXiv preprint 2403.14720.
15. Beurer-Kellner, L., Buesser, B., Creţu, A., Debenedetti, E., Dobos, D., Fabian, D., Fischer, M., Froelicher, D., Grosse, K., Naeff, D., et al. (2025). *Design Patterns for Securing LLM Agents against Prompt Injections*. arXiv preprint 2506.08837.
