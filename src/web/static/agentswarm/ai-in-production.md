# Running Language-Model Applications in Production: A Tutorial on Large Language Model Operations

## What changes when a language-model application goes to production

A model call is a third-party dependency whose latency and cost vary[1].
A customer asks an agent to refund one order and it refunds another, yet every HTTP call returns 200 and latency looks normal[1].
Uptime and latency show that the system responded, not whether it behaved correctly[1].
The tutorial refers to a request path with the client, a gateway or router, a cache, the model provider, and the tools the agent calls.
The source separates the traffic paths: inbound requests from client to agent, outbound model calls to a provider, optionally through a gateway, and tool calls to MCP servers or APIs[1].
Cost is counted in tokens, not requests, because output tokens cost roughly 3x to 5x input tokens[2].
Cost per request is the input tokens times the input price plus the output tokens times the output price[2].
One example bill tripled while traffic grew 22%, because prompts grew far faster than requests[2].
Releases also lack unit tests that give a clear pass or fail, so regressions surface late and diffusely[3].
The source argues that non-determinism is irreducible, arising from GPU floating-point non-associativity and batch-size variance even with identical inputs[3].
The source's 'up to 15%' run-to-run accuracy variation is presented as a measured result, but this tutorial treats it as a practitioner claim with no measured study shown here[3].
The rest of the tutorial answers seven questions: how to trace calls, monitor quality, set budgets, cache, route and fall back, handle retries, and release changes safely.

## Tracing and observability of model calls and agent steps

Uptime and latency show that a system responded, but not whether an agent chose the right order, called the right tool or carried the right context into its next step[1].
Agent observability therefore records the observable steps of a run: model requests, tool calls, state changes and decision metadata[1].

A trace is the record of one agent run, made of spans that share a trace context[1].
A span is one timed operation, and every span except the root references a parent, so the parent-child nesting turns a flat log into an execution path[1].
In the refund example, a root invoke_agent span holds a plan span with its LLM call, an execute_tool lookup_order span, a nested invoke_agent refunds-agent span with an execute_tool issue_refund span, and a final chat span that writes the reply[1].
Crossing process boundaries requires trace context propagation in headers; without it, the traces stay disconnected and must be correlated by ID afterwards[1].

![Tree diagram with a root invoke\_agent span. Its children are plan with an LLM call, execute\_tool lookup\_order, a nested invoke\_agent refunds-agent containing execute\_tool issue\_refund, and a final chat span.](https://atle.dev/static/agentswarm/ai-in-production/refund-trace-span-tree.svg)
*Figure 1. One refund run as a trace: each box is a span, and nesting shows which operation called which.*

For each LLM call, the source's explicit guidance covers the LLM span's input and output messages, which show what the model received and returned[1].
The source tracks the duration of each LLM, tool and memory span, and it places cost at the gateway layer rather than on the agent span[1].
It does not prescribe per-call model version or per-call cost capture.
For each tool call, capture the tool name, a call ID, the outcome and, where policy allows, the arguments, and record each retry as its own span[1].
Full content makes an incident explainable but is sensitive, since arguments and results often contain customer data and some SDKs capture content by default[1].
Metadata-only traces are safer but cannot show what the model received, which is often what an incident turns on.

A gateway between the application and the model providers emits its own spans, so each request and each attempt can be seen[4].
In LangSmith's gateway, a gateway.request span has gateway.attempt #N spans for its tries, and gateway metadata records selected_model and fallback_trigger, so a fallback can be investigated[4].
Traces feed evaluation: offline evaluation runs a fixed task set before release, online evaluation scores production traces, and a production trace that fails an evaluator becomes a new offline case[1].

To start without rebuilding the stack, switch on the tracing your agent framework already emits, add manual spans for custom tools and state changes, and export over OpenTelemetry so the backend stays separate from the framework[1].
Propagate one shared trace ID through the gateway, retrieval and model server, and use consistent event names so dashboards stay comparable across releases[5].
The OpenTelemetry GenAI conventions are still in Development status, so pin instrumentation library versions so that attribute names do not shift[1].

The tooling falls into three kinds: automatic instrumentation from agent frameworks, manual instrumentation to fill the gaps, and OpenTelemetry as the fallback that emits OTLP directly[1].
The sources give no measured evidence that one tracing tool detects more incidents than another.

## Cost and latency budgets: what to measure and how to budget

A model call is billed by tokens, and each request has two token counts that are priced differently[2].
Cost per request is input tokens times the input price, plus output tokens times the output price: $\text{cost} = \frac{n_{in}}{10^6} p_{in} + \frac{n_{out}}{10^6} p_{out}$, where $n_{in}$ and $n_{out}$ are the input and output token counts and $p_{in}$ and $p_{out}$ are the prices per million tokens[2].
The monthly bill is this cost times the number of requests, so no single request looks expensive while the multiplication is large[2].

Consider a team whose monthly bill rose from $40K to $130K while request volume grew 22%[2].
Dividing the bill ratio by the request ratio gives $3.25 / 1.22 \approx 2.7$, so cost per request rose about 2.7 times, a figure this arithmetic derives from the source's numbers rather than one the source states.
The source's investigation found that tokens grew 280% while traffic grew 22%, because three features each roughly tripled the prompt size[2].
Output tokens cost roughly 3x to 5x input tokens across major providers, which the source attributes to hardware: prefill is parallel and compute-bound, while decode is sequential and memory-bandwidth-bound[2].
That explanation is the source's practitioner reasoning, not a measured result.

Time to first token (TTFT) is the delay between sending a request and receiving its first token, and it bundles queuing, prefill and network transit[5].
Inter-token latency (ITL) is the gap between successive generated tokens, and throughput is usually tracked as tokens per second[5].
End-to-end (e2e) latency is TTFT plus generation time[5].
A percentile is the value below which a given fraction of requests fall: p50 is the median, p95 is the value that 5% of requests exceed, and p99 is the value that 1% exceed.
Tail latency matters more than the mean because a few slow requests can breach an objective while the average looks fine[5].

A latency budget divides the end-to-end target into hops, so that a spike in any one hop is visible[5].
The source lists the hops as client render, network, gateway, retrieval, queueing, prefill, decode and post-processing, and warns that tail behavior compounds across hops rather than adding neatly[5].
The source recommends starting from a target end-to-end p99, subtracting network, retrieval and gateway overhead, and carving the rest into prefill and decode with explicit headroom[5].
Retries and fallbacks need their own budget line, because a request that times out and retries consumes two hops' worth of latency while counting as one logical request[5].

The source orders the levers by return on effort: prompt caching first, output token control second, context pruning third, batching for self-hosted models fourth, and model routing last[2].
In the source's examples, caching a static prefix at 10% of the input price saved 13% on a thin prefix and 75% on a heavy one[2].
Streaming reduces perceived latency even when total generation time is unchanged, but the MLflow source gives no measured figure for it[5].

Provider prices differ widely: the FrugalGPT authors report that fees can differ by up to two orders of magnitude[6].
For 10M input tokens, GPT-J hosted by Textsynth cost $0.2 while OpenAI's GPT-4 cost $30[6].
This heterogeneity motivates the cascade that FrugalGPT proposes, covered in the section on routing.

## Monitoring quality online and detecting drift

A model's behaviour can change without any change on your side, and the usual dashboards will not show it[7].
Future AGI, a vendor, describes a groundedness score that fell from 89% to 81% in a day while the prompt, model id and corpus were unchanged and latency and error rate stayed normal[7].
This is practitioner guidance, and the source gives no measured rates of how often such drift occurs[7].

Prompt drift is the unintended effect of your own prompt changes, such as a tweak that improves groundedness but raises the refusal rate[7].
Model drift is a provider-side weight update behind a model id that does not change[7].
Eval-score drift is a fall in the rolling mean of rubric scores attached to live traces, whatever the cause[7].

Input drift shows up as new or shifting clusters of embedded prompts, and output drift as shifts in length quantiles or format pass rate[7].
Cost drift appears as rising token usage per route and prompt version[7].
For model drift, the source's detection pattern is a canary replay: a versioned set of 50 to 200 prompts, replayed daily against the same model id and compared with a day-one baseline[7].
Record the model name and version on each span, because an alias can hide which version answered; this is a practitioner recommendation, not a measured result.

Scoring every production output by hand is impossible, so an LLM-as-a-judge can score a sample of traffic[8].
A judge is a strong model that grades an output and returns a score with an explanation[8].
In the MT-bench experiment, GPT-4 judges reached agreement above 80% with human preferences, the same level as human-human agreement; this is an experimental result on a small controlled set and crowdsourced votes[8].
Known judge biases are position, verbosity, self-enhancement and limited reasoning, which the authors measured and proposed to mitigate[8].
Position bias means the judge favours an answer because of where it appears, and only GPT-4 gave consistent results in more than 60% of cases[8].
To mitigate position bias, call the judge twice with the answers swapped and count a win only when both orders agree[8].
Supplying the judge's own reference answer cut failure on math questions from 70% to 15%[8].
Calibrating the judge against human labels is a sensible step, but the sources give no production calibration procedure[8].

Length and refusal rate are cheap signals, and user feedback is a signal that users give.
The source suggests sampling 5 to 20% of traffic for judge scores, with 100% of errors and high-cost traces[7].
A one-hour window catches sharp regressions and a 24-hour window catches gradual drift[7].
The suggested thresholds of a 2 to 5% drop to investigate and 5% or more to page are vendor opinion, and the sources give no false-alarm rates for them[7].

## Caching: exact, semantic and prompt caching

Three kinds of cache address the cost and latency of model calls, and each fails in its own way.
An exact cache returns a stored answer only when a new request matches a stored request exactly.
It is safe, because a hit answers the same question, but users rarely repeat a request exactly, so its hit rate is low.
A semantic cache, as in GPTCache, embeds each query, searches a vector store for a near neighbour, judges similarity, and stores new answers[9].
A hit requires similarity above a threshold, which the authors set to 0.7 on their own data[9].
Semantically opposite queries can score high similarity, so a near match can return a wrong answer, which the authors call unacceptable in production[9].
The authors also report that even the best hit rates did not exceed 90% with current embedding models[9].

Prefix caching works at the provider: when a long prompt prefix repeats, the provider reuses its computation and charges cached input tokens at a steep discount[2].
The answer is computed from the same tokens, so prefix caching saves cost and latency but never changes the answer.
It matches only an exact prefix, so stable content such as the system prompt and tool definitions must come first, since a changing token near the front defeats it[2].

Scoping matters most for semantic caches, because a cache shared across users can return one user's stored answer to another.
The GPTCache paper suggests sharing a cache only among user groups with the same profile, where user profiling and classification can be done[9].
The sources give no further rule for privacy, tenant isolation or data deletion in a shared cache.

The expected cost of a request is an average over hits and misses, weighted by each outcome's share of traffic.
With hit rate $h$, hit cost $c_h$ and miss cost $c_m$, the expected cost per request is:

$$
\bar{c} = h\,c_h + (1-h)\,c_m
$$

Here $\bar{c}$ is the expected cost per request, $h$ the hit rate, and $c_h$ and $c_m$ the cost of a hit and of a miss.
The miss cost comes from the source's example: 6,700 input tokens at $3 per million and 400 output tokens at $15 per million give $0.0261 per request[2].
If a semantic hit costs no model call, then $c_h = 0$, and a hit rate of $h = 0.3$ gives $0.7 \times 0.026 = 0.0182$ dollars per request, a 30% reduction.

The GPTCache authors report a hit time of about 0.3 seconds against about 3 seconds for a model call, in their own setup only[9].
A cache must also be invalidated when the prompt or model changes, because a stored answer produced under an old prompt or model no longer describes what the system would now return.
The sources give no rule for invalidation on a prompt or model change.

GPTCache claims that it cuts cost and speeds responses, and its conclusion lists less costs and faster response times as benefits[9].
The paper supports the speed claim only with a small experiment: a hit-latency comparison of 0.20 s and 0.17 s, and 876 hits and 124 misses in its first test[9].
The paper measures no cost saving directly, so the cost claim rests on reasoning rather than measurement.
The sources give no measured end-to-end savings for a real application and no hit rate from production traffic.

## Routing between models and falling back when a provider fails

An LLM router decides which model handles each request, while an AI gateway is infrastructure in front of providers that handles one API, authentication, logging, caching, rate limiting and retries[10].
Routing is distinct from load balancing, which spreads identical requests across endpoints serving one model, and from fallback, which is a backup used only when the first choice fails[10].

- Static rules assign a model to each step in configuration, so a role can move to a cheaper model without a deploy (practitioner practice)[10].
- Classifier-based routing uses a small, fast model that returns a label, so the expensive model runs only when the category needs it (practitioner practice)[10].
- Weighted load balancing splits traffic across providers; OpenRouter weights providers by the inverse square of their price by default, a documented vendor default[10].
- Cascades try cheap models first and escalate, as in FrugalGPT[6].

In a FrugalGPT cascade, a query goes to the cheapest model first, a learned scoring function returns a reliability score in $[0,1]$, and the answer is accepted if the score exceeds a threshold $\tau_i$ for stage $i$; otherwise the next model is queried[6].
Let $c_i$ be the cost of stage $i$, $a_i$ the probability that stage $i$ answers and is accepted, and $p_i$ the probability that a query reaches stage $i$, with $p_1 = 1$.
The source states the cascade's average cost as a budget constraint on the expected sum of stage costs, $\mathbb{E}[\sum_i \text{cost}_i] \leq b$, and the reaching-probability form below is our derivation from that expectation[6].

![Flow diagram: a query goes to model 1, then a scoring function, then a threshold check. Passing leads to accepting the answer; failing leads to model 2, then the same check, then model 3.](https://atle.dev/static/agentswarm/ai-in-production/frugalgpt-cascade-flow.svg)
*Figure 2. Each stage answers only if its score clears $\tau_i$; otherwise the query moves on, so stage $i$ is reached with probability $p_i$.*

$$
\mathbb{E}[\text{cost}] = \sum_{i=1}^{m} p_i\, c_i, \qquad p_{i+1} = p_i\,(1 - a_i)
$$

Here $m$ is the cascade length, which the paper's experiments fixed at 3[6].
FrugalGPT matched the best individual LLM with up to 98% cost reduction, or improved accuracy by about 4% at the same cost; this is an experimental result[6].
The cascade was evaluated on finance, law and passage-reading datasets, and the cited pages do not show behaviour under drift[6].

A fallback chain retries a failed request against backup models, and backups should come from a different vendor than the primary (practitioner practice)[10].
Timeouts, 429 rate limits and 5xx server errors are the transient errors that should trigger a fallback[10, 4].
Client errors such as 400 should not trigger a fallback, because the same request fails the same way on the next model[10].
A model that keeps returning 429 can be placed in cooldown and skipped for a period, and an alias lets the application name a route rather than a model[4].
Each attempt should be recorded in the trace with its outcome and the trigger for any fallback, and each fallback must carry the same data rules as the first attempt[4, 10].

Routing is not worth building at low volume, without an evaluation set, or when every request is equally hard, because then there is no easy traffic to move away from the expensive model (practitioner judgement)[10].
An evaluation set is needed to judge the cheaper route, because without tests on your own cases routing becomes a quality gamble[10].
The practitioner's cost figures come from one project and are not a general measurement[10].

## Rate limits, retries, backoff and timeouts

Every remote call needs an explicit timeout, because a default can be long or missing altogether[11].
In boto3 the connect and read timeouts both default to 60 seconds, and the AWS SDK for Java 2.x has no default for the total API call[11].
A slow call holds memory, threads, connections and ephemeral ports while it waits, so a slow dependency can exhaust a caller's threads before it returns any error[11].
Generations are long and variable, so a connect timeout, a time-to-first-token (TTFT) timeout and a total deadline each bound a different failure.

Rate limits appear as HTTP 429 responses, and the gateway documentation lists 429 among the errors that trigger a fallback to a backup model[4].
Throttling and 5xx errors can be retried, while validation and access-denied errors cannot succeed on a second attempt[11].

Retries multiply load: if each of $n$ clients makes one attempt and then up to $r$ immediate retries, the service can receive up to $n(r+1)$ requests, so load grows by up to $r+1$ times.
Layers multiply this further: a call stack five services deep with three attempts per layer sends $3^5 = 243$ times the original load to a failing database[11].

$$
\mathrm{delay}(k) = \min\left(\mathrm{cap},\ \mathrm{base} \times 2^{k}\right)
$$

Space retries with capped exponential backoff, where $k$ is the attempt number, $\mathrm{base}$ is the first delay and $\mathrm{cap}$ is the longest delay allowed[11].
With full jitter, the actual wait is drawn uniformly from 0 to $\mathrm{delay}(k)$, so clients that failed together do not retry together[11].
The AWS simulations cited by the source report that backoff without jitter does more total work and takes longer to finish than either jittered approach[11].

Retry at one layer only, usually the one closest to the failing dependency, and let every other layer fail fast[11].
Each fallback attempt is recorded as a numbered attempt span within the request trace[4].

Suppose the end-to-end p99 target is 6 seconds, the TTFT timeout is 2 seconds and the total deadline is 6 seconds.
If the first attempt stalls at the 2-second timeout, a retry after a random wait of up to 1 second starts at about 3 seconds, and a second attempt could finish near 6 seconds, which leaves no room for a fallback.
So the remaining deadline, not the attempt count, should decide whether a fallback runs.
The source is an AWS practitioner guide on SDK retries, not an LLM-specific measurement, so the example's numbers are arithmetic and the recommended values are practitioner advice[11].

![Timeline from 0 to 6 seconds showing a first attempt ending at the 2-second timeout, a wait of up to 1 second, a second attempt from about 3 to 6 seconds, and the 6-second deadline with no room left for a fallback.](https://atle.dev/static/agentswarm/ai-in-production/retry-deadline-timeline.svg)
*Figure 3. The first attempt stalls until the 2-second timeout, the jittered wait pushes the retry to about 3 seconds, and the second attempt runs up to the 6-second deadline.*

## Releasing a prompt or model change safely

Releasing a prompt or model change is hard for reasons ordinary software releases do not share[3].
An LLM rollout has no unit tests that pin down the right answer, its failures are diffuse, and its signals arrive late[3].
Output is also non-deterministic, and cost is a variable: the source says a model that is 20% better can be 3x more expensive per call[3].

The first gate is offline evaluation on a fixed set, scored by a judge model or by human labels[3].
On MT-bench, strong judges such as GPT-4 reached over 80% agreement with human preferences, an experimental result that supports using a judge[8].
That agreement does not show that a candidate is safe to release.

Shadow traffic duplicates production requests to the candidate while users still receive the production answer, so it has zero user impact[3].
It catches cost blow-ups, length regressions, changed refusal rates and hard errors, but not the quality difference users would perceive, so it is a smoke test rather than a quality guarantee[3].

A canary then exposes real users to the candidate in steps, for example 10%, 25%, 50%, 75% and 100%, with a gate at each step[3].
The gates watch latency percentiles (p50, p95 and p99, the 50th, 95th and 99th percentile latency), cost per request, error and refusal rate, output-length distribution and user-feedback rate[3].
Gates must sit above the noise floor, the run-to-run variation a metric shows with no real change in the candidate[3].
Each step must run long enough to collect samples: at 1% of traffic with 10 requests per minute, the source counts only 50 to 150 data points per window[3].
A/B testing comes after stability is confirmed, and is optional when the candidate is only an improved version of the same model[3].

![Left-to-right pipeline: Offline evaluation, Shadow traffic, Canary with steps 10% to 100% and a gate at each step, then an optional A/B test. A dashed arrow from Canary leads down to Rollback: flip flag, restore previous pinned digest (seconds).](https://atle.dev/static/agentswarm/ai-in-production/staged-release-gates.svg)
*Figure 4. A change passes through offline evaluation, shadow traffic, a canary with a gate at each step, and an optional A/B test; rollback is a flag flip that restores the previous pinned digest, in seconds.*

Rollback speed is decisive: if rollback requires a redeploy, you are too slow[3].
Traffic policy lives in configuration or feature flags, and models are referenced by pinned digests in a registry, so a pinned model does not upgrade silently[3].
Rolling back then means flipping the flag and restoring the previous digest, which the source puts at seconds[3].

As a worked example, suppose the 10% canary shows cost per request 24% above baseline.
The source sets a cost breach at more than 20% above baseline, so the 24% rise breaches that gate, while a 15% rise would not[3].

The source's thresholds, such as 1.5x p99 latency, 2x error and refusal, and 1.5x feedback, are practitioner choices, and it presents no experiment that fixes them[3].
Its 15% non-determinism figure is labelled as measured: up to 15% accuracy variation run-to-run on identical eval sets[3].
Its 3x cost example is stated as an example, not as a measured case[3].

## Comparing the main approaches side by side

The table compares the approaches by what each gains over a simpler option, its risk, and how well the support holds.

| Approach | Gain over simpler option | Risk or limit | Support |
|---|---|---|---|
| Metadata tracing | Shows which call failed and what it cost | Does not show why an answer was wrong | Opinion[1] |
| Full-content tracing | Captures decision context | Privacy exposure; set a capture policy first | Opinion[1] |
| Exact cache | Safe; returns only identical requests | Low hit rate | Opinion |
| Semantic cache | Answers paraphrases; about 0.3 s on a hit | Negative hits; best hit rate under 90% | Experimental[9] |
| Prefix cache | Cuts cost; savings scale with shared prefix | Exact prefix match only; a moving early token busts it | Opinion[2] |
| Static or classifier routing | Moves a role or message type to a cheaper model | Static ignores difficulty; classifier adds a call | Opinion[10] |
| Cascade | Up to 98% cost cut matching GPT-4 on the financial news task HEADLINES | Gain shown on each dataset and task | Experimental[6] |
| Fallback | Survives a provider outage | Repeated errors add cost | Opinion[10] |
| No retry | Fails fast | Transient errors reach users | Arithmetic |
| Fixed retry | Recovers from brief faults | Synchronised clients cause retry storms | Arithmetic |
| Exponential backoff with jitter | Spreads retries over time and clients | Tail latency grows for calls that keep failing | Opinion[11] |
| Offline evaluation | Gates a change before users see it | Only covers cases someone wrote down | Opinion[3] |
| Shadow traffic | Zero user impact; catches cost shifts | Not a quality guarantee | Opinion[3] |
| Canary | Limits users exposed to a regression | Needs samples per step to read gates | Opinion[3] |
| A/B test | Compares a distinct alternative | Only after stability is confirmed | Opinion[3] |

Adopt metadata tracing, exact caching and a canary behind a rollback flag first.
Add retries with jitter and fallbacks when the first provider failure appears.
Consider semantic caches and cascades only once an evaluation set can show their quality cost.

## Summary and self-check questions

Count tokens, because cost scales with them rather than with requests.
Trace every step, because a silent wrong answer leaves no error to find.
Budget the tail, not the average, and set an explicit timeout and total deadline on every remote call[11].
Cache with care, route only where an evaluation set supports the cheaper route, and retry at one layer with capped backoff and full jitter.
Release gradually with fast rollback; the rollback timing is practitioner guidance, not a measured result[3].

Check your understanding with these questions.

- Why does p99 matter more than the mean for a user-facing latency budget?
- Why can a semantic cache return a wrong answer even when it works as designed?
- Why is jitter needed on top of exponential backoff?
- What can shadow traffic not tell you about a candidate model?
- On what does the expected cost of a cascade depend?

## References

1. Ratwatte, E. (2026). [*Agent observability: Tracing agents from LLM to tool calls | Choreo Labs API Content Hub*](https://wso2.com/api-platform/learn/agent-observability). wso2.com (commercial).
2. Sahadevan, S. (2026). [*LLM Token Cost: Why Your Bill Scales With Output*](https://devopsbeast.com/blog/prompt-economics-token-cost-engineering). devopsbeast.com (blog).
3. AI Engineering from Scratch (n.d.). [*Shadow Traffic, Canary Rollout, and Progressive Deployment for LLMs*](https://ai-engineering.academy/learn/17-infrastructure-and-production/20-shadow-canary-progressive). ai-engineering.academy (guide).
4. Docs by LangChain (n.d.). [*Model routing*](https://docs.langchain.com/langsmith/llm-gateway-fallbacks). docs.langchain.com (official).
5. mlflow.org (2026). [*Engineers: Tie p99 SLOs to Token Budgets with MLflow for LLM Latency*](https://mlflow.org/articles/latency-budgets-llm). mlflow.org (institutional).
6. Chen, L., Zaharia, M., Zou, J. (2023). *FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance*. arXiv preprint 2305.05176. Cited at pages 1, 5, 6, 7.
7. Damani, V. (2025). [*What is LLM Drift? Prompt, Model, and Eval-Score Drift in 2026*](https://futureagi.com/blog/what-is-llm-drift-2026). futureagi.com (commercial).
8. Zheng, L., Chiang, W., Sheng, Y., Zhuang, S., Wu, Z., Zhuang, Y., Lin, Z., Li, Z., Li, D., Xing, E. P., et al. (2023). *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*. arXiv preprint 2306.05685. Cited at page 1.
9. Bang, F. (2023). [*GPTCache: An Open-Source Semantic Cache for LLM Applications Enabling Faster Answers and Cost Savings*](https://doi.org/10.18653/v1/2023.nlposs-1.24). Workshop for NLP Open Source Software (NLP-OSS). Cited at pages 2, 3, 4, 5, 6.
10. Reality, M. (2026). [*LLM Router: How We Route Models by Cost, Quality and Failure*](https://themobilereality.com/blog/ai/llm-router). themobilereality.com (blog).
11. Bansal, I. (2026). [*Exponential Backoff and Jitter: Timeouts and Retries on AWS*](https://builder.aws.com/content/3NBjkneiEt3JRTVmJ6k9pgeotJa/exponential-backoff-and-jitter-timeouts-and-retries-on-aws). builder.aws.com (official).
