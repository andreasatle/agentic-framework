# Numerical Computing for Large Models: Speed, Accuracy and Stability

## Orientation: three questions every operation answers

Every operation in a model has an arithmetic cost, counted in floating-point operations (flops), and a memory cost, counted in bytes moved.
Data movement is the key bottleneck when training transformers[1].
This document asks, for each operation, how much arithmetic it needs, how much data it moves and how its rounding error behaves, since the number format touches all three.
Speed is limited by arithmetic bandwidth, memory bandwidth or latency, and reduced precision addresses two of these limiters[2].
The path runs through the hardware, the number formats, the mixed-precision training recipe, the growth of rounding error, the failures of a training run, and the reproducibility of inference.
Notation: $u$ is the unit roundoff, the largest relative error from rounding to a format; with $p$ significand bits (mantissa plus implicit bit) and round-to-nearest, $u=2^{-p}$.
A format has $e$ exponent bits, which set its range, and $m$ mantissa bits, which set its relative precision.
The arithmetic intensity is the ratio of flops to bytes moved, and it decides whether an operation is limited by arithmetic or by memory.
Quantization for memory saving, LoRA and QLoRA, and multi-user serving are out of scope.

## What the hardware actually computes

Nearly all the arithmetic in a transformer is matrix multiplication, in the linear projections, the feed-forward layers, and the attention scores and values, while the other operators are cheap in flops but expensive in memory traffic[1].
In one BERT encoder layer, tensor contractions account for over 99% of the arithmetic operations but only 61% of the runtime, while statistical normalizations and element-wise operators take 0.17% and 0.03% of the flop yet 25.5% and 13.5% of the runtime[1].
The authors conclude that for many operators runtime is set by data movement rather than computation, so data movement is the target for optimization[1].

The heart of Google's Tensor Processing Unit (TPU) is a matrix unit of 65,536 cells, each performing an 8-bit multiply-and-add, whose 16-bit products are collected in 32-bit accumulators[3].
Inputs flow in systolically: data arrives from one side, weights load from the top, and values are combined at regular intervals, which reduces reads and writes of the on-chip buffer and saves energy[3].
The chip's peak throughput is 92 TeraOps per second (TOPS)[3].
The TPU's matrix unit is designed to run at half speed with mixed 8-bit and 16-bit operands, and at quarter speed when both operands are 16-bit[3].
GPUs provide the analogous unit as tensor cores, and the data-movement study ran its tensor contractions on them with single-precision accumulation[1].

Arithmetic intensity $I$ is the number of arithmetic operations per byte of memory access, and an operation is compute-bound when arithmetic sets its time and memory-bound when memory accesses do[4].
The roofline model bounds the attainable performance of an application by $P = \min(P_{\text{peak}}, B \times I)$, where $P_{\text{peak}}$ is the peak compute rate in operations per second, $B$ is the memory bandwidth in bytes per second, and $I$ is the operational intensity in operations per byte[3].
The flat ceiling is $P_{\text{peak}}$, and the slanted line is $B \times I$, since (FLOPS/sec)/(FLOPS/Byte) = Bytes/sec[3].
For the TPU the ridge point, where the slanted line meets the flat ceiling, lies at about 1350 operations per byte of weight memory fetched, so a layer with operational intensity below that is memory-bound on the TPU[3].
On an A100 GPU, high-bandwidth memory (HBM) offers 1.5 to 2.0 TB/s, while on-chip SRAM is an order of magnitude faster but many orders of magnitude smaller[4].
Softmax and normalization are memory-bound, so an unfused implementation reads and writes the whole tensor several times[1, 5].

![Roofline plot: a slanted line labelled B times I rises and meets a flat ceiling P peak at the ridge point, about 1350 operations per byte for the TPU. Left of it is memory-bound, right of it compute-bound.](https://atle.dev/static/agentswarm/numerical-computing/roofline-model.svg)
*Figure 1. Left of the ridge point an operation is limited by memory bandwidth, $B \times I$; right of it, by the peak compute rate $P_{\text{peak}}$.*

The safe softmax subtracts the maximum for stability and takes three passes over the input, so it makes four memory accesses per element[5].
The online algorithm calculates both the maximum value $m$ and the normalization term $d$ in a single pass over the input vector, at the negligible additional cost of two operations per vector element, reducing memory accesses from 4 to 3 per element[5].
On a Tesla V100 with 32-bit floats this gave up to 1.3x speedup for large inputs, a measured result on one GPU[5].

FlashAttention computes exact attention by tiling: it loads blocks of keys and values into on-chip SRAM, computes partial softmax results block by block, and rescales them with the statistics $m$ and $\ell$, so the $N \times N$ attention matrix is never written to HBM[4].
The authors prove that the algorithm returns exactly $\mathrm{softmax}(QK^\top)V$ with $O(N^2 d)$ flops and $O(N)$ additional memory[4].
Standard attention needs $\Theta(Nd + N^2)$ HBM accesses, whereas FlashAttention needs $\Theta(N^2 d^2 M^{-1})$, where $d$ is the head dimension and $M$ the SRAM size; this is an analytical IO bound, not a measured result[4].
Measured on an A100 for GPT-2 medium, forward and backward runtime fell from 66.6 ms for standard attention to 4.4 ms for FlashAttention, although its FLOP count is higher because of recomputation[4].
The IO bounds say nothing about accuracy, and the reported speedups are measurements on specific hardware and sequence lengths.

## Number formats: range against precision

A binary floating-point number has three fields: a sign bit, an exponent field and a mantissa field, where the mantissa is the trailing significand that excludes the implied leading 1 of a normal number[6].
Exponent bits set the range of magnitudes a format reaches, while mantissa bits set the relative precision of each value.
Counting the implicit bit in precision $p$, so $p = m + 1$ for $m$ stored mantissa bits, the unit roundoff under round-to-nearest is $u = 2^{-p}$, giving $u = 2^{-8}$ for bf16 and $u = 2^{-11}$ for fp16.

| Format | Sign/exp/mantissa | Max normal | Min normal | Notes |
|---|---|---|---|---|
| fp32 | 1/8/23 | 3.40e38 | 1.17e-38 | IEEE single[7] |
| fp16 | 1/5/10 | 6.55e4 | 6.10e-5 | IEEE half[7] |
| bf16 | 1/8/7 | 3.38e38 | 1.17e-38 | fp32 range, coarse precision[7] |
| fp8 E4M3 | 1/4/3 | 448 | 2^-6 | no infinities, one NaN pattern[6] |
| fp8 E5M2 | 1/5/2 | 57,344 | 2^-14 | IEEE conventions[6] |
| fp4 E2M1 (MXFP4 element) | not stated in source | not stated in source | not stated in source | 4-bit elements; block of 32 with shared 8-bit E8M0 scale[8] |

The sources give no unit roundoff for the fp8 formats, so none is stated here.
The MX paper's concrete formats are MXFP8, MXFP6, MXFP4 and MXINT8, each with a block size of 32 and an 8-bit E8M0 shared scale, and MXFP4 uses the FP4 element format E2M1, meaning 4 bits per element[8].
The MX paper gives no range or precision figures for E2M1, so its range and precision are not stated here.
Bf16 keeps the exponent range of fp32, while the source reports that fp16 requires hyper-parameter tuning[7].
E4M3 extends its range by dropping infinities and keeping one NaN bit pattern, which adds seven magnitudes from 256 to 448[6].
E5M2 follows IEEE 754 conventions for exponent and special values, so it converts straightforwardly to and from fp16[6].
The recommended use is E4M3 for weight and activation tensors and E5M2 for gradient tensors[6].
Microscaling formats attach one shared scale to a block of narrow elements, with 32 elements per block and an 8-bit E8M0 scale in the concrete MX formats[8].
The MX paper says tensor-level scaling is insufficient for sub-8-bit formats because of their limited dynamic range, which motivates fine-grained block scales[8].
The MX paper reports that MXFP6 training of GPT-like models from 20M to 1.5B parameters matched FP32 loss, and that MXFP4 weights with MXFP6 activations and gradients incurred only a minor loss penalty[8].
These sub-8-bit results cover only the models and settings reported.
The older fixed-point approach fixes the range with integer bits and spends the rest on fractional bits, so an $\langle IL, FL\rangle$ format has resolution $2^{-FL}$ across its whole range[9].

Worked example: 1e-8 is below fp16's smallest subnormal of 5.96e-8, so it cannot be represented in fp16, while it is a normal value in fp32 and bf16[7].
The value 70,000 exceeds fp16's maximum of 6.55e4, while it is representable in fp32 and bf16[7].
Simple arithmetic on the maxima gives 70,000 > 448 and 70,000 > 57,344, so 70,000 exceeds the maximum normal values of both E4M3 and E5M2.
E5M2's maximum normal value of 57,344 is far above E4M3's 448[6].
Shown by experiment: FP8 training matched 16-bit baselines within run-to-run variation on the image, translation and language models tested, up to 175B parameters, with MobileNet v2 the exception[6].
Shown by experiment: bf16 training matched fp32 accuracy on the image, speech, language, generative and recommendation workloads tested[7].
Shown by experiment: fp16 training of the SSD detector diverged without loss scaling and matched FP32 with a scale of 8[2].

## Mixed-precision training: what stays wide and why

Mixed-precision training keeps most tensors and arithmetic in a 16-bit format and holds a few quantities at higher precision, each part answering a specific failure of doing everything in 16 bits[2].

The first part is the fp32 master copy of the weights[2].
Take an update $\Delta w = \eta g$, where $\eta$ is the learning rate and $g$ the gradient, applied to a 16-bit weight $w$ whose spacing between representable neighbours is $\mathrm{ulp}(w)$.
If the update is smaller than half that spacing, nearest rounding returns the original weight, so the update is cancelled[10].
Cancelled updates degrade convergence and model accuracy, because nearest rounding for weight updates ignores small updates[10].
The optimizer therefore accumulates updates in fp32, and a rounded 16-bit copy is used for the forward and backward passes[2].
A second cause is a weight at least 2048 times larger than its update, which shifts the update out of fp16's 10-bit mantissa; computing the update in fp32 avoids this too[2].
On a Mandarin speech model, updating fp16 weights gave 80% relative accuracy loss, while the fp32 master copy matched fp32 training[2].

![Number line with weight w and the next grid point w plus epsilon. A short update arrow is rounded back to w under nearest rounding, while stochastic rounding sends it to w plus epsilon with probability theta.](https://atle.dev/static/agentswarm/numerical-computing/fp16-update-cancellation.svg)
*Figure 2. The same small update $\Delta w$ is always erased by nearest rounding but moves the weight by $\epsilon$ with probability $|\Delta w|/\epsilon$ under stochastic rounding.*

The second part is which operations stay wide.
Large reductions, such as sums in batch-normalization statistics and softmax layers, should be carried out in fp32, while point-wise operations are memory-bandwidth limited and may use either format[2].
Matrix products run narrow, and their partial products accumulate into an fp32 value that is converted to fp16 before it is written to memory; without this wide accumulation some fp16 models did not match baseline accuracy[2].

The third part is loss scaling, which addresses fp16's narrow range[2].
The fp16 exponent range is centred on $[-14, 15]$, while gradients tend to have negative exponents, so many small values become zero[2].
Multiplying the loss by a factor $S$ before back-propagation scales every gradient by $S$ through the chain rule, shifting it up the exponent range at no extra cost during back-propagation[2].
Gradients are divided by $S$ before the update, and this unscaling happens before gradient clipping so that no other hyper-parameter changes[2].
A static $S$ can be chosen empirically, with factors from 8 to 32K tried, or from gradient statistics so that $S$ times the largest gradient stays below 65,504[2].
Overflow yields infinities and NaNs that irreversibly damage the weights, so the update is skipped when overflow is detected[2].
Automatically adjusting $S$ during training is listed by the source as future work[2].
The bfloat16 study argues that bfloat16 needs no loss scaling because its exponent range equals that of fp32, so small gradients stay representable without tuning[7].
Across image, speech, language and recommendation models, bfloat16 training matched fp32 results with no hyper-parameter changes; for example, ResNet-50 reached 74.7% top-1 in fp32 and the bfloat16 emulation follows it almost exactly[7].

![Flow from loss through multiplication by S, back-propagation, division by S, to weight update, above an exponent axis showing gradients shifted up from the underflow-to-zero region into the fp16 range, with overflow above 65,504.](https://atle.dev/static/agentswarm/numerical-computing/loss-scaling-range-shift.svg)
*Figure 3. Scaling by $S$ lifts small gradients out of the underflow zone, but $S$ times the largest gradient must stay below 65,504.*

The fourth part is stochastic rounding, which targets cancellation directly.
With grid spacing $\epsilon$ and $\lfloor x \rfloor$ the largest grid multiple at or below $x$, it returns $\lfloor x \rfloor$ with probability $1-\theta$ and $\lfloor x \rfloor+\epsilon$ with probability $\theta = (x-\lfloor x \rfloor)/\epsilon$[9].
Its expectation is $E[\mathrm{Round}(x)] = \lfloor x \rfloor(1-\theta) + (\lfloor x \rfloor+\epsilon)\theta = x$, so the rounding error has zero mean and an update of size $|\Delta w|$ moves the weight by $\epsilon$ with probability $|\Delta w|/\epsilon$, which survives on average[9].
Under nearest rounding, by contrast, any update in the range $(-\epsilon/2, \epsilon/2)$ is always rounded to zero[9].
Gupta et al. trained networks on MNIST and CIFAR-10 with 16-bit fixed-point numbers and stochastic rounding, with nearly the same performance as 32-bit floating point[9].
Zamirai et al. apply stochastic rounding to the weight-update subtraction only, which keeps the rounded weight an unbiased estimate of the precise value[10].
Kahan summation is the second technique: it keeps a 16-bit auxiliary value that records each cancelled update and adds it back in later iterations, so small updates accumulate until they change the weight[10].
With only 16-bit floating-point units, stochastic rounding for weight updates matched 32-bit validation accuracy to within 0.1% on five of seven applications, and Kahan summation closed the remaining gaps on all of them, at up to 2× weight memory[10].
Note that the pure 16-bit results were tested in a simulator, QPyTorch, rather than on hardware with only 16-bit units[10].
Using Float16 instead of bfloat16 in this pure 16-bit setting left a significant accuracy gap, which the authors attribute mostly to Float16's small dynamic range[10].
The matching-accuracy results are experimental evidence on the listed tasks, while the unbiasedness and cancellation arguments are numerical-analysis results that do not depend on the task.

## Where rounding error grows and what contains it

Rounding error and range problems appear at several points in a transformer: long sums, softmax, attention scores, normalization layers, residual accumulation, gradient clipping and the optimizer's small denominators.
Each point gives the mechanism, the remedy and the level of evidence the sources support.
A sum of $n$ floats computed left to right has a standard error bound: with unit roundoff $u$, each addition is rounded, and the computed sum $\hat s$ satisfies $|\hat s - s| \le (n-1)u\sum_i |x_i| + O(u^2)$, so the bound grows linearly with $n$[11, 12].
Here $s = \sum_i x_i$ is the exact sum and $u$ is half the spacing of floats near 1; for nonnegative inputs the relative error is at most about $nu$[11, 12].
Pairwise summation adds the numbers in a balanced tree, and its bound replaces the factor $n-1$ by $\lceil \log_2 n\rceil$, the depth of the tree[11, 13].
Kahan's compensated summation carries a correction term that recovers the low-order bits lost at each addition, and under the standard model it satisfies $|\hat s - s| \le (2u + O(nu^2))\sum_i |x_i|$, so the first-order dependence on $n$ is removed[11, 13].
The compensation does not guarantee a small relative error when the sum has heavy cancellation, because the bound is in terms of $\sum_i |x_i|$ rather than $|s|$[11].
Accumulating in a wider format is the other containment: the FP16 running sum of 8,192 ones stalls at 2,048, while an FP32 accumulator reaches the exact total, which is why tensor cores add FP16 or BF16 products into an FP32 accumulator[13, 14].
The bounds above are worst-case: Higham's analysis and the MIT notes both report that errors typically behave like a random walk, so the root-mean-square error of a naive sum grows roughly like $\sqrt{n}$, a statistical estimate rather than a guarantee[12, 11].
Higham's numerical experiments on summation methods show that no method is uniformly most accurate for every data set[11].
Computing the softmax $y_i = e^{x_i} / \sum_j e^{x_j}$ directly can overflow or underflow in the exponential, because the hardware range is limited[5].
The safe form subtracts the maximum $m = \max_k x_k$ from every logit before exponentiating, and all major deep learning frameworks use this version[5].
The identity holds because for any constant $c$, $e^{x_i - c}/\sum_j e^{x_j - c} = e^{x_i}/\sum_j e^{x_j}$, since $e^{-c}$ cancels between numerator and denominator.
Choosing $c = m$ makes every exponent non-positive, so no term exceeds 1 and the denominator is at least 1; this is the log-sum-exp trick in its softmax form.
The online recurrence computes the maximum and the normalizer in one pass: keep a running maximum $m_j = \max(m_{j-1}, x_j)$ and a running normalizer $d_j = d_{j-1} e^{m_{j-1} - m_j} + e^{x_j - m_j}$, correcting the old normalizer whenever the maximum changes[5].
By induction on $j$, $d_V = \sum_{j=1}^V e^{x_j - m_V}$ and $m_V = \max_k x_k$, a proven statement in the source[5].
On a Tesla V100, the online version reduced memory accesses for softmax by 1.33 times and ran up to 1.3 times faster than the safe form for large batches, as a measured result[5].
FlashAttention applies the same idea across blocks of keys and values, so the softmax of a row never has to be materialised in slow memory[4].
For two blocks $x^{(1)}, x^{(2)}$, $m(x) = \max(m(x^{(1)}), m(x^{(2)}))$ and $\ell(x) = e^{m(x^{(1)})-m(x)}\ell(x^{(1)}) + e^{m(x^{(2)})-m(x)}\ell(x^{(2)})$, where $m$ is the maximum and $\ell$ the sum of exponentials relative to it[4].
The algorithm rescales its partial output whenever a new block raises the running maximum, and the appendix proof shows by induction that the output is exact in exact arithmetic[4].
The source proves IO bounds, $\Theta(N^2d^2M^{-1})$ HBM accesses against $\Theta(Nd+N^2)$ for standard attention, but it gives no analysis of the rounding error of the tiled computation[4].
Attention scores are a known source of instability in large models[15].
Scores are $\langle q_i, k_j\rangle/\sqrt{d_h}$, where $d_h$ is the head dimension[16].
In scaling ViT beyond prior works, the authors observed divergent training loss after a few thousand steps, in models of around 8 billion parameters, caused by extremely large attention logits that gave almost one-hot attention weights[15].
Their remedy applies layer normalization to the queries and keys before the dot product, and on an 8-billion-parameter model this prevented divergence from uncontrolled logit growth[15].
The small-scale study reproduced the instability at high learning rates, and found that qk-layernorm made training stable across three orders of magnitude of learning rate[16].
A second instability is output-logit divergence, where the logits become very negative; the remedy is z-loss, an auxiliary term $\log^2 Z$ with coefficient $10^{-4}$, where $Z = \sum_j e^{y_j}$[16].
Both fixes are supported only by experiments at the stated scales; the sources give no proof that they prevent divergence in general.
Residual connections keep the signal from shrinking or growing as it passes through layers: each block computes $y = x + F(x)$, so the identity path carries the input forward unchanged[17].
He et al. argue that identity shortcuts make it easy for the solver to drive the residual function toward zero, and report that their residual functions have smaller responses than plain layers on CIFAR-10[17].
Their 34-layer residual network trained better than a plain 34-layer network with the same parameters, which is an experimental result on ImageNet[17].
Glorot and Bengio derived an initialization for linear layers that keeps the variance of activations and back-propagated gradients roughly constant across layers, with $n_i \operatorname{Var}[W^i] = 1$ and $\operatorname{Var}[W^i] = 2/(n_i+n_{i+1})$ as a compromise[18].
They show that with the standard initialization the variance of back-propagated gradients decreases toward the input, and that their normalized initialization keeps it roughly constant, on a tanh network with five hidden layers[18].
The derivation assumes linear activations, and He et al. note that this assumption is invalid for ReLU; they derive $\operatorname{Var}[W^l] = 2/n_l$, which keeps the forward signal variance stable for rectifier networks[19].
He et al. report that their initialization let a 30-layer rectifier network converge, while the Xavier scheme stalled, and that if the forward signal is scaled by a factor $\beta$ per layer, it changes by $\beta^L$ after $L$ layers[19].
Xiong et al. show with mean field theory that, at initialization, the gradients of parameters near the output of the Post-LN Transformer are large, and that the Pre-LN placement keeps them well-behaved; the expected squared norm of the Pre-LN hidden states grows linearly with depth[20].
Xiong et al. present this as a theorem with proof for a simplified single-head setting, and their training experiments on translation and BERT are the empirical evidence[20].
The sources do not analyse how residual scaling and initialization interact with the fp16 or bf16 range, so the link to rounding error is not established here.
Gradient clipping rescales the gradient when its norm is too large, and in loss-scaled training the gradients are unscaled before clipping.
The source says that unscaling is simplest right after the backward pass but before gradient clipping or any other gradient-related computation[2].
The small-scale study clips at global norm 1 by default[16].
The sources give no rounding-error analysis of gradient clipping and do not show that it contains error growth.
The unscaled AdamW update is $\Delta = v/(\sqrt{u}+\epsilon)$ in the study's notation, where $v$ and $u$ are the first and second gradient moment averages; the default $\epsilon$ is $10^{-8}$[16].
When the gradient root mean square is on the order of $\epsilon$, the update shrinks and parameters stop receiving the intended learning signal[16].
In a 4.8-billion-parameter model at learning rate 0.3, lowering $\epsilon$ from $10^{-8}$ to $10^{-15}$ improved the loss and avoided the collapse, while raising it to $10^{-6}$ caused divergence[16].
The authors believe the improvement will grow at scale; this is their hypothesis.
The sources do not test what happens when the second moment underflows to zero in a 16-bit format, so that case is not established here.

![Three panels: a left-to-right addition chain with bound n minus 1 times u, a balanced addition tree with bound log2 n times u, and a chain with a correction term with bound about 2u.](https://atle.dev/static/agentswarm/numerical-computing/summation-error-bounds.svg)
*Figure 4. Compare the structure of each summation and the factor multiplying $u\sum_i |x_i|$ in its worst-case bound.*

## When a training run goes wrong

A failing run usually shows one of a few recognisable patterns, and the first task is to tell them apart, because each points to a different remedy.
In fp16 the largest finite value is 65,504, and overflowing values become infinities, from which NaNs can follow[2].
Underflow is the opposite failure: any value smaller than $2^{-24}$ becomes zero in fp16, and in one speech model about 5% of weight gradients had exponents below $-24$[2].
Slow divergence has a different cause: attention logits that grow until attention collapses, and output logits that drift away from the log normalizer[15, 16].
Without qk-layernorm, the learning rate at which models diverge became smaller as model size grew[16].

A loss spike is a fast jump in loss that often recovers, and it is a different event from slow divergence.
One reported explanation is that when the learning rate is too large relative to curvature, fast loss spikes occur and the parameters oscillate until a region of smaller curvature is reached[16].
These are reported explanations, not proven causes.

Overflow can be detected efficiently by inspecting the computed weight gradients, and one option is to skip the weight update when an overflow is detected[2].
Watching the loss-scale value is a practical check: a scale that falls towards 1 or below means gradients are persistently overflowing[21].
If the scale stays stable but NaN values persist, check custom operations not registered with autocast that receive fp16 inputs, and operations that yield NaN even in fp32, such as the log of zero[21].
Under bf16 there is no loss scaling, so NaN there signals a numerical problem in the model rather than a range issue[21].
To locate overflow per module, the DebugUnderflowOverflow tool in Hugging Face Transformers inserts hooks that test inputs, outputs and weights after each forward call, and reports the frame where inf or NaN appears[22].
DeepSpeed requires an identical version of CUDA installed system-wide to the one PyTorch was built with[22].

The small-scale proxy method works as follows: the source tracks the attention logit maximums across model scales at each learning rate and fits a quadratic to predict how the maximum attention logit changes with model scale[16].
From that fit it predicts that a 4.8B parameter model will be unstable at learning rate 1e-2 without qk-layernorm, and a model trained at that setting diverged as predicted[16].
Testing candidate causes is a separate experiment, in which the source transplants different values of maximum attention logit into a small network[16].
The two known instabilities can be reproduced in small Transformers, and qk-layernorm and z-loss reduce learning-rate sensitivity and enable successful training[16].
This is experimental evidence, and the source does not claim these two causes are the only ones.

- If the loss scale collapses, lower the learning rate and find the overflowing module with the per-module tool.
- If the scale is stable but NaN persists, check custom operations, fp32-only operations and toolkit versions.
- If the loss spikes and recovers, check the learning rate against curvature and, for adaptive optimizers, consider a lower β2.
- If the loss rises slowly, log maximum attention logits and output logits, and test query/key normalization or z-loss at small scale.

## Reproducibility: why temperature 0 is not deterministic

Greedy decoding at temperature 0 always picks the highest-probability token, so the sampling step is mathematically deterministic[23].
Yet LLM APIs and open-source servers such as vLLM and SGLang still return different completions for the same prompt in practice[23].
A kernel is the GPU routine that performs one operation, such as a matrix multiplication or a normalization[23].
A reduction combines many numbers into fewer, such as summing a vector or taking the mean of squares over a row[23].
Floating-point addition is not associative, so the grouping of a sum can change its value[23].
In the article's toy model with 3 significant digits, $(0.1 + 10^{20}) - 10^{20}$ evaluates to 0 while $0.1 + (10^{20} - 10^{20})$ evaluates to 0.1, because the small term is lost when added to the large one first[23].
Summing the values from $10^{-10}$ to $1$ and their negatives in 10000 random orders gave 102 distinct results[23].

A common hypothesis blames concurrency: GPU threads finish in a varying order, and an atomic add (a hardware read-modify-write into one memory location, with no guaranteed order) accumulates values in that order[23].
The article says this hypothesis is not entirely wrong but misses the main cause[23].
Repeating the same bfloat16 matrix multiplication on the same data gave bitwise equal results 1000 times on a GPU[23].
The authors' analysis is that the typical LLM forward pass contains essentially no atomic adds, so it is run-to-run deterministic, and that the real culprit is a lack of batch invariance[23].
Server load varies from the user's point of view, so batch size and reduction order vary, and each request's output changes[23].
In the authors' demonstration, one row multiplied alone differed from the first row of a full-batch product by up to 1669.25[23].

Pointwise operations are treated as batch-invariant, so three reduction operations need care: RMSNorm (root-mean-square normalization), matrix multiplication and attention[23].
For RMSNorm, the reduction order for each element must stay fixed whatever the batch size, and a strategy that splits the work when the batch is small breaks this[23].
For matrix multiplication, split-K variants (which split the summation dimension across parallel workers) break invariance, so the easiest fix is one kernel configuration for all shapes, at some loss of performance[23].
For attention, the KV cache is updated before the attention kernel, so a token's reduction does not depend on how many tokens are processed at once[23].
For split-KV decoding, the remedy is a fixed split size rather than a fixed number of splits[23].

In the article's experiment, Qwen3-235B-A22B-Instruct-2507 gave 80 unique completions in 1000 samples at temperature 0, and with batch-invariant kernels all 1000 were identical[23].
On one GPU serving Qwen-3-8B, 1000 sequences took 26 seconds with default vLLM, 55 seconds with unoptimised deterministic vLLM and 42 seconds with an improved attention kernel[23].
This throughput comparison is a single small test, and the authors say the deterministic kernels were not heavily optimised[23].
Differing sampler and trainer numerics turn on-policy reinforcement learning into effectively off-policy training, and deterministic inference lets the two match bitwise[23].
These reinforcement learning results come from one setup reported by the authors, not from a general proof.

## Side by side: formats and techniques compared

Compare range separately from precision; bf16 avoids fp16’s loss-scaling requirement in the reported training experiments[7].

| Format | Bits | Largest normal magnitude | Mantissa bits | Scaling | Use; evidence |
|---|---|---|---|---|---|
| fp32 | 32 | $3.40\times10^{38}$ | 23 | — | Training baseline; format specification[7] |
| fp16 | 16 | 65,504 | 10 | Loss scaling where needed | Mixed-precision training; experiments[7, 2] |
| bf16 | 16 | $3.38\times10^{38}$ | 7 | No loss scaling | Training; cross-domain experiments[7] |
| fp8 E4M3 | 8 | 448 | 3 | Per-tensor factors | Weights/activations; recommended assignment[6] |
| fp8 E5M2 | 8 | 57,344 | 2 | Per-tensor factors | Gradients; recommended assignment[6] |
| Microscaling fp8 | 8 + 8/32 | Scale-dependent | 3 or 2 | Shared block scale | Dot-product inputs; emulated experiments[8] |
| Microscaling fp4 | 4 + 8/32 | Scale-dependent | 1 | Shared block scale | Weights with 6-bit activations/gradients; experimental loss penalty[8] |
| 16-bit fixed point | 16 | Integer-split-dependent | Fixed fractional length | — | MNIST/CIFAR-10 training; experiments with stochastic rounding[9] |

| Remedy | Problem addressed | Cost | Limitation; support |
|---|---|---|---|
| Loss scaling | fp16 gradient underflow | Scale loss; unscale gradients | Avoid overflow; experiments[2] |
| fp32 master weights | Cancelled small updates | Extra fp32 weight copy | Not universally needed; experiments[2] |
| Stochastic rounding | Cancelled weight updates | Random-bit generation | Matched five of seven bf16 applications; simulations[10] |
| Kahan summation | Cancelled updates accumulated across iterations | One bf16 auxiliary per weight; three extra additions/subtractions | Doubles weight storage; matched seven applications in simulations[10] |

In Revisiting BFloat16 Training, “16-bit” units still accumulate internally in fp32; weights, optimizer states, inputs and outputs are bf16[10].
Kahan compensation uses nearest rounding throughout, rather than requiring stochastic rounding simultaneously[10].
These remedies do not replace exponent range: the paper’s fp16 experiments without loss scaling still showed substantial accuracy degradation[10].
For online softmax and query/key normalization, see the section on error growth; for deterministic kernels, see the section on reproducibility.

## Summary and self-check questions

Data movement and number format constrain speed alongside arithmetic throughput[1, 2].
Exponent range and significand precision are separate resources: bfloat16 retains single precision's exponent range, not its precision[7].
Wide accumulators and single-precision master weights protect sums and small weight updates[2].
Nearest rounding of weight updates cancels small updates, and stochastic rounding is unbiased in expectation, so the rounded weights still move on average[10].
In 16-bit-only training on the BFloat16 unit, stochastic rounding alone matched 32-bit accuracy on five of seven applications, and adding Kahan compensated summation closed the remaining gaps[10].
The Kahan variant keeps an extra 16-bit auxiliary value per weight, so it doubles weight memory[10].
These results come from simulated 16-bit-FPU training on listed tasks, and the paper does not claim a general guarantee for all models[10].
Gradient range problems are addressed by loss scaling and fp32 master weights[2].
Attention-score and output-logit growth were observed experimentally, and query/key normalization and z-loss mitigated them[16].
The inference article attributes nondeterminism to kernels lacking batch invariance, so their results change with batch size[23].

- When does nearest rounding erase an update, and how do master weights or stochastic rounding help?
- Why did bfloat16 training avoid loss scaling in the reported experiments?
- How does the online softmax recurrence keep its denominator exact when the running maximum changes?
- How would a loss-scale history help distinguish gradient overflow from other not-a-number causes?
- Which small-scale measurements would help investigate growing attention scores?
- Why can batch size change a temperature-zero answer, and what must batch-invariant kernels preserve?

## References

1. Ivanov, A., Dryden, N., Ben-Nun, T., Li, S., Hoefler, T. (2020). *Data Movement Is All You Need: A Case Study on Optimizing Transformers*. arXiv preprint 2007.00072. Cited at page 1.
2. Micikevicius, P., Narang, S., Alben, J., Diamos, G., Elsen, E., Garcia, D., Ginsburg, B., Houston, M., Kuchaiev, O., Venkatesh, G., et al. (2017). *Mixed Precision Training*. arXiv preprint 1710.03740. Cited at pages 1, 2, 3, 4, 5, 6, 9.
3. Jouppi, N. P., Young, C., Patil, N., Patterson, D., Agrawal, G., Bajwa, R., Bates, S., Bhatia, S., Boden, N., Borchers, A., et al. (2017). *In-Datacenter Performance Analysis of a Tensor Processing Unit*. arXiv preprint 1704.04760. Cited at pages 1, 3, 4, 5, 6.
4. Dao, T., Fu, D. Y., Ermon, S., Rudra, A., Ré, C. (2022). *FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness*. arXiv preprint 2205.14135. Cited at pages 3, 5, 6.
5. Milakov, M., Gimelshein, N. (2018). *Online normalizer calculation for softmax*. arXiv preprint 1805.02867.
6. Micikevicius, P., Stosic, D., Burgess, N., Cornea, M., Dubey, P., Grisenthwaite, R., Ha, S., Heinecke, A., Judd, P., Kamalu, J., et al. (2022). *FP8 Formats for Deep Learning*. arXiv preprint 2209.05433. Cited at pages 2, 3, 4.
7. Kalamkar, D., Mudigere, D., Mellempudi, N., Das, D., Banerjee, K., Avancha, S., Vooturi, D. T., Jammalamadaka, N., Huang, J., Yuen, H., et al. (2019). *A Study of BFLOAT16 for Deep Learning Training*. arXiv preprint 1905.12322. Cited at pages 1, 3, 4, 5, 8.
8. Rouhani, B. D., Zhao, R., More, A., Hall, M., Khodamoradi, A., Deng, S., Choudhary, D., Cornea, M., Dellinger, E., Denolf, K., et al. (2023). *Microscaling Data Formats for Deep Learning*. arXiv preprint 2310.10537. Cited at pages 1, 3, 4, 7.
9. Gupta, S., Agrawal, A., Gopalakrishnan, K., Narayanan, P. (2015). *Deep Learning with Limited Numerical Precision*. arXiv preprint 1502.02551. Cited at pages 1, 2, 3, 4.
10. Zamirai, P., Zhang, J., Aberger, C. R., De Sa, C. (2020). *Revisiting BFloat16 Training*. arXiv preprint 2010.06192. Cited at pages 1, 2, 3, 5, 6, 9, 10, 11, 12, 20, 23, 33.
11. Higham, N. J. (1993). [*The Accuracy of Floating Point Summation*](https://nhigham.com/wp-content/uploads/2023/10/high93s.pdf). SIAM Journal on Scientific Computing 14(4).
12. learn.mit.edu (2019). [*18.335J (S19) Lecture 3a - Notes on the accuracy of naive summation*](https://learn.mit.edu/courses/o/18-335j-introduction-to-numerical-methods-spring-2019/906cd44ea38d0bb54e13138efd67f3a1_MIT18_335JS19_lec3-1.pdf). learn.mit.edu (institutional).
13. numerics-explained.vercel.app (n.d.). [*Accumulation error · Numerics Explained*](https://numerics-explained.vercel.app/learn/03-accumulation). numerics-explained.vercel.app (guide).
14. marvinvanaalst.github.io (n.d.). [*Marvin van Aalst*](https://marvinvanaalst.github.io/ref/reliable/summation-reductions). marvinvanaalst.github.io (blog).
15. Dehghani, M., Djolonga, J., Mustafa, B., Padlewski, P., Heek, J., Gilmer, J., Steiner, A., Caron, M., Geirhos, R., Alabdulmohsin, I., et al. (2023). *Scaling Vision Transformers to 22 Billion Parameters*. arXiv preprint 2302.05442. Cited at page 2.
16. Wortsman, M., Liu, P. J., Xiao, L., Everett, K., Alemi, A., Adlam, B., Co-Reyes, J. D., Gur, I., Kumar, A., Novak, R., et al. (2023). *Small-scale proxies for large-scale Transformer training instabilities*. arXiv preprint 2309.14322. Cited at pages 2, 4, 8, 9, 10.
17. He, K., Zhang, X., Ren, S., Sun, J. (2015). *Deep Residual Learning for Image Recognition*. arXiv preprint 1512.03385.
18. Glorot, X., Bengio, Y. (2010). *Understanding the difficulty of training deep feedforward neural networks*. International Conference on Artificial Intelligence and Statistics.
19. He, K., Zhang, X., Ren, S., Sun, J. (2015). [*Delving Deep into Rectifiers: Surpassing Human-Level Performance on ImageNet Classification*](https://www.openaccess.thecvf.com/content_iccv_2015/papers/He_Delving_Deep_into_ICCV_2015_paper.pdf). IEEE/CVF International Conference on Computer Vision (ICCV).
20. Xiong, R., Yang, Y., He, D., Zheng, K., Zheng, S., Xing, C., Zhang, H., Lan, Y., Wang, L., Liu, T. (2020). *On Layer Normalization in the Transformer Architecture*. arXiv preprint 2002.04745.
21. Brenndoerfer, M. (2026). [*Debugging Mixed Precision Training*](https://mbrenndoerfer.com/writing/mixed-precision-training-fp16-bf16-loss-scaling/debugging-mixed-precision-training). mbrenndoerfer.com (guide).
22. huggingface.co (n.d.). [*Multi-GPU debugging · Hugging Face*](https://huggingface.co/docs/transformers/v4.57.1/debugging). huggingface.co (official).
23. Thinking Machines Lab (2025). [*Defeating Nondeterminism in LLM Inference*](https://dx.doi.org/10.64434/tml.20250910). dx.doi.org (institutional).
