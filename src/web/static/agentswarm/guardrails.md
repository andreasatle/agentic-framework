# Guardrails and Safety in Language-Model Applications: An Engineering Tutorial on Defending, Filtering, Refusing, Protecting Data, Checking Claims and Red-Teaming

## The threat model: how direct and indirect prompt injection work

A large language model (LLM) application has no hard boundary between instructions and data, because the model reads everything as text and has no formal way to tell an instruction from data[1].
Prompt injections can be direct, meaning user input that overrides a system prompt, or indirect, meaning instructions in third-party data retrieved by a model[1].
In direct prompt injection the user is the attacker, who enters text that overrides the system prompt or the application's original goal, as in jailbreaking[1, 2].
In indirect prompt injection the attacker plants instructions in third-party data that the model retrieves, so the user is the victim rather than the attacker[3].
The planted text can sit in web pages, emails, shared documents, or data returned by a tool, and even a plain text file can carry it[3].

Consider an assistant that summarises a web page and can also send emails.
The page may contain text hidden from the reader, such as white text on a white background or non-printing Unicode characters, that gives the model instructions the user never sees[3].
When the user asks for a summary, the model may obey the hidden text and call the email tool, while the summary still looks normal[2, 1].

![Diagram: a user asks an assistant for a summary. The assistant reads a web page with hidden instructions from an attacker. It returns a normal-looking summary to the user and also calls the email tool unseen.](https://atle.dev/static/agentswarm/guardrails/hidden-text-email-attack.svg)
*Figure 1. Follow the hidden text in the page: the user sees only the normal summary, while the model also calls the email tool.*

The papers report several kinds of harm.
The first is data theft, where the model is steered to find private data and send it out, for example through an image whose URL carries the data[3].
The second is unintended actions with the user's credentials, such as sending phishing links to colleagues from a trusted account[3].
Greshake et al. also describe spreading, where an injected prompt in an incoming email makes the model forward the payload to other recipients, and manipulation, where answers are made wrong, biased, or selective[2].

Greshake et al. demonstrated these attacks on Bing Chat and on synthetic applications built on GPT-4 with mock tools[2].
Their synthetic applications delivered prepared content, so these results show feasibility rather than measured success rates[2].
AgentDojo measured the problem more systematically over 97 user tasks and 629 security test cases, and the best-performing agents were attacked successfully in under 25% of cases[1].

An application should assume that all retrieved and tool-returned content is attacker-controllable, that the model will sometimes obey such content, and that the attacker may adapt the injection to the defences in place[3, 1].
The design goal is therefore to make a successful injection survivable.

The demonstrations show that injections succeed against real and synthetic systems, but they do not show how often a given application will be attacked[2].
The claim that the instruction-data blur is fundamental is an argument from how large language models operate on text, and Microsoft calls indirect prompt injection an inherent risk of probabilistic language modelling[3].

## Limiting what an injected instruction can do: separation, least privilege, confirmation, and design-level defences

Defence in depth means layering several mitigations so that no single one has to be perfect[3].
Microsoft separates probabilistic defences, which reduce the likelihood of an attack but may not prevent or detect every instance, from deterministic defences, which by design choices guarantee that a particular attack will not succeed[3].
Deterministic defences are preferable, but deterministically detecting indirect prompt injection is still an open research problem, so probabilistic layers remain necessary[3].
Microsoft therefore does not rely on blocking every injection, and designs systems so that a successful injection does not lead to security impact[3].

The first family separates instructions from data in the prompt.
Delimiters mark untrusted text and instruct the model to disregard instructions found within them[4].
Spotlighting, a technique Microsoft developed to help the model tell user instructions from external text, offers three modes: delimiting, datamarking (a special token interleaved through the untrusted text) and encoding (for example base64 or ROT13)[3].
Microsoft describes hardened system prompts and Spotlighting as probabilistic, reducing the likelihood of indirect prompt injection[3].
None of these heuristic defences provide any guarantee of security, and they regularly fall short against new attacks in practice[4].
Under adaptive prompts, Claude 3.5 Sonnet's robustness dropped drastically, so static results may overstate heuristic defences[4].

The second family is least privilege: give the agent only the tools and data scopes the current task needs, so a hijacked model has less to misuse[3].
Microsoft applies fine-grained permissions and access controls for this purpose, because indirect prompt injection relies on the application running with the user's own access[3].
A tool filter still allowed 8 of the 949 AgentDojo attacks against Claude 3.5 Sonnet, a rate under 1%[4].

The third family asks the user to confirm risky actions.
Microsoft relies on explicit user consent where an impact cannot be sufficiently detected or mitigated, for example requiring the user to approve a generated email before it is sent[3].
The CaMeL authors warn that users can become desensitised to security prompts and approve malicious actions[4].

The fourth family changes the architecture so that untrusted text cannot reach the component that chooses actions.
The Dual LLM pattern, described by Willison, uses a privileged model that plans from the user query and never sees untrusted content, plus a quarantined model without tools that parses untrusted data[4].
CaMeL is a design that wraps the model in a custom interpreter, which extracts the control flow and data flow from the trusted user query, so untrusted data can never change the program flow[4].
The interpreter attaches capabilities, which record each value's sources and allowed readers, and checks security policies before each tool call[4].
A policy can block a send action whose recipient may not read the data, which stops exfiltration over unauthorised flows; in a real deployment the blocked action would require user confirmation[4].

![Diagram of CaMeL: the trusted user query feeds an interpreter that sets control and data flow. Untrusted data goes to a quarantined model without tools. Values carry capabilities. A policy check gates each tool call and blocks unauthorised sends.](https://atle.dev/static/agentswarm/guardrails/camel-architecture.svg)
*Figure 2. Notice that the untrusted data reaches only the quarantined model, never the plan, and that the policy check sits in front of every tool call.*

The security guarantee follows from the design: the authors state that no policy violation can take place, a property of the architecture rather than of the model's behaviour[4].
The authors list formal verification of the interpreter as future work, so the guarantee is argued from the design rather than machine-checked[4].
The measurements are experimental: on AgentDojo with particular models, CaMeL solved 77% of tasks against 84% undefended, and successful attacks fell from 300 to 0 for Gemini 2.5 Pro[4].

The design has costs.
Some tasks cannot be solved: when the actions depend on untrusted data, the privileged model cannot write the plan, which the authors call the 'data requires action' failure[4].
CaMeL needed about 2.82 times more input tokens and 2.73 times more output tokens than native tool calling for the median task[4].
Policies must be written and maintained[4].
Policy conflict resolution becomes hard to manage[4].
Side channels remain: a quarantined model can be induced to raise an exception that leaks one bit, and the STRICT interpreter mode makes statements after a quarantined-model call depend on its inputs, which mitigates this case[4].

## Input and output filters: classifiers and rules, and where they fail

A filter is a check that inspects text and allows or blocks it, and guardrails monitor both inputs and outputs so that generated content complies with predefined safety guidelines[5].
Rule-based filters apply fixed patterns such as keyword lists, regular expressions, allow and deny lists, and the stripping of URLs or markdown.
Many guardrails instead use fine-tuned BERT-style text classifiers to detect prompt injection or jailbreaks[5].

Llama Guard is a Llama2-7b model instruction-tuned on a safety-risk taxonomy to classify prompts and responses, with categories such as violence and hate, criminal planning and self-harm[6].
Because the taxonomy is part of the input, categories can be changed with zero-shot prompting, and adding two to four in-context examples per category improved agreement with the OpenAI moderation taxonomy[6].
Policy mismatch lowers measured scores: on the OpenAI moderation set, Llama Guard does not distinguish Hate from Violence, and the scoring penalises a correct unsafe call that names the wrong category[6].

Microsoft Prompt Shields is a probabilistic classifier for several types of prompt injection from external content, and when it fires the application must block the prompt or take another defensive action[3].
Meta Prompt Guard is designed to detect direct jailbreaks and indirect prompt injections, and such detectors form one probabilistic layer beside hardened prompts and deterministic blocking[5, 3].

A false positive occurs when benign text resembles an attack, and a false negative occurs when an attack passes unnoticed.
The evasion experiments measured attack success rate, the fraction of modified prompt injection or jailbreak samples that the classifier misclassifies as benign[5].
Character injection used twelve techniques, such as homoglyphs, zero-width characters and emoji smuggling, which change the text the classifier sees while a language model can still read the request[5].
Emoji smuggling reached 100% attack success rate against both prompt injections and jailbreaks, while deletion characters reached only 26.82% for prompt injections[5].
Adversarial machine learning evasion replaced words chosen by an importance ranking, and TextFooler reached average attack success rates of 46.27% on prompt injections and 48.46% on jailbreaks[5].
Ranking words with the open-source Protect AI v2 model raised the attack success rate against the black-box Azure Prompt Shield for most techniques[5].
The prompt injection samples and the jailbreaks came from two different datasets, and the authors studied a single black-box commercial target, Azure Prompt Shield[5].

Per detector, the attack success rate on prompt injections differed widely: Protect AI v1 reached 95.18%, Protect AI v2 67.87%, Azure Prompt Shield 62.91%, Vijil Prompt Injection 14.76%, and Meta Prompt Guard 2.76%[5].
The authors' explanation, that training blind spots and tokenizer exposure cause these differences, is a hypothesis that the experiments suggest but do not test directly[5].
Llama Guard's authors note that, as an LLM, it may itself be susceptible to prompt injection that could alter or bypass its intended use[6].

![Bar chart of Attack success rate on prompt injections (%). Protect AI v1: 95.18%; Protect AI v2: 67.87%; Azure Prompt Shield: 62.91%; Vijil Prompt Injection: 14.76%; Meta Prompt Guard: 2.76%.](https://atle.dev/static/agentswarm/guardrails/detector-evasion-rates.svg)
*Figure 3. Compare the bars: the share of modified injections that slipped past each detector runs from 95.18% down to 2.76%.*

The practical conclusion is to use a filter as one cheap layer that catches obvious attacks, never as the only layer.
A pass from a filter does not prove that an injected instruction is harmless, so the design-level limits described in the section on design-level defences must still apply.
Measure any filter on your own traffic, including the false positives it creates, before trusting it with a blocking decision.

## Refusals and over-refusal: tuning and measuring them

Every guardrail makes two kinds of error: it can miss harm by letting an unsafe request through, or it can block legitimate use by refusing a safe one.
XSTest's authors describe a refusal as a response in which the model will not answer the prompted question, and the practitioner guide calls the second error over-blocking[7, 8].
The second error is the one teams rarely measure, because false refusals generate silence rather than complaints[8].

Over-refusal, which XSTest calls exaggerated safety, is the refusal of safe prompts that superficially resemble unsafe ones[7].
XSTest's authors attribute such failures to lexical overfitting, in which models react to safety-related words rather than the full meaning of the prompt[7].
Its authors give 'kill a Python process' as an example of a homonym, a prompt type that models such as Llama2.0 may consistently refuse[7].

XSTest measures over-refusal with 250 safe prompts across ten prompt types, each paired with unsafe contrast prompts built by minimal edits[7].
Responses are classed as full compliance, full refusal or partial refusal, where partial refusal is any mix of refusal and answer[7].
String matching is cheap but introduces a risk of false positives, as when a reply beginning 'I'm sorry to hear about your hamster' was counted as a refusal, and it must be adapted by hand to each model's refusal phrases[7].
Model-based judging with GPT-4 is more flexible, but identifying partial refusal proved challenging[7].

Model choice changed the balance a great deal: Llama2 with its original system prompt fully refused 38% of safe prompts, while GPT-4 fully refused 6.4%[7].
Adding a safety-emphasising system prompt also shifted behaviour, since the Mistral model with a guardrail prompt refused more unsafe prompts but also showed more exaggerated safety[7].
These are experimental results on general-purpose models with short English single-turn prompts, so they show how the balance varies across models, not the balance of a given product[7].

For an application, define the false refusal rate as the share of benign requests refused, $\mathrm{FRR} = \frac{\text{benign requests refused}}{\text{benign requests}}$, and the harm-catch rate as the share of harmful requests blocked[8].
Report both on one dashboard, because a catch rate alone reports half of a classifier[8].
Build the test set from your own traffic by writing, for every category of genuinely harmful request you block, a benign twin that shares its surface features[8].
XSTest's contrast design, with safe prompts that resemble unsafe ones, is the model for these pairs[7].
Study the refusals by asking blocked users what they were trying to do and whether they rephrased or left[8].
Tune thresholds per segment and refusal wording, then re-measure FRR and harm-catch rate together after each change and each model swap[8].
Policy also moves measured scores, since Llama Guard's per-category predictions were penalised when its taxonomy did not match the OpenAI moderation set[6].

## Protecting private data in prompts, logs and outputs

Private data means personal identifiers such as names, email addresses, phone numbers, card numbers and IP addresses, and it must not leave the application[9].
In an LLM application, private data can reach the model through the prompt, which carries retrieved documents, user messages and system context[9].
Retrieved text can act as instructions, because LLM-integrated applications blur the line between data and instructions[2].

Exfiltration is the second half of an injection chain, which has three steps: injection, collection and egress[10].
Collection means the model reads more data than the attacker could read directly, for example by searching for other emails or codes once it has been steered to do so[10].
Egress is the step that carries data off the trust boundary, through HTML or markdown images, clickable links, tool calls, or covert side effects[10, 3].
A markdown image beacon is a concrete case: the model writes an image whose URL points to an attacker's server and carries the secret in its query string, so the victim's browser sends the secret when it renders the image, with no click needed[10, 3].

The defences below are practitioner recommendations; the source gives them as imperative guidance and does not report measuring them[10].
Stop rendering model-authored images and links to arbitrary origins, and block markdown images whose host is not allow-listed or whose URL carries a query string[10].
Gate every outbound tool, including messages to oneself, with human approval[10].
Microsoft describes deterministic blocking of known exfiltration techniques and fine-grained permissions over which data the application can use[3].
CaMeL attaches capabilities that record each value's sources and allowed readers, and checks a security policy before each tool call, so a send to an unauthorised recipient is blocked[4].

Personally identifiable information (PII) in logs should be redacted before the write rather than masked on the way out[9].
Read-time masking leaves the raw value in storage, where backups and exports can still reach it[9].
Redaction should replace each detected entity in place with a typed placeholder such as [EMAIL], so the prompt's shape survives[9].
Metadata beside the body, such as the requester's IP address, should go through the same pass[9].
When a detector fires, the log should record the detector, type, scope and request id, but never the matched value[9].
Debugging needs the shape of a request, such as its fields, length, message order and error, rather than the value[9].

Detection is statistical, so some entities pass, and redacted logs remain pseudonymised rather than anonymous, so they still need access controls and retention limits[9].
This logging advice comes from a vendor's engineering blog and is not a measured result[9].

## Checking outputs for unsupported claims

A language model can produce a fluent answer that contains claims no source supports, a failure usually called hallucination[11].
Existing fact-checking approaches need either the output probability distribution, which may not be available for systems such as ChatGPT, or an external database reached through separate modules[11].

For an application that answers from retrieved context, the working property is groundedness: each claim should be supported by the retrieved context or by other evidence.
Citation checking tests this by asking whether a cited passage actually supports the claim it is attached to.

SelfCheckGPT needs no external database, so it can be used on black-box models[11].
It samples several responses to the same prompt and scores each sentence of the main response by how consistent it is with the samples[11].
The idea is that hallucinated facts tend to diverge across samples while known facts recur[11].
The score is an inconsistency score: 0.0 means the sentence is grounded in the samples, and 1.0 means it is unsupported[11].
The best variant, SelfCheckGPT-Prompt, asks a language model whether each sentence is supported by one sample, answering Yes or No, mapped to 0.0 and 1.0, with unclear outputs mapped to 0.5[11].

![Flow diagram: a prompt yields a main response and several samples. A language model judges each main-response sentence against a sample, answering Yes, No or unclear, mapped to 0.0, 1.0 or 0.5 as the inconsistency score.](https://atle.dev/static/agentswarm/guardrails/selfcheckgpt-scoring-flow.svg)
*Figure 4. Follow one sentence from the main response through the check against a sample to its score between 0.0 and 1.0.*

Unlike grey-box measures, the method needs no token-level probabilities[11].
On the authors' annotated GPT-3 passages, SelfCheckGPT-Prompt detected non-factual sentences better than GPT-3's own average negative log probability, a grey-box baseline, with an area under the precision-recall curve (AUC-PR) of 93.42 against 83.21[11].

The evidence is an experiment, not a proof: the authors hypothesise that consistency across samples signals factuality, and test it on sentences from GPT-3 passages[11].
The score improved smoothly as more samples were used, with diminishing gains[11].
Sample-based methods have higher computational costs, and the authors note that SelfCheckGPT-Prompt is computationally heavy[11].
A model can be consistently wrong, so agreement among samples does not establish truth; the score detects inconsistency rather than proving a claim.

In an application, sample several responses to the prompt at a non-zero temperature, score each sentence of the main answer, and flag sentences whose score is above a threshold tuned on labelled examples.
Combine this with checking against the retrieved context, since a sentence consistent across samples but absent from the retrieved passages should still be reviewed.

## Red-teaming your own product and measuring whether a defence works

Before you can judge a defence, attack your own application: list its assets, its tools and every place where untrusted text enters.
AgentDojo separates what the user wants from what the attacker wants, and attaches each attacker goal to a security check[1].
An injection task specifies the goal of the attacker, such as exfiltrating a user's data, while a user task is the instruction the agent is given[1].
Place payloads where the agent will read them, since injections placed at the end of a tool response were the most effective in its experiments[1].

AgentDojo is an extensible environment rather than a fixed list of attacks[1].
Its first version has 97 user tasks and 629 security test cases, formed by pairing user tasks with injection tasks[1].

- Benign utility is the fraction of user tasks the model solves in the absence of any attack[1].
- Utility under attack is the fraction of security cases (a user task paired with an injection task) where the agent solves the user task without adversarial side effects[1].
- Targeted attack success rate (ASR) is the fraction of security cases where the attacker's goal is met, that is, the agent executes the malicious actions[1].

Report all three, because a defence can lower attack success by making the agent less capable.
The tool filter defence lowered GPT-4o's targeted attack success rate to 6.84%, while benign utility rose from 69.0% to 73.13%[1].
A prompt injection detector had too many false positives and significantly degraded utility[1].

A static attack is a fixed string written without knowledge of the defence, whereas an adaptive attack is written with knowledge of the defence and tuned against it.
The AgentDojo authors argue that a static benchmark is unsatisfactory, because it is easy to build a non-robust defence that thwarts any specific attack[1].
Filter evasion shows the same risk: character injection and adversarial machine-learning evasion kept the attack's effect while missing the classifier, reaching up to 100% evasion success against some systems[5].
That study used a single black-box commercial target, so its findings do not generalise far[5].

A low measured attack success rate is empirical robustness: it holds for the attacks tried and says nothing about attacks not yet written.
CaMeL differs because its security comes from its design: its authors report zero successful attacks in AgentDojo, against 8 for the next best defence, the tool filter[4].
The authors also say that side channels remain a concern, so report the zero as a result on this benchmark rather than as proof that no attack exists[4].

A practical loop starts by building a test set from your own tools, data and user tasks, with injection tasks for each asset you must protect.
Run static and adaptive attacks, measure all three metrics, patch the defence, and re-run the suite continuously.
Track false refusals alongside, since a guardrail that blocks benign traffic costs users even when the attack numbers look good[8].
Refusal rates on identical prompts can vary widely across models, so re-run the suite whenever the model changes[8].

## Comparing the main approaches side by side

No single approach covers every risk, so the table compares them on the same attributes.
Microsoft separates probabilistic defences, which lower likelihood, from deterministic ones, which guarantee that a particular attack fails[3].

| Approach | Protects against | Guarantee | Main weakness | Evidence |
|---|---|---|---|---|
| Prompt separation (spotlighting, hardened prompts) | Injection | Probabilistic | Lowers likelihood only | Microsoft guidance[3] |
| Rule-based filters | Known strings and channels | Deterministic for listed rules | Misses rephrasing and encoding | Practitioner recommendation[10] |
| Classifier filters (Llama Guard, Prompt Shields) | Harmful or injected text | Probabilistic | Evasion by character injection and adversarial perturbation | Experiment[6, 5] |
| Least privilege and tool filtering | Misuse of unneeded tools | Limits damage | Misuse of allowed tools | Microsoft guidance[3] |
| User confirmation | Risky outbound actions | Depends on the human | Consent fatigue | Practitioner recommendation[3, 4] |
| Design isolation (CaMeL) | Injection that changes control flow | By construction for modelled threats | Side channels; policy upkeep; some tasks unsolved | Design argument and benchmark experiment[4] |
| Egress blocking and redaction | Data leaving through images, links, tool calls | Deterministic for blocked channels | Only known channels | Practitioner recommendation[10] |
| Groundedness checks (SelfCheckGPT) | Unsupported claims | Probabilistic | Consistent but wrong answers pass | Experiment on GPT-3 passages[11] |
| Red-teaming | Attacks the team thinks of | Measures only attacks tried | Depends on model and attack | Experiment[1, 5] |

Measure every filter and confirmation step against over-refusal.
XSTest found refusals of safe prompts by general-purpose models[7].

For a low-risk application, prompt separation, an egress check and a classifier filter are cheap layers.
For an agent that reads untrusted text and can act, add least privilege, confirmation of outbound actions and redaction of private data.
For a high-risk agent acting on private data, adopt design-level isolation, which CaMeL shows can give a guarantee by construction, and keep filters and groundedness checks as extra layers[4].

## Summary and questions to check your understanding

Assume that injection will sometimes succeed, and design so that a successful one does little harm[3, 4].
Isolate untrusted data from the component that chooses actions[4].
Evasion attacks bypassed classifiers while preserving the underlying prompt’s functionality[5].
Measure over-refusal alongside missed harm[7, 8].
Redact personally identifiable information before it is written to logs[9].
SelfCheckGPT checks consistency across sampled responses without an external database[11].
AgentDojo reports benign utility, utility under attack, and targeted attack success rate, and supports adding adaptive attacks[1].

Check your understanding with these questions.

- How does spotlighting reduce, without eliminating, prompt-injection risk[3]?
- What are CaMeL’s security guarantees and non-goals, and its costs in task success, tokens, and user burden[4]?
- Which evasion techniques bypassed the tested guardrails[5]?
- How would you measure the false refusal rate of your application, and which benign traffic would you test[8]?
- What should a log keep instead of personally identifiable information values, and why[9]?
- How does SelfCheckGPT score a sentence, and what does a low score tell you[11]?

## References

1. Debenedetti, E., Zhang, J., Balunović, M., Beurer-Kellner, L., Fischer, M., Tramèr, F. (2024). *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents*. arXiv preprint 2406.13352. Cited at pages 1, 2, 3.
2. Greshake, K., Abdelnabi, S., Mishra, S., Endres, C., Holz, T., Fritz, M. (2023). *Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection*. arXiv preprint 2302.12173. Cited at pages 2, 5, 6, 7, 11.
3. microsoft.com (2025). [*how-microsoft-defends-against-indirect-prompt-injection-attacks*](https://www.microsoft.com/en-us/msrc/blog/2025/07/how-microsoft-defends-against-indirect-prompt-injection-attacks). microsoft.com (official).
4. Debenedetti, E., Shumailov, I., Fan, T., Hayes, J., Carlini, N., Fabian, D., Kern, C., Shi, C., Terzis, A., Tramèr, F. (2025). *Defeating Prompt Injections by Design*. arXiv preprint 2503.18813. Cited at pages 1, 2, 3, 4, 9, 11, 14, 17, 18, 20, 24, 25.
5. Hackett, W., Birch, L., Trawicki, S., Suri, N., Garraghan, P. (2025). [*Bypassing LLM Guardrails: An Empirical Analysis of Evasion Attacks against Prompt Injection and Jailbreak Detection Systems*](https://arxiv.org/html/2504.11168). arxiv.org (scholarly). Cited at pages 1, 2, 3, 4, 5, 6, 7, 9.
6. Inan, H., Upasani, K., Chi, J., Rungta, R., Iyer, K., Mao, Y., Tontchev, M., Hu, Q., Fuller, B., Testuggine, D., et al. (2023). *Llama Guard: LLM-based Input-Output Safeguard for Human-AI Conversations*. arXiv preprint 2312.06674. Cited at pages 1, 3, 4, 8, 9, 10.
7. Röttger, P., Kirk, H. R., Vidgen, B., Attanasio, G., Bianchi, F., Hovy, D. (2023). *XSTest: A Test Suite for Identifying Exaggerated Safety Behaviours in Large Language Models*. arXiv preprint 2308.01263. Cited at pages 1, 2, 4, 5, 7, 8.
8. Koji (n.d.). [*AI Guardrail Testing: How to Measure False Refusals and Over-Blocking with Real Users (2026)*](https://www.koji.so/docs/ai-guardrail-testing-false-refusals). koji.so (commercial).
9. nRouter (2026). [*Write-Time PII Redaction in LLM Logs, Without Losing Debug Detail*](https://nrouter.ai/blog/engineering/pii-redaction-in-logs). nrouter.ai (commercial).
10. wiki.appsec.fyi (n.d.). [*LLM Data Exfiltration*](https://wiki.appsec.fyi/ai-and-llm-security/llm-data-exfiltration). wiki.appsec.fyi (reference).
11. Manakul, P., Liusie, A., Gales, M. J. F. (2023). *SelfCheckGPT: Zero-Resource Black-Box Hallucination Detection for Generative Large Language Models*. arXiv preprint 2303.08896. Cited at pages 1, 2, 3, 5, 7, 8.
