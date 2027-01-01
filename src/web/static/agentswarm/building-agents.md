# Building Agents on Language Models: An Engineering Tutorial

## What an agent is and the questions an engineer must answer

In this tutorial, an agent is a language model placed in a loop: it chooses an action, the program carries it out, the model observes the result, and the loop continues until the task is done[1, 2].
Formally, at each time step the agent receives an observation from its environment and takes an action following a policy that depends on its context, which is built from the earlier observations and actions[1].
The running example is a research assistant that answers questions about a company's stock chart by searching sources, running code on price data, and reporting a result.
The map has six engineering questions: tools and structure, protocol, control loop, memory, several agents, and testing and bounds.
The control loop is the basis of the others, because ReAct interleaves reasoning traces with actions, which lets the model track and adjust its plan as observations arrive[1].
Several agents, such as a code writer and a code executor in conversation, show a design in which the work is split between two agents that exchange messages[3].
Each answer must be judged by cost and reliability as well as accuracy, which is why testing and bounds close the map.

## Tool calling and structured output: how models emit machine-readable actions and how reliable that is

A model's answer is free text, and free text is not enough when code must act on it.
A program that calls a search API or writes to a database needs a tool to be identified and its arguments to be checked before anything runs.

Function calling describes each tool by a name, a natural-language description and a JSON schema for its arguments[4].
The model then emits a call, the program validates it and runs the tool, and the result returns to the model as an observation.

```json
{
  "name": "get_stock_price",
  "description": "Return the latest closing price for a ticker symbol.",
  "parameters": {
    "type": "object",
    "properties": {
      "ticker": {"type": "string", "description": "Exchange ticker, e.g. AAPL"},
      "days": {"type": "integer", "minimum": 1, "maximum": 365}
    },
    "required": ["ticker"]
  }
}
```

Calls fail in predictable ways: malformed JSON, wrong types, hallucinated parameters or tool names, and missing required fields[4].
For example, a model may emit {"ticker": "AAPL", "days": "ten"}, where days is a string rather than an integer, which the schema's type rules out.
A repair loop would validate the call against the schema, return the validator's error message to the model, and retry, so that the next call would typically supply days as 10; this is an illustration of the retry idea, not a measured outcome.

Defense is layered: clear schemas and descriptions reduce errors at the source, validation catches the rest, retries with error feedback recover many of them, and typed models in code give the program a checked object to use[4].
The most direct layer is constrained decoding, which restricts the tokens the model may sample so that the output follows a grammar[5].
The practitioner guide presents a spectrum of these layers, from JSON mode to constrained decoding, as practice to adopt, and it gives approximate failure-rate figures that are estimates rather than measurements[4].
The research paper on constrained decoding reports a speed comparison with Guidance and describes the index it builds, including its memory cost[5].

Schema validation tells us that a call is well formed, but not that the chosen tool or the values are right.
The question that the next section answers is what can be guaranteed by construction, and what remains a matter of testing.

## Constrained decoding: guaranteeing structure by construction

Guided generation is used to make LLM output usable under rigid formatting requirements that are either hard or costly to capture through fine-tuning alone[5].
A common approach sets the probabilities of invalid tokens to zero after evaluating the whole vocabulary, which is equivalent to masking them before sampling[5].
Write the vocabulary as $V$, with $N = |V|$ often on the order of $10^4$ or larger, and let $\alpha \in \mathbb{R}^N$ be the model's scores for the next token[5].
Let $\tilde{S}_t$ be the sequence of tokens generated so far, and let a mask $m$ be a boolean vector over $V$ that depends on that sequence and restricts the support of the distribution[5].
The masked scores are $\tilde{\alpha} = m(\tilde{S}_t) \odot \alpha$, where $\odot$ is elementwise multiplication, so a zero in the mask removes that token's score before sampling[5].
Tokens that break the constraint therefore receive zero probability[5].

Take the regular expression $([0-9]*)?\\.?[0-9]*$ for floating-point numbers, written as a finite-state machine (FSM): a tuple $(Q, \Sigma, \delta, q_0, F)$ of states $Q$, alphabet $\Sigma$, transitions $\delta$, start state $q_0$ and accept states $F$[5].
Generation is a walk: the automaton starts in state 0, and each sampled token advances it along a transition, so the state is tracked without rereading the whole output[5].
In the authors' example, state 0 masks the token "A", and sampling the multi-character token ".2" moves the automaton to state 3, where only "42" and "1" remain valid[5].
Looping through the whole vocabulary at each step is the costly part, so the authors precompute a map $\sigma: Q \to \mathcal{P}(V)$ from each state to the tokens it accepts[5].
With a hash map for $\sigma$, the masking step costs $O(1)$ on average, though the index needs memory proportional to the number of states $|Q|$[5].
For a naively built index for a slightly augmented Python grammar, the authors report a size of only around 50 MB[5].

![Two state boxes joined by an arrow. State 0 masks the token A. Sampling the token .2 leads to state 3, where only 42 and 1 are valid. A side box shows a map from state to accepted tokens that supplies the mask.](https://atle.dev/static/agentswarm/building-agents/fsm-token-masking-walk.svg)
*Figure 1. Follow the walk from state 0 to state 3: the current state selects the allowed tokens through the precomputed map $\sigma$, so the whole vocabulary is never rescanned.*

For grammars such as JSON or Python, the authors extend the approach with pushdown automata (PDA), which add a stack, and the index for a PDA must be a trie so that queries can be made against the parser's stack values[5].
The guarantee is that the output conforms to the grammar or regular expression, because only tokens that keep a valid parse remain unmasked[5].
The guarantee does not cover the meaning of values, so a schema-valid field can still hold a wrong number or a false fact.
The speed claims rest on a timing comparison with the Guidance library on one GPT-2 setup, so they are experimental evidence on one configuration rather than a proof[5].

## The Model Context Protocol: one standard for connecting tools

Every application that wants to use a tool has traditionally needed its own connector to that tool, so an engineer wiring a coding agent to a database wrote custom function definitions, serialized JSON schemas into prompts and built a bespoke execution loop[6].
The source compares this to the early 2000s, when each device needed its own cable until USB-C replaced them with one reversible connector and a standard protocol[6].
The Model Context Protocol (MCP), open-sourced by Anthropic, plays that role for AI applications, letting any client discover and invoke tools across local or remote data sources without custom glue code[6].

MCP uses a client-server architecture in which the agent harness is the host or client and external tools run as isolated MCP servers[6].
Messages are JSON-RPC 2.0 requests and responses carried over a local standard I/O pipe (stdio) or Server-Sent Events (SSE) over HTTP for remote servers[6].
A server exposes resources (read-only context such as database schemas), prompts (parameterized templates) and tools (executable functions with side effects)[6].
A client finds and uses a server in three steps: an initialize handshake, discovery with tools/list, and execution with tools/call[6].

![Diagram of a host or client box connected to several MCP server boxes by a JSON-RPC link over stdio or SSE. Each server lists resources, prompts and tools. Below, three numbered steps: initialize, tools/list, tools/call.](https://atle.dev/static/agentswarm/building-agents/mcp-client-server-flow.svg)
*Figure 2. The client connects to each server with the same three steps, and each server exposes resources, prompts and tools.*

Consider an agent that must answer questions about a product database.
The developer registers a database server in the project's configuration file, giving the command that starts it, and the client starts the process over stdio and loads its schemas[6].
The server exposes a tool named query_database, described as a read-only SQL query, with one required string parameter query[6].
When the model decides to count active users, the client sends tools/call with the tool's name and the SQL statement as arguments, and the server's result goes back to the model[6].

The protocol standardizes the message format, the discovery and invocation steps, and how servers describe their tools, so one server can serve any compatible client[6].
Each tool publishes an exact JSON Schema describing required parameters, parameter types, and descriptions[6].
The source estimates that a server's tool schemas occupy roughly 1,200 to 2,500 prompt tokens for 20 database tools, a cost that prompt caching reduces across turns[6].
This is a practitioner tutorial centred on one client, Claude Code, not a protocol specification, and its latency and token figures are the author's estimates rather than measured results[6].

## Control loops: ReAct and why interleaving reasoning with acting works

A ReAct agent is a language model that interleaves reasoning and acting, prompting the model to generate verbal reasoning traces and actions for a task in an interleaved manner[1].
At time step $t$ the agent receives an observation $o_t$ and takes an action $a_t$ under a policy $\pi(a_t \mid c_t)$, where $c_t$ is the history of earlier observations and actions up to $o_t$[1].
Chain-of-thought reasoning is a static black box not grounded in the world, which leads to fact hallucination and error propagation[1].
Acting-only agents lack abstract reasoning about goals, and in an ALFWorld example they kept producing hallucinated actions after misreading the state[1].
In ReAct, a thought changes no external state and only extends the context, used to decompose goals, track progress and handle exceptions, while actions fetch the information the reasoning needs[1].

![A cycle of thought, action and observation. The action goes to the environment, which returns an observation that leads to the next thought. A growing context bar sits beneath, and Finish exits the loop.](https://atle.dev/static/agentswarm/building-agents/react-thought-action-loop.svg)
*Figure 3. Only the action touches the environment; the thought and each new observation are added to the context $c_t$ that the next step reads.*

On HotpotQA, a question answering benchmark, the agent has three actions on a simple Wikipedia interface: Search[entity], Lookup[string] and Finish[answer][1].
In a trace on the elevation range of the area the eastern sector of the Colorado orogeny extends into, the agent issues Search[Colorado orogeny], looks up the eastern sector, searches the High Plains, and then issues Finish with a range of about 1,800 to 7,000 ft[1].
With PaLM-540B and few-shot prompting, ReAct scored 27.4 exact match on HotpotQA against 29.4 for chain-of-thought, but 60.9 against 56.3 on Fever, a fact verification benchmark[1].
In a manual analysis of 200 HotpotQA trajectories, hallucination was the major failure of chain-of-thought at 56%, while ReAct's main failure was reasoning error at 47%[1].
On ALFWorld, a text-based household game, the best ReAct trial reached 71% success against 45% for the best acting-only trial[1].
These are few-shot results for one frozen model on benchmark subsets, so they show the effect on these tasks, not general superiority[1].

The planning source distinguishes deliberative planners, which commit early to a sequence and pay for replanning when the world diverges, from reactive planners, which decide one step at a time[2].
The source argues the right choice depends on the environment's predictability, so step-by-step loops suit high-novelty tasks such as web research[2].

Loops can fail by repetition, drift, or never stopping.
Repetition is the case where the model regenerates earlier thoughts and actions, which the authors counted as a reasoning error[1].
Drift is the case where a noninformative search derails the reasoning, which accounted for 23% of ReAct's errors[1].
The authors capped ReAct at 7 steps for HotpotQA and 5 for Fever, and found that more steps did not improve results[1].

## Beyond the basic loop: plan-and-execute, reflection and tree search

The ReAct loop of thought, action and observation handles simple tasks well, but complex goals require the agent to think ahead, decompose work into subtasks and recover when a step fails[2].
Three successors address this: plan-and-execute commits to a plan before acting, reflection revises an answer after criticising it, and tree search explores several branches before committing[2].

Plan-and-execute first generates a numbered list of steps, then executes each step and checks results against expectations after each one[2].
If a step fails, the agent revises the plan, which keeps the reasoning transparent and easier to debug, but the plan stays fixed until replanning occurs[2].
ReWoo, short for Reasoning WithOut Observation, plans all steps in one call and later steps refer to earlier results through placeholders such as $E1, so it cannot adapt when an intermediate result invalidates a later step[2].
The source's guidance, which is practitioner opinion rather than a measured result, is that most production agents start with plan-and-execute and add replanning after failures[2].

Reflection adds a critique step: a Responder writes an answer with a self-critique and follow-up search queries, and a Revisor uses retrieved results to produce a revised answer with references[2].
Reflection loops can cycle without progress, so the source recommends a maximum of two to three iterations and a good-enough threshold[2].

Tree search explores several candidate action sequences instead of one, keeping the promising ones rather than committing to the first path[2].
Language Agent Tree Search (LATS) applies Monte Carlo tree search, a method that grows a search tree by repeated sampling, to agent actions[2].
Each iteration selects a node by a UCB1 score, which balances options with high estimated value against options visited few times, then expands and evaluates it, and backpropagates the result to its parents[2].
Its cost is high: a depth-3, branching-factor-3 tree has 40 nodes, each needing one call, which the source puts at 8 times a five-call greedy run[2].

The choice turns on cost against the price of a wrong action: the source advises reserving tree search for high-stakes decisions where a wrong action costs far more than the extra compute[2].
Plan-and-execute suits tasks with clear subtasks and dependencies, while ReAct suits exploratory work where each observation may change the next step[2].
The ReAct paper reports that its loop could repeat earlier thoughts and actions without stopping, so a step limit matters for any loop[1].

## Memory: managing the context window and storing what outlives it

A language model reads a fixed-length context window, and that window is limited[7].
Because of this limit, a model can support only a few dozen back-and-forth messages or reason about a short document before exceeding its maximum input length[7].
Extending the window directly is costly, because self-attention makes computational time and memory grow quadratically with context length[7].
Longer context also does not guarantee use, since recent research cited by the authors finds that long-context models struggle to use additional context effectively[7].

MemGPT answers this with virtual context management, which gives the illusion of extended memory by moving data between a small main context and external storage, much as an operating system pages data between main memory and disk[7].
Main context holds the prompt: read-only system instructions, a fixed-size read/write working context for key facts, and a first-in-first-out queue of recent messages[7].
External storage holds the full message history in recall storage and arbitrary-length text in archival storage, both outside the window[7].
The model moves data itself by emitting function calls, and it can chain several calls before control returns to the user[7].
When the prompt reaches 70% of the window, the system inserts a memory-pressure warning so the model can save important content to working or archival storage[7].
At 100% of the window, the queue manager evicts a set share of messages and produces a new recursive summary from the old summary and the evicted messages[7].
The evicted messages stay in recall storage and can be read again through function calls[7].

![Two panels. The main context holds system instructions, working context and a FIFO queue, with markers at 70 percent for a warning and 100 percent for eviction and summary. The external storage panel holds recall storage and archival storage. Arrows labelled function calls link the two.](https://atle.dev/static/agentswarm/building-agents/memgpt-memory-tiers.svg)
*Figure 4. Read the window from the top down: the 70% warning lets the model save facts, and at 100% old messages leave the queue but remain in recall storage.*

Consider an agent in a long conversation asked about a trip mentioned weeks earlier, when that detail has already been evicted from the queue.
The agent issues a search call against recall storage, which holds the full message history, and answers from the retrieved text[7].

On deep memory retrieval, a consistency test about a prior conversation, MemGPT improved accuracy and ROUGE-L recall over fixed-context baselines[7].
On multi-document question answering, fixed-context baselines were capped by the retriever's quality, while MemGPT could page through more results[7].
On nested key-value retrieval, where a value may itself be a key, GPT-3.5 and GPT-4 dropped to zero accuracy at one and three nesting levels, while MemGPT with GPT-4 was unaffected by the number of levels[7].
The limits are substantial: the document task used 50 sampled questions, and MemGPT with GPT-3.5 performed poorly because of weaker function calling[7].

Plain retrieval selects documents once, before the model runs, so a fixed-context baseline never sees a document the retriever missed[7].
In MemGPT the model decides when and what to search and can repeat searches, so the memory it can use grows beyond what fits in the window[7].
The authors' view, which is not a tested result, is that plain retrieval suffices when the questions are known in advance, while self-managed memory is worth its extra calls for long tasks where the agent must decide what to keep.

## Several agents: orchestrator and workers, critics, hand-offs, and when one agent is enough

Splitting one task among several language model roles can give specialization, separate contexts, and a second model that checks the first[3].
The AutoGen authors present this as intuition and early evidence of promise, not as proof[3].
Because each agent can be developed, tested and maintained separately, the authors also present modularity as a benefit[3].

In AutoGen the building block is the conversable agent, an entity with a role that can receive, react to and respond to messages, with capabilities supplied by a language model, a human, a tool, or a mix of these[3].
A user proxy is the built-in agent that stands in for the human: it can ask the person for input at configured points, and it can also execute code suggested by the language model[3].
Conversation programming has two steps: define the agents, then program their interaction through conversation-driven control[3].

A two-agent critic loop is the simplest pattern: the assistant writes code, and the user proxy executes it and returns the output as feedback[3].
In the source's example, a request to plot stock price changes fails because the yfinance package is not installed; the assistant tells the user to install it, and the loop continues with revised code[3].

- Orchestrator and workers: a Commander delegates to a Writer, which crafts code, and a Safeguard, which checks it before execution[3].
- Dynamic group chat: a GroupChatManager selects the next speaker, collects that speaker's response and broadcasts it to the others[3].
- Nested chat: one agent holds the current conversation while invoking a conversation with another agent, depending on the message content[3].

In the OptiGuide coding application, the authors report that a multi-agent design raised the F-1 score for identifying unsafe code by 8% with GPT-4 and 35% with GPT-3.5-turbo, compared with a single agent[3].
In a dynamic group chat pilot on 12 manually crafted tasks, the role-play speaker prompt gave a higher success rate and fewer LLM calls than a purely task-based prompt[3].
These are small studies run by the framework's developers, so they show feasibility rather than a general ranking of patterns.

More agents mean more model calls, and the authors warn that as workflows grow more complex, it may become difficult to log and adjust them, risking incomprehensible chatter among agents[3].
For subtasks that need no back-and-forth troubleshooting, the source says a one-directional pipeline built with other libraries can be enough[3].
Kapoor and colleagues argue that cost must be reported alongside accuracy, because simple baselines can match costly complex agents[8].

## Testing agents and bounding cost, latency, loops and failures

A single accuracy number hides what an agent costs, so the authors argue that agent evaluations must be cost-controlled[8].
Language models are stochastic, so calling a model several times and keeping a passing answer can raise accuracy without any better agent design[8].
The authors plot accuracy against dollar cost as a Pareto frontier: an agent is on the frontier if no other agent is significantly better on both measures[8].
On HumanEval, the warming baseline, which raises temperature across retries, matched the best complex agent's accuracy at much lower cost, and escalation from a cheap model to costlier ones strictly improved accuracy while costing less than half of LDB (GPT-3.5), an empirical finding on one benchmark[8].

Total cost has a fixed part, a one-time cost of tuning prompts and few-shot examples, and a variable part paid on every run that depends on input and output tokens[8].
In the authors' HotPotQA experiment, joint optimization of accuracy and token count cut variable cost by 53% for GPT-3.5 at similar accuracy[8].
Because prices change, the authors recommend reporting input and output token counts alongside dollar costs[8].

The authors argue that model evaluation and downstream evaluation have different needs, and that a developer choosing an agent needs dollar cost rather than proxies such as parameter count[8].
The more general the intended agent, the more its held-out set should differ from the training set, and most surveyed benchmarks lacked an appropriate holdout set[8].
Seven of 17 surveyed benchmarks had no holdout set and no plan to add one[8].
A lookup table can reach 100% accuracy on many agent benchmarks, which is why held-out test sets matter[8].
In a WebArena case study, the top agent hardcoded policies for specific tasks, which would fail if a website changed its URL structure[8].

Many reported accuracies lay above the maximum of five reproduction runs, and the high cost of agent runs makes error bars rare, an empirical finding from the authors' reproduction attempts[8].
As a practical cost bound, the SWE-Agent authors capped each task at USD 4, and a full SWE-bench run at that cap could cost over USD 8,000[8].
The authors' conclusion recommends cost-controlled comparisons, separating model and downstream evaluation, preventing shortcuts with appropriate hold-outs, and greater standardization of evaluation practices[8].

A practitioner guide recommends capping steps, tokens and money per run, and limiting reflection to two or three iterations with a good-enough stopping threshold; this is advice, not a measured result[2].
Schema validation can reject malformed output so that the model is retried until it parses, a claim the guide asserts rather than measures[4].

## Comparing the approaches side by side

The table compares the approaches by the limitation each addresses, the evidence behind it, and a rule of thumb for choosing.

| Approach | Limitation addressed | Evidence | Rule of thumb |
|---|---|---|---|
| Unconstrained prompting | Output format not guaranteed | Not measured here | Free text that a person reads[5] |
| Constrained decoding | Output must always parse | Syntax guaranteed by construction; efficiency experimental | Malformed output is unacceptable[5] |
| Context-only memory | Context window is fixed and limited; earlier information falls out of it | Conceptual in these sources | Short conversations that fit the window[7] |
| Paged or retrieved memory | Context window is fixed and limited; earlier information falls out of it | Experimental: MemGPT on document QA and nested key-value retrieval | Information that outlives the window, or exceeds it[7] |
| ReAct | Chain-of-thought hallucinates; cannot consult the world | Experimental: HotpotQA, Fever, ALFWorld, WebShop | Next step depends on what is found[1] |
| Orchestrator, critic, hand-off | Separate roles and checks | Experimental in AutoGen | Add when a second check or role is needed[3] |

Context-only memory keeps everything in the window, but the window is limited and long context costs more and is not used effectively[7].
Paged or retrieved memory moves facts to external storage and brings back what is needed, and MemGPT showed this experimentally on document question answering and nested key-value retrieval[7].
So the sources favour context-only memory for short conversations that fit the window, and paging or retrieval once information must outlive a conversation.

Constrained decoding guarantees that the generated text is structured as its grammar requires, which makes it reliable as an interface[5].
The source's guarantee covers the structure of the output, not the correctness of the values inside it[5].

## Summary and self-check questions

The main design principles are these.
Start with the simplest agent that could work, because simple baselines matched complex agents on HumanEval at a fraction of the cost[8].
Make outputs structured and validated, since constrained decoding guarantees that the generated text follows its grammar[5].
Bound the loop, because ReAct traces sometimes repeated the same thoughts and actions without stopping[1].
Manage context deliberately, since paging data between context and external storage lets a fixed window act larger[7].
Add agents only when justified, because multi-agent conversation has its own design costs.
Measure cost together with accuracy, because accuracy alone can be improved by retrying[8].

Answer these questions to check your understanding.

- Why does constrained decoding guarantee the syntax of the output[5]?
- What problem does the Model Context Protocol solve?
- Why does ReAct reduce hallucination compared with chain-of-thought alone[1]?
- How does paging let a fixed context window act larger[7]?
- When does a single agent suffice?
- Why can a cost-aware evaluation change which agent is best[8]?

## References

1. Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., Cao, Y. (2022). *ReAct: Synergizing Reasoning and Acting in Language Models*. arXiv preprint 2210.03629. Cited at pages 1, 2, 3, 4, 5, 6, 7, 8, 16.
2. llmbook.icsgen-ai.org (n.d.). [*Section 26.2: Planning & Agentic Reasoning*](https://llmbook.icsgen-ai.org/part-6-agentic-ai/module-26-ai-agents/section-26.2.html). llmbook.icsgen-ai.org (guide).
3. Wu, Q., Bansal, G., Zhang, J., Wu, Y., Li, B., Zhu, E., Jiang, L., Zhang, X., Zhang, S., Liu, J., et al. (2023). *AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation*. arXiv preprint 2308.08155. Cited at page 1.
4. The Agentic Engineering Guide (n.d.). [*Ch. 30: Structured Outputs & Function Calling · The Agentic Engineering Guide*](https://agents.siddhantkhare.com/30-structured-outputs). agents.siddhantkhare.com (guide).
5. Willard, B. T., Louf, R. (2023). *Efficient Guided Generation for Large Language Models*. arXiv preprint 2307.09702. Cited at pages 1, 2, 4, 5, 6, 7, 11, 14, 16.
6. narenvadapalli.com (2026). [*Model Context Protocol (MCP): Tool Integration in Claude*](https://www.narenvadapalli.com/blog/mcp-model-context-protocol-claude-code-tool-integration). narenvadapalli.com (blog).
7. Packer, C., Wooders, S., Lin, K., Fang, V., Patil, S. G., Stoica, I., Gonzalez, J. E. (2023). *MemGPT: Towards LLMs as Operating Systems*. arXiv preprint 2310.08560. Cited at pages 1, 2, 3, 5, 6, 7, 8.
8. Kapoor, S., Stroebl, B., Siegel, Z. S., Nadgir, N., Narayanan, A. (2024). *AI Agents That Matter*. arXiv preprint 2407.01502. Cited at pages 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 27.
