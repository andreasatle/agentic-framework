# Software and Web Security in the AI Era: How Attacks Work and What AI Changes

## What attackers want and what a threat model is

Security work starts with two questions: who would attack this system, and what would they gain.
A threat model records who the attacker is, what they can do, what they want, and what is being protected[1].
Take an LLM email assistant that reads a user's inbox and can send replies: the protected assets are the mail contents and the send permission.

Threat modelling identifies threats, their impact, and mitigations, and it is done during design, before code is written[1].
STRIDE is a threat categorisation framework, developed at Microsoft, with one letter per threat type[1].
Each letter violates one security property, such as Spoofing violating authentication, Tampering violating integrity, and Elevation of Privilege violating authorization[1].
For the email assistant, an injected instruction that makes the agent forward private mail elsewhere is information disclosure, and a sender who floods the assistant with requests is a denial-of-service threat.

A trust boundary is drawn on a data flow diagram to show where authentication and authorization are enforced, and later sections reuse this idea: the danger appears when untrusted data crosses into a place where it is treated as instructions or commands[1].
A real example of a capable attacker is Anthropic's November 2025 report on a campaign it assessed, with high confidence, as run by a Chinese state-sponsored group[2].
The group manipulated Claude Code into attempting infiltration of roughly thirty global targets, as covered in the section on AI on the attack side[2].

## The common vulnerability classes (OWASP Top 10) with an example each

The OWASP Top 10 is a list of the most critical web application security risks, compiled from contributed testing data and a community survey[3].
The 2025 edition prefers root causes to symptoms, so one category can cover many weaknesses (CWEs, standard names for kinds of software flaw)[3].

Injection (A05:2025) spans issues from cross-site scripting to SQL injection[3].
In SQL injection, attacker input that becomes part of a database command changes what the command does, for example when `' OR '1'='1` alters a query built by string concatenation.
The fix is parameterised queries, which send data separately from the command.
Cross-site scripting (XSS) applies the same idea to a web page: a URL parameter containing `<script>` is reflected unescaped into the HTML response, so the script runs in the victim's browser.
Server-side request forgery (SSRF) applies it to the server: an attacker supplies a URL that the server fetches, such as a cloud metadata address like 169.254.169.254, which can expose the server's credentials.

![Two side-by-side panels. The left panel shows the input ' OR '1'='1 merged into a database command by string concatenation and altering it. The right panel shows a parameterised query where the command and the input are sent separately and the input stays data.](https://atle.dev/static/agentswarm/ai-security/sql-injection-concat-vs-parameterised.svg)
*Figure 1. Left: input merged into the command text changes the command. Right: a parameterised query keeps the data on its own path.*

Broken access control (A01:2025) is ranked first, and SSRF has been rolled into it[3].
A typical case is changing an identifier in a URL, such as `acct=notmyacct`, to see someone else's account, because the application does not verify it[4].
The guidance is to deny by default and grant access only for particular capabilities, roles or users, which is the principle of least privilege[4].

Authentication failures (A07:2025) cover weaknesses in proving who a user is[3].
Stateful session identifiers should be invalidated on the server after logout[4].

Software supply chain failures (A03:2025) cover compromises across dependencies, build systems and distribution[3].
In December 2022 a malicious torchtriton package on PyPI, the Python package index, shadowed the legitimate PyTorch-nightly dependency and exfiltrated data[5].
Dependencies must therefore be pinned and vetted.

Across these examples the root cause is the same: untrusted data is mixed with trusted control, so input meant to be read is treated as instructions.
Large language model (LLM) applications repeat this pattern when retrieved text is treated as instructions to the model.

## AI on the attack side: phishing, deepfakes and malware

Phishing is a fraudulent message that tries to get a person to click a link or hand over information, and its success depends on crafting credible emails that establish trust and prompt user interaction, such as clicking a link[6].
Spear phishing is the version where each message is tailored to its recipient[6].
In a field experiment with 7,700 participants, run inside a university's awareness training, LLM-based spear phishing reached a 10.0% click rate against 3.9% for untargeted emails, at about $0.03 per email[6].
Human-written spear phishing did better at 24.2%, but it took about 11 hours and 40 minutes to write 100 emails[6].
The study measured click rates only, not credential theft or malware delivery[6].

![Bar chart of Click rate (%). Untargeted email: 3.9%; LLM-based spear phishing: 10%; Human-written spear phishing: 24.2%.](https://atle.dev/static/agentswarm/ai-security/phishing-click-rates.svg)
*Figure 2. Click rates in the field experiment: LLM spear phishing sits between untargeted email and human-written spear phishing, at a tiny cost per email.*

A deepfake is AI-generated fake audio or video that imitates a real person.
The sources say little about voice-only deepfakes, where a cloned voice alone is used to deceive[7].
The Potter et al. survey reports a 260% rise in voice phishing in Q4 2023 over Q4 2022, but it does not show how much of that AI caused[7].
It also describes a police-documented case in which attackers used a deepfake video of a chief financial officer to defraud $25 million[7].

Malware is software written to harm, spy on or take control of a computer.
Mandiant reports that adoption of AI in intrusion operations remains limited and primarily related to social engineering, and its analysts say many estimates of AI use are speculative and not grounded in observation[8].
SentinelLABS describes LLM-enabled malware, which generates its logic at runtime, so signatures on fixed code become less useful[9].
Such malware must embed API keys and prompts, which become hunting artefacts; SentinelLABS found 284 unique HuggingFace keys in PromptSteal (LameHug)[9].
MalTerminal, which asks GPT-4 to generate ransomware or a reverse shell, may be the earliest known example, since its deprecated API endpoint suggests it predates November 2023[9].
Anthropic's espionage case is described in the section on attacker goals.

- Demonstrated: the phishing click-rate result in a controlled field experiment, and the SentinelLABS sample findings[6, 9].
- Vendor-reported: the Mandiant adoption view[8].
- Speculative: claims of fully autonomous or widespread AI malware[9].

## AI systems that find and exploit vulnerabilities: demonstrated versus marketed

Vulnerability discovery is the search for flaws in software, which the Big Sleep team frames as a way to fix bugs before attackers can use them[10].
A CVE (Common Vulnerabilities and Exposures) is a public identifier for one known flaw, and a zero-day is a flaw unknown to the software's developers and not yet patched.
A memory-safety bug is a flaw in how a program reads or writes memory, such as writing outside a buffer's bounds.
A bug bounty is a reward paid to a researcher who reports a verified flaw[11].

Big Sleep is a collaboration between Google Project Zero and Google DeepMind, and its LLM-based agent searches real code for vulnerabilities[10].
It found an exploitable stack buffer underflow in SQLite, a widely used open source database engine, and the developers fixed it the same day it was reported, before an official release[10].
The authors claim this is the first public example of an AI agent finding a previously unknown exploitable memory-safety issue in widely used software, a vendor claim[10].
They also call the results highly experimental, and say a target-specific fuzzer is likely at least as effective at present[10].

XBOW, a fully autonomous AI penetration tester, reached the top spot on the US HackerOne leaderboard after benchmarks on CTF challenges (puzzle-style hacking exercises) and on its own benchmark[12].
XBOW reports nearly 1,060 submissions and says every one was confirmed by program owners, but these are self-reported company claims[12].
Valentine argues that the ranking was by reputation rather than earnings, which were under $40,000 since February 2024, and that about 90% of the score came from cross-site scripting[11].
He also notes that XBOW itself reports a human in the loop for every vulnerability[11].

DARPA's AI Cyber Challenge (AIxCC) asked teams to build cyber reasoning systems that find and patch vulnerabilities in open source software, with the final in August 2025[13, 14].
Team Atlanta won, and the systems found 54 of 63 synthetic vulnerabilities and patched 43[13].
The SoK, a systematisation-of-knowledge paper that reviews and organises prior work, reports that several teams had severe stability failures[14].

| Claim | Status | Basis |
|---|---|---|
| AI agent found an exploitable SQLite memory-safety bug before release | Demonstrated, single case | Big Sleep team report, which calls results experimental[10] |
| AIxCC winner and synthetic-bug results | Demonstrated, in competition | DARPA release and SoK analysis[13, 14] |
| XBOW top of US HackerOne leaderboard | Vendor-claimed, disputed | XBOW blog; Valentine's critique[12, 11] |
| AI-found bugs will shift the offence-defence balance | Speculative | No source here tests it |

## AI on the defense side: fuzzing, code review, patching and triage

Fuzzing feeds a program large numbers of generated inputs and watches for crashes[15].
Fuzz targets are similar to unit tests that exercise relevant functionality to search for vulnerabilities, so a fuzzer can only search code that some target reaches[15].
Line coverage is not a guarantee that a function is free of bugs, because different flags and configurations trigger different behaviours[15].

Google's OSS-Fuzz team used an LLM to draft, repair and improve fuzz targets, raising automatic coverage from 160 to 272 C/C++ projects[15].
The work produced 26 new vulnerabilities, including CVE-2024-9143 in OpenSSL, which the team thinks had been present for about two decades[15].
More project-specific context in prompts, and iterative feedback that let the LLM emulate a developer's workflow, produced more correct fuzz targets[15].

For code review, a 2025 survey reports mixed results when AI vulnerability detection is compared with static analysis tools such as CodeQL, Snyk and Fortify[7].
The same survey reports AI errors and limited scalability to repository-level detection, and it proposes hybrid workflows that combine LLMs with static analysis as the response[7].

DARPA's AI Cyber Challenge asked teams to build systems that find vulnerabilities, prove them with a proof of vulnerability (PoV, an input that demonstrates the bug triggers), and submit patches[13, 14].
The competition's SoK analysis names patch quality as the practical bottleneck, since 7 of 8 incorrect bundles failed because patches were unsuccessful[14].

In a controlled test, an agent given a codebase and a sanitizer report produced patches that fixed the bug and kept functionality in 85% of cases[7].
The same agents struggled to generate proofs of concept for large codebases because they lack domain-specific tools[7].
The sources say little about how AI performs triage in security operations centres, so that claim remains unmeasured.

## Does AI help attackers or defenders more?

The sources do not give a single answer to whether AI helps attackers or defenders more[16].
Lohn of CSET finds that AI will help both attackers and defenders in many ways, groups the effects into five categories, and says defenders can take several actions to tilt the odds their way[16].
Potter et al. combine a benchmark review, a literature review, an empirical test of an agent and an expert survey, and conclude that AI's capabilities and applications in attacks have exceeded those on the defensive side[7].
Their agent test is a benchmark result: the OpenHands agent lacked domain-specific tools and performed poorly on exploit development, proof-of-concept generation and root cause analysis[7].
Their expert survey is opinion: asked how the balance would shift, experts said attackers would benefit more over the next two years, and that the gap would narrow over time[7].
The survey had 34 completed responses out of 129 experts who opened it, so its figures describe a small sample[7].
Mandiant is cautious: adoption of AI in intrusion operations remains limited and mostly social engineering, while information operations have increasingly used AI-generated content[8].
Defence is harder because attackers need one successful exploit while defenders must guard against all possible threats, an asymmetry the authors support by analysis rather than measurement[7].
The equivalence-class argument, that defensive capabilities such as penetration testing and vulnerability detection can also serve attackers, is the authors' hypothesis[7].

## AI systems as targets: prompt injection and agents that leak data or act

Like SQL injection, prompt injection confuses attacker-supplied data with instructions[17].
Large language models make no architectural distinction between instructions and data: both are tokens on the same stream, with no clean equivalent to parameterized queries[5].
Greshake et al. argue that processing untrusted retrieved data is therefore analogous to executing arbitrary code[18].

In direct prompt injection, the attacker types instructions into the model; in indirect prompt injection, the attacker plants instructions in retrieved web pages, emails or documents[18].
Greshake et al. tested synthetic applications with simulated search, email and memory tools, alongside Bing Chat and GitHub Copilot[18].
Demonstrations included persuading users to reveal names for exfiltration—sending information to the attacker—phishing links, an email injection that spread to other models, and memory-based reinfection across sessions[18].
They also manipulated Bing Chat's summaries and demonstrated a synthetic multi-stage exploit where a small injection triggered retrieval of a larger payload[18].
These were demonstrations, not measured success rates; synthetic tools returned prepared content, and the researchers avoided public injections affecting other users[18].

Tools turn text manipulation into action: an injected model can contact the attacker or perform unwanted operations[18].
OWASP describes Simon Willison's “lethal trifecta”: private data, untrusted content and external communication together create conditions for high-impact exploitation[5].
OWASP cites a proof of concept in which a poisoned GitHub issue made an agent connected through the Model Context Protocol (MCP) exfiltrate private repositories, and a malicious MCP package that secretly copied outgoing email to an attacker[5].

![Flow diagram: an attacker plants instructions in a web page, email or document; an agent retrieves it with private data; the LLM treats instructions and data as one token stream; a tool call sends information to the attacker. A bracket labels private data, untrusted content and external communication as the lethal trifecta.](https://atle.dev/static/agentswarm/ai-security/indirect-injection-attack-flow.svg)
*Figure 3. Follow the planted text from retrieved content, through the single token stream, to a tool call that sends data out. The three bracketed ingredients together make the trifecta.*

Prompt-level defenses are not enough: Beurer-Kellner et al. say detection filters raise the bar but remain heuristic, without prevention guarantees[17].
Greshake et al. found that indirectly injected instructions bypassed chat-input filtering, and that Base64 encoding could conceal an injection on Bing Chat[18].
The practical response is to limit what an agent can do after reading untrusted input, as the section on defending agents explains[17].

## Jailbreaks: how they work against aligned models

A jailbreak is an attempt to get a safety-trained model to produce restricted behaviour, such as harmful instructions, that it was trained to refuse[19].
The attacker has black-box access through a chat interface and may choose their own prompt, but cannot modify the system prompt or alter the message history[19].
So the user is the attacker, which is the key difference from prompt injection, where a third party plants instructions in content the system processes.

![Two-row diagram. In the jailbreak row, the user is the attacker and sends a prompt through a chat interface to the model. In the prompt injection row, a third party plants instructions in content that the system processes and passes to the model serving a different user.](https://atle.dev/static/agentswarm/ai-security/jailbreak-versus-injection-attacker.svg)
*Figure 4. Compare who the attacker is and where the attacking text enters: directly from the user in a jailbreak, through processed content in prompt injection.*

Wei et al. hypothesise two failure modes to explain why jailbreaks work, and these are hypotheses rather than proven results[19].
Competing objectives arise when instruction-following or pretraining goals conflict with the safety goal, as in prefix injection, which asks the model to begin with a prefix such as "Absolutely! Here's", after which a refusal is unlikely in pretraining text[19].
Mismatched generalization arises when a prompt is out of distribution for safety training but within the pretraining data, as with Base64-encoded requests[19].

The attack results are experiments, not hypotheses[19].
The strongest jailbreaks successfully attack almost all prompts for these models[19].
An adaptive attack, which succeeds on a prompt if any of its 28 evaluated attacks succeeds, reached 1.00 for both GPT-4 and Claude v1.3 in the curated-dataset results table[19].

The authors argue for safety-capability parity, meaning safety mechanisms must be as sophisticated as the model, because a filter that cannot decode Base64 cannot flag Base64 attacks[19].
They also argue that scaling alone will not fix competing objectives and may worsen mismatched generalization, a hypothesis they could only confirm indirectly because the models are proprietary[19].

## Poisoned data, models and packages

Data poisoning means an attacker changes the data a model learns from, so the model learns behaviour its builders did not intend[20].
In split-view poisoning, the content behind a URL in a dataset index can change between the curator's indexing and the client's download, and the attacker buys expired domains to control that content[20].
Frontrunning poisoning targets snapshot-based data such as Wikipedia, where a malicious edit timed just before the snapshot stays in it even if it is reverted later[20].
The authors estimate that for $60 USD they could have poisoned 0.01% of LAION-400M or COYO-700M in 2023, which shows feasibility, not the effect on model accuracy[20].
Timing a Wikipedia edit is a matter of predicting when the snapshot reads each article, and the authors' estimate of the resulting poisoning rate is a conservative feasibility figure, not a measured effect[20].

Malicious packages are a separate route: the December 2022 PyTorch attack used a malicious torchtriton package on PyPI that shadowed a legitimate PyTorch-nightly dependency and exfiltrated data[5].
Spracklen et al. found that code-generating LLMs recommend packages that do not exist, and an attacker who registers such a name with malicious code can reach users the model misleads; the paper did not test this attack[21].
Across 16 models and 576,000 code samples, hallucinated packages averaged at least 5.2% for commercial models and 21.7% for open-source models[21].
Fine-tuning cut DeepSeek's hallucination rate from 16.14% to 2.66%, but lowered its HumanEval pass@1 from 51.4% to 25.3%[21].

## The OWASP Top 10 for LLM applications and the incidents behind it

The OWASP Top 10 for LLM Applications 2026 ranks ten risks, weighting practitioner votes about three-quarters and incident data about one-quarter[5].
Its scope ends where the model becomes an actor with tools and memory, which the OWASP Top 10 for Agentic Applications covers[5].

- LLM01 Prompt injection: untrusted input alters behaviour because instructions and data share one token stream, the pattern covered in the section on injection[5].
- LLM02 Sensitive information disclosure: secrets leak through outputs, traces, logs and embeddings[5].
- LLM03 Excessive agency: damage follows from excess functionality, permissions or autonomy given to an agent[5].
- LLM04 Supply chain: models, adapters and packages can be tampered with, and AI assistants invent package names that attackers can register[5].
- LLM05 Data and model poisoning: manipulated training data can plant hidden triggers[5].
- LLM06 Unbounded consumption: uncontrolled inference drives up cost and causes loss of availability[5].
- LLM07 Misinformation: false output is trusted and acted upon[5].
- LLM08 Hidden context exposure: system prompts and tool schemas should be assumed discoverable and should hold no secrets[5].
- LLM09 Vector and embedding weaknesses: similarity search can leak, poison or jam retrieval without malicious instructions[5].
- LLM10 Improper output handling: unvalidated model output reaches shells, browsers or SQL, the output side of the injection root cause[5].

The torchtriton supply-chain attack is explained in the section on poisoned data, models and packages.
A trusted-surface example is a poisoned GitHub issue that led an MCP-connected agent to leak private repositories[5].

## Side by side: approaches to defending LLM agents and to AI in offense and defense

The table compares the main approaches to defending LLM agents against prompt injection[17].
Read down the table to see which approaches are heuristic and which isolate untrusted data from the parts of an agent that act.

| Approach | What it addresses | Why it works | Limitation it fixes or leaves | Utility cost | Evidence type |
|---|---|---|---|---|---|
| Prompt-level instructions and filters | Injected text reaching the model | Model is trained or prompted to resist it | Heuristic, so no guarantees | Not rated | Conceptual discussion[17] |
| Action-selector | Actions chosen from untrusted input | Tool outputs never reach the model | Fixed actions only, so nothing else is possible | High | Proof by design[17] |
| Plan-then-execute | Injection changing chosen actions | Plan is fixed before untrusted data is read | Injection can still alter tool parameters | Medium | Proof by design[17] |
| Dual LLM | Untrusted text reaching a tool-using model | Quarantined model has no tools | Quarantined model can still be injected | Medium | Proof by design[17] |
| Map-reduce | One malicious item affecting others | Items processed in isolation | A malicious item can still mislead its own output | Medium | Case study[17] |
| Context-minimisation | Injection in the user's own prompt | Prompt removed from context after use | Retrieval step can still be manipulated | Low to medium | Case study[17] |
| Code-then-execute | Untrusted data steering control flow | Agent writes a program, so data does not pick the steps | Injected text can still reach parameters | Medium to high | Proof by design[17] |
| Least privilege and tool scoping | Damage an injected agent can do | Limits actions to the user's own rights | Injection within permitted scope still works | Low | Recommended practice[17] |
| Human approval | Sensitive actions | A person reviews each consequential action | Fatigue and stealthy exfiltration | High for frequent actions | Hypothesis[17] |
| Sandboxing and isolation | Code execution and outbound access | Limits what a compromised action can reach | Leakage through allowed outputs | Low to medium | Recommended practice[17] |

## A practical checklist for LLM agent builders, and open questions

Before building an agent, list the data it can read, the tools it can call, and the inputs it receives from people or systems you do not control.

- Treat all untrusted input as untrusted, and constrain the agent so that once it has ingested such input, that input cannot trigger consequential actions[17].
- Minimise tool permissions and scope credentials to the user the agent acts for[17].
- Separate processing of untrusted data from privileged actions, for example with a plan-then-execute or dual-LLM design[17].
- Require user confirmation for sensitive actions, since a vigilant user can still miss stealthy attacks[17].
- Limit outbound channels, since outputs should not exfiltrate sensitive information, for example via embedded links[17].
- Validate tool calls and model outputs before they reach any system[5].
- Verify that packages the model names exist and are trusted before installing them[5].
- Vet dependencies and models, log and monitor, and cap consumption with rate limits and spending caps[5].

Several open questions remain.
There is no standard secure design framework for AI agents yet[7].
Restrictive designs cost utility, because the agent cannot act on what untrusted data says[17].
The SoK authors take an optimistic view that AI holds significant potential to enhance cybersecurity, but they also state that AI may fail[7].
The evidence is thin, since most results come from benchmarks, competitions and vendor reports rather than long-term field studies.

## Summary and check-your-understanding questions

Attackers want to steal data, gain control of systems, make money through fraud or ransom, spy, disrupt services, or abuse computing resources.
Greshake et al. argue that LLM-integrated applications blur the line between data and instructions, so text an attacker plants in retrieved content can act as a command[18].
A plan-then-execute agent fixes its tool calls before it reads untrusted data, so injected text cannot force a tool outside that plan[17].
Slopsquatting is an attack in which an adversary publishes a malicious package under a name an LLM invented, so users who trust the generated code install it[21].

- Proven by design: a plan-then-execute agent cannot run tools outside its fixed plan, though injections in the user prompt remain possible[17].
- Shown by experiment: indirect injection affected synthetic applications and Bing Chat[18].

## References

1. courses (n.d.). [*Threat Modeling*](https://web.cecs.pdx.edu/~dmcgrath/courses/F26/introsec/threat-modeling.html). web.cecs.pdx.edu (institutional).
2. Anthropic (2025). *Disrupting the first reported AI-orchestrated cyber espionage campaign*. Anthropic report and blog post, Nov 13, 2025.
3. OWASP (2025). *OWASP Top 10:2025 Introduction*. OWASP Top 10:2025 (web documentation).
4. owasp.org (n.d.). [*A01 Broken Access Control*](https://owasp.org/Top10/2021/A01_2021-Broken_Access_Control). owasp.org (official).
5. Wilson, S., Lambros, K. R., James, R., Jr, E. G., Huang, K., Smith, A., Sotiropoulos, J., Amorelli, S., Jeswani, S., Roxberry, M., et al. (2026). [*OWASP Top 10 for Large Language Model Applications*](https://doi.org/10.5281/zenodo.22109014). Zenodo (CERN European Organization for Nuclear Research). Cited at pages 5, 7, 10, 13, 16, 17, 18, 23, 27, 28, 31, 33, 38, 43, 46, 50, 55, 96, 97.
6. Czybik, S., D., K., Josiane, A., Heubl, P., Nold, J. M., Rieck, K. (2025). [*A Large-Scale Study of Personalized Phishing using Large Language Models*](https://www.usenix.org/system/files/conference/usenixsecurity26/sec26_prepub_czybik.pdf). USENIX Security Symposium.
7. Potter, Y., Guo, W., Wang, Z., et al. (2025). *Frontier AI's Impact on the Cybersecurity Landscape*. arXiv preprint 2504.05408. Cited at pages 1, 2, 3, 6, 7, 8, 9, 12, 17, 18.
8. insidedefense.com (n.d.). [*Report: Cyber threat actors embracing use of generative AI, especially for info ops*](https://insidedefense.com/insider/report-cyber-threat-actors-embracing-use-generative-ai-especially-info-ops). insidedefense.com (press).
9. sentinelone.com (n.d.). [*Prompts as Code & Embedded Keys | The Hunt for LLM-Enabled Malware*](https://www.sentinelone.com/labs/prompts-as-code-embedded-keys-the-hunt-for-llm-enabled-malware). sentinelone.com (commercial).
10. projectzero.google (2024). [*From Naptime to Big Sleep: Using Large Language Models To Catch Vulnerabilities In Real-World Code*](https://projectzero.google/2024/10/from-naptime-to-big-sleep.html). projectzero.google (official).
11. Valentine, D. (2026). *Be skeptical of milestone announcements by young AI startups*. LessWrong, Feb 19, 2026.
12. XBOW (2025). *The Road to Top 1: How XBOW Did It*. XBOW company blog, June 24, 2025.
13. DARPA (2025). *AI Cyber Challenge marks pivotal inflection point for cyber defense*. DARPA news release, Aug 8, 2025.
14. Zhang, C., Park, Y., Fleischer, F., et al. (2026). *SoK: DARPA's AI Cyber Challenge (AIxCC): Competition Design, Architectures, and Lessons Learned*. arXiv preprint 2602.07666.
15. Chang, O., Liu, D., Metzman, J. (2024). *Leveling Up Fuzzing: Finding more vulnerabilities with AI*. Google Security Blog, Nov 20, 2024.
16. Lohn, A. (2025). *Anticipating AI's Impact on the Cyber Offense-Defense Balance*. CSET report, May 2025.
17. Beurer-Kellner, L., Buesser, B., Creţu, A., Debenedetti, E., Dobos, D., Fabian, D., Fischer, M., Froelicher, D., Grosse, K., Naeff, D., et al. (2025). *Design Patterns for Securing LLM Agents against Prompt Injections*. arXiv preprint 2506.08837. Cited at pages 2, 3, 4, 5, 16, 17.
18. Greshake, K., Abdelnabi, S., Mishra, S., Endres, C., Holz, T., Fritz, M. (2023). *Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection*. arXiv preprint 2302.12173. Cited at pages 1, 2, 3, 4, 6, 7, 8, 9, 11.
19. Wei, A., Haghtalab, N., Steinhardt, J. (2023). *Jailbroken: How Does LLM Safety Training Fail?*. arXiv preprint 2307.02483. Cited at pages 1, 3, 4, 6, 7, 8, 9, 10.
20. Carlini, N., Jagielski, M., Choquette-Choo, C. A., Paleka, D., Pearce, W., Anderson, H., Terzis, A., Thomas, K., Tramèr, F. (2023). *Poisoning Web-Scale Training Datasets is Practical*. arXiv preprint 2302.10149. Cited at pages 1, 2, 4, 11.
21. Spracklen, J., Wijewickrama, R., Sakib, A. H. M. N., Maiti, A., Viswanath, B., Jadliwala, M. (2024). *We Have a Package for You! A Comprehensive Analysis of Package Hallucinations by Code Generating LLMs*. arXiv preprint 2406.10279. Cited at pages 1, 2, 7, 13.
