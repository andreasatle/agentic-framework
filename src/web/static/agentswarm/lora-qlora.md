# Low-Rank Adaptation (LoRA) and Quantized Low-Rank Adaptation (QLoRA): The Mathematics, the Numerics and the Practice

## Scope, notation and how to read the claims

Throughout, $W_0 \in \mathbb{R}^{d \times k}$ is the frozen pretrained weight of one dense layer, with input $x \in \mathbb{R}^k$ and output $h \in \mathbb{R}^d$[1].
The trainable factors are $B \in \mathbb{R}^{d \times r}$ and $A \in \mathbb{R}^{r \times k}$, with rank $r \ll \min(d, k)$, and the adapted layer computes $h = W_0 x + (\alpha/r) B A x$, where $\alpha$ is a constant in $r$[1].
Block size, code book and bit width are defined where quantization is introduced.

Labels: Proved marks a theorem or derivation, Measured marks an empirical result with its model, dataset and numbers, and Rule of thumb marks a heuristic or recommended practice.
Results derived in this document, which a source does not state, are marked derived here.
Only the key claims of each section carry a label, not every sentence.

LoRA changes what is trained: the pretrained weights stay fixed and only the low-rank factors $A$ and $B$ receive gradient updates[1].
Quantization changes how the frozen $W_0$ is stored, in a few bits per weight with block scales[2].

## The LoRA update: definition, parameter and memory counts, initialization

LoRA keeps the pretrained weight matrix $W_0 \in \mathbb{R}^{d \times k}$ frozen and represents its update by a low-rank product, so that for an input $x \in \mathbb{R}^k$ the modified layer computes $h = W_0 x + (\alpha/r) B A x$, with $B \in \mathbb{R}^{d \times r}$, $A \in \mathbb{R}^{r \times k}$, rank $r \ll \min(d, k)$, and $\alpha$ a constant in $r$[1].
The trainable parameters are $A$ and $B$ only, so a layer has $r(d + k)$ trainable parameters, against $dk$ for a full update of $W_0$[1].
For example, with $d = k = 4096$ and $r = 8$, the adapter has $8 \times 8192 = 65{,}536$ parameters, against $16{,}777{,}216$ for the full matrix, a ratio of 256 (derived here).
For GPT-3 175B fine-tuned with Adam, Hu et al. report that LoRA can reduce the number of trainable parameters by 10,000 times and the GPU memory requirement by 3 times[1].
The memory saving comes from not storing optimizer states for frozen parameters, and the source reports a VRAM reduction of up to 2/3 for a large Transformer trained with Adam when $r \ll d_{model}$[1].
The saving does not cover the frozen weights $W_0$, which still occupy memory during deployment, since the pre-trained model is still needed[1].
The initialization is $B = 0$ with $A$ random Gaussian, so $\Delta W = BA = 0$ at the start and the model begins exactly at the pretrained function[1].
Let $L$ be the loss, $x \in \mathbb{R}^k$ the layer input, $g = \partial L/\partial h \in \mathbb{R}^d$ the gradient at the layer output, and $u = A x \in \mathbb{R}^r$ the intermediate vector, so that $h = W_0 x + (\alpha/r) B u$[1].
The gradient with respect to $B$ is $\partial L/\partial B = (\alpha/r)\, g\, u^\top \in \mathbb{R}^{d \times r}$, since $\partial L/\partial B_{ij} = g_i (\alpha/r) u_j$ (derived here).
The gradient with respect to $u$ is $\partial L/\partial u = (\alpha/r) B^\top g \in \mathbb{R}^r$, because $h_i$ contains $(\alpha/r)\sum_j B_{ij} u_j$ (derived here).
Since $u = A x$, the chain rule gives $\partial L/\partial A = (\alpha/r) B^\top g\, x^\top \in \mathbb{R}^{r \times k}$ (derived here).
At initialization $B = 0$, so $\partial L/\partial A = 0$ at step one, while $\partial L/\partial B$ is nonzero whenever $g$ and $Ax$ are nonzero, so only $B$ moves first.
Setting both $A$ and $B$ to zero would give a saddle with zero gradient in both factors, so no signal would reach either matrix, which is why $A$ is random (derived here).
Because $W = W_0 + (\alpha/r) B A$ can be computed once and stored, the deployed model has no added inference latency compared to a fully fine-tuned model, by construction[1].

![Block diagram: input x splits into a frozen W\_0 box and a chain of two trainable boxes A then B with an alpha over r scale; both outputs join at a sum node producing h.](https://atle.dev/static/agentswarm/lora-qlora/lora-adapter-layout.svg)
*Figure 1. The frozen W\_0 path and the thin trainable A-then-B path run in parallel and are summed. Only the thin path is trained.*

## Why the weight change is assumed low rank, and the evidence

The hypothesis is that the update $\Delta W$ to a pretrained matrix $W_0$ has a low intrinsic rank[1].
This is a hypothesis about $\Delta W$, not a theorem that $\Delta W$ is low rank; the evidence below consists of measurements on specific models and tasks.

Hu et al. cite Aghajanyan et al. for the finding that pretrained language models have a low "intrinsic dimension" and can still learn efficiently despite a random projection to a smaller subspace[1].

On GPT-3 175B with 18M trainable parameters, adapting $W_q$ and $W_v$ at rank 4 gave 73.7% on WikiSQL and 91.3% on MultiNLI, while adapting $W_q$ alone at rank 8 gave 70.4% and 91.0%[1].
A rank as small as one sufficed for adapting $W_q$ and $W_v$ on these datasets, but the authors do not expect a small $r$ to work for every task[1].
On GPT-2 Medium the optimal rank lies between 4 and 16 depending on the metric[1].

To compare subspaces, Hu et al. take the top $i$ right-singular vectors of the learned $A$ at $r = 8$ (columns of $U_i$) and the top $j$ at $r = 64$ (columns of $U_j$), and measure $\phi = \lVert U_i^\top U_j \rVert_F^2 / \min(i, j)$, which lies in $[0,1]$[1].
The value 1 means complete overlap of the subspaces, and 0 means complete separation[1].
Runs with different random seeds at $r = 64$ share common singular directions, while two random Gaussian matrices share none[1].

To relate $\Delta W$ to $W_0$, Hu et al. project $W_0$ as $U^\top W_0 V^\top$, where $U$ and $V$ hold the top-$r$ left and right singular vectors of $\Delta W$ as columns[1].
The projected norm is compared with the full norm $\lVert W_0 \rVert_F$[1].
For $r = 4$ in the 48th layer, the projected norm is 0.32 against $\lVert W_q \rVert_F = 61.95$, and $\lVert \Delta W_q \rVert_F = 6.91$, and the authors conclude that $\Delta W$ amplifies directions not emphasized in $W_0$[1].

As a derivation, for $M = \sum_i \sigma_i u_i v_i^\top$ the Eckart-Young theorem gives the best rank-$r$ approximation in the Frobenius norm as $M_r = \sum_{i \le r} \sigma_i u_i v_i^\top$, with squared error $\lVert M - M_r \rVert_F^2 = \sum_{i > r} \sigma_i^2$.

## The scale alpha/r, the learning rate, Adam and rank-stabilized LoRA

In the original formulation the adapter output is scaled by $\alpha/r$, where $\alpha$ is a constant that does not depend on $r$[1].
Hu et al. state that when optimizing with Adam, tuning $\alpha$ is roughly the same as tuning the learning rate if the initialization is scaled appropriately, so $\alpha$ is set to the first $r$ tried and not tuned[1].
This is a rule of thumb from Hu et al., not a derived result.

Adam keeps running estimates $m$ and $v$ of the first and second moments of each parameter's gradient $g$, where $m$ is the running mean of $g$, $v$ is the running mean of $g^2$, and $\eta$ is the learning rate, so its step is approximately $\eta\, m/(\sqrt{v}+\epsilon)$ with a small constant $\epsilon$ (derived here).
If the gradient is multiplied by a constant $c > 0$, then $m$ and $\sqrt{v}$ both scale by $c$, so the ratio and the step are approximately unchanged (derived here, up to the small constant $\epsilon$).
With $x_n$ the input to the adapter and $g_n$ the gradient of the loss with respect to the adapter output at sample $n$, the gradients are $\nabla_B L = \gamma_r g_n x_n^T A^T$ and $\nabla_A L = \gamma_r B^T g_n x_n^T$, so $\gamma_r$ is a gradient factor that Adam largely normalizes away (derived here)[3].
Scaling $\gamma_r$ therefore changes the function's step through the product $BA$, which is not the same as scaling $\eta$.

Kalajdzievski defines a rank-stabilized adapter $\gamma_r BA$ through two conditions: if the inputs to the adapter have i.i.d. entries whose $m$-th moment is $\Theta_r(1)$, the outputs have $m$-th moment $\Theta_r(1)$, and if the loss gradients with respect to the outputs are $\Theta_r(1)$, the gradients into the input are also $\Theta_r(1)$[3].
Theorem 3.2 states that, in expectation over initialization, all adapters are rank-stabilized if and only if $\gamma_r \in \Theta_r(1/\sqrt{r})$, and otherwise learning is unstable or collapsing for sufficiently large $r$[3].
The proof is a derivation: with $B_0 = 0$ and $\mathbb{E}(A_0^T A_0) = r\sigma_A I$, the output term is of order $\gamma_r^2 r$[3].
For the forward-pass term to stay $\Theta_r(1)$ as $r \to \infty$, the source requires $\Theta_r((\gamma_r^2 r)^m) = \Theta_r(1)$, equivalently $\gamma_r \in \Theta_r(1/\sqrt{r})$[3].
With $\gamma_r = \alpha/r$ the gradient collapses as the rank increases, which the source identifies as overly aggressive scaling that slows learning[3].
Measured: fine-tuning Llama 2 on 20,000 OpenOrca examples with AdamW and learning rate 0.00005, LoRA runs at ranks 4 to 2048 converge to similar loss, while rsLoRA improves performance at higher rank[3].
A learning-rate sweep shows that LoRA at rank 4 reaches perplexity 1.863 at its best learning rate, which does not match rsLoRA at rank 2048 with the default learning rate at 1.836[3].

The rsLoRA scale is $\alpha/\sqrt{r}$, and the adapter keeps the LoRA form, so $W + \gamma_r BA$ is used in inference with no change in inference cost across ranks[3].
Larger ranks therefore cost more compute during training but not during inference[3].
The theorem concerns stability in the limit of large $r$ and makes no claim that performance is better at every rank[3].
The proof assumes $B$ initialized to zero, the entries of $A$ i.i.d. with mean zero and variance independent of $r$, $\gamma_r \to 0$, adapter inputs i.i.d. with $\Theta_r(1)$ moments, and SGD updates with learning rate $\eta$[3].

## Which matrices to adapt: attention query and value versus all linear layers

In the original LoRA study on GPT-3 175B, a fixed budget of 18M trainable parameters was spread over attention weights: one weight type at rank 8, or two types at rank 4, across all 96 layers[1].
Adapting Wq and Wv together was best overall on WikiSQL and MultiNLI, while putting the whole budget into Wq or Wk alone was significantly worse[1].
The MLP modules were frozen for simplicity and parameter efficiency[1].
QLoRA reports a different comparison, on LLaMA rather than GPT-3: adapting only the query and value attention projections did not match full 16-bit fine-tuning for large base models[2].
On LLaMA 7B fine-tuned on Alpaca, LoRA on all linear transformer-block layers was required to match full fine-tuning, and the projection dimension r did not affect performance[2].

Take a transformer layer with square matrices of size $d_{model} \times d_{model}$, so $d = k = d_{model}$ in the rank-$r$ count $r(d+k)$ for one adapter[1].
Adapting Wq and Wv, one adapter each, costs $2 \times 2 r d_{model} = 4 r d_{model}$ per layer (derived here).
Adapting all four attention matrices Wq, Wk, Wv and Wo, one adapter each, gives $8 r d_{model}$ per layer[1].
With the paper's convention $d_{ff} = 4 d_{model}$, one MLP matrix with one adapter adds $r(d_{model}+d_{ff}) = 5 r d_{model}$ parameters, so the two MLP matrices give $10 r d_{model}$ (derived here)[1].

Rule of thumb: adapt all linear layers of each transformer block when memory allows[2].
Rule of thumb: start with a small rank, since rank 1 to 4 was competitive on the tasks tested, though a small r may not work for every task[1].

## Merging the adapter versus keeping it separate

When deployed, the adapted weight can be computed once and stored as W = W0 + BA, where W0 and BA are both in R^{d x k}, so W has the same shape as W0[1].
Because the merged weight is stored and used as usual, inference introduces no additional latency compared with a fully fine-tuned model, by construction[1].
Keeping the adapter separate stores only B and A for each task while the base W0 is shared, so one base model serves many tasks[1].
To switch tasks in the merged setting, one subtracts BA to recover W0 and then adds a different B'A', a quick operation with very little memory overhead[1].
The separate form adds two thin products per adapted layer, A applied to x and then B applied to the result.
Absorbing A and B into W makes it hard to batch inputs for different tasks in one forward pass[1].
Floating-point caveat (derived here): if W0 and the update are stored in 16-bit, the sum is rounded, so merged and unmerged outputs differ at the level of rounding.
In mlx-lm, mlx_lm.fuse with the --adapter-path flag merges a trained adapter into the base weights for serving[4].
If the base is quantised, fusing raises the question of requantisation, treated in the section on fusing an adapter trained on a 4-bit base.

## QLoRA: NormalFloat, block-wise absmax, double quantization, paged optimizers, gradients

Block-wise absmax quantization splits a weight tensor into contiguous blocks of size I, and each block is quantized independently with its own quantization constant[2, 5].
Let q_1, ..., q_16 be the code book, a fixed set of 16 values in [-1, 1] (a 4-bit code has 2^4 = 16 entries), and let each stored weight be represented by a 4-bit index into it[6].
For a block with entries w_i, i in I, the constant is c = max_i |w_i|, and each weight is normalized to x_i = w_i / c in [-1, 1][5].
Each normalized x_i is then assigned the index of the nearest code value, so the stored state is the 4-bit index per weight plus the constant c[6].
Dequantization computes w_i approximately equal to c q(x_i), where q(x_i) is the code value at the stored index[6].

![Flow diagram: block of weights, absmax constant c, normalize to (-1,1), nearest code value gives 4-bit index; stored indices and c are dequantized by multiplying the code value by c.](https://atle.dev/static/agentswarm/lora-qlora/absmax-block-quantization.svg)
*Figure 2. Follow one block from weights to stored indices and back. Only the 4-bit indices and the constant c are kept.*

NormalFloat (NF4) is a 4-bit data type whose 16 values are quantiles of a normal distribution normalized into [-1, 1][2].
The authors estimate the quantiles of N(0,1) and split them into an asymmetric negative and positive part so that zero is exactly representable[2].
The authors state that this data type is information theoretically optimal for zero-centered normal data, in the sense that each quantization bin receives an equal expected number of values[2].
Yoshida shows that this claim does not hold: after absmax normalization the distribution of normalized values depends on the block size, so a single fixed code cannot be optimal for all block sizes[6].
Blumenberg et al. note that equal probability per codebook point is optimal only for uniformly distributed input, and they derive an expectation-maximization algorithm in the style of Lloyd's algorithm that computes the codebook minimizing the mean squared error (MSE) or mean absolute error (MAE), called BOF4[5].
Their measured results show BOF4 and BOF4-S equal to or better than NF4 and AF4 in quantization error, and BOF4-S at equal or lower WikiText-2 perplexity than NF4 at block size 64 for the Llama-3.1 8B and Qwen-2.5 7B models[5].

Double quantization quantizes the fp32 block constants in a second step, using 8-bit floats with a block size of 256[2].
Derived here: with 32-bit constants and block size 64 the constants cost 32/64 = 0.5 bits per parameter, while with 8-bit second-level codes they cost 8/64 + 32/(64 · 256) = 0.127 bits per parameter, a saving of 0.373 bits[2].
Paged optimizers use NVIDIA unified memory to move optimizer states between CPU and GPU when the GPU runs out of memory, which absorbs memory spikes during gradient checkpointing on long mini-batches[2].

In the forward pass the 4-bit base is dequantized to BFloat16, so y = dequant(W_nf4) x + (alpha/r) B A x[2].
Derived here: the gradient with respect to the input is dL/dx = dequant(W_nf4)^T dL/dy plus the adapter term.
Derived here: the adapter gradients are dL/dB = (alpha/r)(dL/dy)(A x)^T and dL/dA = (alpha/r) B^T (dL/dy) x^T, summed over tokens.

Measured, on LLaMA 7B to 65B with 5-shot MMLU after finetuning on Alpaca and FLAN v2, NF4 with double quantization matches the BFloat16 mean (53.1 against 53.0), while FP4 is consistently about one percentage point behind[2].
Measured, on GLUE with RoBERTa-large and Super-NaturalInstructions with T5 models, the 16-bit, 8-bit and 4-bit adapter methods replicate the performance of the fully finetuned 16-bit baseline[2].

## NF4 compared with affine group quantization (MLX), GGUF k-quants and GPTQ

MLX's default quantisation is affine and group-wise: each group of $g$ consecutive weights stores a scale $s$ and a bias $\beta$, and a weight is reconstructed as $w \approx s\,q + \beta$, where $q$ is an integer code in $[0, 2^{n}-1]$ and $n$ is the bit width[4].
The scale is $s = (\max - \min)/(2^{n} - 1)$, the bias is the group minimum, and each weight becomes $q = \mathrm{round}((w - \min)/s)$[4].
The grid is uniform and shifted by the bias, so it fits groups whose values are not centred on zero, at the cost of two parameters per group.
NF4 differs on both counts: it has a fixed non-uniform grid, and its blocks carry a single absmax scale with no offset[2].

MLX's default 4-bit layout uses a group size of 64 with a scale and bias per group, about 4.5 bits per weight[7].
GGUF's Q4_K nests 32-weight blocks in 256-weight superblocks whose block scales are themselves quantised, and Q4_K_M keeps some sensitive tensors at a higher precision[7].
The article does not give the bit layout of the quantised scales and minimums, or the rule that selects the higher-precision tensors[7].
GPTQ is a one-shot post-training method that uses approximate second-order information to compensate the error of each rounding step, and it quantises with a per-row asymmetric min-max grid[8].
Its calibration uses 128 random 2048-token segments from the C4 dataset[8].
NVIDIA's INT4 scheme defines the quantised value as roundWithTiesToEven(clip(x/s, -8, 7)) with a per-block scale, and supports block sizes 64 and 128[9].

| Axis | NF4 (QLoRA) | MLX affine group | GGUF k-quants | GPTQ |
|---|---|---|---|---|
| Grid shape | Fixed non-uniform | Uniform, shifted by bias | Not given in detail | Uniform per-row min-max[4, 8] |
| Per-group metadata | One absmax scale | Scale and bias | Quantised block scales and minimums | Per-row min-max grid[2, 7, 8] |
| Bits per weight | About 4.13 (4.5 without double quantization) | About 4.5 (g = 64) | About 4.5 to 4.8 | Not in these sources[2, 7] |
| Calibration data | None | None | Not given | 128 C4 segments[8] |
| Fit with fine-tuning | Adapters on frozen NF4 base | Adapters on 4-bit base, fused by mlx-lm | Not given | Not stated; one-shot, no training[4, 8] |

Fine-tuning fits differently for each scheme: QLoRA trains adapters on a frozen NF4 base, and the sources given here do not state how GGUF k-quants or GPTQ codes interact with gradient-based adapter training.
Derived here: a group of $g$ weights with $n$-bit indices and two 16-bit parameters costs $n + 32/g$ bits per weight, which gives 4.5 for $n = 4$ and $g = 64$.

## Numerics of quantization: round trips, projections and where they fail

Here $R$ denotes the rounding rule, for example round to nearest with ties to even, and $\operatorname{clip}$ clamps a value to the legal code range $C=\{q\in\mathbb Z: q_{\min}\le q\le q_{\max}\}$[10].
The simplified quantizer is $Q(x)=\operatorname{clip}(R(x/s))$ and the dequantizer is $D(q)=sq$, with scale $s>0$[10].
The general affine form in that source is $Q(x)=\operatorname{clip}(R(x/s+z))$ and $D(q)=s(q-z)$, where the zero point $z$ stays inside $R$[10].
Under exact arithmetic, $Q(D(q))=q$ for every $q\in C$, because the scale cancels, rounding preserves an integer, and clipping preserves a value already in range (derived here from the affine definition)[10].
Q then D is idempotent: since $Q(D(Q(x)))=Q(x)$, we get $D(Q(D(Q(x))))=D(Q(x))$ (derived here).
The map $x\mapsto D(Q(x))$ is a nearest-point projection onto the grid $s\mathbb Z$ within the clip range, not an orthogonal linear projection, because the grid is discrete and the clip is nonlinear (derived here).
The reference contract fixes the parameters, integer ranges and rounding rule, and requires $K(q)=Q_y(f(D_x(q)))$ for every legal code; in exact arithmetic this is equivalent to matching fake quantization for every input (proved in the zhiqwang article)[10].
Failure (1), floating-point scales and products: $x/s$ and $qs$ are rounded in floating point, which can make $Q(D(q))$ differ from $q$ near a rounding boundary.
In one zhiqwang example, two FP32 inputs whose exact sum lies just above one half round to one half in FP32 addition, changing the output code from 1 to 0[10].
A decimal scale such as 0.1 and its stored FP32 value are different rationals, so an exact reference must use the stored bits[10].
Failure (2), ties: NVIDIA's INT8 and INT4 schemes use round-with-ties-to-even inside a clip to $[-128,127]$ and $[-8,7]$[9].
The zero point stays inside the rounding function: with ties to even, $R(0.5+1)=2$ while $R(0.5)+1=1$, so moving the zero point outside gives the wrong code[10].
Failure (3), data-driven methods: GPTQ quantizes weights in a fixed order and updates the remaining weights to compensate for each rounding error[8].
Its calibration data consists of 128 random 2048-token segments from the C4 dataset[8].
Hence a naive round-to-nearest quantizer applied to dequantized GPTQ weights need not recover the same codes unless the scales and grid are retained (derived here).
Failure (4), recomputed scales: taking the absmax of the dequantized block as the scale can give a different scale from the original, changing every code in the block (derived here).
Monotonicity-based interval testing: if $Q$ is nondecreasing and $a\le r\le b$ with $Q(a)=Q(b)=c$, then $Q(r)=c$, with no distributional assumption[10].
Sampled tests do not establish agreement on the full domain: a deterministic kernel can match the specification on a tested subset and differ at an untested input, so exhaustive coverage or a separate proof is needed[10].

## Fusing an adapter trained on a 4-bit base and quantizing again; QA-LoRA

QLoRA stores the frozen base in a low-precision data type, usually 4-bit, and computes in BFloat16[2].
Whenever a QLoRA weight tensor is used, it is dequantized to BFloat16 and a matrix multiplication is then performed in 16-bit[2].
Write W_q for the dequantized stored base, Q for the quantizer, D for its dequantizer, and W0 for the original 16-bit weight, so that W_q = D(Q(W0)) (derived here).
The trained update is delta = (alpha/r) B A, so the fused weight is W_q + delta, which is in general not on the 4-bit grid because delta is a dense real matrix (derived here).

Let s be the quantizer step of a group, the spacing between adjacent grid values; for affine quantization, s = (max - min)/(2^n - 1) over the group[11].
If W_q lies exactly on the grid, W_q + delta rounds back to W_q's code whenever |delta_ij| < s/2 under round-to-nearest, so the error bound is |error_ij| <= s/2 for entries inside the clip range (derived here).
Entries of delta that are small compared with s are therefore erased, while entries whose sum crosses s/2 flip by a full step (derived here).

![Number line with evenly spaced grid points a distance s apart and the base weight on one point. A short arrow within half a step returns to the same point. A longer arrow past half a step lands on the next point.](https://atle.dev/static/agentswarm/lora-qlora/fused-update-on-grid.svg)
*Figure 3. Compare the two arrows. The short update is rounded away, and the longer one crosses the s/2 boundary and moves a whole step.*

Merging the adapter back into 16-bit, as QLoRA does, leaves the deployed model non-4-bit and slower, so the training-time and deployment-time models differ[11].
QA-LoRA's motivation is an imbalance of degrees of freedom: each column of the pre-trained weight has one scale and one zero parameter but many more LoRA parameters[11].
QA-LoRA partitions each column into L groups with their own scale and zero factor, and sums the input within each group so that only L inputs reach A, so the adapter can be absorbed into the zero-points[11].
The authors claim no loss of accuracy at merge, which is their claim rather than a result derived here[11].
On 5-shot MMLU with LLaMA-7B and Alpaca, QA-LoRA at 4 bits scores 39.4 against 38.4 for QLoRA with FP16 inference and 36.0 for QLoRA with GPTQ at 4 bits, and at 2 bits it scores 27.5 against 25.8 for QLoRA with GPTQ (measured by the authors)[11].
The merged model stays in INT4, so inference is more than 50% faster than QLoRA, which converts back to FP16[11].
Quantization-aware training, which simulates quantization in the forward pass, generally narrows the gap to floating-point accuracy more than post-training quantization at low bit widths[12].

![Grouped bar chart. At 4 bits: QA-LoRA 39.4, QLoRA with FP16 inference 38.4, QLoRA with GPTQ 36.0. At 2 bits: QA-LoRA 27.5, QLoRA with GPTQ 25.8.](https://atle.dev/static/agentswarm/lora-qlora/qa-lora-mmlu-scores.svg)
*Figure 4. MMLU accuracy by method at 4 and 2 bits. In each group the QA-LoRA bar is the tallest.*

## Are results identical across hardware and frameworks?

A quantized format is a specification: its codes, scales, grid and rounding rule determine the represented values[10].
Equal integer tensors produce identical floating-point bit patterns when both use the same deterministic dequantization implementation, parameters, data type, and floating-point environment[10].
The computation that uses those weights is a different matter.
Floating-point addition is not associative, and GPU kernels exploit this freedom through tile sizes, split-K factors and atomic reductions[13].
Low precision amplifies these differences: bfloat16 rounding can flip the argmax when the top two tokens are nearly tied, and greedy generations then diverge[13].
In one inference study, unmitigated BF16 decoding gave a different greedy token stream across A100, L40S and H100 GPUs for 31 to 100 percent of problems[13].
Fused-upcast kernels with a fixed reduction order made the linear-layer outputs bitwise identical across the three GPUs, but attention kernels remained unpinned and a residual divergence persisted in one cell[13].

Format equality does not by itself imply output equality.
Bitwise agreement needs an agreed arithmetic contract that fixes scaling, rounding, clipping and intermediate arithmetic[10].
The cited measurements concern inference kernels for three models on three GPU architectures; none of them studies fine-tuning[13].
Derived here: LoRA and QLoRA training also run matrix products whose floating-point reduction order depends on kernels and hardware, so training runs are not expected to be bit-reproducible across hardware.
Rule of thumb: compare such runs by metrics, such as validation loss or task accuracy over several seeds, rather than by adapter weights.

## Practical: LoRA and QLoRA on an Apple-silicon Mac, and exporting

MLX is Apple's open-source array framework for machine learning, designed around Apple Silicon, with a NumPy-like core in mlx.core, layers in mlx.nn and optimisers in mlx.optimizers[4].
In MLX an array is a buffer in unified memory that the CPU and GPU can both address, so it has no device, and each operation runs on a device chosen by the default or by a stream argument[4].
Because the GPU shares system RAM, exhausting memory does not raise a clean error first; the system swaps and everything slows[4].
Paged optimizers in QLoRA move optimizer state between GPU and CPU when the GPU runs out of memory, so on a Mac, where memory is already shared, the role of paging changes[2, 4].

The mlx-lm package fine-tunes with LoRA, and its flag names are version-dependent, so check the installed release because MLX changes quickly[4].

<!-- not run: Needs an Apple-silicon Mac, the mlx-lm package and a downloaded model. -->
```bash
pip install mlx-lm
mlx_lm.lora --model mlx-community/Mistral-7B-Instruct-v0.3-4bit --train \
--data ./data --iters 600 --batch-size 1 --num-layers 8 \
--mask-prompt --grad-checkpoint --adapter-path ./adapters
```

Here --num-layers 8 sets the number of layers that receive adapters, and --grad-checkpoint trades recomputation for activation memory[4].
To cap memory, mx.set_memory_limit bounds MLX allocations and mx.set_cache_limit bounds freed buffers kept for reuse[4].
MLX quantizes the base with affine group quantization: per group it stores a scale s = (max - min) / (2^bits - 1) and a bias equal to the group minimum[4, 7].
The QLoRA pipeline of the source uses NF4 with double quantization and paged optimizers, so LoRA on an MLX-quantized base is a different pipeline from that one[2].
The command mlx_lm.fuse merges the adapter into the base weights for serving[4].
Fusing into the 4-bit base and quantizing again can erase part of the fine-tune, as the section on fusing an adapter trained on a 4-bit base derives.
Rule of thumb: fuse into a 16-bit model and convert that instead, and measure the result on your own evaluation set.

The MLX 4-bit layout is flat, with one scale and bias per group of 64 weights, whereas GGUF's k-quant layout nests 32-weight blocks in 256-weight superblocks[7].
Converting to GGUF quantizes the weights again into a different layout, so the exported model is not a copy of the MLX model[7].
Requantization loses the rounding error and any part of the update smaller than the affine step s of the group.

## Summary and self-check questions

Proved results come first, then measured results, then rules of thumb.
Proved: in exact arithmetic, Q(D(q)) = q for every legal code q, and matching the integer reference for every legal input is equivalent to matching fake quantization[10].
Proved: Theorem 3.2 gives the scale 1/sqrt(r) as the unique stable choice in the large-r limit, under the stated initialization and input assumptions[3].
Measured: on GPT-3 175B, LoRA reduces trainable parameters by 10,000 times and GPU memory by 3 times relative to Adam fine-tuning[1].
Measured: QLoRA with NF4 and double quantization matches BFloat16 mean 5-shot MMLU, while FP4 is about one percentage point behind[2].
Measured: QA-LoRA reports higher 5-shot MMLU than QLoRA with post-training quantization at 4, 3 and 2 bits on LLaMA with the Alpaca dataset[11].
Rule of thumb: Hu et al. suggest setting alpha to the first r tried and not tuning it[1].
Rule of thumb: adapt all linear transformer-block layers, since QLoRA found this necessary to match full fine-tuning[2].

- Self-check 1: for d = k = 4096 and r = 8, how many trainable parameters does one LoRA module have, and how many does the frozen matrix have? (Hint: the section on the LoRA update, its parameter and memory counts.)
- Self-check 2: why is the gradient with respect to A zero at the first step? (Hint: it involves B, which is zero; the section on the LoRA update and its initialization.)
- Self-check 3: why does Kalajdzievski's analysis give 1/sqrt(r) rather than 1/r? (Hint: Theorem 3.2 and the large-r limit; the section on the scale alpha/r and rank-stabilized LoRA.)
- Self-check 4: what evidence supports adapting all linear layers? (Hint: QLoRA's LLaMA experiments, not a theorem; the section on which matrices to adapt.)
- Self-check 5: how many bits per parameter does double quantization use with block size 64? (Hint: 8/64 + 32/(64 x 256); the QLoRA section.)
- Self-check 6: why can Q(D(q)) differ from q in floating point? (Hint: scales and products round near boundaries; the section on quantization numerics.)
- Self-check 7: when does a fused update vanish under requantization? (Hint: when its entries are much smaller than one quantization step; the section on fusing an adapter trained on a 4-bit base.)
- Self-check 8: why can identical formats still give different outputs? (Hint: floating-point accumulation order differs; the section on whether results are identical across hardware and frameworks.)
- Self-check 9: why is a sampled test not a proof on the full domain? (Hint: the monotonicity argument; the section on quantization numerics.)

## References

1. Hu, E. J., Shen, Y., Wallis, P., Allen-Zhu, Z., Li, Y., Wang, S., Wang, L., Chen, W. (2021). *LoRA: Low-Rank Adaptation of Large Language Models*. arXiv preprint 2106.09685. Cited at pages 1, 2, 3, 4, 5, 10, 11, 12, 26.
2. Dettmers, T., Pagnoni, A., Holtzman, A., Zettlemoyer, L. (2023). *QLoRA: Efficient Finetuning of Quantized LLMs*. arXiv preprint 2305.14314. Cited at pages 4, 6, 8.
3. Kalajdzievski, D. (2023). *A Rank Stabilization Scaling Factor for Fine-Tuning with LoRA*. arXiv preprint 2312.03732. Cited at pages 1, 2, 3, 4, 8, 9, 11.
4. Kumar, S. B. A. (2026). [*MLX, in depth: unified-memory arrays, lazy evaluation, composable transforms, quantisation, mlx-lm fine-tuning and custom Metal kernels*](https://aicassindra.com/blogs/gpu/gpu_mlx_apple.html). aicassindra.com (blog).
5. Blumenberg, P., Graave, T., Fingscheidt, T. (2025). [*Improving Block-Wise LLM Quantization by 4-bit Block-Wise Optimal Float (BOF4): Analysis and Variations*](https://arxiv.org/pdf/2505.06653). arxiv.org (scholarly).
6. Yoshida, D. (2023). *NF4 Isn't Information Theoretically Optimal (and that's Good)*. arXiv preprint 2306.06965.
7. TensorFoundry (2026). [*MLX vs GGUF: How 4-bit Quantisation Really Works*](https://tensorfoundry.io/blog/mlx-vs-gguf-quantisation). tensorfoundry.io (guide).
8. Frantar, E., Ashkboos, S., Hoefler, T., Alistarh, D. (2022). *GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers*. arXiv preprint 2210.17323.
9. docs.nvidia.com (n.d.). [*Quantization Schemes*](https://docs.nvidia.com/deeplearning/tensorrt/latest/inference-library/quantized-types-schemes.html). docs.nvidia.com (official).
10. Zhiqiang Wang (2026). [*Testing Quantized Operators: From First Principles to Mathematical Proof*](https://zhiqwang.com/posts/quantization-unit-tests-proof). zhiqwang.com (blog).
11. Xu, Y., Xie, L., Gu, X., Chen, X., Chang, H., Zhang, H., Chen, Z., Zhang, X., Tian, Q. (2023). *QA-LoRA: Quantization-Aware Low-Rank Adaptation of Large Language Models*. arXiv preprint 2309.14717. Cited at pages 1, 2, 3, 5, 7, 8.
12. Nagel, M., Fournarakis, M., Amjad, R. A., Bondarenko, Y., van Baalen, M., Blankevoort, T. (2021). *A White Paper on Neural Network Quantization*. arXiv preprint 2106.08295. Cited at page 1.
13. Cooper, L., Jeong, S., Jeon, H., Young, J., Kim, H. (2026). [*Accelerating the Mitigation of LLM Inference Nondeterminism Across GPU Architectures*](https://arxiv.org/abs/2609.25624). arxiv.org (scholarly).
