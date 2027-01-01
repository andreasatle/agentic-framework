# How a Large Language Model Works Inside: From Text In to Text Out

## The Big Picture: Text In, Text Out

A language model is a model of the probability of the next token given the previous ones, and a GPT-style model produces text by repeating one loop[1, 2].
The loop turns text into token IDs, adds embeddings and positional signals, passes the vectors through a stack of transformer blocks, scores the vocabulary with logits, samples one token, and appends it to the input[1, 2].

![Flow diagram of the generation loop: text, token IDs, embeddings plus position, transformer blocks, logits, sampling, new token, with an arrow looping back to the input.](https://atle.dev/static/agentswarm/llm-inside/generation-loop.svg)
*Figure 1. One pass through the pipeline yields one token, which is appended to the context before the loop runs again.*

```text
text -> token IDs -> embeddings + position -> [transformer blocks x L] -> logits over vocabulary -> sampling -> one new token
                                                                                                              |
                                  <-------------------------- append the token to the context and repeat ----+
```

The model is decoder-only because it stacks only decoder blocks with masked self-attention, so each position sees itself and earlier positions[2].
The transformer replaced recurrence because recurrent hidden states are computed step by step, which precludes parallelization within a training example[3].
Self-attention connects all positions with a constant number of sequential operations, so distant dependencies have short paths[3].
The running example is the prompt "The cat sat", with three tokens, processed by a toy model with d_model of 4, 2 heads and 1 block, using illustrative numbers rather than real model values.
For scale, the GPT-2 small model has d_model of 768 and a vocabulary of 50,257 entries, which the toy model replaces[1].
The roadmap follows the pipeline from tokenization to the worked example, then compares the approaches and summarises.
The scope excludes fine-tuning, interpretability and serving at scale.

## Step 1: Splitting Text into Tokens

Models could in principle read characters or whole words, but the sources give no direct comparison of a character model with subword units[4].
The Princeton lecture slides list large vocabulary size as a drawback of regular word tokens, alongside forms such as play and playing and compound words such as overripe[5].
Subword segmentation splits words into pieces, for example Hello_world. becomes [Hello] [_wor] [ld] [.][4].

Byte-pair encoding (BPE) begins with a vocabulary of single characters and adds common adjacent character pairs as new entries[5].
Take the lecture's words low, lowest, newer and wider, each with an end-of-word symbol *, giving low*, lowest*, newer* and wider*[5].
Illustrative counting (not from the source): the pairs e-r and l-o each occur twice, so they tie for the first merge, and here the tie is broken arbitrarily.
Merge e+r to get er, so the words become low*, lowest*, new+er*, wid+er*.
The slides list the vocabulary additions { r*, lo, low, er* } and show low* built as low + er* from l + o + w + e + r + *[5].
The paper reports that BPE and unigram models perform almost comparably[4].

SentencePiece implements a unigram language model as a second subword algorithm, but the source does not describe how its vocabulary is pruned or how segmentations are scored[4].
The sources given here do not describe WordPiece, so its rules are not explained in this section.

SentencePiece trains directly on raw sentences, without pre-tokenization, because pre-tokenization is language-dependent and makes lossless tokenization difficult[4].
It replaces whitespace with a meta symbol (U+2581), so whitespace is an ordinary symbol and detokenizing is joining the pieces and restoring the spaces[4].
The paper states that Decode(Encode(Normalize(text))) = Normalize(text), so the original text is recovered[4].

After segmentation, each token is mapped to an integer ID through a vocabulary table, so the model receives integers rather than strings[4].
In the paper's example, Hello world. is encoded as the IDs 151, 88, 21, 887 and 6, and decoding maps them back to the same text[4].
GPT-style models use BPE tokens, as the Princeton lecture slides on GPT note[5].

## Step 2: Embeddings and Positional Information

Each token is first mapped to an integer ID, and the model looks up that token's embedding in an embedding matrix whose rows are learned vectors of dimension $d_{\text{model}}$[2, 3].
The smallest GPT-2 uses 768 dimensions per token, and GPT-3 175B uses $d_{\text{model}} = 12288$ with a 2048-token context[2, 6].
Self-attention computes weighted sums over positions and is position-agnostic, so position information must be added[7].
The original Transformer adds a positional encoding to each input embedding, which works because the two vectors have the same dimension[3].

The sinusoidal scheme sets dimensions $2i$ and $2i+1$ of the encoding at position $pos$ to $PE_{(pos,2i)} = \sin(pos/10000^{2i/d_{\text{model}}})$ and $PE_{(pos,2i+1)} = \cos(pos/10000^{2i/d_{\text{model}}})$[3].
The authors hypothesised that, for any fixed offset $k$, $PE_{pos+k}$ is a linear function of $PE_{pos}$, which would make attention by relative position easy to learn; this is a hypothesis, not a proof[3].
The learned scheme instead trains one vector per position up to a maximum length, as in GPT-style models[7, 2].
In the original experiments, learned positional embeddings gave nearly identical results to the sinusoidal version[3].

Rotary position embedding (RoPE) rotates the query and key vectors by an angle proportional to their position, rather than adding a position vector to the embedding[7].
To derive it, take $d=2$ and set the query and key at positions $m$ and $n$ to $f_q(x_m,m) = (W_q x_m)e^{im\theta}$ and $f_k(x_n,n) = (W_k x_n)e^{in\theta}$, where $\theta$ is a preset non-zero constant[7].
Their inner product is then $\mathrm{Re}[(W_q x_m)(W_k x_n)^* e^{i(m-n)\theta}]$, which depends on the positions only through $m-n$[7].
For even $d$, the space is split into $d/2$ two-dimensional pairs, each with its own frequency $\theta_j = 10000^{-2(j-1)/d}$[7].
The paper derives that the attention sum decays as relative distance grows under this frequency choice, which is a derivation with a bound rather than an experiment[7].
Length flexibility is claimed as a property of the method, not proven for long inputs[7].
On WMT 2014 English-to-German, RoFormer scored 27.5 BLEU against 27.3 for the Transformer base, and it converged faster in BERT-style pre-training; these are experimental results[7].

The top block's output vector is multiplied by the embedding matrix, and the result is interpreted as a score for each word in the vocabulary[2].
In GPT-2 the logit for token $j$ is the dot product $h \cdot e_j$ of the final hidden state with that token's embedding, so the same matrix serves at both ends[1].
Vaswani et al. also shared the weight matrix between the embedding layers and the pre-softmax linear transformation[3].
Some later models, such as Llama and Mistral, learn a separate unembedding matrix instead[1].

## Step 3: Attention and Multi-Head Attention

Attention is a content-based lookup: each position compares what it is looking for with what every other position offers, and gathers information in proportion to the match[2, 3].
The layer's input rows (the residual stream) are multiplied by three learned weight matrices, $W^Q$, $W^K$ and $W^V$, giving the queries, keys and values: $Q = XW^Q$, $K = XW^K$ and $V = XW^V$, where $X$ holds one input row per position[2, 3].
The query represents the current token, the keys act as labels to be matched, and the values hold the content that is blended once the scores are known[2].

Scaled dot-product attention is computed as follows[3].

$$
\mathrm{Attention}(Q,K,V)=\mathrm{softmax}\!\left(\frac{QK^{\top}}{\sqrt{d_k}}\right)V
$$

Here $Q$, $K$ and $V$ are the packed query, key and value matrices, and $d_k$ is the dimension of the queries and keys[3].
Each entry $(QK^{\top})_{t,s}$ is the dot product of the query at position $t$ with the key at position $s$, and each output row is a weighted sum of value rows[3].
If the components of $q$ and $k$ are independent with mean 0 and variance 1, then $q \cdot k = \sum_{i=1}^{d_k} q_i k_i$ has mean 0 and variance $d_k$, so the dot products grow with $d_k$[3].
Dividing by $\sqrt{d_k}$ gives variance $\frac{1}{d_k} \cdot d_k = 1$, independent of $d_k$, which keeps softmax out of the regions with extremely small gradients[3].
This is a derivation under the stated independence assumption, and the authors present the small-gradient problem as a suspicion, not a proven result[3].

In a decoder, position $t$ must not see later positions, so before the softmax the entries with $s > t$ (the upper triangle of the score matrix) are set to $-\infty$[3, 1].
Softmax maps $-\infty$ to 0, so those positions receive exactly zero weight and each row sums to 1 over the visible positions only[1].
Because each output depends only on tokens up to its own position, the model can be trained to predict the next token at every position without reading the answer[1].

As a toy example with three tokens and $d_k = 2$ (illustrative numbers, not from any source), take $Q = K = V = \begin{pmatrix}1&0\\0&1\\1&1\end{pmatrix}$.
The raw scores $QK^{\top}$ are $\begin{pmatrix}1&0&1\\0&1&1\\1&1&2\end{pmatrix}$; after masking and dividing by $\sqrt{2}\approx1.41$, row 1 sees only itself and outputs $(1,0)$.
Row 2 sees positions 1 and 2, with scaled scores $0$ and $0.71$, so its softmax is $(0.33, 0.67)$ and its output is $(0.33, 0.67)$.
Row 3 sees all three keys, with scores $(0.71, 0.71, 1.41)$, so its softmax is about $(0.25, 0.25, 0.50)$ and its output is about $(0.75, 0.75)$.

![A three-by-three attention weight grid with the upper triangle masked as minus infinity, showing softmax weights per row and the resulting output vectors.](https://atle.dev/static/agentswarm/llm-inside/causal-mask-toy-attention.svg)
*Figure 2. Masked cells get zero weight, so each row's weights sum to 1 over the positions it can see. Row 3 sees all three keys.*

Multi-head attention splits the projections into $h$ heads of size $d_{head}$, runs them in parallel, concatenates the results and projects them with $W^O$: $\mathrm{MultiHead}(Q,K,V)=\mathrm{Concat}(\mathrm{head}_1,\ldots,\mathrm{head}_h)W^O$, where $\mathrm{head}_i = \mathrm{Attention}(QW_i^Q, KW_i^K, VW_i^V)$[3].
The original Transformer uses $h=8$ heads with $d_k=d_v=d_{model}/h=64$, so the total computational cost is similar to that of one full-size head[3].
The authors argue that multi-head attention lets the model jointly attend to information from different representation subspaces at different positions, which a single averaged head inhibits[3].
This is the authors' argument, supported by experiments rather than proved: single-head attention was 0.9 BLEU worse than the best setting in their ablation[3].

## Step 4: Inside a Transformer Block

A decoder block takes the residual stream, a sequence of d-dimensional vectors with one vector per token position, and returns an updated sequence[1].
Each block has two sublayers: masked self-attention first, then a position-wise feed-forward network[2].
The mask keeps the prediction for position i dependent only on known outputs at earlier positions[3].

The feed-forward network applies two linear transformations with a nonlinearity between them, using the same parameters at every position[3].
The original Transformer used a ReLU, with $d_{model}=512$ and inner dimension $d_{ff}=2048$, four times $d_{model}$[3].
GPT-2 uses GELU, and GPT-3 uses a feed-forward layer four times the size of the bottleneck layer[1, 6].
Attention is the only part of the block that moves information between positions, while the feed-forward network transforms each position's vector on its own[3].

Each sublayer is wrapped in a residual connection followed by layer normalization[3].
In the residual stream view, a sublayer returns an update $\Delta$ added to its input, so $x_{next} = x + \Delta$[1].
A Jacobian here means the matrix of derivatives of a sublayer's output with respect to its input, so the derivative of a residual add contains an identity term[1].
This identity term means gradients reach early layers without being multiplied through every sublayer's derivative, which the source describes as what makes deep networks trainable[1].
The original paper wrote each sublayer as $\mathrm{LayerNorm}(x + \mathrm{Sublayer}(x))$, the post-norm arrangement[3].
The GPT-3 paper uses the pre-normalization ordering of GPT-2, but the sources here do not compare the two orderings[6].

$$
\mathrm{LN}(x) = \gamma \odot \frac{x - \mu}{\sigma} + \beta
$$

Here $x$ is one position's vector, $\mu$ and $\sigma$ are the mean and standard deviation of its components, and $\gamma$ and $\beta$ are learned scale and shift vectors[1].
Normalization fixes the scale of the activations passed on, and the learned $\gamma$ and $\beta$ let the model restore any scale it needs[1].

Blocks are stacked one after another, and each block has its own weights in both sublayers[2].
The largest GPT-3 has 96 layers, $d_{model}=12288$ and 96 heads, and the smallest has 12 layers, $d_{model}=768$ and 12 heads[6].
The layer count, width and head count are design choices made for computational efficiency, and the GPT-3 authors report that validation loss is not strongly sensitive to them within a reasonably broad range[6].

## Step 5: Next-Token Prediction and Training

At the top of the stack, the final hidden state for each position is multiplied by an unembedding matrix, which gives one score (a logit) per vocabulary entry[1].
In GPT-2 the unembedding matrix is the transpose of the input embedding matrix, so the logit for token $j$ is the dot product of the final representation $h$ with that token's embedding $e_j$[1].
A softmax turns these scores into a probability distribution over the next token[1, 2].

$$
P(j \mid \text{context}) = \frac{\exp(\text{logit}_j)}{\sum_{k=1}^{|V|} \exp(\text{logit}_k)}
$$

Here $|V|$ is the vocabulary size, about 50,000 entries for GPT-2[1].
A decoder-only model stacks only decoder blocks with masked self-attention, and it generates one token at a time, appending each new token to its input for the next step[2].
Its probability for a text is factorised into next-token terms, $P(\text{token}_0,\dots,\text{token}_T)=\prod_t P(\text{token}_{t+1}\mid \text{token}_{0..t})$[1].

Training maximises the probability of the true next token, which is the same as minimising the cross-entropy loss, the negative log-likelihood averaged over positions: $\mathcal{L} = -\frac{1}{T}\sum_{t=0}^{T-1}\log P(\text{token}_{t+1}\mid \text{token}_{0..t})$, where a sequence of $T+1$ tokens gives $T$ predictions[1].
The causal mask gives future positions zero attention weight, so the prediction at position $t$ depends only on tokens $0$ to $t$[1].
Because every position has a true next token, all of them can be scored in one parallel pass with the true tokens supplied as inputs, which is the teacher-forcing setup[1, 5].
Generation has no such shortcut, because each new token must be produced before the next one can be predicted.

Pretraining uses large amounts of text, and the GPT-3 authors describe GPT-3 as an autoregressive language model with 175 billion parameters[6].
The GPT-3 model has 175 billion parameters, 96 layers and a model width of 12288, and it was trained on 300 billion tokens, with filtered Common Crawl making up 60% of the training mix[6].
The authors report that validation loss follows a smooth power-law trend with training compute, an empirical observation rather than a proof[6].
Their experiments show that few-shot performance improves faster with model size than zero-shot performance, so a model shown demonstrations in its prompt, with no gradient updates, gains more from them as it grows[6].

The earlier pretrain-then-fine-tune view pretrained the model and then replaced its final layer and trained on a labelled dataset for each task[5].
The GPT-3 authors note that this approach needs a large task-specific dataset, typically thousands to hundreds of thousands of examples, for each task[6].

## Step 6: The KV Cache and Fast Generation

Generation is sequential because each new token is appended to the context and the whole forward pass runs again to choose the token after it[1].
During generation the output at one position affects the input at the next position, which prevents the parallel computation that makes training fast[8].
Causal masking stops each token from attending to future positions, and the lesson says that cached keys and values from positions 0 to t−1 are reused directly[1].

The KV cache stores these keys and values for all previous positions, so each step computes only the new token's query, key and value, and concatenates the new key and value to the cache[1, 2].
Here $T$ is the number of tokens so far, and generating token $t$ without a cache recomputes queries, keys and values for all $T$ tokens, giving $O(T^2)$ total work in the lesson's terms[1].
With the cache, step $t$ takes $t$ query-key dot products, one new query against the $t$ cached keys, so each step costs $O(T)$ in attention[1].

The cache is not free: in the lesson's notation, $L$ is the number of layers, $T$ the number of cached positions and $d$ the model width, and the memory is $O(L \times T \times d)$ per sequence, so it grows linearly with sequence length[1].
Shazeer identifies the bottleneck as memory bandwidth, because incremental decoding must repeatedly reload the large keys and values tensors[8].

Multi-query attention is Shazeer's response: all query heads share a single set of keys and values, which reduces the size of these tensors by a factor of the number of heads $h$[8].
Empirically, Shazeer reports that the resulting models can be much faster to decode, with only minor quality degradation from the baseline[8].
On WMT14 English-German translation, his amortized decoder time fell from 46 to 3.8 microseconds per token, while dev-set perplexity and BLEU were only slightly worse than the baseline[8].

## Step 7: Turning Logits into Text: Sampling

A language model ends its forward pass with logits, one score per vocabulary entry, and the softmax turns them into a probability distribution over the next token[1].
Sampling picks one token from that distribution, and the rule chosen changes the text that comes out.
Beam search keeps the b highest-scoring partial continuations, and common practice is to use it for maximisation-based decoding[9].
Holtzman et al. found that maximisation yields text that is bland, incoherent, or stuck in repetitive loops[9].
In their experiments, greedy decoding of GPT-2 Large reached a repetition rate of 73.66%, against 0.28% for human text[9].
Pure sampling, which draws from the full distribution, produces text that is incoherent and almost unrelated to the context, which the authors attribute to the unreliable tail of many low-probability tokens[9].

Temperature $t$ divides each logit $u_l$ before the softmax, so that $p(x = V_l) = \exp(u_l/t) / \sum_{l'} \exp(u_{l'}/t)$[9].
For illustration, take logits $(2, 1, 0)$: at $t = 1$ the probabilities are about $(0.67, 0.24, 0.09)$, at $t = 0.5$ they sharpen to about $(0.87, 0.12, 0.02)$, and at $t = 2$ they flatten to about $(0.51, 0.31, 0.19)$.
These are our own computed numbers, not results from the sources.
Lower temperature skews the distribution toward high-probability tokens, which implicitly lowers the mass in the tail[9].

![Bar chart of Probability of the token. Token 1 (logit 2): t = 0.5 0.87, t = 1 0.67, t = 2 0.51; Token 2 (logit 1): t = 0.5 0.12, t = 1 0.24, t = 2 0.31; Token 3 (logit 0): t = 0.5 0.02, t = 1 0.09, t = 2 0.19.](https://atle.dev/static/agentswarm/llm-inside/temperature-sharpening-chart.svg)
*Figure 3. Same logits $(2, 1, 0)$ at three temperatures: at $t = 0.5$ the top token takes most of the mass, and at $t = 2$ the bars are nearly even. Numbers are illustrative.*

Top-k sampling keeps the $k$ most probable tokens, renormalises their probabilities, and samples from them[9].
A fixed $k$ is its weakness, because the next-token distribution can be flat over tens or hundreds of options in some contexts and concentrated on one or a few tokens in others[9].
Nucleus (top-p) sampling instead takes the smallest set $V^{(p)}$ whose cumulative probability reaches $p$, so that $\sum_{x \in V^{(p)}} P(x \mid x_{1:i-1}) \geq p$, and renormalises over that set[9].
Because the set is defined by cumulative mass, its size adapts to the shape of the distribution[9].

With $p = 0.95$, nucleus sampling obtained perplexity of 13.13 against 12.38 for human text, and 0.36% repetition against 0.28% for humans, measured on GPT-2 Large[9].
The paper's distributional comparisons, including Zipf coefficients, Self-BLEU and repetition, are experiments, while its claim that the unreliable tail must be truncated is presented as a result of the authors' experiments[9].
Values of p in [0.9, 1) match the human distribution of text in the authors' Self-BLEU experiments[9].
The authors note that normal values of p in this range sit in the usual parameter range, while temperatures below 0.9 severely increase repetition[9].

## Worked Example: One Prompt, End to End

This section traces one short prompt through a toy model whose numbers are invented for illustration and are not values from any real model.
The toy model has a vocabulary of six entries, a model dimension $d_{model}=4$, 2 heads of size $d_{head}=2$, and 1 block.

Stage 1 is tokenization: illustratively, "The", "cat" and "sat" map to IDs 0, 3 and 5 in a toy vocabulary table, so the prompt becomes $(0, 3, 5)$.
Real GPT-2 tokens are usually parts of words, because GPT-2 uses byte pair encoding to create its vocabulary[2].

Stage 2 is embedding and position: the IDs index rows of the embedding matrix, and a position vector is added to each token's embedding[2].
The invented residual-stream rows are $x_0=(1,0,1,0)$, $x_1=(0,1,1,0)$ and $x_2=(1,1,0,1)$, and they already include the position vectors.

Stage 3 is layer normalization, $\mathrm{LN}(x)=\gamma(x-\mu)/\sigma+\beta$, where $\mu$ and $\sigma$ are the mean and standard deviation of the row's entries[1].
For $x_0=(1,0,1,0)$ we have $\mu=0.5$ and $\sigma=0.5$, so with $\gamma=1$ and $\beta=0$ the row becomes $(1,-1,1,-1)$.
The attention steps below use the unnormalized rows to keep the arithmetic short, which is a simplification.

Stage 4 is queries, keys and values: the first-head vectors below are chosen by hand with $d_k=2$, not computed from weights: $q_2=(1,1)$, $k_0=(1,0)$, $k_1=(0,1)$, $k_2=(1,1)$, $v_0=(1,0)$, $v_1=(0,1)$ and $v_2=(1,1)$.

Stage 5 is scores and the causal mask: the scores $QK^\top/\sqrt{d_k}$ are computed, and future entries are set to $-\infty$ before the softmax[1, 2].
With $d_k=2$ the scaling factor is $1/\sqrt{2}\approx0.707$, so the raw dot products $q_2\cdot k_0=1$, $q_2\cdot k_1=1$ and $q_2\cdot k_2=2$ give scaled scores $(0.71, 0.71, 1.41)$.
The softmax over these three scores gives weights of about $(0.25, 0.25, 0.50)$, matching the attention section.

Stage 6 is the attention output and residual: the block adds its result to the residual stream, $x^{(l+1)} = x^{(l)} + \Delta^{(l)}$[1].
Applying these weights to the first-head values gives $0.25\,v_0+0.25\,v_1+0.50\,v_2\approx(0.75,0.75)$ for position 2, matching the attention section.

Stage 7 is the feed-forward network, $\mathrm{FFN}(x)=\mathrm{GELU}(xW_{up}+b_{up})W_{down}+b_{down}$, followed by a second residual addition[1].
In GPT-2 small the first FFN layer has 768*4 = 3072 units[2].

Stage 8 is logits: the final hidden state at the last position is multiplied by the transpose of the embedding matrix, giving one score per vocabulary entry[1].
The invented logits for the six toy entries are $z=(2.0, 1.0, 0.5, 0.1, -1.0, 0.0)$, and they are not computed from the block above.

Stage 9 is softmax with temperature: each logit is divided by the temperature $\tau$ before normalizing, and lower $\tau$ sharpens the distribution[1].
With $\tau=1$ the probabilities are about $p \approx (0.52, 0.19, 0.12, 0.08, 0.03, 0.07)$.

Stage 10 is sampling: top-k sampling keeps the k highest-probability tokens, while nucleus (top-p) sampling keeps the smallest set whose cumulative probability reaches p[1].
With $p=0.9$, the sorted cumulative sums are $0.52, 0.71, 0.83, 0.91$, so the kept set is the top four entries, IDs 0, 1, 2 and 3.
The chosen token is appended, and the loop repeats until the context is generated or an end-of-sequence token is produced[2].

![Bar chart of Cumulative probability. Top 1 token: 0.52; Top 2 tokens: 0.71; Top 3 tokens: 0.83; Top 4 tokens: 0.91.](https://atle.dev/static/agentswarm/llm-inside/nucleus-cumulative-chart.svg)
*Figure 4. Adding tokens in order of probability, the cumulative probability first reaches the p = 0.9 threshold at the fourth token (0.91), so IDs 0 to 3, four of the six tokens, are kept. The numbers are invented.*

Stage 11 is the next step with the KV cache: the keys and values of positions 0 to 2 are stored, so the new token computes only its own query, key and value and attends to the cached keys and values[1, 2].
The cache makes each step O(T) in attention rather than O(T^2), and its memory grows with sequence length, layers and heads[1].

In GPT-2 small the model dimension is $d=768$, the vocabulary has about 50,000 entries, there are 12 layers and 12 heads, and the model handles 1024 positions[1, 2].
Real models differ from this toy in scale, in trained weights, and in the exact form of each stage, so the probabilities here are not model outputs.

## Side by Side: Comparing the Main Approaches

Each choice addresses a specific limitation, and the strength of support differs, so the tables record which is which.

| Tokenizer | Limitation addressed | Support |
|---|---|---|
| BPE | Open vocabulary via subword units | Experiment: almost comparable to unigram[4] |
| Unigram LM | Probabilistic segmentation model | Experiment: almost comparable to BPE[4] |
| WordPiece | Not covered by the sources | Not covered |
| Raw words | Large vocabulary; baseline | Subwords improved BLEU over words[4] |

| Positional scheme | Limitation addressed | Support |
|---|---|---|
| Sinusoidal | Order must be injected; possible extrapolation to longer sequences | Hypothesis for extrapolation[3] |
| Learned absolute | Order must be injected | Experiment: nearly identical to sinusoids[3] |
| Rotary (RoPE) | Position enters only as relative offset in the dot product | Derived in 2D; experiments on long text classification[7] |

| Attention variant | Quality | Decoding speed and cache |
|---|---|---|
| Multi-head | Baseline | Reloads large keys and values each step[8] |
| Multi-query | Slightly worse perplexity than baseline | Experiment: 3.9 ms against 47 ms per decoding step (WMT 2014)[8] |

| Decoding method | Limitation addressed | Support |
|---|---|---|
| Greedy or beam search | Bland, repetitive text | Experiment: degeneration observed[9] |
| Pure sampling | Incoherent text | Experiment; attributed to the unreliable tail[9] |
| Temperature | Reshapes whole distribution | Experiment; lower values reduce diversity[9] |
| Top-k | Constant k can be too small or too large | Experiment[9] |
| Top-p (nucleus) | Set size adapts to the distribution | Experiment: perplexity closest to human text[9] |

The speed gains come from one translation benchmark and one hardware setup, so they are experimental rather than proven[8].
Beam search suits directed tasks, where the input tightly scopes the output, while nucleus sampling is the paper's best available strategy for open-ended long-form text[9].

## Summary and Check Your Understanding

A language model assigns a probability to each next token given the tokens before it, and it generates text by repeating one loop[1].
Text is split into tokens, and a vocabulary table maps each token to an integer ID[4].
Learned embeddings convert each input token into a vector of dimension $d_{model}$, and positional encodings are added because the model has no recurrence or convolution[3].
A stack of blocks then applies masked self-attention and a feed-forward network, each wrapped in a residual connection and layer normalization[1].
The final vectors become one logit per vocabulary entry, and softmax turns the logits into probabilities[1].
Temperature, top-k or top-p sampling then picks one token, which is appended to the context[9].
The KV cache stores the keys and values of earlier positions, so each new step reuses them[1].

The check questions below test the main ideas.

- Why are attention scores divided by $\sqrt{d_k}$? Large dot products push softmax into regions with extremely small gradients, so the scaling counteracts this[3].
- What does the causal mask do, and why can training be parallel but generation not? The mask sets future positions to $-\infty$ before softmax, so training predicts every position in one pass, while generation needs each token before the next can be computed[1, 8].
- What is cached in the KV cache, and why not queries? Keys and values of earlier positions are stored and reused, because only the new token's query is needed at each step[1].
- How does temperature 0.5 differ from top-p 0.9? Temperature 0.5 divides the logits by 0.5 before softmax to sharpen the whole distribution, whereas top-p 0.9 keeps the smallest set of tokens whose cumulative probability reaches 0.9[9].
- Why does RoPE give relative-position dependence? Rotating queries and keys by angles proportional to position makes their dot product depend only on the offset between them[7].
- What do residual connections do for deep stacks? They keep an identity path, so each block adds a change to the stream and gradients reach early layers directly[1].

## References

1. sotmasman.github.io (n.d.). [*Lesson 3 · Forward Pass*](https://sotmasman.github.io/LLM-mechanics/lesson3.html). sotmasman.github.io (guide).
2. Alammar, J. (n.d.). [*The Illustrated GPT-2 (Visualizing Transformer Language Models)*](https://web.archive.org/web/20260430183753/https://jalammar.github.io/illustrated-gpt2). web.archive.org (blog).
3. Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, L., Polosukhin, I. (2017). *Attention Is All You Need*. arXiv preprint 1706.03762. Cited at pages 2, 3, 4, 5, 6, 9.
4. Kudo, T., Richardson, J. (2018). *SentencePiece: A simple and language independent subword tokenizer and detokenizer for Neural Text Processing*. arXiv preprint 1808.06226.
5. cs.princeton.edu (n.d.). [*Improving Language*](https://www.cs.princeton.edu/courses/archive/spring20/cos598C/lectures/lec4-pretraining.pdf). cs.princeton.edu (institutional).
6. Brown, T. B., Mann, B., Ryder, N., Subbiah, M., Kaplan, J., Dhariwal, P., Neelakantan, A., Shyam, P., Sastry, G., Askell, A., et al. (2020). *Language Models are Few-Shot Learners*. arXiv preprint 2005.14165. Cited at pages 1, 3, 5, 8, 9, 11.
7. Su, J., Lu, Y., Pan, S., Murtadha, A., Wen, B., Liu, Y. (2021). *RoFormer: Enhanced Transformer with Rotary Position Embedding*. arXiv preprint 2104.09864.
8. Shazeer, N. (2019). *Fast Transformer Decoding: One Write-Head is All You Need*. arXiv preprint 1911.02150. Cited at pages 1, 4, 5, 7, 8.
9. Holtzman, A., Buys, J., Du, L., Forbes, M., Choi, Y. (2019). *The Curious Case of Neural Text Degeneration*. arXiv preprint 1904.09751. Cited at pages 1, 2, 3, 4, 5, 6, 7, 8, 9.
