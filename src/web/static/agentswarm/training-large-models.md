# How a Large Language Model Is Trained: Parallelism, Schedules, Failures and Cost

## What one training step does and what has to fit in memory

A training step has a fixed loop: a forward pass computes the model's output for a batch of tokens, a loss measures the error, a backward pass computes gradients, and an optimizer uses those gradients to update the parameters[1].
The step must hold the parameters, the gradients and the optimizer's state at the same time, so one step on a large model already needs many devices.
Adam, the common optimizer, keeps two running statistics per parameter: a running mean of the gradients, called the momentum, and a running mean of the squared gradients, called the variance[1].
For large models, the majority of the memory is occupied by model states, which include the optimizer states, gradients and parameters[1].

Under mixed-precision training, the forward and backward passes use 16-bit numbers (2 bytes each), while the optimizer keeps 32-bit (4-byte) values[1].
With $\Psi$ parameters, the 16-bit parameters and the 16-bit gradients take $2\Psi$ bytes each[1].
The optimizer state holds a 32-bit copy of the parameters, the momentum and the variance, each taking $4\Psi$ bytes, so the optimizer part is $K\Psi$ bytes with $K=12$[1].
Adding the parts gives $2+2+12=16$ bytes per parameter, so the model states need[1]

$$
16\Psi \text{ bytes of model states}
$$

For a 7B-parameter model, $7\times10^{9} \times 16$ bytes is about 112 GB, and for a 175B-parameter model, $175\times10^{9} \times 16$ bytes is about 2.8 TB, before any activations are counted.
Both exceed the 80 GB memory of one A100 GPU, the reference device of the activation study[2].

Activations are the tensors created in the forward pass that the backward pass needs, such as layer inputs, attention matrices and dropout masks[2].
For a transformer layer with sequence length $s$, microbatch size $b$, hidden size $h$ and $a$ attention heads, stored in 16-bit form, the activation memory per layer is $sbh(34 + 5as/h)$ bytes[2].
The $34sbh$ term comes from the linear layers, layer norms and dropouts, and the $5as^2b$ term from the attention matrices, so activations grow with batch size and layer count, and faster than linearly with sequence length[2].

Activation checkpointing stores only the inputs of groups of layers and recomputes the other activations with an extra forward pass during the backward pass[2].
The sources report a 30 to 40% execution time overhead for full recomputation[2].
Selective activation recomputation recomputes only the attention operations, which hold most of the $5as/h$ term but need few floating-point operations per element[2].
Sequence parallelism splits the layer-norm and dropout regions along the sequence dimension, removing the replicated $10sbh$ term, so with tensor parallelism of degree $t$ the per-layer memory becomes $sbh(34/t + 5as/(ht))$ bytes[2].
With both techniques, the authors report a 5x reduction in activation memory and a recomputation overhead of 4% for a 22B model, against 39% for full recomputation of the layer[2].

Data parallelism copies the full model states to every device and averages gradients across them with an all-reduce, a collective operation that gives every device the combined result[1].
Because each device holds the full model states, data parallelism does not reduce memory per device[1].
The next section therefore splits the model states, activations and computation across devices.

## Splitting the work: data, tensor, pipeline and expert parallelism, and sharded states

Parallelism is needed because training a large model runs into limits of memory and of compute time[3].
GPU memory capacity is limited, so large models cannot fit even on a multi-GPU server, and the number of compute operations can make training times unrealistically long[3].
Data parallelism replicates the model: each worker has a copy of the full model, the input dataset is sharded, and workers aggregate their gradients periodically so that all workers see a consistent version of the weights[3].
An all-reduce is a collective operation in which every device contributes a vector and every device receives the elementwise sum of all contributions.
The state-of-the-art implementation runs it as a reduce-scatter, which leaves each device with one reduced part of the data, followed by an all-gather, which gives every device all the parts[1].
Here $\Psi$ is the number of parameters, and each of the reduce-scatter and the all-gather moves $\Psi$ elements, so baseline data parallelism moves $2\Psi$ elements per device per step[1].
Its limit is memory: every device stores the full model states, and basic data parallelism runs out of memory for models with more than 1.4B parameters on 32 GB GPUs[1].

ZeRO (Zero Redundancy Optimizer) keeps the compute and communication pattern of data parallelism but partitions the model states across the $N_d$ data-parallel processes, where $N_d$ is their number[1].
Here $K$ is the memory multiplier of the optimizer states, which is 12 for mixed-precision Adam[1].
Model-state memory without partitioning is $4\Psi+K\Psi$ bytes per device, which equals $16\Psi$ bytes when $K=12$[1].
Stage 1 partitions the optimizer states, so each process updates only its $1/N_d$ share and all-gathers the updated parameters at the end of the step; model-state memory falls from $4\Psi+K\Psi$ to $4\Psi+K\Psi/N_d$ bytes[1].
Stage 2 also partitions the gradients, so each gradient is reduced only on the process that owns its parameters, using a reduce-scatter[1].
Stage 3 partitions the parameters too, so each process keeps only its own and receives the others by broadcasts spread through the forward pass and again in the backward pass[1].
Stage 3 therefore moves the reduce-scatter of the gradients, which is $\Psi$ elements, plus two all-gathers of the parameters, one in the forward pass and one in the backward pass, each of $\Psi$ elements, for $3\Psi$ elements in total[1].
This is 1.5 times the baseline of $2\Psi$, which has only the gradient reduce-scatter and one all-gather of the parameters[1].
The memory reductions are 4x for stage 1, 8x for stage 2 and a factor of $N_d$ for stage 3, so with 64 processes stage 3 gives a 64x reduction for a 1.5 times communication increase[1].

![Four rows of three blocks (parameters, gradients, optimizer states) for baseline and ZeRO stages 1 to 3, with more blocks shown as sharded at each stage and labels for 4x, 8x and N\_d memory reduction and communication of 2Psi versus 3Psi.](https://atle.dev/static/agentswarm/training-large-models/zero-stage-partitioning.svg)
*Figure 1. Shaded blocks are sharded across the $N_d$ processes. Follow the rows down to see memory per device shrink from $16\Psi$ bytes, while communication grows only at stage 3.*

Tensor parallelism splits the matrix multiplications inside a layer across devices[3].
In the MLP block, the first weight matrix $A$ is split by columns, so GeLU can be applied to each half independently without synchronization, and the second matrix $B$ is split by rows, so the two partial outputs are summed by one all-reduce[3].
In self-attention, the query, key and value matrices are split column-parallel and the output linear layer is split by rows, so each layer needs two all-reduces in the forward pass and two in the backward pass[3].
Because the all-reduce runs inside every layer, tensor parallelism works well within a multi-GPU server joined by fast NVLink but degrades across the slower links between servers[3].

Pipeline parallelism splits the layers into consecutive stages on different devices[3].
A batch is split into smaller microbatches so that the stages can work on different microbatches at once[3].
To keep strict optimizer semantics, the optimizer steps must be synchronized across devices, which causes a pipeline flush at the end of every batch[3].
This idle time is the pipeline bubble, and its size is a fraction $\frac{p-1}{m}$ of the ideal compute time, where $p$ is the number of stages and $m$ the number of microbatches[3].
The PipeDream-Flush schedule alternates one forward and one backward pass (1F1B) and keeps at most $p$ microbatches in flight, instead of the $m$ that GPipe stores[3].
The interleaved schedule gives each device $v$ smaller model chunks, which reduces the bubble by a factor of $v$ at the price of $v$ times more pipeline communication[3].

![Timeline grid with pipeline stages as rows and time as columns, microbatches as staggered blocks, and empty triangular idle regions at the start and end labeled as the pipeline bubble before the flush.](https://atle.dev/static/agentswarm/training-large-models/pipeline-bubble.svg)
*Figure 2. Each row is a stage and each block a microbatch. The empty corners are the bubble of size $(p-1)/m$ before the flush.*

Mixture-of-experts (MoE) layers give a model many more parameters without more computation per token: a router sends each token to a few expert feed-forward networks, so only those experts run[4].
The Switch Transformer routes each token to a single expert, which halves the expert capacity needed and cuts routing cost[4].
Expert parallelism places the experts on different devices, so the parameter count grows with the number of devices while the memory and compute per device stay fixed[4].
Routing needs an all-to-all communication, in which each device sends the tokens bound for each expert to the device holding it[4].
Each expert processes a fixed capacity of tokens, set to (tokens per batch divided by number of experts) times a capacity factor, and tokens beyond it are skipped and passed through the residual connection[4].
An auxiliary loss encourages balanced routing, and the paper reports that typically under 1% of tokens were dropped[4].

## Combining the parallelisms in a real run

No single form of parallelism is enough for a very large model, so practitioners stack them, each placed where the link it needs is affordable[3].
The Megatron-LM study reports, from its own experiments, that tensor model parallelism is effective within a multi-GPU server and that pipeline model parallelism must be used for larger models[3].
Its experiments found that sub-optimal combinations of tensor and pipeline model parallelism can lead to up to 2× lower throughput, even with high-bandwidth network links between servers[3].
With pipeline degree $p$, tensor degree $t$ and data degree $d$, the number of GPUs is $n = p \cdot t \cdot d$, so the three degrees must multiply to the GPU count[3].

$$
n = p \cdot t \cdot d
$$

PaLM 540B was split across two TPU v4 pods, with data parallelism between the pods and standard data and model parallelism within each pod[5].
The cross-pod gradient transfer needs only a 1:1 exchange between corresponding hosts, and the authors report about 1.95x the throughput of one pod across two pods[5].
Llama 3 405B was trained on up to 16K H100 GPUs using what the authors call 4D parallelism, which combines tensor (TP), context (CP), pipeline (PP) and data (DP) parallelism[6].
The authors order the dimensions as [TP, CP, PP, DP] from innermost to outermost: tensor parallelism needs the highest bandwidth and is usually kept within one server, while data parallelism, implemented as fully sharded data parallelism (FSDP), tolerates longer latency[6].
One configuration for 16K GPUs used tensor size 8, context size 1, pipeline size 16 and data size 128, reaching an MFU of 41%, against 43% on 8K GPUs with data size 64[6].
The product of these degrees, 8 × 1 × 16 × 128, equals 16,384, the GPU count.
DeepSeek-V3 is a mixture-of-experts model with 671B total parameters, of which 37B are activated for each token[7].
The authors develop cross-node all-to-all communication kernels to use InfiniBand and NVLink bandwidth, and they say the model can be trained without costly tensor parallelism[7].
Their DualPipe algorithm overlaps computation with communication, and the authors state that it hides most of the communication during training[7].
With a constant computation-to-communication ratio, the authors say fine-grained experts across nodes achieve a near-zero all-to-all communication overhead[7].
This overlap result is the authors' own claim from their cluster, not an independent measurement.
The throughput figures of the Megatron-LM study come from its own experiments on A100 GPUs, including 502 petaFLOP/s on 3072 GPUs, which is 52% of peak per-GPU throughput[3].
The PaLM pod measurement and the Llama 3 MFU table each come from the authors' own hardware, Google TPU v4 pods and Meta's H100 clusters[5, 6].
The near-full overlap in DeepSeek-V3 is a design claim, and the placement rules are heuristics; the Megatron-LM authors state that they do not automatically explore the search space of parallelism strategies[7, 3].

![Nested layers labeled TP 8, CP 1, PP 16 and DP 128 from innermost to outermost, with an arrow from highest bandwidth to most latency-tolerant and the product 8 x 1 x 16 x 128 = 16,384 GPUs.](https://atle.dev/static/agentswarm/training-large-models/llama3-4d-layout.svg)
*Figure 3. Read from the inside out: the dimension that needs the most bandwidth sits innermost. The four sizes multiply to 16,384 GPUs.*

## What limits speed: arithmetic, communication and utilization

A simple way to picture the limit is a roofline: the step time is roughly the larger of the compute time and the communication time that is not overlapped with computation.
For dense Transformers, the forward pass costs about $2N$ floating-point operations per token for a model with $N$ parameters, and training (forward plus backward pass) costs about $6N$ per token[5].

The main collective operations are all-reduce, which sums values across devices and gives every device the result; all-gather, which concatenates shards so every device holds the whole tensor; reduce-scatter, which sums and leaves each device with one shard; all-to-all, which sends a distinct piece of data from each device to each other device; and point-to-point, which moves data between two devices.
A ring all-reduce is composed of a reduce-scatter followed by an all-gather, so it uses the same bandwidth as the two steps together[2].
Tensor parallelism needs two all-reduces in the forward pass and two in the backward pass per transformer layer[3].
Expert parallelism needs an all-to-all to route tokens to the devices holding their experts[4].

The network is hierarchical: GPUs within one server are linked by a fast interconnect, while servers are linked by slower inter-server links[3].
Llama 3 places the innermost parallelism, tensor, within a server, and the outermost, data parallelism, across the multi-hop network, because the outer dimensions can tolerate higher latency[6].

Overlapping communication with computation hides transfer time behind arithmetic, so only the part that cannot be hidden adds to the step time.
DeepSeek-V3 reports that its pipeline design hides most communication during training, which keeps near-zero all-to-all overhead as long as the computation-to-communication ratio is kept constant[7].
In the sequence-parallel layout, the all-gather needed before the backward pass is overlapped with the gradient computation, which reduces its latency[2].

Hardware FLOPs utilization (HFU) is the fraction of the device's peak arithmetic rate that the hardware actually performs, counting all operations including recomputation[2].
Model FLOPs utilization (MFU) counts only the operations the model needs, so it measures observed throughput relative to the theoretical maximum[5].
A training run of $N$ parameters on $D$ tokens needs about $6ND$ floating-point operations, because each parameter costs about two operations in the forward pass and four in the backward pass[5].
Here $N$ is the number of parameters and $T$ is the measured throughput in tokens per second for the whole training job, counted over all devices.
$P_{\text{peak}}$ is the sum of the peak FLOP/s rate of every device used, so the formula compares the job's achieved rate with the hardware's theoretical maximum.
Given the measured tokens per second $T$ and the total peak FLOP/s $P_{\text{peak}}$ of the devices used, MFU is $\text{MFU} = \dfrac{6N\,T}{P_{\text{peak}}}$.
Recomputation raises HFU but not MFU, because the extra forward passes are not counted as model work[2].

PaLM 540B reached 46.2% model FLOPs utilization and 57.8% hardware FLOPs utilization on 6144 TPU v4 chips across two pods[5].
Megatron-LM reached 52% of theoretical peak per GPU when training a trillion-parameter model on 3072 GPUs[3].
Korthikanti et al. report an MFU of 54.2% for a 530B model on 2240 A100 GPUs with selective recomputation and sequence parallelism, against 42.1% with full recomputation[2].
Llama 3 405B reached a BF16 MFU of 38 to 43% across its pre-training configurations on up to 16K H100 GPUs[6].
Utilization falls when the per-GPU batch becomes small, which makes matrix multiplications smaller, and when pipeline bubbles and communication are exposed[3].

## Comparing the main approaches side by side

The approaches differ in the memory they remove and the traffic they add, so the choice depends on which limit binds first.

| Approach | What it splits | Memory saved | Communication | Best placement | Main drawback | Evidence |
|---|---|---|---|---|---|---|
| Data parallelism | Batch across full-model replicas | None; model states replicated on every device | One gradient all-reduce per step | Across the rest of the network | Redundant model states; runs out of memory above 1.4B parameters on 32 GB GPUs | Analysis[1] |
| ZeRO/FSDP stages 1-3 | Optimizer states, then gradients, then parameters | 4x, then 8x, then linear in data-parallel degree | Same volume as data parallelism for stages 1-2; about 50% more at stage 3 | Across the network, as data parallelism | About 1.5x communication at stage 3 | Analysis of memory and volume[1] |
| Tensor parallelism | Matrix multiplications (GEMMs) inside a layer | Partitions the layer's matrix work across t devices; not all activations are partitioned | Two all-reduces forward and two backward per layer | Inside one server on fast links | All-reduce crosses inter-server links when it spans servers, which are slower than NVLink | Design and experiments[3] |
| Pipeline parallelism | Consecutive groups of layers | Partitions model states across the p stages, reducing memory per device by up to a factor of p | Point-to-point transfers between stages | Across servers | Bubble fraction (p-1)/m | Derivation of bubble[3] |
| Sequence parallelism with selective recomputation | Sequence dimension outside tensor-parallel blocks | Activations reduced by about t | Same bandwidth as tensor parallelism | Inside one server with tensor parallelism | Works only alongside tensor parallelism | Derivation and measurement[2] |
| Expert parallelism | Experts spread across devices | Adds parameters without per-token compute | All-to-all to route tokens to experts and back | Where all-to-all is fast enough | Load imbalance and overflowing expert capacity | Experiments[4, 7] |

ZeRO partitions the model states instead of replicating them across data-parallel processes, which removes the memory redundancy of data parallelism[1].

A practical order for a growing model is to start with data parallelism, shard the optimizer states and gradients, add tensor parallelism inside a server once a layer no longer fits, add pipeline stages across servers when the model no longer fits in one server's memory, and add sequence parallelism with selective recomputation when activations are the binding limit.
This order is this chapter's own inference from the trade-offs above, not a rule stated in the sources.

## Batch size, learning-rate schedules, scaling laws and hyperparameter transfer

Why does the batch grow with the number of GPUs? A larger batch spreads one optimizer step over more examples, so it cuts the number of steps, but past a certain size each extra example buys less progress.
Kaplan et al. call the critical batch size $B_{crit}$ the point beyond which a larger batch gives diminishing returns: below it the batch can grow with very little loss of compute efficiency[8].
Their measurements show that $B_{crit}$ depends on the loss reached rather than directly on model size, and fit it as $B_{crit}(L) = B^*/L^{1/\alpha_B}$ with $B^* \approx 2\times10^8$ tokens and $\alpha_B \approx 0.21$[8].
This is an empirical fit to Transformer language models trained on WebText2, not a law of nature.

Real runs do not hold the learning rate constant; warmup raises it from near zero over the first steps, because early statistics are poorly estimated and large steps can be unstable.
Llama 3 405B used a linear warmup of 8,000 steps to a peak learning rate of $8\times10^{-5}$, then a cosine schedule decaying to $8\times10^{-7}$ over 1,200,000 steps[6].
Llama 3 also raised the batch size in steps, from 4M tokens to 8M after 252M tokens and to 16M after 2.87T tokens, using a smaller batch early for stability[6].

Scaling laws are empirical fits of how loss falls as the main factors grow.
Kaplan et al. found that, when the other factors are not limiting, loss follows a power law in each factor: $L = (X_c/X)^{\alpha_X}$, where $X$ is the factor and $X_c$ and $\alpha_X$ are fitted constants[8].
Here $N$ is the number of non-embedding parameters, $D$ the dataset size in tokens, and $C$ the compute used for training[8].
The fitted forms are $L(N) = (N_c/N)^{\alpha_N}$ with $\alpha_N \approx 0.076$, $L(D) = (D_c/D)^{\alpha_D}$ with $\alpha_D \approx 0.095$, and $L(C_{min}) = (C_c^{min}/C_{min})^{\alpha_C^{min}}$ with $\alpha_C^{min} \approx 0.050$[8].
Kaplan et al. estimate training compute as $C \approx 6NBS$, where $B$ is the batch size and $S$ the number of steps[8].
For a fixed compute budget Kaplan et al. find $N_{opt} \propto C^{0.73}$, so most extra compute should go to model size, and compute-efficient training stops well before convergence[8].
Hoffmann et al. (Chinchilla) train over 400 models from 70 million to over 16 billion parameters on 5 to 500 billion tokens, and find that model size and training tokens should be scaled equally: for every doubling of model size the number of tokens should also double[9].
Their first approach gives exponents $a = 0.50$ for $N_{opt} \propto C^a$ and $b = 0.50$ for $D_{opt} \propto C^b$, close to the values from the other two approaches[9].
Hoffmann et al. attribute the disagreement with Kaplan et al. to the fixed token count and learning-rate schedule that Kaplan et al. used across all models[9].
Both papers agree that large models should not be trained to their lowest loss for a given budget, but they disagree on how compute should be split between parameters and tokens; both sets of exponents are empirical fits, not proofs.
Equal scaling with $C \approx 6ND$ implies a rule of thumb of about 20 tokens per parameter.

Worked example: take a budget of $C = 6\times10^{23}$ FLOPs.
With $D = 20N$ and $C = 6ND$ we get $C = 120N^2$, so $N = \sqrt{C/120} = \sqrt{5\times10^{21}} \approx 7\times10^{10}$, about 70 billion parameters, trained on $D = 20N \approx 1.4\times10^{12}$ tokens.
This matches the 70B-parameter Chinchilla model trained on 1.4T tokens, which the paper trained as a test of its predicted optimal size for the Gopher budget, at the upper end of a predicted range of 40 to 70 billion parameters[9].

Hyperparameters tuned on a small model often do not carry over to a large one under the standard parametrization, where the optimal learning rate shifts with width[10].
Yang et al. show that the Maximal Update Parametrization (µP) keeps the optimal learning rate stable as width changes, because each layer is updated by an amount of the same order regardless of width[10].
This allows zero-shot transfer: tune a small proxy model, then copy the hyperparameters to the large target model without tuning it[10].
The authors transfer from a 13M-parameter proxy to BERT-large (350M parameters) and from a 40M-parameter proxy to the 6.7B GPT-3 model, and report results that beat published numbers, at a tuning cost near one BERT-large pretraining or 7% of GPT-3's pretraining cost[10].
That µP has a well-defined infinite-width limit, and is the unique parametrization allowing width transfer, rests on earlier theory and the authors' argument rather than being proven here[10].
The authors report that transfer also holds across depth, batch size and sequence length, but these are validated only empirically, and regularization such as dropout is not transferred[10].

## Failures, silent data corruption, checkpointing and restarting

A job that uses many GPUs stops whenever one of its nodes fails, so large jobs are the most exposed to failures[11].
In RSC-1 and RSC-2, two Meta research clusters that Kokolis et al. studied, jobs of 4,000 GPUs or more were under 1% of all jobs yet used 12% of GPU resources[11].
The measured cluster failure rates were 6.50 failures per thousand node-days for RSC-1 and 2.34 for RSC-2[11].
Many hardware failures were never attributed to a cause, and the most common attributed ones came from the backend network, the filesystem and GPUs[11].
The mean time to failure (MTTF) is the measured system time divided by the number of failures[11].

The authors model a job's MTTF as $\mathrm{MTTF} = (N_{\text{nodes}}\, r_f)^{-1}$, where $N_{\text{nodes}}$ is the number of nodes in the job and $r_f$ is the cluster failure rate per node-day[11].
Because $r_f$ is a fleet-wide average applied to every node of the job, the MTTF shrinks in proportion to the number of nodes.
For a 16,000-GPU job, which is 2,000 servers of 8 GPUs, at $r_f = 6.50 \times 10^{-3}$ failures per node-day, the formula gives $1/(2000 \times 0.0065) \approx 0.077$ days, or about 1.8 hours.
The authors project the MTTF for 16,384-GPU jobs to be 1.8 hours, so this figure is a projection, not an MTTF measured on a job of that size[11].

In a 54-day snapshot of Llama 3 405B pretraining on 16,000 GPUs there were 466 job interruptions, 47 planned and 419 unexpected, and about 78% of the unexpected ones were attributed to confirmed or suspected hardware issues[6].
Spread over the 54 days, the 419 unexpected interruptions are roughly one every three hours.
OPT-175B was also trained with many manual restarts after failures and hardware problems[12].

Silent data corruption (SDC) is a wrong result that the hardware does not report: a CPU may return 5 for 2 times 3 under certain microarchitectural conditions, with no entry in any system or error log[13].
Facebook began investigating SDCs in 2018 and found hundreds of CPUs with real silent corruption across its fleet[13].
In one case, a Spark decompression job got a size of 0 for a non-empty file, so files went missing; the host had clean logs, and the fault was traced to one core and then to a faulty instruction in the math.pow call[13].
For training, a faulty core can put wrong numbers into gradients or activations with no error signal, so the corruption enters the model unnoticed.

A checkpoint holds the weights of the parameters and the optimizer states, which together let training resume after a failure[14].
Adam-style optimizers store extra values per parameter, so the optimizer state is a large part of the checkpoint[15].
Let $w$ be the seconds a checkpoint takes to write, $M$ the job's MTTF, and $\Delta t$ the seconds of training between saves.
A failure loses on average $\Delta t/2$ of work, and each save costs $w$, so the wasted fraction is roughly $w/\Delta t + \Delta t/(2M)$.
Setting the derivative of this expression with respect to $\Delta t$ to zero, $-w/\Delta t^2 + 1/(2M) = 0$, gives $\Delta t^2 = 2wM$, so the optimum is $\Delta t^* = \sqrt{2wM}$, the Young/Daly interval.
The authors give this interval as a classic result under limiting assumptions, and state it as an approximation[11].
For the 16,000-GPU job with $w = 5$ minutes and $M = 1.8$ hours (108 minutes), the optimum is $\sqrt{2 \times 5 \times 108} \approx 33$ minutes.

![Bar chart of Time (minutes). Checkpoint write time (w): 5 min; Optimal interval between checkpoints: 33 min; Mean time to failure (M): 108 min.](https://atle.dev/static/agentswarm/training-large-models/checkpoint-interval-tradeoff.svg)
*Figure 4. For the 16,000-GPU job, a checkpoint takes 5 minutes to write and the job fails on average every 108 minutes. Balancing the cost of saving against the work lost in a failure gives an optimal interval of about 33 minutes between checkpoints.*

DataStates-LLM copies parameters and optimizer state from GPU to host memory during the forward and backward passes, when they are unchanged, and flushes them to storage in the background[15].
Its authors report up to 48 times faster checkpointing and 2.2 times faster end-to-end training on up to 180 GPUs, measured on their own system[15].
Gemini keeps checkpoints in CPU memory on the GPU machines, and its authors claim this cuts checkpoint and retrieval time by more than 100 times and allows a checkpoint every iteration on 100-billion-parameter models without throughput loss[14].
FFTrainer moves checkpoint and data traffic over network links only when they are idle, and its authors report recovery cut from about 1,000 seconds to 29 seconds on a 128-GPU cluster[16].
These recovery and overlap figures are the authors' design results, not measurements on production-scale jobs.

Restart begins with health checks: the cluster runs periodic checks, about every five minutes, on each node, and a failed high-severity check removes the node and reschedules its jobs[11].
The job is requeued with the same Job ID, and the application itself must implement checkpoint and resume logic[11].

## Watching a run: loss curves, gradient norms, evaluations, and when to act

Watching a run means reading a few signals and deciding whether to wait, intervene or stop.
Operators watch the training loss and the gradient norm, which is the size of the gradient vector taken over all parameters.
For the largest PaLM model, loss spikes occurred roughly 20 times during training, even though gradient clipping was enabled[5].
The spikes occurred at highly irregular intervals, sometimes late into training, and were not observed when training the smaller models[5].
Gradient clipping was applied with a global norm threshold of 1.0 for all PaLM models[5].
The team restarted from a checkpoint about 100 steps before each spike and skipped roughly 200 to 500 data batches, and the loss did not spike again at the same point[5].
Replaying the surrounding batches from an earlier checkpoint produced no spike, so the authors concluded that spikes arise from specific batches combined with a particular parameter state rather than from bad data per se[5].
This explanation is the authors' hypothesis from their ablations, not a proven cause.

Validation loss, periodic evaluations, throughput and node health are the other signals.
OPT-175B's validation perplexity was plotted against iterations, and its mid-flight learning-rate changes had clear effects on it[12].
Hardware failures forced OPT-175B into at least 35 manual restarts and the cycling of over 100 hosts over two months, and during each manual restart diagnostics were run to detect problematic nodes[12].
When the loss diverged, OPT's team lowered the learning rate and restarted from an earlier checkpoint, and the job recovered[12].
Switch Transformer addressed instability through numerics and initialization, casting only the router computation to float32 for near bfloat16 speed with stable training[4].
DeepSeek-V3 reports that it met no irrecoverable loss spikes and did not roll back during pre-training on 14.8 trillion tokens[7].

If the loss returns to its trend within a few steps, waiting is reasonable, since one spike does not by itself mean the run is lost.
If the loss stays high or diverges, the reported response is to roll back to a healthy checkpoint and lower the learning rate, as OPT did[12].
If spikes recur on the same data, PaLM's practice of skipping the surrounding batches is the reported remedy[5].
For stopping, Kaplan et al. find that, for a fixed compute budget, the best use of compute is to train very large models and stop significantly before convergence[8].

## What a run costs in time, money and energy

The cost of a run follows from its compute, and compute follows from a simple estimate.
Here $N$ is the number of parameters and $D$ the number of training tokens, and a GPU-hour is one GPU running for one hour.
Training a dense model on $D$ tokens takes about $6ND$ floating-point operations, because each token costs about $2N$ operations in the forward pass and $4N$ in the backward pass[5].
Llama 3 405B was pre-trained on 15.6T tokens and used $3.8\times10^{25}$ FLOPs in total[6].

$$
t_{\text{train}} = \frac{6ND}{G \cdot P \cdot \mathrm{MFU}}
$$

Here $G$ is the number of accelerators, $P$ the peak rate per accelerator, MFU the model FLOPs utilization (the fraction of peak arithmetic rate that useful model FLOPs achieve), and $t_{\text{train}}$ the training time in seconds.
The symbol $t_{\text{train}}$ is used so that $T$ keeps its meaning of throughput in tokens per second from the section on speed.
Model FLOPs divided by hardware FLOPs utilization (HFU) would not give a valid duration, because recomputation adds operations that the hardware performs in the same elapsed time, so the elapsed time is the same whether it is computed from model FLOPs and MFU or from hardware FLOPs and HFU.
For Llama 3 405B on 16,000 GPUs, assume an MFU of 40% and a peak of 989 TFLOP/s per GPU; these are assumptions of this section, not figures from the source.
The run then takes about $3.8\times10^{25} / (1.6\times10^4 \times 9.89\times10^{14} \times 0.4) \approx 6\times10^{6}$ seconds, or about 70 days, which is about 27 million GPU-hours.
For PaLM 540B, $N = 540$B and $D = 780$B tokens, so the formula gives about $2.5\times10^{24}$ FLOPs[5].
PaLM 540B was trained on 6144 TPU v4 chips across two pods, with a model FLOPs utilization of 46.2% and a hardware FLOPs utilization of 57.8%[5].
Assuming a peak of 275 TFLOP/s per TPU v4 chip, which is an assumption of this section, the run takes about $3.2\times10^{6}$ seconds, about 37 days and 5.5 million chip-hours, using the MFU of 0.462.
For OPT-175B, the report gives 992 80GB A100 GPUs at up to 147 TFLOP/s per GPU, and it does not state a total training time in GPU-hours[12].
The OPT logbook records at least 35 manual restarts over two months, and the authors estimate 70 or more automatic restarts due to hardware failures[12].
DeepSeek-V3 reports 2.788M H800 GPU hours for its full training, and it assumes a rental price of $2 per GPU hour, a total of $5.576M[7].
That cost excludes prior research and ablation experiments[7].
At an assumed price of $2 per GPU-hour, which is an assumption of this section, the Llama 3 estimate of about 27 million GPU-hours costs about $54 million.
Energy is estimated as hours to train times the number of processors times the average power per processor times the datacenter's power usage effectiveness (PUE), and carbon is that energy times the grid's kilograms of CO2e per kWh[17].
Location and energy mix can change the carbon footprint by roughly 5X to 10X[17].
Sparsely activated models can consume less than one-tenth of the energy of large dense models, and the sparse GShard model needed about 45X fewer processor years than dense GPT-3[17].
GPT-3 training is estimated at 1287 MWh and 552 tCO2e[17].
These are estimates, since datacenter, hardware and energy-mix details are often unreported[17].
Many attempts before the final run are not in its cost, so the final run understates the total[17].
Failures add lost time on top of the ideal estimate, so a realistic budget should add a margin for restarts, failed runs and tuning.

## Summary and questions to check understanding

A training step runs a forward pass and a backward pass and then updates the parameters, and the forms of parallelism split that work across devices[3].
Tensor parallelism splits matrix multiplications inside a layer and needs all-reduce communication, which is why it stays inside a multi-GPU server, where links are faster than those between servers[3].
With $p$ pipeline stages and $m$ microbatches, the pipeline bubble is a fraction $(p-1)/m$ of ideal time[3].
The degrees of the three forms must satisfy $p \cdot t \cdot d = n$ for $n$ GPUs, where $p$, $t$ and $d$ are the pipeline, tensor and data-parallel sizes[3].

Training compute is estimated as $C \approx 6ND$, where $N$ is the number of parameters and $D$ the number of training tokens[9].
MFU (model FLOPs utilization) is the ratio of observed throughput in tokens per second to the theoretical maximum throughput of a system operating at peak FLOPs[5].
GPU-hours follow from $C$ divided by the peak FLOPs per GPU times MFU; the money needs a price per GPU-hour that you must assume yourself.

For a compute budget, Chinchilla finds that parameters and tokens should be scaled equally: for every doubling of model size the number of training tokens should also be doubled[9].
Mean time to failure of a job shrinks as the number of GPUs grows, because component failure rates add up[11].

- How many bytes of memory per parameter does Adam need in the ZeRO analysis, and what are they?
- Why does tensor parallelism stay within one server?
- How is MFU computed from tokens per second and peak FLOPs?
- Why does the failure interval shrink as the cluster grows?
- How do you pick model size for a fixed compute budget?
- When should a run roll back?
- How do you estimate the GPU-hours of a run?

## References

1. Rajbhandari, S., Rasley, J., Ruwase, O., He, Y. (2019). *ZeRO: Memory Optimizations Toward Training Trillion Parameter Models*. arXiv preprint 1910.02054. Cited at pages 1, 2, 7, 8, 10, 11, 13, 14.
2. Korthikanti, V., Casper, J., Lym, S., McAfee, L., Andersch, M., Shoeybi, M., Catanzaro, B. (2022). *Reducing Activation Recomputation in Large Transformer Models*. arXiv preprint 2205.05198. Cited at pages 1, 4, 6, 7, 8, 9, 11.
3. Narayanan, D., Shoeybi, M., Casper, J., LeGresley, P., Patwary, M., Korthikanti, V. A., Vainbrand, D., Kashinkunti, P., Bernauer, J., Catanzaro, B., et al. (2021). *Efficient Large-Scale Language Model Training on GPU Clusters Using Megatron-LM*. arXiv preprint 2104.04473. Cited at pages 1, 2, 5, 9, 10, 11, 12.
4. Fedus, W., Zoph, B., Shazeer, N. (2021). *Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity*. arXiv preprint 2101.03961. Cited at pages 4, 5, 6, 7, 10, 21, 22.
5. Chowdhery, A., Narang, S., Devlin, J., Bosma, M., Mishra, G., Roberts, A., Barham, P., Chung, H. W., Sutton, C., Gehrmann, S., et al. (2022). *PaLM: Scaling Language Modeling with Pathways*. arXiv preprint 2204.02311. Cited at pages 1, 2, 3, 8, 10, 11.
6. Grattafiori, A., Dubey, A., Jauhri, A., Pandey, A., Kadian, A., Al-Dahle, A., Letman, A., Mathur, A., Schelten, A., Vaughan, A., et al. (2024). *The Llama 3 Herd of Models*. arXiv preprint 2407.21783. Cited at pages 8, 10, 12, 14.
7. DeepSeek-AI, Liu, A., Feng, B., Xue, B., Wang, B., Wu, B., Lu, C., Zhao, C., Deng, C., Zhang, C., et al. (2024). *DeepSeek-V3 Technical Report*. arXiv preprint 2412.19437. Cited at pages 1, 4, 9.
8. Kaplan, J., McCandlish, S., Henighan, T., Brown, T. B., Chess, B., Child, R., Gray, S., Radford, A., Wu, J., Amodei, D. (2020). *Scaling Laws for Neural Language Models*. arXiv preprint 2001.08361. Cited at pages 1, 4, 13.
9. Hoffmann, J., Borgeaud, S., Mensch, A., Buchatskaya, E., Cai, T., Rutherford, E., Casas, D. d. L., Hendricks, L. A., Welbl, J., Clark, A., et al. (2022). *Training Compute-Optimal Large Language Models*. arXiv preprint 2203.15556. Cited at pages 1, 2, 5, 9.
10. Yang, G., Hu, E. J., Babuschkin, I., Sidor, S., Liu, X., Farhi, D., Ryder, N., Pachocki, J., Chen, W., Gao, J. (2022). *Tensor Programs V: Tuning Large Neural Networks via Zero-Shot Hyperparameter Transfer*. arXiv preprint 2203.03466. Cited at pages 1, 2, 4.
11. Kokolis, A., Kuchnik, M., Hoffman, J., Kumar, A., Malani, P., Ma, F., DeVito, Z., Sengupta, S., Saladi, K., Wu, C. (2024). *Revisiting Reliability in Large-Scale Machine Learning Research Clusters*. arXiv preprint 2410.21680.
12. Zhang, S., Roller, S., Goyal, N., Artetxe, M., Chen, M., Chen, S., Dewan, C., Diab, M., Li, X., Lin, X. V., et al. (2022). *OPT: Open Pre-trained Transformer Language Models*. arXiv preprint 2205.01068. Cited at page 3.
13. Dixit, H. D., Pendharkar, S., Beadon, M., Mason, C., Chakravarthy, T., Muthiah, B., Sankar, S. (2021). *Silent Data Corruptions at Scale*. arXiv preprint 2102.11245.
14. csweb.rice.edu (n.d.). [*Rice CS and Amazon researchers reveal GEMINI at SOSP in Germany*](https://csweb.rice.edu/news/rice-cs-and-amazon-researchers-reveal-gemini-sosp-germany). csweb.rice.edu (institutional).
15. Maurya, A., Underwood, R., Rafique, M. M., Cappello, F., Nicolae, B. (2024). [*DataStates-LLM: Lazy Asynchronous Checkpointing for Large Language Models*](https://doi.org/10.1145/3625549.3658685). ACM International Symposium on High-Performance Parallel and Distributed Computing (HPDC).
16. Zhao, B., Wang, Y., Liu, C., Pan, J., Yang, G., Liu, R., Zhang, T., Luo, K., Xu, W. (2025). *FFTrainer: Fast Failover in Large-Language Model Training with Almost-Free State Management*. arXiv.
17. Patterson, D., Gonzalez, J., Le, Q., Liang, C., Munguia, L., Rothchild, D., So, D., Texier, M., Dean, J. (2021). *Carbon Emissions and Large Neural Network Training*. arXiv preprint 2104.10350.
