# Checkpointing: Trading Computation for Memory When Computing Gradients

## The problem: why the backward pass needs the forward values

Consider a computation carried out as a chain of $n$ steps, $x_{k+1}=F_k(x_k)$ for $k=0,\dots,n-1$, where $x_0$ is the input and the output is a scalar $y=\ell(x_n)$, with $\ell$ a scalar function of the final state $x_n$.
Write $J_k = \partial F_k(x_k)/\partial x_k$ for the Jacobian of step $k$, a matrix whose entry in row $i$ and column $j$ is the derivative of the $i$-th component of $F_k$ with respect to the $j$-th component of $x_k$.
Define the adjoint of the state as $\bar x_k = \partial y/\partial x_k$, a column vector with one entry per component of $x_k$, so that $\bar x_n = \nabla \ell(x_n)$.
By the chain rule, $\partial y/\partial x_k = (\partial y/\partial x_{k+1})(\partial F_k(x_k)/\partial x_k)$, which in index form reads $\bar x_{k,j} = \sum_i \bar x_{k+1,i}\, (J_k)_{ij}$[1].
In vector form this is the recurrence $\bar x_k = J_k^\top \bar x_{k+1}$, so the adjoint is carried backwards from the output, and unrolling it gives $\nabla_{x_0} y = J_0^\top J_1^\top \cdots J_{n-1}^\top \nabla \ell(x_n)$.
Each backward step therefore needs the local Jacobian $J_k$, which depends on the state $x_k$ of the matching forward step, so the adjoint must meet the stored states in reverse order[1].
Reverse mode is therefore a generalised backpropagation: in a first phase the function is run forward and intermediate values are recorded, and in a second phase adjoints are propagated from the output to the inputs[1].
The time cost is small: for a function $f:\mathbb{R}^n\to\mathbb{R}^m$ the reverse mode computes the Jacobian in $m\,c\,\mathrm{ops}(f)$ operations, where $\mathrm{ops}(f)$ is the operation count of $f$ and $c$ is typically between 2 and 3[1].
The memory is the obstacle, since the storage requirement of reverse mode grows, in the worst case, in proportion to the number of operations in the evaluated function[1].
If every state $x_k$ is stored, the storage is $n\,s$ numbers, where $s$ is the state size, so memory grows linearly with the number of steps.
As a concrete case, take $n = 10{,}000$ steps and a state of $s = 10^6$ double-precision numbers of 8 bytes each; one state then takes 8 MB, and the $n$ stored states take about 80 GB, which exceeds the memory of a typical workstation.
Forward mode needs no stored history, because each tangent is computed alongside its primal value, but the full gradient of a function $\mathbb{R}^n \to \mathbb{R}$ takes $n$ forward passes, while reverse mode takes one[1].
In neural networks the stored states are called activations, meaning the intermediate outputs of each layer, where a layer is one stage of the network that transforms its input.
A mini-batch is the group of examples processed together in one step.
For a transformer, a network built from stacked blocks that process sequences, the activations scale with batch size, sequence length and layer count[2].
At long sequence lengths activations, not weights, are often the dominant memory cost[2].
Chen et al. observe that the cost of storing feature maps and their gradients scales linearly with the depth of the network, so the depth that can be explored is limited by the memory of the device, usually a GPU[3].
The limit in this setting is memory rather than time, because the stored activations must fit in GPU memory[3].
Checkpointing, the subject of the rest of this tutorial, exchanges some of this memory for recomputation of the forward states.

![Two rows of boxes. The top row shows states x₀ to xₙ joined by forward steps. The bottom row shows adjoints from x̄ₙ back to x̄₀ joined by transposed Jacobian steps. A vertical arrow links the forward state x\_k to the matching backward step.](https://atle.dev/static/agentswarm/checkpointing/adjoint-needs-forward-states.svg)
*Figure 1. The forward pass runs left to right; the adjoint runs right to left. Each backward step J\_kᵀ reaches back to the forward state x\_k.*

## Backpropagation and the adjoint method as one computation, and where checkpointing is used

The adjoint equations are often described as counterintuitive, since they run backwards in time, but this follows from nothing more than transposition[4].
Take a linear system with a lower-triangular matrix, in which the value at node 1 depends on node 0 but not on node 2, so information flows left to right[4].
The adjoint of a linear operator is its transpose, which is upper-triangular, so the adjoint propagates information from right to left, from later times to earlier ones[4].

Write a time-stepping scheme as $u_{n+1}=\mathcal{N}(u_n)$, where $\mathcal{N}$ advances the state one step and $u_n$ is the state at step $n$.
The discrete adjoint of a scalar functional $\psi(u_N)$ of the final state is found by solving $\lambda_n=\left(\frac{d\mathcal{N}}{du}(u_n)\right)^T\lambda_{n+1}$ for $n=N-1,\dots,0$, starting from $\lambda_N=\left(\frac{d\psi}{du}(u_N)\right)^T$, where $\lambda_n$ is the adjoint variable at step $n$[5].
The adjoint variable carries the derivative information backwards in time, and each adjoint step uses the transposed Jacobian of the forward step at the same state $u_n$, which is why the forward values are needed in reverse order[5].

The reverse mode is the same idea applied to a program: each intermediate variable $u_i$ is computed as $u_i=\phi_i(v_i)$, where $v_i$ collects the variables $u_j$ on which $\phi_i$ depends directly, and $i\succ j$ means that $u_i$ depends directly on $u_j$[6].
Its adjoint $\bar u_j$ is the sum over the successors $i\succ j$ of the adjoints $\bar u_i$ weighted by the partials $d_{ij}=\partial\phi_i/\partial u_j$, so $\bar u_j=\sum_{i\succ j}\bar u_i\,d_{ij}$[6].
Backpropagation is this computation applied to a neural network, and Baydin et al. describe it as a specialised counterpart of automatic differentiation whose reverse mode generalises the backpropagation idea[1].
For a scalar output the gradient costs at most a small constant multiple of the function, independent of the number of inputs $n$[6].

The following is background, flagged as history rather than as a result of this section.
Griewank reports that the reverse mode was reinvented several times, including by Linnainmaa, Ostrowski, and Hachtel et al., the last of whom used the costate equation for circuit optimisation[6].
Griewank also notes that Hachtel et al. saw a close connection between the reverse mode of discrete evaluation procedures and continuous adjoints of differential equations[6].
For time-dependent problems the gradient of a final-time functional with respect to the initial state is given by the backward adjoint evolution, which Griewank says has been understood since Pontryagin[6].
Griewank describes the reverse mode as a discrete analogue of the extremum principle going back to Pontryagin, a historical remark rather than a result derived here[6].

- Weather and ocean models: one of the earliest uses of the reverse mode was data assimilation in weather forecasting and oceanography[6].
- Optimal control: Baydin et al. list optimal control among the fields where automatic differentiation has been applied[1].
- Seismic imaging, named only: Kukreja et al. use adjoint-based gradients in this setting[7].
- PDE-constrained optimization and inverse problems: Zhang and Constantinescu state that adjoint computation is a key component of these problems[5].
- Neural networks: Zhang and Constantinescu state that adjoint computation has been used for training neural networks, where it is called backpropagation[5].

Definition: the reverse mode and the discrete adjoint are the same transposed computation, as shown above.
Reported use: the application areas listed above are reported by the cited sources, and this section does not claim them as results.
Checkpointing enters because the adjoint needs the forward states in reverse order, and storing them all is the memory cost that the later sections address[5].

## The simple version: a checkpoint every square root of n steps

Write the scheme for a chain of $n$ steps, where each stored state is one unit of memory.
Divide the chain into equal segments and retain only their outputs[3].
Chen et al. describe the same idea for a linear chain of layers: the network is divided into segments, the algorithm remembers only the output of each segment, and the dropped results are recomputed at the segment level during back-propagation[3].
Peak memory is therefore the stored segment outputs plus the states needed to backpropagate through one segment, which with segment length $s$ gives about $M(s) \approx n/s + s$ units[3].
Chen et al. choose $\sqrt{n}$ equal segments, giving $O(\sqrt{n})$ memory[3].

![A chain split into equal segments. The end state of each segment is marked as a stored checkpoint. One segment is expanded to show its internal states recomputed during the backward pass, while the interiors of the other segments are greyed out.](https://atle.dev/static/agentswarm/checkpointing/sqrt-n-segment-checkpoints.svg)
*Figure 2. Stored segment outputs (about n/s) plus one live segment (about s) give the memory M(s) ≈ n/s + s. Every segment is rerun once, which adds one forward pass in total.*

Each segment of length $s$ is rerun forward exactly once during the backward pass, so the reruns total $n$ steps, which is one extra forward pass and not $n$ passes[3].
Chen et al. state that the backward operation is nearly twice as time consuming as the forward one, so the scheme slows the computation down by only a small amount[3].
They also state that the scheme only requires an additional forward pass during training[3].
Our own sum of these two statements gives about 3 forward-pass units for ordinary training (one forward pass plus a backward pass of about twice its cost) and about 4 with the extra forward pass; the paper does not state this total.
Their experiments report about 30 percent additional running time compared with normal training[3].

The method reduces peak memory because only one segment's states are alive at a time, while the checkpoints are few, so memory is no longer proportional to $n$[3].
The limit that remains is that the number of checkpoints still grows with $n$, so memory is sublinear but not constant in $n$[3].
Chen et al. also describe a recursive variant in which each segment is itself split by the same strategy, with $k$ stored results per level and a segment length that shrinks by a factor of $k+1$ at each level[3].
Their recursion gives memory $g(n) = k\log_{k+1}(n)$, and for $k = 1$ this is $g(n) = \log_2 n$, so memory is $O(\log n)$[3].
The authors state that this extreme case can be reached with as little as $O(n\log n)$ extra forward cost, and they note that it may not be used commonly for that reason[3].
This recursive result is an analysis in the paper, not a measured result.
In their experiments, the authors report that the memory of a 1,000-layer deep residual network fell from 48 GB to less than 7 GB on ImageNet problems[3].
That result is a measurement in their experiments, not a derivation.

## The optimal version: Griewank's binomial schedule and revolve

Suppose a computation has $n$ time steps, the state at each step can be kept in one of $c$ checkpoint slots, and the goal is to choose which states to keep and which to recompute so that the number of recomputed forward steps is as small as possible[8, 5].
The number of recomputations is the performance metric, under the assumption that every step costs the same and that copying a checkpoint is negligible[5].
In this conventional problem each checkpoint holds the solution at one time step, for $m$ time steps and $s$ checkpoints[5].
For a fixed number of time steps and constant step cost, a checkpointing scheme based on binomial coefficients yields, for a given number of checkpoints, the minimal number of time steps to be recomputed[7].
Zhang and Constantinescu state the minimal number of recomputations as $p(m,s)=t\,m-\binom{s+t}{t-1}$, where $t$ is the unique integer, called the repetition number, with $\binom{s+t-1}{t-1}<m\le\binom{s+t}{t}$[5].
The result is proven optimal for the one-stage case, such as the Euler method[5].

A worked example from Zhang and Constantinescu's Figure 1 is reversing 10 time steps with 3 checkpoints[5].
During the forward run the states at steps 0, 4 and 7 are stored in the three checkpoints[5].
The last step, 9 to 10, is reversed directly, because its solution and stage values are usually still in memory[5].
For the next backward step, 9 to 8, the state at step 7 is restored from the second checkpoint and two steps are computed again, and once the backward step 8 to 7 is done that checkpoint is discarded so its storage can be reused[5].
Using the formula, $\binom{4}{1}=4<10\le\binom{5}{2}=10$, so $t=2$ and $p(10,3)=2\cdot 10-\binom{5}{1}=15$, which is the 15 recomputations the source counts for this schedule[5].
The growth of this count is our own calculation from the same formula, not a result stated by the source.
With 10 checkpoints, $t=3$ is enough for $\binom{13}{3}=286$ steps and $t=4$ for $\binom{14}{4}=1001$ steps, so 1,000 steps take $4\cdot 1000-\binom{14}{3}=3636$ recomputed steps, while only 10 states are stored instead of 1,000[5].

![A timeline from step 0 to step 10 with stored checkpoints at steps 0, 4 and 7. Arrows show the last step reversed directly, a restore from step 7, a two-step forward recomputation to step 9, the backward steps to step 7, and the freed slot.](https://atle.dev/static/agentswarm/checkpointing/revolve-ten-steps-three-checkpoints.svg)
*Figure 3. Follow the restore from step 7: two forward steps are recomputed, the backward steps 9→8 and 8→7 run, and then the slot at step 7 is freed for reuse.*

The dolfin-adjoint documentation states that revolve achieves logarithmic growth of both space and time, and is provably optimal in the offline case[4].
Storing every state gives storage linear in the number of steps and no recomputation, while storing nothing gives quadratic time and constant space[4].
Revolve is a controller: each call returns one action, and the application carries it out[7].
The action advance runs part of the forward integration up to a target step, and takeshot stores the current state in a checkpoint[7].
The action restore copies a checkpoint back into the state, firstrun starts the adjoint computation after the target function is evaluated, and youturn asks for the next adjoint step[7].
Revolve is published as Algorithm 799 and is used by automatic differentiation tools such as ADOL-C, ADtool and Tapenade, and by dolfin-adjoint[8, 5].
Kukreja et al. wrap Revolve in a Python library, pyRevolve, which needs a user-supplied checkpoint with save and load methods[7].

Multistage time-stepping schemes, such as Runge–Kutta methods, compute several stages within one time step, and the adjoint step needs those stage values[5].
Zhang and Constantinescu demonstrate that the classical Revolve algorithm can become suboptimal when multistage time-stepping schemes such as Runge–Kutta methods are used[5].
They present two new algorithms, modified Revolve and CAMS, and CAMS is based on dynamic programming[5].
CAMS takes no more recomputations than Revolve or the modified Revolve, and it takes zero recomputations if there is sufficient memory[5].
In the example of 10 steps with 6 units, Revolve needs 12 recomputations, while CAMS needs 8 for a general two-stage scheme and 6 for a stiffly accurate one[5].
The optimality of CAMS is proven under the stated recurrence, whereas the speedups are measured or estimated: the authors estimate about 1.6 times for 30 units and 300 steps, and state up to two times speedup over Revolve[5].
On one supercomputer benchmark, the best modified Revolve ran about 2.2 times faster than Revolve for backward Euler and Crank–Nicolson, a measured result from one machine[5].

## Checkpointing in neural networks: blocks and selective recomputation

A layer is one stage of a neural network, a function that takes the previous stage's output and produces the next one.
An activation is an intermediate result of the forward pass that backpropagation needs when the gradient reaches its layer.
A mini-batch is the group of training examples processed together in one pass, and the micro-batch size $b$ below is the number of examples processed at one time on a device.
For a transformer, activations scale with batch size, sequence length and layer count[2].
The per-layer activation memory of a transformer, derived for the case where no model parallelism is applied, is given below[9].

Checkpointing per block stores only the input of each transformer block in the forward pass, so the block's temporary activations are discarded[2].
Neural networks seldom need the optimal schedule of the section on revolve, because a simulation may have many thousands of steps whose states do not all fit, so which few to keep matters.
A network has only some tens of blocks, 42 say, and the input of each block is small beside the values computed inside it, so all 42 block inputs can be kept and every block is computed again just once.
During the backward pass, when the gradient reaches a block, its forward computation is rerun from the stored input, the gradients are computed, and the temporary activations are freed[2].
The cost is one extra forward pass for the checkpointed parts, and since the forward pass is about a third of a training step's compute, full recomputation adds roughly 30 to 35 percent to step time[2].
This 30 to 35 percent is a typical figure from a web source, not a guarantee.
Korthikanti et al. measured 30 to 40 percent execution time overhead for full activation recomputation in their training runs[9].
Storing one tensor per block gives activation memory of $2sbhL$ bytes, where $s$ is the sequence length, $b$ the micro-batch size, $h$ the hidden dimension and $L$ the number of layers, in 16-bit precision[9].

Selective recomputation asks which operations to recompute rather than whole blocks[9].
The attention operations (the $QK^T$ product, softmax, softmax dropout and attention over values) have large inputs and therefore large activations, yet few floating-point operations per element[9].
The policy is therefore to checkpoint and recompute only the attention part, and store everything else[9].

The per-layer memory is derived under the assumptions that activations are stored in 16-bit floats (2 bytes per element), except dropout masks (1 byte), and that small buffers are ignored[9].
With $s$ the sequence length, $b$ the micro-batch size, $h$ the hidden dimension and $a$ the number of attention heads, the activation memory per layer without model parallelism is the following[9].

$$
M_{\text{layer}} = s\,b\,h\left(34 + 5\,\frac{a\,s}{h}\right)\ \text{bytes}
$$

Multiplying out, the second term is $5as^2b$ bytes, and it comes from the attention-score tensors of the softmax, the softmax dropout mask and the attention-over-values dropout[9].
The first term, $34\,sbh$, is the rest of the layer, which the source calls the 34 term in its Equation 5[9].
Once selective recomputation has removed the $5as/h$ term, the source's Equation 6 gives total activation memory $34\,sbhL/t$, where $t$ is the tensor parallel size[9].
For GPT-3, with $a=96$, $s=2048$ and $h=12288$, the term $5as/h$ equals 80, and the authors report saving 70 percent of activation memory with a 2.7 percent FLOPs overhead[9].

The memory formulas above are derivations from the paper's accounting, and the experimental speedups are kept separate from them.
On a 22B-parameter model with one layer, selective recomputation cut the backward overhead from 64 percent to 11 percent, and the combined forward and backward overhead from 39 percent to 7 percent[9].
Across end-to-end training on NVIDIA A100 GPUs with model parallelism, the authors measured a throughput increase of 29.0 to 32.1 percent over full recomputation when sequence parallelism and selective recomputation are used together[9].

Neural ODE training is a case where the adjoint and checkpointing meet, since the forward solve is time-stepping whose states must be stored or recomputed for the backward pass.

## In practice today: libraries, time cost, large models and QLoRA

Most major training frameworks ship gradient checkpointing as a built-in feature[10].
In PyTorch, torch.utils.checkpoint.checkpoint recomputes intermediate activations during backward, while checkpoint_sequential splits a sequential model into segments[11].
The documentation recommends passing use_reentrant=False explicitly, since the reentrant variant has more restrictions, such as needing an input with requires_grad=True[11].
Other libraries offer jax.checkpoint (alias jax.remat), tf.recompute_grad, the DeepSpeed activation checkpointing API, apply_activation_checkpointing for FSDP, and the checkpoint-activations setting of Megatron-LM[10].

The PyTorch documentation gives caveats that matter for correctness[11].
By default checkpointing stashes and restores the random-number-generator (RNG) state, which keeps dropout identical to the non-checkpointed pass[11].
This stash-and-restore logic can incur a moderate performance cost, and preserve_rng_state=False omits it when identical random outputs are not required[11].
If checkpointed functions use randomness across several devices, the gradients may be incorrect, because only one device type's RNG state is saved[11].

The time cost is the main price of checkpointing: a typical web-source figure is roughly 30 to 35 percent extra step time for full recomputation, a number to treat as typical rather than guaranteed[2].
Selective recomputation reduces this cost, and Korthikanti et al. report that their combined approach, sequence parallelism and selective activation recomputation together with tensor parallelism, reduces the recomputation overhead by over 90 percent and cuts activation memory by a factor of five in their experiments[9].
At long sequence lengths activations, not weights, are often the dominant memory cost[2].
The PyTorch memory guide advises activation checkpointing when memory limits batch size or context length, while warning that training may slow down[12].

QLoRA fine-tunes a pretrained model while keeping its pretrained weights frozen and stored in 4-bit precision[13].
Low-rank adapters (LoRA) are small trainable matrices added to the frozen weights, and gradients pass through the frozen weights to the adapter[13].
Most of the memory footprint for LLM finetuning comes from activation gradients and not from the learned LoRA parameters[13].
The authors report finetuning a 65-billion-parameter model on one 48 GB GPU, versus more than 780 GB for regular 16-bit finetuning[13].
Paged optimizers use NVIDIA unified memory to avoid gradient checkpointing memory spikes when processing mini-batches with long sequences[13].
The authors provide no hard measurements of paged optimizers, but their runtime analysis for 65-billion-parameter models on 48 GB GPUs with batch size 16 reports the same training speed as regular optimizers[13].

## Comparing the approaches side by side

Every approach here trades stored values for recomputation, but the sources measure different things, so the table separates analytic growth from reported experiments.
Storing every intermediate result needs memory that grows linearly with the number of layers n[3].

| Approach | Memory growth | Extra computation | What is stored | How general | Evidence |
|---|---|---|---|---|---|
| Store everything | O(n) | None | Every state | Any chain of steps | Linear baseline[3] |
| Checkpoint every √n steps | O(√n) | About one extra forward pass | Checkpoints, then one segment | Deep networks | Analysis and experiments[3] |
| Revolve (binomial) | Set by checkpoint count | Minimal for a given checkpoint count | Checkpointed states | One-stage time-stepping | Proof for one-stage schemes[5] |
| Multistage CAMS | Set by checkpoint units | Fewest recomputations among those compared | States and stage values | Multistage schemes | Speedup up to 2x over Revolve, by experiment[5] |
| Block-wise checkpointing | Block inputs plus one block at a time | About one extra forward pass | Block inputs | Networks with block structure | Documentation[12] |
| Selective recomputation | Reduced per-layer activation memory | Small fraction of full recomputation | Cheap-to-store values kept, large ones recomputed | Transformer-specific | Experiment[9] |
| Gradient accumulation | Set by batch size | Extra steps, lower throughput | Gradients summed over batches | Any training loop | Documentation[12] |
| Offloading | Moves values to CPU memory | Transfer time | Activations or optimizer states on CPU | Needs CPU memory and bandwidth | Documentation[12] |
| Reversible networks | Independent of depth | About 33% more operations by the authors' count | Only non-reversible layers | Restricted architecture | Experiment[14] |

Revolve's optimality is proven for one-stage schemes, while CAMS's speedups over Revolve are shown by experiments[5].
Selective recomputation, combined with sequence parallelism and tensor parallelism, reduces the execution time overhead from activation recomputation by over 90%[9].
Rule of choice: store everything if the states fit; otherwise use block-wise checkpointing for networks, or revolve or CAMS for a chain of steps.
Prefer gradient accumulation, offloading or a reversible architecture when the architecture allows it and the extra time is unacceptable.

## When not to use checkpointing, and the alternatives

Checkpointing trades computation for memory, and the PyTorch tutorial advises enabling it only when memory is the constraint, because training can slow down quite a bit as a result[12].
When at least one sample fits on the GPU, gradient accumulation may train faster than checkpointing, which trades memory for speed[12].
Its effect on time is therefore the decisive question: if the computation is already the bottleneck, the extra forward pass is a cost that buys nothing.
Their experiments indicate that selective recomputation, combined with sequence and tensor parallelism, removes most of the recomputation overhead, reducing it by over 90 percent[9].
Checkpointing is also unsafe when the recomputed operations are random, since with randomness on several devices the gradients may be incorrect[11].
Preserving the RNG state so that dropout is reproduced has a moderate performance cost, which depends on the runtime of the checkpointed operations[11].

Gradient accumulation sets the total batch size to the batch size times the number of accumulation steps, so a batch of 1 with 32 accumulation steps gives an effective batch of 32[12].
Activation offloading moves temporarily stored tensors to CPU memory and brings them back in the backward pass, trading GPU memory for transfer time[12].
Paged optimizers address the memory spikes that gradient checkpointing leaves behind when a mini-batch has a long sequence length, by letting NVIDIA unified memory page optimizer states out to CPU RAM when the GPU runs out of memory[13].

The Reversible Residual Network (RevNet) makes each layer's activations reconstructible exactly from the next layer's, so most activations need not be stored[14].
Each block splits the channels into $x_1, x_2$ and computes $y_1 = x_1 + F(x_2)$ and $y_2 = x_2 + G(y_1)$, which inverts as $x_2 = y_2 - G(y_1)$ and $x_1 = y_1 - F(x_2)$[14].
Activation storage is therefore independent of depth, at the price of recomputing the residual functions, which the authors estimate at roughly 33 percent more operations than ordinary backpropagation[14].
The architecture is restricted, since reversible blocks must have stride 1 and non-reversible layers still need their inputs stored[14].
In the authors' experiments on CIFAR-10, CIFAR-100 and ImageNet, RevNets never underperformed equally sized ResNets by more than 0.5 percent, a result shown experimentally rather than proven[14].
The authors also report that float32 reconstruction accumulates numerical error, which was noticeable but did not significantly affect final performance[14].

![Two side-by-side diagrams of a reversible block. The forward diagram combines x₁ and x₂ through functions F and G into y₁ and y₂. The inverse diagram recovers x₂ from y₂ and G of y₁, then x₁ from y₁ and F of x₂.](https://atle.dev/static/agentswarm/checkpointing/reversible-block-inversion.svg)
*Figure 4. Left: the forward block. Right: the same block run backwards, recovering x₂ first and then x₁ from the outputs alone.*

## Summary and questions to check your understanding

Reversal needs forward states because the backward pass visits the steps in reverse order[3].
Most gradient operators depend on forward intermediate results, so storing them takes memory of order $O(n)$ in the number of steps $n$[3].
Checkpoints trade memory for recomputation: segment outputs are kept, and dropped intermediates are recomputed from the closest recorded result during backpropagation[3].
Splitting $n$ steps into $k$ equal segments gives memory of order $n/k+k$, minimised at $k=\sqrt{n}$, with roughly one additional forward pass[3].
Revolve generates checkpointing schedules provably optimal with regard to a primary and a secondary criterion[8].
In neural networks, full activation recomputation stores inputs to groups of layers and recomputes the other required activations[9].

- Why does reversal need forward states, and how does memory scale with $n$?
- Derive the optimal segment length $s$ and memory for $n$ steps, using memory $\approx n/s+s$[3].
- Why is the extra forward work roughly one pass rather than $n$ passes[3]?
- What does revolve minimise, given $c$ checkpoint slots and $n$ steps?
- Why might recomputing attention internals pay off more than recomputing the whole block?
- What can go wrong with dropout under recomputation, and what does `preserve_rng_state` do[11]?

## References

1. Baydin, A. G., Pearlmutter, B. A., Radul, A. A., Siskind, J. M. (2015). *Automatic differentiation in machine learning: a survey*. arXiv preprint 1502.05767. Cited at pages 3, 10, 12, 13.
2. CalibreOS (n.d.). [*What is Gradient checkpointing?*](https://www.calibreos.com/decoder/gradient-checkpointing). calibreos.com (commercial).
3. Chen, T., Xu, B., Zhang, C., Guestrin, C. (2016). *Training Deep Nets with Sublinear Memory Cost*. arXiv preprint 1604.06174. Cited at pages 1, 4, 5, 7, 8, 10.
4. dolfin-adjoint.org (n.d.). [*Properties of the adjoint equations*](http://www.dolfin-adjoint.org/en/release/documentation/maths/4-adjoint.html). dolfin-adjoint.org (official).
5. Zhang, H., Constantinescu, E. (2021). [*Optimal Checkpointing for Adjoint Multistage Time-Stepping Schemes*](https://arxiv.org/pdf/2106.13879). arxiv.org (scholarly). Cited at pages 1, 2, 3, 4, 5, 12, 13, 19, 22.
6. Griewank, A. (2012). [*Who Invented the Reverse Mode of Differentiation?*](https://ems.press/content/book-chapter-files/27379). Documenta Mathematica Series. Cited at pages 1, 2, 5.
7. Kukreja, N., Hückelheim, J., Lange, M., Louboutin, M., Walther, A., Funke, S. W., Gorman, G. (2018). [*High-level python abstractions for optimal checkpointing in inversion problems*](https://ar5iv.labs.arxiv.org/html/1802.02474). ar5iv.labs.arxiv.org (scholarly). Cited at pages 1, 3, 4, 5.
8. Griewank, A., Walther, A. (2000). [*Algorithm 799: Revolve: An implementation of checkpointing for the reverse or adjoint mode of computational differentiation*](https://redi.cedia.edu.ec/document/17860). ACM Transactions on Mathematical Software.
9. Korthikanti, V., Casper, J., Lym, S., McAfee, L., Andersch, M., Shoeybi, M., Catanzaro, B. (2022). *Reducing Activation Recomputation in Large Transformer Models*. arXiv preprint 2205.05198. Cited at pages 1, 2, 4, 8, 9, 11.
10. aiwiki.ai (n.d.). [*Gradient checkpointing*](https://aiwiki.ai/wiki/gradient_checkpointing/revisions/2). aiwiki.ai (reference).
11. PyTorch Contributors (n.d.). [*torch.utils.checkpoint*](https://docs.pytorch.org/docs/2.8/checkpoint.html). docs.pytorch.org (official).
12. docs.pytorch.org (n.d.). [*Memory Optimization Overview*](https://docs.pytorch.org/torchtune/0.6/tutorials/memory_optimizations.html). docs.pytorch.org (official). Cited at page 1.
13. Dettmers, T., Pagnoni, A., Holtzman, A., Zettlemoyer, L. (2023). *QLoRA: Efficient Finetuning of Quantized LLMs*. arXiv preprint 2305.14314. Cited at pages 1, 2, 3, 4, 6.
14. Gomez, A. N., Ren, M., Urtasun, R., Grosse, R. B. (2017). *The Reversible Residual Network: Backpropagation Without Storing Activations*. arXiv preprint 1707.04585. Cited at page 5.
