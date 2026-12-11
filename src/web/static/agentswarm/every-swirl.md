# Resolving Every Swirl: Is Next-Token Prediction the Wrong Way to Learn a World Model?

## The question, and a way to judge both camps

Yann LeCun's 2022 position paper argues that machines which learn, reason and plan need a configurable world model, and it describes one as one module of its proposed architecture[1].
The paper observes that animals and humans can learn new tasks and predict and plan ahead given their world knowledge[1].
Others reply that next-token prediction already yields a world model, so the two camps seem to disagree about the same kind of system.
The dispute is hard to judge without precise claims, so this section sets out the author's position, the labels used throughout, and a roadmap.

The author's position has four parts.
First, structure lies inside a model rather than in its output tokens, so the real question is what representation a model builds (opinion).
Second, next-token prediction is the long way round, because it must predict every detail of its input (opinion).
Third, prediction in a learned representation space is a bet: LeCun proposes that an encoder can discard unpredictable detail, but this is a proposal, not a result (opinion)[1].
Fourth, the outcome is open, and the author leans towards latent prediction contributing to world models (opinion).

Three labels mark the status of each claim.
PROVEN marks a theorem or derivation from stated assumptions.
SHOWN BY EXPERIMENT marks a result in a stated setting, with its limits given.
OPINION or HYPOTHESIS marks the author's judgement, or a proposal that no cited source tests.

The turbulence picture is the author's own intuition from numerical analysis, not a result from the machine learning sources.
Direct numerical simulation resolves every swirl down to the smallest scale, while large-eddy simulation computes the large structures and models the small ones.
The analogy is tested later rather than assumed here.

## Four terms, defined from their sources

A world model, in LeCun's position paper, is the configurable predictive module of the proposed architecture: it estimates missing information about the state of the world and predicts plausible future states, including those resulting from action sequences proposed by an actor[1].
In the planning mode, the world model feeds predicted states to the cost, and the world model is a kind of simulator of the relevant aspects of the world used for planning[1].
Interpretability work uses the phrase in a second sense: Othello-GPT, a sequence model trained only on legal moves, and Gurnee and Tegmark's language models are probed for internal representations of world state, with no action-conditioned predictor implied[2, 3].
The term is therefore used in two senses, and the first requires planning while the second requires only that structure can be decoded.

An energy-based model (EBM) associates a scalar energy, a measure of compatibility, with each configuration of its variables, and inference sets the observed variables $X$ and finds the remaining values $Y$ that minimise it: $Y^* = \arg\min_{Y \in \mathcal{Y}} E(Y, X)$[4].
Learning finds an energy function that gives observed configurations lower energies than unobserved ones, guided by a loss functional that is minimised during learning[4].
Because there is no requirement for proper normalization, energy-based approaches avoid the problems of estimating the normalization constant in probabilistic models[4].
A probability can be obtained through the Gibbs distribution, $P(Y|X) = e^{-\beta E(Y,X)} / \int_{y} e^{-\beta E(y,X)}$, where $\beta$ is a positive constant akin to an inverse temperature and the denominator is the partition function, which is often intractable[4].
A latent variable $z$ is an input variable whose value is not observed, and inference over $z$ minimises the energy, $\check{z} = \arg\min_{z \in \mathcal{Z}} E(x,y,z)$[1].
Minimising over $z$ removes it from the expression, leaving an energy over $x$ and $y$ alone, $F(x,y) = \min_{z \in \mathcal{Z}} E(x,y,z)$, where $\mathcal{Z}$ is the set of latent values[1].
The source says that $F(x,y)$ should technically be called a zero-temperature free energy, but that it will still be called the energy[1].

A joint-embedding predictive architecture (JEPA) encodes $x$ and $y$ separately, as $s_x = \mathrm{Enc}(x)$ and $s_y = \mathrm{Enc}(y)$, and predicts $s_y$ from $s_x$ through a predictor $\tilde{s}_y = \mathrm{Pred}(s_x, z)$[1].
The energy is the prediction error in representation space, $E(x,y,z) = D(s_y, \mathrm{Pred}(s_x, z))$, where $D$ is a distance, so the energy lives in embedding space and not in pixel or token space[1].
A generative architecture instead reconstructs $y$ itself in input space, whereas a plain joint-embedding architecture pulls compatible pairs to similar embeddings with no predictor[5].

Representation collapse is the failure in which the encoders produce constant or non-informative outputs, so the energy is flat and the loss is trivially minimised[6, 1].
Suppose an encoder maps every image to the vector (0.5, 0.5); the distance between the embeddings of any two views is then exactly zero, yet the vector carries no information about the image.
The main challenge with joint-embedding architectures is representation collapse, and the I-JEPA authors name it as such[5].

## LeCun's argument against autoregressive prediction

The 2022 position paper sets three aims: machines should learn as efficiently as animals and humans, reason and plan, and represent percepts and action plans at several levels of abstraction so as to predict over multiple time horizons[1].
Its first challenge is to learn to represent, predict and act largely by observation, since interaction with the world is expensive and dangerous[1].
The architecture has a perception module, a world model, a cost module that outputs a scalar energy, and an actor that proposes action sequences[1].
In Mode-2 planning, perception estimates the current state, the actor proposes actions, the world model predicts the resulting state sequence, the cost sums energy over the predicted states, and the actor searches for a lower-cost sequence and outputs its first action, which the paper calls model-predictive control with a receding horizon[1].

The natural world is not completely predictable, so the world model must be able to represent multiple possible predictions of the world state[1].
The paper argues that predicting every pixel of future video frames is essentially impossible, because texture and motion details cannot be predicted accurately over long periods[1].
For high-dimensional continuous signals such as video, the paper says the dimensionality precludes representing uncertainty through a normalised distribution[1].
The paper does not present a compounding-error argument for rollouts, and it does not claim that a single output distribution must spread over many futures[1].

The alternative is a joint embedding predictive architecture whose energy is the prediction error in representation space, $F_w(x,y)=\min_z E_w(x,y,z)$ with $E_w(x,y,z)=D(s_y,\mathrm{Pred}(s_x,z))$, where $s_x$ and $s_y$ are the encodings of $x$ and $y$, $z$ is a latent variable, and $D$ is a distance[1].
The reason for preferring it is that the encoder of $y$ can drop irrelevant details, so the predictor need not reproduce every detail of $y$[1].
The latent variable must be limited in information content, otherwise the predictor can copy it and the energy collapses to zero everywhere[1].

The central bet is that the encoder can discard unpredictable detail, either through the encoder's invariances or by pushing it into the latent variable, with training criteria that trade completeness against predictability[1].
This is a position paper with proposals and challenges, and it lists avenues that are likely or unlikely to succeed, so its claims are hypotheses and not results, with no theorem or benchmark in the paper[1].
The paper says it is not a scholarly paper in the traditional sense and that almost all its ideas were formulated earlier by many authors, so it offers a way to assemble them rather than a claim of priority[1].
Opinion: the claim that the encoder discards noise remains unproven until the image and video tests in the section on JEPA evidence are read.

## The turbulence analogy: DNS, LES, and where it breaks

The turbulence picture is the author's own intuition from numerical analysis, not a result of any machine-learning source, and no source tests it directly (opinion).
Turbulence still offers a precedent for deciding which detail a model must keep.
A direct numerical simulation (DNS) resolves the flow down to its smallest scales, while a large eddy simulation (LES) computes only the large scales and models the rest[7].
The LES's subgrid-scale model is an eddy viscosity that adjusts the LES energy spectrum to that of the DNS[7].
The LES agrees with the filtered DNS (fDNS) on the transfer spectrum, the skewness and flatness factors, and the vorticity alignment PDFs[7].
The two fields decorrelate after about two large-eddy turnover times[7].
The LES field tended to be more Gaussian than the fDNS field, and the authors did not know whether this was a fluctuation or a shortcoming of LES[7].

The mapping I propose is that token or pixel prediction plays the role of DNS, representation prediction plays the role of LES, and the encoder plays the role of the filter (opinion).
The analogy holds where much of the detail in sensory data is unpredictable, since the position paper says the natural world is not completely predictable[1].
The claim that the large structures carry most of the physics is the author's own (opinion).

It breaks in several places.
The LES filter is known and its error can be checked against a DNS, whereas a learned encoder defines its own filter, can collapse, and has no ground-truth DNS to compare with (opinion).
Subgrid scales can feed back on the large scales, and by analogy tokens can carry information that matters, so discarding them is not free (opinion).
A token is also a human-made abstraction rather than raw noise-like detail, so the analogy is weakest for language (opinion).
DNS is a computational cost and not a different learning objective, so the contrast says nothing about which loss to train with (opinion).
The LES cutoff is chosen by the modeller, whereas in a joint-embedding predictive architecture the model must learn what to discard.

The analogy can support the intuition that a model should not spend capacity on every small detail, and it can suggest which questions to ask of a representation-level predictor.
It cannot support the claim that latent prediction beats token prediction, since the turbulence source compares an LES with a filtered DNS and does not address learning objectives[7].
Nor can it show that an LES-like predictor keeps the physics, because the agreement is limited to chosen statistics and the LES tended toward Gaussianity[7].

## How joint-embedding methods avoid collapse

A joint-embedding architecture trains two branches to produce similar embeddings for two views of the same input, and its main risk is collapse, in which the encoders produce constant or non-informative vectors[6].
A predictive loss alone is trivially minimised by such a constant output, so each practical method adds something that blocks this shortcut[5].

Contrastive methods push the embeddings of dissimilar samples apart, and they tend to be costly, requiring large batch sizes or memory banks[6].
LeCun's appendix lists such losses, from exact maximum likelihood with a partition function to margin-based hinge losses that depend on finding hard negatives[1].

VICReg is a regularised method with three terms applied to each branch's batch of $n$ embeddings $Z$ of dimension $d$[6].
The invariance term is the mean squared distance between the embeddings of two views, $s(Z,Z') = \frac{1}{n}\sum_i \lVert z_i - z'_i \rVert_2^2$[6].
The variance term is a hinge on the regularised standard deviation $S(z^j)=\sqrt{\mathrm{Var}(z^j)+\epsilon}$ of each dimension $j$, $v(Z)=\frac{1}{d}\sum_j \max(0,\gamma - S(z^j))$, with target $\gamma=1$, which keeps each dimension spread out across the batch[6].
The standard deviation, not the variance, must sit in the hinge, because the gradient of the variance vanishes near the batch mean and the embeddings then collapse[6].
The covariance term $c(Z)=\frac{1}{d}\sum_{i\neq j}[C(Z)]_{i,j}^2$ sums the squared off-diagonal entries of the covariance matrix, decorrelating the dimensions so that they do not encode the same information[6].
VICReg reaches parity with the state of the art on ImageNet without negative pairs, cluster assignments or stop-gradient, but its linear accuracy of 73.2% is below the 75.3% of the best listed method, so the claim is parity and not superiority[6].

Asymmetry tricks avoid collapse by making the branches differ, for example with an exponential moving average (EMA) target encoder, whose weights are a slow running average of the trained encoder's weights, and stop-gradient, which means no gradient flows through the target branch[6].
I-JEPA uses an EMA target encoder, and the authors find the EMA essential for training with Vision Transformers[5].
Adding variance regularisation to BYOL gave a 0.9% gain at 100 epochs, shrinking to 0.2% at 1000 epochs, and the gain for SimSiam was smaller, so the stabilising effect is shown for BYOL and only weakly for SimSiam[6].

LeJEPA replaces these heuristics with a distribution-matching term called SIGReg[8].
The paper proves that, among distributions with a scalar covariance constraint, the isotropic Gaussian is the unique minimiser of the integrated square bias for k-NN and kernel probes, under its stated regularity assumptions[8].
SIGReg projects embeddings onto random unit directions $a$ and applies a univariate test to each projection, averaging the statistic over $M$ directions[8].
The chosen Epps-Pulley statistic compares the empirical characteristic function with that of a standard Gaussian, at linear cost in the batch size $N$[8].
The LeJEPA loss is a prediction term plus SIGReg weighted by one hyperparameter $\lambda$, with no stop-gradient or teacher-student network[8].
LeJEPA reaches 79% on ImageNet-1k linear evaluation with a frozen ViT-H/14 backbone[8].
Opinion: the isotropic-Gaussian theory holds only under its stated assumptions, and the stability claims are the authors' experimental results.

On pixel versus latent prediction, the evidence at this level is indirect: I-JEPA predicts in representation space and reports better linear probing than the pixel-reconstruction method MAE on ImageNet-1K, which is shown by experiment only[5].
Neither the VICReg nor the LeJEPA paper tests pixel prediction against latent prediction directly, so no claim about that comparison is proven here.

## What the JEPA evidence shows, and what it does not

I-JEPA applies the joint-embedding predictive idea to single images: from one context block it predicts the representations of several target blocks in the same image, with a target encoder whose weights are an exponential moving average of the context encoder's weights[5].
Large target blocks and a spatially distributed context block were found crucial; multi-block masking reached 54.2% top-1 against 15.5% to 20.2% for the alternatives in a 1%-label ImageNet evaluation (shown by experiment, one ViT-B/16 setting)[5].
Computing the loss in pixel space instead of representation space cut the 1%-label top-1 accuracy of a ViT-L/16 from 66.9% to 40.7% (shown by experiment)[5].
I-JEPA pretrains a ViT-H/14 on ImageNet in under 1200 GPU hours and beats MAE on linear probing (shown by experiment)[5].
Without hand-crafted view augmentations, I-JEPA is competitive with view-invariance methods on semantic tasks and beats them on object counting and depth prediction (shown by experiment)[5].
V-JEPA applies feature prediction to video as its only objective, with no pretrained image encoder, text, negative examples or pixel reconstruction, trained on about 2 million videos[9].
With a frozen backbone and an attentive probe, V-JEPA beats pixel-prediction models on the motion-based Something-Something-v2 task, but OmniMAE reaches 75.1% on ImageNet against V-JEPA's 74.8% (shown by experiment, ViT-L/16)[9].
The comparison is not fully controlled, since the pixel baselines were trained with different sample counts and schedules[9].
V-JEPA 2 scales the recipe to over 1 million hours of video and up to 1 billion encoder parameters, and reports 77.3% top-1 on Something-Something v2 with an attentive probe[10].
On Epic-Kitchens-100 action anticipation it reaches 39.7 recall-at-5, a 44% relative improvement over PlausiVL, which uses an 8-billion-parameter language model (shown by experiment)[10].
After alignment with a language model, V-JEPA 2 reports 84.0 on PerceptionTest at the 8-billion-parameter scale, but the language work is done by the language model on top of a video encoder, not by latent prediction in language[10].
V-JEPA 2-AC is a 300M-parameter action-conditioned predictor trained on the frozen encoder with 62 hours of unlabeled Droid robot data, and it plans with model predictive control on Franka arms[10].
Against the Cosmos video model, V-JEPA 2-AC needed 16 seconds per action instead of 4 minutes and scored higher across all considered robot skills (shown by experiment)[10].
The limits are real: the evidence comes from a small number of robot tasks, and autoregressive prediction suffers error accumulation over long horizons, since prediction accuracy decreases with longer autoregressive rollouts[10].
Garrido et al. report that violation-of-expectation tests show latent prediction doing better than pixel prediction and multimodal LLMs, which stay closer to chance (shown by experiment)[11].
Punzo et al. complicate this: VideoMAE, a masked-reconstruction model, can match or exceed V-JEPA on some benchmarks, decodability depends on layer, probe type and benchmark, and probing shows information is present rather than that the model uses it (shown by experiment)[12].
NOT SHOWN: that latent prediction is necessary, that it beats pixel prediction everywhere, that it scales to language or long-horizon reasoning, or that these models plan in open-ended environments[10].
OPINION: the author reads this evidence as support for latent prediction as a useful route to video representations, but not yet as proof that it is the right objective.

## The strongest case that LLMs do learn world models

The strongest case against the 'dead end' claim is empirical, and it comes from work that looks inside trained sequence models rather than only at their outputs[2, 3].

A probe is a classifier whose input is a network's internal activations, trained to predict a feature of interest, and an accurate probe suggests that a representation of the feature is encoded in those activations[2].

Othello-GPT is a GPT variant trained only on sequences of legal Othello moves, with no prior knowledge of the rules[2].
Linear probes never got below 20% error, while a two-layer MLP probe recovered the board state with much lower error[2].
The authors read this gap as evidence that the board state is not stored in a simple linear form[2].
Intervening on the internal representation of one tile changed the legal moves the model predicted[2].

Gurnee and Tegmark fit linear probes to Llama-2 activations of place names, historical figures, artworks and headlines, recovering their coordinates and dates[3].
Nonlinear probes improved fit only minimally, and explicit prompting made little difference to the results[3].
They also found individual space and time neurons, which received no supervision beyond next-token prediction[3].

What these results show is that information about the world is decodable from the hidden state, and in Othello-GPT it is also causally used[2].
What they do not show is a world model in LeCun's sense, an action-conditioned predictor used for planning.
The Othello world is synthetic and closed, with perfect data and fixed rules, which is not the open physical world[2].
A probe can find structure the model does not use, and decodability does not imply the model uses the representation[3].
Gurnee and Tegmark hedge their own claim: they say the representations are basic ingredients, not a dynamic causal world model, and they conjecture but do not show that these underlie one[3].

This evidence is in tension with the strong form of the 'dead end' claim, that next-token training cannot yield useful internal models of the world.
It supports the author's point 1, structure inside rather than tokens out, while complicating point 2, since next-token prediction does build structure.
Opinion: the author takes this as a real complication of point 2, though the sources do not show that next-token prediction is the most efficient route to such structure.

## Objections, with answers or concessions

This section takes the four strongest objections in turn and says, for each, whether the answer holds, is conceded in part, or stays open.
Each argument's status is marked as PROVEN, SHOWN BY EXPERIMENT, or OPINION.

Objection 1, scaling works.
Kaplan et al. found that test cross-entropy loss follows a power law in model size, dataset size and training compute, with some trends spanning more than seven orders of magnitude (SHOWN BY EXPERIMENT)[13].
Other architectural details such as network width or depth have minimal effects within a wide range[13].
What this shows is smooth, predictable improvement in next-token loss, which the authors describe as a predictive framework[13].
The authors also say that smooth quantitative change can mask major qualitative improvements, and that they do not yet know which results depend on the structure of natural language data[13].
They also say they have no solid theoretical understanding of the scaling laws yet[13].
The concession is clear: the success of next-token scaling is real, and no JEPA result in these sources has matched it at comparable scale.

Objection 2, a token is already an abstraction.
The concession is real: text is tokenized with byte-pair encoding into a vocabulary of 50,257 entries, far from raw sensory signal[13].
So the claim that most of the data is unpredictable noise is much weaker for language than for video.
The author's answer is that the position concerns the unpredictable residual in sensory data, so the DNS and LES analogy is weakest for text (OPINION).

Objection 3, next-token prediction builds structure, is conceded in part.
The probing and scaling results in earlier sections show that usable structure is built, so the strong claim that next-token prediction learns nothing about the world is not supported.
The author's point that structure should sit inside the model rather than in the output tokens survives (OPINION), while the claim that next-token prediction is a long way round is weakened but not refuted, since no source compares it with a latent objective at equal cost.

Objection 4, JEPA has not matched LLMs on language or reasoning, is the strongest objection, and it is largely correct for pure JEPA.
LLM-JEPA adds a JEPA-style loss to the standard next-token objective, so the model keeps its generative ability[14].
Its JEPA term predicts the embedding of one view, such as code, from the other, such as the text description, and is added to the next-token loss with a weight $\lambda$[14].
It reports accuracy gains over the next-token objective on some datasets and models, across Llama3, OpenELM, Gemma2 and Olmo families[14].
The gains are shown mostly in fine-tuning, on small models, with five seeds, extra compute from a second forward pass, and the token loss still present[14].
The authors report that the JEPA component mainly serves as a regularisation term, since with the generative weight at zero the model produces only empty outputs[14].
So LLM-JEPA is a hybrid that complements next-token prediction, not a replacement for it.
The V-JEPA 2 video-question-answering results are a different case: there, the video encoder is aligned with a large language model, which does the language work[10].
There is no evidence that a pure JEPA language model matches an LLM, and none of these sources claims one.

Opinion on how much of the position survives: the claim that prediction in representation space is a useful bet for perception survives, supported by experiments in images and video, and LLM-JEPA shows a narrow gain from adding it to language.
The stronger claim that autoregressive token prediction is a dead end does not survive, since scaling and probing both show that it builds usable structure.
The author's view is that the outcome for language remains open, and that the next decisive experiments are matched-compute comparisons between pure next-token training and hybrid objectives at large scale.

## The approaches side by side

The table compares six families on the same attributes.

| Family | Predicted, and in what space | Trivial solution avoided by | Source evidence shows | Does not show | Main cost or risk | Status |
|---|---|---|---|---|---|---|
| Next-token prediction (LLM) | Next token, in token space, by cross-entropy | Not addressed in the cited sources | Smooth power-law fall in test loss with parameters, data and compute | Whether another objective is more efficient, or physical understanding | Output must spread over many futures | Shown by experiment[13] |
| Pixel or token reconstruction (masked autoencoders, diffusion) | Pixels or tokens, in input space | Reconstruction keeps the embedding informative about the input | Frozen video evaluation: pixel-prediction baselines trail V-JEPA on most tasks | That reconstruction fails on every task | Capacity spent on unpredictable detail | Shown by experiment[9, 11] |
| Contrastive joint embedding | Views mapped into a shared space; negative pairs pushed apart | Negative samples are one anti-collapse mechanism | Not tested in these sources | Gains over regularised methods | Needs many negatives | Hypothesis[8] |
| Regularised or EMA JEPA (I-JEPA, V-JEPA, V-JEPA 2) | Representation of a masked or future part, in latent space | Stop-gradient, EMA teacher, variance and covariance terms | V-JEPA beats pixel prediction on frozen video tasks, with fewer samples | That latent prediction is necessary or scales to language | Brittle recipes needing tuning | Shown by experiment[9, 8] |
| LeJEPA / SIGReg | Embedding of one view, predicted from another, matched to an isotropic Gaussian | SIGReg matches random 1-D projections | Gaussian optimal under stated assumptions; about 79% ImageNet with ViT-H/14 | That it beats the best earlier methods | Theory holds only under its assumptions | Proven under assumptions; performance shown by experiment[8] |
| Hybrid LLM-JEPA | Next-token loss plus a JEPA loss between text and code views | Token loss kept, so generation is not removed | Better fine-tuning accuracy on some models and datasets | That a pure JEPA language model matches an LLM | Extra forward pass; token loss still present | Shown by experiment[14] |

The author's view is that the regularised latent-prediction row is the strongest case for the position, and that the LeJEPA row is narrower, since its optimality claim holds only under stated assumptions.
No row shows a pure JEPA model matching an LLM on language.

## Tests you can apply to a world-model claim

Five tests can be applied to a claim that a model has a world model, and each gives different evidence; none is decisive alone.
Tests 1 to 4 rest on experiments in the sources named below, while Test 5 is the author's proposal (opinion) that no source runs in this form.

- Test 1, probing: train a small classifier on frozen internal activations to decode the state. Li et al. scored probes by error on the three-way tile state, and linear probes never fell below 20% error, so a nonlinear probe that does far better is evidence of a nontrivial board representation[2].
- A pass shows the state is decodable, not that the model uses it: high out-of-sample predictive performance indicates linear decodability, although this does not imply that the model actually uses these representations[3].
- Test 2, causal intervention: edit the internal representation of one board tile and check that the predicted moves change as the new state implies. Li et al. reported an average intervention error of 0.12 on the natural benchmark, against a null baseline of 2.68[2].
- A pass shows the representation is used causally in this toy setting, not that an open-world model exists; the intervention layer was chosen by experiment, so a failure on one layer does not show that no representation is causal[2].
- Test 3, planning: place the learned predictor inside a planner that must reach goals and compare it with baselines. V-JEPA 2-AC, planned with model predictive control, outperformed a Cosmos baseline on the same robot skills[10].
- A pass on one lab's robot tasks shows usefulness for control there, not long-horizon planning, where autoregressive prediction suffers error accumulation[10].
- Test 4, physical-intuition benchmarks: violation of expectation asks whether the model's surprise, the distance between predicted and observed representations, is larger for the impossible clip of a pair. Garrido et al. reported 98% pairwise accuracy for V-JEPA on IntPhys, while pixel prediction and multimodal models stayed close to chance[11].
- A pass shows sensitivity to plausibility, not counterfactual or physical reasoning in general[12].
- Test 5, held-out dynamics and consistency, is the author's proposal (opinion): test whether the model holds on states absent from training and gives consistent answers under rephrased prompts.

Applied to the next-token camp, the Othello-GPT claim passes the probing and intervention tests in its synthetic setting, and no planning test has been run on it[2].
Applied to the latent-prediction camp, the V-JEPA intuitive-physics claim passes the violation-of-expectation test on IntPhys, but mixed probe results mean it needs more tests before it is accepted (opinion)[11, 12].

## Open questions, summary and self-check

The sources leave six questions open, and each answer below says what the sources show and what is the author's view.
First, does latent prediction scale to language and long-horizon reasoning?
LeCun's paper proposes a hierarchical architecture for multi-horizon planning but reports no experiment on it[1].
The LLM-JEPA results are for a hybrid objective that keeps the token loss, not for a pure latent-prediction language model[14].
Second, is the benefit about the objective or about the data and architecture?
The V-JEPA 2 scaling analysis reports separate gains from data size, model size, training length and resolution[10].
Third, can collapse prevention be made theory-grounded and cheap?
LeJEPA claims that an isotropic Gaussian embedding minimises downstream prediction risk, and that SIGReg avoids stop-gradients and teacher-student networks at linear cost[8].
LeJEPA reaches 79% on ImageNet-1k with a frozen ViT-H/14 backbone[8].
Fourth, do LLM probes imply planning-grade world models?
Probes show that information is decodable, and the sources do not show that a language model uses it to plan.
Fifth, how much of the noise in text is predictable and useful?
The sources do not measure how much of the residual in text is unpredictable detail of the kind LeCun's argument concerns.
Sixth, is the turbulence analogy more than an analogy?
Opinion: the analogy is the author's own intuition, and no source in this essay tests it.

Summary.
Opinion: the author's position has four parts: structure should be learned inside the model rather than by predicting tokens out, next-token prediction is a long route to a world model, prediction in representation space is a bet, and the outcome is open, with the author leaning towards yes.
The isotropic-Gaussian optimality in LeJEPA holds as a theorem only under its stated regularity assumptions[8].
The sources show by experiment that latent prediction yields useful video representations and robot planning in a limited setting, and that an LLM-JEPA term can improve fine-tuning accuracy on some tasks[10, 14].
They leave open whether any of this scales to language, and whether a pure latent-prediction model can match an LLM.

- Why does an energy-based model need no normalisation, and what does the energy have to do instead?
- What stops VICReg from collapsing, and which of its three terms does that work?
- What does an Othello intervention show that a probe cannot?
- Why is the DNS/LES analogy weakest for text?
- What would a pass on violation-of-expectation not prove?

## References

1. LeCun, Y. (2022). *A Path Towards Autonomous Machine Intelligence*. Position paper, version 0.9.2, Courant Institute (NYU) and Meta FAIR. Cited at pages 4, 5, 6, 11, 61.
2. Li, K., Hopkins, A., Bau, D., Viégas, F. B., Pfister, H., Wattenberg, M. P. (2023). [*Emergent World Representations: Exploring a Sequence Model Trained on a Synthetic Task*](https://doi.org/10.48550/arxiv.2210.13382). International Conference on Learning Representations. Cited at pages 1, 2, 3, 4, 5, 7, 9.
3. Gurnee, W., Tegmark, M. (2024). *Language Models Represent Space and Time*. International Conference on Learning Representations (ICLR 2024). Cited at pages 1, 3, 4, 8, 9.
4. LeCun, Y., Chopra, S., Hadsell, R., et al. (2006). *A Tutorial on Energy-Based Learning*. Predicting Structured Data, MIT Press.
5. Assran, M., Duval, Q., Misra, I., Bojanowski, P., Vincent, P., Rabbat, M., LeCun, Y., Ballas, N. (2023). [*Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture*](https://doi.org/10.1109/cvpr52729.2023.01499). IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings. Cited at pages 1, 2, 3, 6, 7, 8.
6. Bardes, A., Ponce, J., LeCun, Y. (2022). *VICReg: Variance-Invariance-Covariance Regularization for Self-Supervised Learning*. International Conference on Learning Representations (ICLR 2022). Cited at pages 1, 4, 5, 6, 22.
7. Shtilman, L., Chasnov, J. R. (1992). *LES versus DNS: a comparative study*. NASA Technical Reports Server (NASA).
8. Balestriero, R., LeCun, Y. (2025). *LeJEPA: Provable and Scalable Self-Supervised Learning Without the Heuristics*. arXiv. Cited at pages 1, 4, 7, 9, 12.
9. Bardes, A., Garrido, Q., Ponce, J., et al. (2024). *Revisiting Feature Prediction for Learning Visual Representations from Video*. arXiv preprint arXiv:2404.08471. Cited at pages 1, 7, 8.
10. Assran, M., Bardes, A., Fan, D., Garrido, Q., Howes, R., Mojtaba, Komeili, Muckley, M. J., Rizvi, A., Roberts, C., et al. (2025). *V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning*. arXiv. Cited at pages 1, 3, 14, 15, 18, 21.
11. Garrido, Q., Ballas, N., Assran, M., Bardes, A., Najman, L. A., Rabbat, M., Dupoux, E., LeCun, Y. (2025). *Intuitive physics understanding emerges from self-supervised pretraining on natural videos*. arXiv. Cited at pages 1, 3, 4.
12. Punzo, S., Caselli, N., Pantelidis, I., Massafra, F., Sardo, S. L., Salehi, M. (2026). *How Do Video Foundation Models Encode Intuitive Physics? Probing Across Pretraining Paradigms*. arXiv. Cited at pages 1, 2.
13. Kaplan, J., McCandlish, S., Henighan, T., Brown, T. B., Chess, B., Child, R., Gray, S., Radford, A., Wu, J., Amodei, D. (2020). *Scaling Laws for Neural Language Models*. arXiv. Cited at pages 1, 6, 19, 22.
14. Huang, H. Y., LeCun, Y., Balestriero, R. (2026). [*LLM-JEPA: Large Language Models Meet Joint Embedding Predictive Architectures*](https://doi.org/10.48550/arxiv.2509.14252). International Conference on Learning Representations. Cited at pages 1, 2, 3, 5, 9, 17.
