# Data for AI Systems: A Practical Tutorial on Collecting, Cleaning, Labelling, Synthesizing and Mixing Training Data

## Why data is an engineering problem, and what a pipeline looks like

Model size is not the only lever: the data a model sees shapes what it learns, and curation choices can change downstream performance a great deal[1].
For a fixed compute budget, model size and training tokens should be scaled equally, so the amount of data matters as much as model size[2].

A pretraining pipeline built from web crawl snapshots has stages, each preventing a specific failure.
Collection gathers snapshots from Common Crawl, a publicly available and continually updated collection of website snapshots, because running a web scraper at scale needs significant resources and expertise[1].
Text extraction avoids the boilerplate and menu text that WET files retain, so FineWeb extracted text from WARC files with trafilatura[1].
Language identification keeps the target language, and URL blocklists remove adult content[1].
Quality filtering removes unnatural text such as boilerplate and gibberish, which can harm a language model's performance[1].
Deduplication removes repeated content such as mirrors and templated pages, which has been correlated with better performance and less memorization[1].
Mixing sets the proportions of the sources, a choice covered in the section on data mixtures.
Training consumes the mixture, so any flaw left by earlier stages ends up in the model's weights.
Decontaminated evaluation removes overlap between training data and benchmarks, so that scores are not inflated by train-test overlap[3].

![Flow diagram of eight boxes from collection through extraction, filtering, deduplication, mixing and training to decontaminated evaluation, each labelled with the failure it prevents.](https://atle.dev/static/agentswarm/data-for-ai/pretraining-pipeline-stages.svg)
*Figure 1. Read left to right: each stage exists to stop one failure, and whatever earlier stages leave behind reaches training.*

The ablation, which trains small models that differ only in the data and compares them on benchmarks, is the method FineWeb used to test its design choices[1].
The source describes its design of FineWeb as primarily empirical, built through a series of such data ablation experiments at each stage of the pipeline[1].
FineWeb, a 15-trillion token dataset, was built from 96 Common Crawl snapshots by applying text extraction, base filtering, per-crawl MinHash deduplication, C4 filters and custom heuristic filters[1].

## Collecting and cleaning: extraction, filtering and quality classifiers

Raw web text comes from Common Crawl, a publicly available and continually updated collection of website snapshots that has run since 2007[1].
Extraction quality matters: WET files, which are text-only versions of pages, kept too much boilerplate and menu text, so the FineWeb team extracted text from the full WARC files with the trafilatura library, which gave a clearly more performant model[1].

Base filtering removes content unlikely to be useful: a blocklist removes adult content, a fastText classifier keeps English text with a score of at least 0.65, and quality and repetition filters from MassiveText are applied with their original thresholds[1].
As a starting point to the filtering, this base pipeline gave a performance uplift[1].

Heuristic quality filters act on document statistics, such as the fraction of lines ending with punctuation, the fraction of characters in duplicated lines, and the fraction of short lines[1].
Three of 16 candidate filters, chosen from histograms of over 50 statistics, together removed about 22% of tokens and raised the aggregate score by about 1% in 28B-token ablations[1].
The C4 terminal punctuation filter gave the biggest single boost but removed around 30% of tokens, so it was dropped[1].

Design choices are tested by ablation: models with identical architecture are trained on different versions of the data for an equal number of tokens and compared on average benchmark scores[1].
Each filtering comparison averaged two models trained on different random subsets with different seeds, to reduce noise from data sampling[1].

FineWeb-Edu applies a model-based filter that uses a strong model's annotations as labels for training a cheaper classifier that can then score data at scale[1].
Llama-3-70B-Instruct scored 460,000 sampled webpages for educational quality on a scale from 0 to 5, and a linear regression on a frozen embedding model was trained on 410,000 of these annotations and validated on 50,000, treating the LLM labels as ground truth[1].
A minimum threshold of 3 was chosen because it gave the best trade-off between performance on knowledge- and reasoning-intensive benchmarks and performance on other benchmarks such as HellaSwag[1].
At that threshold the F1 score on the validation set was 82%, and applying the classifier to 15 trillion tokens took 6,000 H100 GPU hours[1].
In a 1.71B-model ablation on 350 billion tokens, MMLU accuracy rose from 33% to 37% and ARC from 46% to 57%[1].
The classifier also shifts topics, favouring education and history while down-sampling business, finance and law[1].

Filtering trades quality against volume: FineWeb-Edu keeps 1.3 trillion tokens, against 15 trillion for FineWeb[1].
Removing data is not free: the terminal punctuation filter helped most on its own but removed too much data, and global deduplication did not outperform per-snapshot deduplication, so more aggressive processing is not always better[1].
The FineWeb authors state that most of their experiments were run at a smaller scale due to computational constraints[1].

## Deduplication: exact, near-duplicate and what it does to models

Duplicates arise on the web because aggregators, mirrors and templated pages repeat the same content across domains and pages[1].
Lee et al. found a 61-word sentence repeated 61,036 times verbatim in the C4 training set and 61 times in its validation set[3].
Near-duplicates are subtler: documents identical except for names, places, dates or prices differ by a few words, so exact string matching misses them[3].

The first tool, exact substring matching, builds a suffix array, a sorted list of all suffixes of the concatenated dataset, in which repeated spans appear as neighbouring entries sharing a long prefix[3].
The authors remove verbatim spans of at least 50 BPE tokens, so only part of a document can be removed[3].
The second tool, NearDup, compares whole documents with MinHash, which approximates pairwise similarity without comparing every pair directly[3].

Lee et al. represent each document by its set of n-grams, and the Jaccard index of two documents is the size of the intersection of their sets divided by the size of their union: $J(d_i,d_j)=|d_i\cap d_j|/|d_i\cup d_j|$, where $d_i$ and $d_j$ are the n-gram sets of documents $i$ and $j$[3].
Take two sentences of 7 words each that differ by one word, such as 'the cat sat on the mat today' and 'the dog sat on the mat today'.
Each such sentence has 3 5-grams, so their union has $3 + 3 - 1 = 5$ elements; since their 5-gram sets share 'sat on the mat today' only, the intersection has 1 element, giving a Jaccard index of $1/5 = 0.20$.
MinHash hashes each n-gram and keeps the smallest hashes as the document's signature, and there are several ways to build estimators of the Jaccard index from such signatures[3].
Signatures are split into $r$ buckets of $b$ hashes each, and two documents are a potential match if they share the same value in at least one bucket[3].
The probability that two documents are considered a potential match is $1-(1-s^b)^r$, where $s$ is their Jaccard index, $b$ the hashes per bucket and $r$ the number of buckets[3].
Lee et al. use $b=20$ and $r=450$, and confirm candidate pairs with edit similarity above 0.8[3].
FineWeb uses 112 hash functions in 14 buckets of 8, targeting documents at least 75% similar, and keeps one random document per duplicate cluster[1].

![Diagram of two similar documents turned into n-gram sets, then hash signatures split into buckets, with one matching bucket highlighted, followed by confirmation and keeping one document per cluster.](https://atle.dev/static/agentswarm/data-for-ai/minhash-near-duplicate-matching.svg)
*Figure 2. Follow the two example sentences from n-gram sets to signatures to buckets; one shared bucket makes them a candidate pair.*

Shown by experiments, deduplication reduces memorization: over 1% of tokens emitted unprompted by a model trained on original C4 belong to memorized 50-token sequences, about ten times fewer after deduplication[3].
Deduplication also reduces train-test overlap, which affects over 4% of the validation set of standard datasets[3].
Deduplicated models reach the same or better accuracy with fewer training steps, without a rise in perplexity[3].
Applying MinHash globally across all 96 snapshots removed up to 90% of the oldest snapshots' data and gave only a modest uplift[1].
Deduplicating each snapshot independently matched RefinedWeb, and FineWeb adopted this choice[1].
The FineWeb authors hypothesise that the gain comes from removing large clusters of duplicates, so more deduplication is not always better[1].
Semantic, embedding-based deduplication is not developed in these sources.

## Labelling and annotation: preference data, label noise and keeping quality high

In fine-tuning, annotation supplies the examples that tell a pretrained model which behaviour is wanted[4].
InstructGPT collected labeler demonstrations for supervised fine-tuning, then collected rankings of model outputs, which were used for further fine-tuning with reinforcement learning from human feedback[4].
About 40 contractors were hired, and the authors screened them with a test designed to measure how well they identified sensitive content[4].
The authors selected labelers who agreed with researchers on flagging sensitive speech and on rankings, using soft cutoffs of 75% agreement on flagging and comparisons and a 6/7 demonstration score[4].
The authors collaborated closely with labelers through onboarding, detailed written instructions and a shared chat room[4].
Training labelers agreed with each other 72.6 ± 1.5% of the time, and held-out labelers 77.3 ± 1.3%, compared with 73 ± 4% between researchers in an earlier summarization study[4].
High agreement is reassuring but does not prove that labels are right, and the authors note that how models should behave where humans disagree remains open[4].

Label noise is the problem that a recorded label differs from the true label; the survey by Song et al. treats it for classifiers with a softmax output[5].
Let $\tilde{y}$ be the noisy label, $y$ the true label, and $T_{ij}=p(\tilde{y}=j \mid y=i)$ the probability that true label $i$ is recorded as $j$, so the matrix $T$ of these entries is the noise transition matrix[5].
Noise is symmetric (uniform) with noise rate $\tau$ when $T_{ii}=1-\tau$ and each wrong label is equally likely, and asymmetric (label-dependent) when a true label is more likely to be mislabelled into particular labels[5].
Real-world noise rates are reported to range from 8.0% to 38.5%[5].
Deep networks overfit noisy labels: they can fit an entire training set with any ratio of corrupted labels, which then generalizes poorly[5].
In the survey's Figure 1, training accuracy on CIFAR-100 with 40% symmetric noise rises towards 100%, while test accuracy stays well below the model trained on clean data[5].
Networks first learn simple patterns and only later overfit noisy ones, so small-loss examples are commonly treated as clean[5].

The survey groups robust training methods into five families[5].
Robust architectures add a noise adaptation layer that models the transition matrix, but this family cannot identify false-labelled examples and its estimates are poor when the noise rate is high[5].
Robust regularisation, such as label smoothing or mixup, improves generalisation without reducing representational capacity[5].
Robust loss functions, such as mean absolute error, are noise-tolerant only under stated conditions and perform well only in simple cases with few classes[5].
Loss adjustment adjusts the loss of every example, allowing full exploration of the data, but errors from false correction accumulate, especially with many classes or many mislabelled examples[5].
Sample selection trains only on examples judged clean, often by small loss, but it discards all unselected examples and accumulates error when classes are ambiguous[5].

Label smoothing replaces the one-hot label with $\bar{y}(i)=(1-\alpha)\,[\tilde{y}=i]+\alpha/c$, where $[\cdot]$ is the Iverson bracket (1 if the statement holds, 0 otherwise), $\alpha\in[0,1]$ is the smoothing degree and $c$ is the number of classes[5].
The smoothed target keeps most probability on the given label and spreads $\alpha/c$ over the others[5].
The survey is mostly about image classification, so transfer to language data is the reader's judgement[5].

## Synthetic data and its risks, including model collapse

Synthetic data is text that a model generates and that is then used to train another model, or a later version of the same model[6].
It is attractive when human-written data is scarce, because collecting human instruction data is costly and often lacks diversity[7].

Self-Instruct is a concrete recipe for generating instruction data with a language model itself, starting from 175 human-written seed tasks[7].
Each generated instruction is classified as a classification task or not, and instances are generated input-first or, for classification tasks, output-first, because input-first tended to produce inputs biased toward one label[7].
A new instruction is kept only if its ROUGE-L similarity (a measure of word-sequence overlap) with every existing instruction is below 0.7, and heuristics remove invalid generations[7].
Applied to GPT3, the pipeline produced 52,445 instructions, and fine-tuning gave a 33% absolute improvement on SUPER-NATURALINSTRUCTIONS over the original model[7].
Quality is the weak point: in a review of 200 sampled instructions, 92% described a valid task, but only 58% of outputs were correct and acceptable[7].

Model collapse is a degenerative process in which models trained on data produced by earlier generations forget the true data distribution[6].
In early collapse the model loses the tails of the distribution, while in late collapse it converges to a distribution with little resemblance to the original, often with very small variance[6].
The authors identify statistical approximation error, from finite samples, as the primary cause, and functional approximation error as secondary[6].
Functional approximation error has two forms: functional expressivity error, where the model class cannot represent the true distribution (for example, fitting a mixture of two Gaussians with one Gaussian), and functional approximation error proper, where the fitted model puts non-zero likelihood outside the support of the original data[6].

![Diagram of successive model generations trained on each other's samples, with the distribution losing its tails and then narrowing, and a dashed arrow from original human data showing the mitigation.](https://atle.dev/static/agentswarm/data-for-ai/model-collapse-generations.svg)
*Figure 3. Each arrow is a new fit on samples from the previous model: the tails vanish first, then the variance. The dashed arrow shows original data being kept in.*

The intuition is easiest to see for a one-dimensional Gaussian $\mathcal{N}(\mu,\sigma^2)$, where each generation is fitted to samples drawn from the previous fit[6].
With $M$ samples per generation, the mean and variance are estimated by $\mu_{i+1}=\frac{1}{M}\sum_j X^i_j$ and $\sigma^2_{i+1}=\frac{1}{M-1}\sum_j (X^i_j-\mu_{i+1})^2$, where $X^i_j$ is sample $j$ of generation $i$[6].
With the variance held fixed, the variance of the estimated mean $\mu_n$ grows linearly in $n$, the same scaling as a Gaussian random walk[6].

$$
\mathrm{Var}(\mu_n) \approx \frac{\sigma^2}{M}\,n, \qquad \mathbb{E}(\mu_n)=\mu
$$

Tails disappear first because a rare state with probability $q$ is missed by a sample of $M$ draws, and when $q \le 1/M$ its expected count is below 1[6].
The theoretical argument is proved only for simple models: a discrete distribution with exact approximation, and a single-dimensional Gaussian, plus a lower bound that rests on stated assumptions[6].
For Gaussian mixture models and variational autoencoders trained from scratch, the evidence is experimental: they lost their tails and collapsed toward low-variance estimates[6].
For language models, the authors fine-tuned OPT-125m on wikitext2 across generations and observed degraded performance and a longer tail of improbable sequences; this is experimental, not proved[6].

The mitigation the authors propose is to keep access to original human-generated data, since learning the tails requires real data[6].
In experiments, preserving 10% of the original data each generation led to only minor degradation, compared with larger loss when no original data was kept[6].

## Benchmark contamination: what it is, how to detect it, how to reduce it

Benchmark data contamination (BDC) occurs when a language model inadvertently sees evaluation benchmark information during training or fine-tuning, which leads to inflated scores that do not reflect its true capabilities[8].
The survey separates four levels of exposure: semantic, information (metadata or label distributions), data (test content without labels) and label (full exposure, including labels, which allows direct memorization)[8].
Detection gets harder as exposure becomes more abstract, so label-level leakage is the easiest to find and the most damaging[8].
Deduplication work found the same problem: validation examples with near-duplicates in the training set got lower perplexity (how surprised the model is by a text) than unique examples[3].

The survey groups detection methods into matching-based and comparison-based families[8].
Matching-based methods look for overlap between training and evaluation data, by inspecting the data or by n-gram overlap, such as the 13-gram overlap that Brown et al. associated with GPT-3 as a sign of contamination[8].
Membership inference tests whether the model reproduces a given text it was trained on, and example generation prompts the model to produce task examples that can be checked for overlap[8].
Comparison-based methods compare model outputs with the evaluation data by similarity, output distribution, perplexity or generation order[8].
Chronological analysis compares performance on datasets released before and after the training cutoff, so a drop after the cutoff suggests earlier exposure[8].
Matching needs access to training data, which is often impractical for proprietary models, and string matching misses paraphrased leakage[8].
Comparison-based methods need substantial computation, and chronological analysis cannot be applied to datasets without temporal information[8].

Mitigation falls into three groups: curating new data, refactoring existing data and benchmark-free evaluation[8].
Private and dynamic benchmarks keep evaluation data off the public web or refresh it over time, though new data is uncontaminated only until it enters a future pre-training corpus[8].
LLM-as-judge and human evaluation avoid fixed benchmarks, but a judge model may itself be contaminated[8].
The survey considers removing contamination risk entirely impracticable[8].

The detection and mitigation methods above are surveyed experimental work[8].
The one provable-style result reported is Oren et al.'s statistical test, which compares the likelihood of a benchmark's canonical ordering with a shuffled version and suggests that provable guarantees of test set contamination are possible[8].

## Data mixtures for pretraining and fine-tuning

A pretraining corpus is usually a mixture of several domains, such as web texts, academic papers and code, and the proportion of each domain is a tunable parameter[9].
Most practice tunes these proportions by heuristics, upsampling domains judged high quality or underrepresented, and such choices are hard to predict before a training run[9].

Data mixing laws are functional relationships that predict model performance from the mixture proportions $r_1,\dots,r_M$ of $M$ domains[9].
A monotonic relationship between losses and the proportion of any domain would indicate that a lopsided mixture can achieve minimum loss without endeavors to balance domain proportions, which contradicts the practice[9].
The validation loss on domain $i$ is modelled as an exponential of a linear combination of the proportions[9].

$$
L_i(r_1,\dots,r_M) = c_i + k_i \exp\left(\sum_{j=1}^{M} t_{ij} r_j\right)
$$

Here $i$ indexes the validation domain whose loss is predicted, $j$ indexes the training domain whose proportion is $r_j$, and $c_i$, $k_i$ and $t_{ij}$ are parameters to fit[9].
The constant $c_i$ is loss that no change of mixture can reduce, and a negative $t_{ij}$ means training data from domain $j$ lowers the validation loss on domain $i$[9].
The form was found by conjecture and then verification, and the authors selected the candidate with low fitting error and fewer coefficients[9].

Fitting the mixing law directly at the target size is too expensive, so the authors nest it with scaling laws[9].
The pipeline trains small models on each candidate mixture, fits a power law in training steps and one in model size, and then fits the mixing law to the predicted losses at the target scale[9].
For a 1B model trained on 100B tokens of RedPajama, the optimized mixture reached the default mixture's performance at 0.73 of the steps and ended at a loss comparable to the default mixture trained with 48% more steps[9].
In continual pretraining of a 70M model on a mix of the Pile and Python code, the same form predicted the critical proportion that keeps loss on the original data unchanged[9].
Using repeated mixing-law stages as a dynamic data schedule is presented as an outlook, not as a demonstrated result[9].

InstructGPT's demonstrations and rankings came from labeller-written prompts and prompts submitted to the OpenAI API, and its reinforcement learning updates were mixed with updates that increase the log likelihood of the pretraining distribution (PPO-ptx), which greatly reduces performance regressions on public NLP datasets without compromising labeller preference scores[4].
LIMA fine-tunes a 65B LLaMa model on 1,000 curated prompts and responses, and its responses were equivalent or preferred to GPT-4's in 43% of human comparisons[10].
Ablations on a 7B model show that scaling up input diversity and output quality has measurable positive effects, while doubling the Stack Exchange examples did not improve response quality[10].
The Superficial Alignment Hypothesis, that knowledge is learned almost entirely in pretraining and alignment teaches the style of interaction, is the authors' hypothesis, supported by experiments[10].
The sources do not develop curriculum learning or fixed dynamic schedules beyond the multi-stage outlook above[9].

## Data versus model size: scaling laws and compute-optimal training

For a fixed compute budget, a practitioner must choose between a larger model trained on fewer tokens and a smaller model trained on more[2].
Training compute is approximated as $C \approx 6ND$, where $C$ is the total FLOPs, $N$ the number of parameters and $D$ the number of training tokens[2].
Hoffmann et al. compute FLOPs with their own detailed breakdown and find the differences from this approximation very small, so they do not impact their analysis[2].

The loss is modelled as $\hat{L}(N,D)=E+\frac{A}{N^{\alpha}}+\frac{B}{D^{\beta}}$, a form motivated by a classical risk decomposition[2].
Here $E$ is the irreducible loss, the entropy of natural text; $A/N^{\alpha}$ is the finite-model penalty for a transformer with $N$ parameters that underperforms the ideal generative process; and $B/D^{\beta}$ is the finite-data penalty, since training takes only a finite number of steps on a sample of the data[2].
Fixing model sizes and varying tokens gave exponents $a=0.50$ and $b=0.50$ for $N_{opt}\propto C^a$ and $D_{opt}\propto C^b$[2].
IsoFLOP profiles gave $a=0.49$ and $b=0.51$, and the parametric fit gave $a=0.46$ and $b=0.54$, so all three approaches suggest that parameters and tokens should grow in approximately equal proportions[2].

![Bar chart of Scaling exponent with compute (a for model size N\_opt, b for tokens D\_opt). Fixed model sizes: Exponent a (model size) 0.5, Exponent b (tokens) 0.5; IsoFLOP profiles: Exponent a (model size) 0.49, Exponent b (tokens) 0.51; Parametric fit: Exponent a (model size) 0.46, Exponent b (tokens) 0.54.](https://atle.dev/static/agentswarm/data-for-ai/compute-optimal-exponents.svg)
*Figure 4. The exponents for parameters ($a$) and tokens ($b$) stay close to 0.5 under all three approaches.*

The efficient frontier $N_{opt}$ and $D_{opt}$ is obtained by minimising the parametric loss $\hat{L}$ under the constraint $\mathrm{FLOPs}(N,D)\approx 6ND$[2].
The resulting $N_{opt}$ and $D_{opt}$ balance the two terms in the loss that depend on model size and data, and have power-law form $N_{opt}(C)=G\left(\frac{C}{6}\right)^{a}$ and $D_{opt}(C)=G^{-1}\left(\frac{C}{6}\right)^{b}$ with $a=\frac{\beta}{\alpha+\beta}$, $b=\frac{\alpha}{\alpha+\beta}$ and $G=\left(\frac{\alpha A}{\beta B}\right)^{\frac{1}{\alpha+\beta}}$[2].
When $\alpha$ and $\beta$ are similar, $a$ and $b$ are both close to one half, which is why the two quantities scale together[2].
This contrasts with Kaplan et al., who suggested that model size should increase 5.5 times for a 10 times larger budget while the number of training tokens should only increase 1.8 times[2].

The experimental test is Chinchilla, a 70B-parameter model trained on 1.4 trillion tokens with the compute budget of Gopher, a 280B model[2].
Chinchilla outperforms Gopher on a large range of downstream tasks, reaching 67.6% average 5-shot accuracy on MMLU, and being four times smaller it has lower memory footprint and inference cost[2].
The authors note that only two comparable runs exist at large scale, that the fitted frontier may overestimate the optimal size of large models, and that all runs used less than one epoch of data[2].
Data quality shifts the constants: FineWeb ablations showed that filtering improved benchmark scores, and labelers preferred outputs from the 1.3B InstructGPT model to those from the 175B GPT-3[1, 4].
Regimes of repeated data are only touched on in these sources, so the laws should not be extrapolated to them without further evidence.

$$
\hat{L}=E+A N^{-\alpha}+B\left(\frac{C}{6N}\right)^{-\beta}
$$

## Side by side: comparing the main approaches

The table compares the main approaches by what each fixes, what it costs, its main limit, and how well the evidence supports it.

| Approach | What it fixes | Cost | Main risk or limit | Evidence status |
|---|---|---|---|---|
| Heuristic filtering | Low-quality pages | Rule-based | Removes data | Shown by experiments that the added heuristic filters improve performance[1] |
| Classifier-based filtering | Low educational quality | 6,000 H100 GPU hours for FineWeb | Skews topics | Shown by experiments[1] |
| Exact deduplication | Verbatim repeated substrings | Suffix arrays | Exact matches only | Shown by experiments[3] |
| MinHash near-deduplication | Near-duplicate documents | Hash signatures and banding | Threshold choice needs checking | Shown by experiments[3] |
| Human demonstrations and preferences | Behaviour not learned in pretraining | Contractors, screening, labeller time | Labeller agreement high but not perfect (72.6%) | Shown by experiments[4] |
| Noisy-label robust training | Label errors | Extra models, rounds or tuning | No single method has all properties | Shown by experiments (survey)[5] |
| Self-Instruct synthetic data | Scarce instruction data | Low cost; noisy outputs | Gains plateau near 16K instructions | Shown by experiments[7] |
| Small curated instruction sets | Need for diverse, high-quality examples | 1,000 curated examples | Small sample | Shown by experiments; superficial alignment is the authors' hypothesis[10] |
| Contamination detection families | Evaluation leakage into training data | Matching needs training data; comparison needs compute | False negatives on paraphrased leakage | Surveyed; no proven guarantee in general[8] |
| Mixture search by mixing laws | Hand-tuned domain proportions | Many small runs to fit the law | Fitted from sampled mixtures | Shown by experiments[9] |
| Compute-optimal scaling | Wrong split of compute between size and data | Runs at several scales | Only two large comparable runs; single-epoch | Shown by experiments (Chinchilla)[2] |

Model collapse is proven only for simple models such as discrete distributions and a single Gaussian, while the language-model results are experimental[6].

Decision guide: fix quality and duplication first, then check decontamination[1, 3, 8].
Then set domain proportions with a mixture search, and choose model size and token count with compute-optimal reasoning[9, 2].
For fine-tuning, start with a small curated set and add human labels or synthetic data where evaluation shows a gap[10, 7].

## Summary and self-check questions

Data quality and quantity both shape a model, and compute-optimal training asks how to split a fixed budget between them.
Deduplication removes repeated text, which reduces verbatim memorization and train-test overlap without making perplexity worse[3].
Model collapse is the degradation that occurs when models train on generated data, and the tails of the original distribution disappear first[6].
Benchmark contamination inflates reported scores, so detecting it matters[8].

- Why MinHash estimates Jaccard similarity: MinHash uses hash functions to approximate the Jaccard index, the overlap of two documents' n-gram sets divided by their union[3].
- Why tails disappear first in model collapse: rare events are the least likely to be sampled in each generation[6].
- How to choose model size and token count for a fixed budget: fit the loss as a function of model size and tokens, then predict the best split[2].
- Why high annotator agreement does not guarantee good labels: labellers can agree on the same wrong answer.
- How a chronological split helps detect contamination: data released after the training cutoff cannot have been seen in training[8].
- What a data mixing law predicts: validation loss for a given mixture under a fixed model size and amount of training data[9].

## References

1. Penedo, G., Kydlíček, H., allal, L. B., Lozhkov, A., Mitchell, M., Raffel, C., Von Werra, L., Wolf, T. (2024). *The FineWeb Datasets: Decanting the Web for the Finest Text Data at Scale*. arXiv preprint 2406.17557. Cited at pages 1, 2, 3, 4, 5, 6, 7, 8, 9, 10.
2. Hoffmann, J., Borgeaud, S., Mensch, A., Buchatskaya, E., Cai, T., Rutherford, E., Casas, D. d. L., Hendricks, L. A., Welbl, J., Clark, A., et al. (2022). *Training Compute-Optimal Large Language Models*. arXiv preprint 2203.15556. Cited at pages 1, 2, 5, 6, 7, 9, 11, 15, 28.
3. Lee, K., Ippolito, D., Nystrom, A., Zhang, C., Eck, D., Callison-Burch, C., Carlini, N. (2021). *Deduplicating Training Data Makes Language Models Better*. arXiv preprint 2107.06499. Cited at pages 1, 2, 3, 4, 6, 7.
4. Ouyang, L., Wu, J., Jiang, X., Almeida, D., Wainwright, C. L., Mishkin, P., Zhang, C., Agarwal, S., Slama, K., Ray, A., et al. (2022). *Training language models to follow instructions with human feedback*. arXiv preprint 2203.02155. Cited at pages 1, 2, 4, 7, 8, 36.
5. Song, H., Kim, M., Park, D., Shin, Y., Lee, J. (2020). *Learning from Noisy Labels with Deep Neural Networks: A Survey*. arXiv preprint 2007.08199. Cited at pages 1, 2, 3, 5, 6, 7, 8, 9.
6. Shumailov, I., Shumaylov, Z., Zhao, Y., Gal, Y., Papernot, N., Anderson, R. (2023). *The Curse of Recursion: Training on Generated Data Makes Models Forget*. arXiv preprint 2305.17493. Cited at pages 1, 5.
7. Wang, Y., Kordi, Y., Mishra, S., Liu, A., Smith, N. A., Khashabi, D., Hajishirzi, H. (2022). *Self-Instruct: Aligning Language Models with Self-Generated Instructions*. arXiv preprint 2212.10560.
8. Xu, C., Guan, S., Greene, D., Kechadi, M. (2024). *Benchmark Data Contamination of Large Language Models: A Survey*. arXiv preprint 2406.04244. Cited at pages 1, 4, 8, 9, 10, 11, 12, 13, 17, 18.
9. Ye, J., Liu, P., Sun, T., Zhan, J., Zhou, Y., Qiu, X. (2024). *Data Mixing Laws: Optimizing Data Mixtures by Predicting Language Modeling Performance*. arXiv preprint 2403.16952. Cited at pages 1, 2, 4, 5, 6, 9, 10, 11, 12.
10. Zhou, C., Liu, P., Xu, P., Iyer, S., Sun, J., Mao, Y., Ma, X., Efrat, A., Yu, P., Yu, L., et al. (2023). *LIMA: Less Is More for Alignment*. arXiv preprint 2305.11206. Cited at pages 1, 2, 6, 8.
