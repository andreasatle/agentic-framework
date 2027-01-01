# Designing Products Around AI: A Tutorial on User Experience, Human Oversight, Trust, Interfaces and Measurement for Language-Model Applications

## Why designing around AI is a different problem

A product built on a language model cannot be designed like deterministic software, because its outputs are uncertain, differ between runs and fail in ways users cannot predict[1, 2].
The guidelines for human-AI interaction therefore ask designers to make clear what the system can do, how well it does it, and how often it may be wrong[2].
The authors of the field study call the boundary of AI's abilities a 'jagged technological frontier', because AI can help a lot on some tasks and hurt on neighbouring ones[1].
In a field experiment with 758 consultants at Boston Consulting Group, AI raised performance on tasks inside the frontier, but on a complex task outside it, AI users were 19% less likely to produce correct solutions[1].
The central design question is how to get users to rely on the AI exactly as much as it deserves.
This document answers six questions: how to set expectations, how to handle editing and correction, what to automate, how to show confidence and sources, which interface to choose, and how to measure whether the feature helps.

## Setting expectations for uncertain output

Users form expectations about what an AI feature can do, and those expectations can differ from what the feature actually does.
The first initial-phase guideline for human-AI interaction is to make clear what the system can do and to help users understand what it is capable of doing[2].
A second is to make clear how well the system can do what it can do, and to help the user understand how often the AI system may make mistakes[2].
A usability study of GitHub Copilot, a code-generation tool built on a large language model, shows the gap in practice[3].
In a within-subjects study of 24 participants, Copilot did not necessarily reduce task completion time or increase the success rate, even though benchmarks had reported strong results[3].
Yet 19 of 24 participants preferred Copilot because it gave a useful starting point, and the failures came from users struggling to understand, debug and trust generated code[3].

Perceived benefit is also an unreliable guide to measured benefit.
In a randomized controlled trial with 16 experienced open-source developers completing 246 tasks, each task was randomly assigned to allow or disallow AI tools[4].
Before the tasks, developers forecast a 24% speedup and afterwards estimated a 20% speedup, but with AI allowed, tasks took 19% longer[4].
The study measures this as relative time change, $S = \frac{E[T_{\text{AI}}]}{E[T_{\text{no AI}}]} - 1$, where $E[T_{\text{AI}}]$ is the expected completion time with AI allowed and $E[T_{\text{no AI}}]$ is the expected completion time with AI disallowed[4].
Negative values of $S$ are speedups and positive values are slowdowns, so $S = +0.19$ means tasks took 19% longer with AI allowed[4].
Developers' forecasts of issue times were informative, but their expectations about whether AI helped were reversed[4].
Forecasts and self-reports therefore have to be checked against measured behaviour, because a user who feels faster may not be faster.
This was one small trial on mature repositories that developers knew well, so the size of the effect is specific to that setting[4].

![Bar chart of Size of change in task completion time (%). Forecast before tasks: Faster (speedup) 24%; Estimated after tasks: Faster (speedup) 20%; Measured with AI allowed: Slower (took longer) 19%.](https://atle.dev/static/agentswarm/ai-products/expectation-vs-measured-time.svg)
*Figure 1. Developers forecast a 24% speedup and afterwards estimated a 20% speedup, but measured tasks took 19% longer with AI allowed. The expected change was a speedup, while the measured change was a slowdown.*

In practice, state the capabilities and limits at first use, and show what the feature cannot do, such as which task types it handles poorly.
Avoid over-promising in onboarding copy, because the gap between expectation and experience is where trust is lost.
Measure the behaviour you want to change, and compare it with what users say they gained.

## Editing, undo, correction and failing gracefully

Users will make mistakes with an AI feature, and the AI will too, so the design goal is to make errors cheap to notice and fix.
AI output is probabilistic, so errors are expected, not exceptional, and the question is how much they cost[5].
Amershi et al. list 'when wrong' guidelines: make it easy to dismiss undesired services, make it easy to edit, refine or recover when the system is wrong, scope services when in doubt, and make clear why the system did what it did[2].

Undo for AI actions means that every change an AI makes can be reversed easily and in one step[5].
Reliable undo also changes behaviour, since people are more willing to try an AI feature when they can get back to where they were[5].
Practical rules are to put Undo next to the AI change, make one AI action one undo step, keep the pre-AI original, and say before an irreversible action runs that it cannot be undone[5].

Maksom et al. propose the Repairable Generative Interaction framework, a conceptual proposal that has not been tested with users, to structure recovery from a generative breakdown[6].
Its stages can repeat or be skipped: detect the breakdown, locate the affected objects, interpret the gap between intended and generated states, make a bounded correction, restore a coherent task state, and keep a trace of what changed[6].
The authors state that the framework has not been empirically validated[6].

Benner et al. compared recovery strategies for chatbot service breakdowns in a short paper with two studies run online[7].
In the first study, with 180 participants, the action-focused Repair strategy significantly improved recovery quality and service perception, whereas the explanation-only Inform strategy had little benefit alone[7].
The second study, with a generative chatbot, is preliminary: its pre-test had 20 participants, and generative recovery raised resolution success in complex interactions but may demand higher cognitive effort from users[7].

- Edit in place, so the user corrects the affected sentence or cell rather than regenerating everything[5].
- Put undo next to the change, and make one AI action one undo step[5].
- Limit reversibility to a stated scope, and warn before actions that cannot be undone[6].
- Offer a repair action, such as a rephrase request or a set of options, rather than an apology alone[7].
- Provide an escalation path to a person when the system cannot resolve the problem safely[6].

## Waiting and streaming

Delivery is a design choice as well as content: the same answer can stream word by word or appear at once from a store[8].
The labour illusion is the finding that people credit a service more when they can see the work behind it, even when the results are identical[8].
The evidence below comes from natural experiments on a public arena and on everyday ChatGPT logs, reported in a preliminary arXiv preprint[8].

A replay serves a stored earlier answer at once, instead of generating a fresh answer that is written out on screen[8].
For repeated opening prompts, the platform randomly drew either a fresh answer or a stored earlier answer from the same model[8].
Because the draw is random within each prompt, the difference in outcomes between fresh and replayed answers to that prompt is attributable to delivery rather than to the question.
The limit is that this holds for one arena, and for prompts asked repeatedly, which are shorter and more often suggested or assigned than the average prompt[8].
Within the same prompt, a replay lowered an answer's chance of winning a decisive blind vote by 25.8 percentage points[8].
The same stored text won 57% of its decisive votes when streamed and 29% when replayed[8].
Voters also called replays less complete and more often incorrect[8].

![Bar chart of Share of decisive blind votes won by the same stored text (%). Streamed: 57%; Replayed: 29%.](https://atle.dev/static/agentswarm/ai-products/streamed-vs-replayed-votes.svg)
*Figure 2. The text is identical in both bars; only the delivery differs.*

Provider congestion also slowed streamed answers, and the second assumption behind the estimates is that congestion affects what visitors do only through the time the answer takes[8].
Slower answers earned no detectable net credit in the vote, but a slower first exchange made visitors less likely to ask a follow-up question[8].
In everyday ChatGPT use, replies slowed by congestion also made users less likely to continue[8].

- Stream by default, and test replay at a readable pace rather than hiding latency behind instant cached text[8].
- Watch follow-up rate as an engagement signal, because a preference vote may not register the cost of a slow answer[8].
- Treat preference votes as judgements of delivered answers, not of text alone[8].

These results come from one arena in a blind-vote setting and from a preliminary preprint, so they should be replicated before being treated as settled.

## Human in the loop: what to automate, suggest or leave to a person

Delegation can be seen as a ladder with five rungs: the person works alone, the AI suggests and the person decides, the AI acts once the person approves, the AI acts and then reports, or the AI acts autonomously.
A copilot suggests code while the person keeps driving the work, whereas a coding agent carries out actions a developer could, such as editing files and running code[9].
In a controlled study of regular GitHub Copilot users, agents raised task correctness from 25% to 60% in the reported means, which the paper calls a 35% increase[9].
User effort fell from 25.1 minutes with copilots to 12.5 minutes with agents[9].
Yet participants found it hard to understand what the agent had done, and their work shifted towards reviewing its actions[9].
In a staggered rollout of a generative AI chat assistant, access to AI assistance raised issues resolved per hour by 15% on average across 5,172 customer support agents[10].
The gains were largest for less experienced and lower-skilled agents, while the most experienced agents saw small gains in speed and small declines in quality[10].
The tool gives agents real-time suggestions, and they remain free to ignore or edit them[10].
The goal for a mixed system is complementary performance, where the human-AI team is more accurate than either the human alone or the AI alone.
With $A_H$ the accuracy of the human alone, $A_{AI}$ the accuracy of the AI alone and $A_{T}$ the accuracy of the team, complementary performance means $A_{T} > \max(A_H, A_{AI})$[11].
In the study by Bansal et al., the team performed better than the human alone and the AI alone on every task[11].
Explanations added no benefit beyond showing the AI's confidence, and they increased reliance on the AI even when it was wrong[11].
Deskilling is the loss of competence through lack of practice, and an assistant that takes over a task can remove the practice that keeps people skilled[12].
The author proposes 'Human Goes First', in which the AI's output is withheld until the user has formed an independent assessment[12].
This is a design position with limited evidence, drawn from a 15-participant navigation study that the author says is too small for statistical significance.
A decision rule follows: ask how costly an error is (stakes), whether the action can be undone (reversibility), how long checking takes (verification cost), how expert the user is, and how well the user can judge the output.
When stakes are high, the action is irreversible, or the user cannot judge the output, keep the person in charge and move down the ladder.
When the action is reversible, checking is cheap and the user can judge the output, acting and then reporting is reasonable.

![Vertical ladder with five rungs from person works alone at the bottom to AI acts autonomously at the top. One arrow points down for high stakes, irreversible or unjudgeable tasks, and one points up for reversible, cheap-to-check tasks.](https://atle.dev/static/agentswarm/ai-products/delegation-ladder.svg)
*Figure 3. Read the ladder from the person alone up to full AI autonomy; the arrows show which task conditions push the design down or up.*

## Automation bias, overreliance and tired reviewers; when to ask for approval

Automation bias is the tendency to accept an automated suggestion even when it is wrong[13].
Skitka and colleagues distinguish two errors it produces: errors of commission, where a person follows automated advice despite more valid indicators that it is wrong, and errors of omission, where a person fails to act because the tool did not prompt them[13].
Complacency names insufficient monitoring of automation output, but there is no general agreement on what it means, and the term casts the operator as at fault[13].

A systematic review of automation bias in clinical decision support found that workload, time constraint and task complexity pressurise cognitive resources, and that trust and confidence also mediate it[14].
Mitigators include training, emphasising user accountability, the position of advice on the screen, and updated confidence levels attached to the output[14].
This evidence comes mostly from clinical and laboratory work, so it shows associations rather than tested product rules.

Alberdi and colleagues argue that overreliance hides several distinct mechanisms, so training or procedure changes alone do not address all of them[13].
Their analysis is a descriptive framework from case work on computer-aided mammography, so its mechanisms are hypotheses rather than tested effects[13].

Cognitive forcing designs make the user reason before or while seeing the AI output.
Buçinca and colleagues ran an experiment with 199 participants comparing three such designs with two simple explanation displays and a no-AI baseline[15].
The forcing designs significantly reduced overreliance, but participants rated them least favourably, and the benefit was larger for participants high in need for cognition[15].

Explanations alone did not reliably help: in a study with about 100 participants per condition, explanations did not significantly improve team accuracy over showing the model's confidence[11].
Explanations of the top prediction improved accuracy when the AI was right but worsened it when the AI was wrong[11].

Direct experiments on reviewer fatigue in language-model products are thin, so the evidence here comes from workload and time-pressure findings and from approval-burden findings in agent studies.
The authors of a controlled coding-agent study note the challenge of ensuring users adequately understand agent behaviours[9].

- Require approval for irreversible or high-stakes actions, and let the system act with a report for low-stakes, reversible ones.
- Avoid approval prompts so frequent that people click through them without reading.
- Where the decision matters, show the AI's answer after the person has formed their own judgement.
- Track override and acceptance rates per task type, since an acceptance rate near 100% may signal complacency rather than quality.

## Showing confidence and sources so trust matches reliability

Calibrated trust means that reliance is high when the AI's answer is right and low when it is wrong.
This is a definition rather than a finding of any study, so the design question is how to make what the system shows signal when it is likely to be wrong.
Kim et al. (2024) ran a pre-registered experiment (N=404) in which participants answered yes-or-no medical questions with or without answers from a fictional LLM-infused search engine[16].
Answers were unhedged, or hedged in the first person ("I'm not sure, but it seems...") or from a general perspective ("It's not clear, but..."), and the AI was correct on half the questions[16].
First-person uncertainty lowered confidence in the AI's answers and raised accuracy, and it reduced overreliance on incorrect answers without eliminating it[16].
The general-perspective wording had weaker effects that were not statistically significant[16].
The measures included agreement with the AI, self-reported confidence in its answer on a five-point scale, and accuracy[16].
The AI in that study had low accuracy and expressed uncertainty often in a poorly calibrated way, which the authors list as a design choice that may have affected results[16].

Liu et al. (2023) audited four commercial generative search engines with human annotators, defining citation recall as the share of statements fully supported by their citations and citation precision as the share of citations that support their statement[17].
Averaged over systems, only 51.5% of generated statements were fully supported by citations and 74.5% of citations supported their statement[17].
Responses were rated fluent and helpful, and citation precision was inversely correlated with perceived utility, so the most helpful-looking answers often had weak verifiability[17].
A citation can raise trust without raising correctness, because a link signals that a claim was checked even when the link does not support it.
Explanations do not automatically help either: in one study of AI-assisted decisions, explanations increased reliance on the AI even when it was incorrect, and team accuracy was no better than showing the AI's confidence[11].
Buçinca et al. (2021) compared cognitive forcing functions, which are interventions applied at decision-making time to disrupt heuristic reasoning, with simple explainable AI conditions and a no-AI baseline (N=199)[15].
The forcing designs reduced overreliance more than the simple explainable AI conditions, but participants rated them least favourably[15].

The following recommendations are our own practical judgement and were not tested in these studies.
Tie first-person uncertainty wording to the model's real uncertainty, and test it in your own setting before release.
Attach citations at statement level so a user can check each claim quickly, and keep the link between a statement and its source when the text is edited.
Test displays with real users for calibration, meaning whether reliance follows correctness, rather than asking only whether they are satisfied.

## Choosing an interface: chat, inline suggestions or background agents

Each interface asks something different of the user, and the choice decides how much of the work the person keeps.
Inline suggestions appear as completions while the user types, and the user decides whether to accept them[9].
In a study of GitHub Copilot, acceptance rate (accepted suggestions divided by shown suggestions) predicted perceived productivity better than measures of how long accepted code persisted[18].
Suggestions need only be a useful starting point, not correct, for the tool to add value[19].
Chat asks the user to write prompts, and prior work reports that providing sufficient context through prompting is a recurring challenge for chat-based interactions[9].
In a usability study of 24 developers, most preferred Copilot, yet it did not reduce task time or raise success, and participants struggled to understand, edit and debug generated code[3].
Background agents act on a natural language task description, executing the same kinds of actions a developer can[9].
In a controlled study of 20 students, agents raised task correctness to 60% from 25% with copilots, and cut user effort on correct solutions from 25.1 to 12.5 minutes[9].
Participants, however, found agent actions harder to understand, and debugging shifted toward overseeing what the agent had done[9].
The gains are not universal, and they depend on the user.
In a randomized trial, experienced developers working on mature projects they knew well were 19% slower with AI tools, although they expected to be faster[4].
In a customer-support field study, the largest gains went to less experienced agents[10].
For routine work the user can check at a glance, start with inline suggestions.
For unfamiliar tasks, where a starting point matters most, prefer chat.
Use a background agent only for well-specified tasks with a low cost of error, and only when the user can review the result.
For experts working in code they know well, measure before adopting any interface.

## The main approaches side by side

The options differ in what the user does, what they gain and risk, and how strong the evidence behind them is.

| Option | What the user does | Strengths | Main risk | Evidence (strength) | Prefer when |
|---|---|---|---|---|---|
| Inline suggestion | Accepts, edits or rejects completions while writing | Acceptance rate is the measure most associated with perceived productivity | Accepted code that later proves wrong | Telemetry and survey of Copilot users (correlational) | Frequent completions whose acceptance can be tracked[18] |
| Chat | Writes prompts and reviews the answer | A useful starting point for unfamiliar tasks | Prompt-writing and debugging effort; code that is hard to understand | Usability study, 24 participants (controlled, small) | Unfamiliar tasks where a draft helps[3] |
| Background agent | Gives the agent a task, then reviews what it did | Reduces user effort; lets users complete more tasks | Users struggle to understand agent actions | Controlled study, 20 students (copilot vs agent) | Our own judgement, not stated in the study: tasks the user can review after the agent runs[9] |

| Approach | What is measured | Strength | Main risk | Evidence (strength) | Prefer when |
|---|---|---|---|---|---|
| Explicit feedback | Thumbs, ratings and surveys the user chooses to give | Clear and directly interpretable | Captures only 1 to 3% of interactions, skewed to extremes | Practitioner blog (opinion) | Judging a finished answer, alongside implicit signals[20] |
| Implicit feedback | Rephrasing, edits, copying, abandonment, return and escalation | Covers every interaction without user effort | Noisy; no single signal is definitive | Practitioner blog (opinion) | Finding where a feature fails, by intent category[20] |
| Productivity study | Task time and self-reported productivity | Tests real work against perception | Small samples; perception can diverge from time | Randomized trial (experienced developers); Copilot survey with telemetry | Judging time on real tasks[4, 18] |

First-person uncertainty wording ('I'm not sure, but...') reduced agreement with incorrect answers and raised accuracy in a pre-registered experiment with 404 participants[16].
Only 51.5% of generated statements were fully supported by their citations in an audit of generative search engines[17].
Cognitive forcing, which makes users deliberate before seeing the answer, reduced overreliance, but users liked those designs least[15].

## Learning from feedback and measuring whether the feature helps

Explicit feedback, such as thumbs buttons, star ratings and surveys, reaches few users, since it captures only 1 to 3% of interactions and skews toward extreme experiences[20].
Implicit feedback is read from behaviour in every interaction, such as rephrasing, abandonment, return, escalation and copying, and for generated text, editing, regenerating or discarding it[20, 21].
No single implicit signal is definitive, since a quick session may mean fast resolution or immediate frustration[20].
Grouping signals by intent category shows where the feature fails and for which users, and a small sample of explicit ratings can check that the interpretation still matches how users feel[20, 21].
Both sources are practitioner and vendor material, not controlled studies, so their figures describe practice rather than measured effects.

Field studies of real use test which behavioural measure tracks the benefit the user cares about.
In a telemetry study of GitHub Copilot, acceptance rate, the fraction of shown completions that the developer accepted, was the measure that most positively predicted perceived productivity, with a correlation of 0.24 against an aggregate productivity score[18].
Persistence measures, which check whether accepted code stays unchanged, were less well correlated than acceptance rate[18].
The authors stress that much variance stays unexplained, and that perceived productivity is not the same as faster task completion[18].
Optimising acceptance alone can reward splitting suggestions into parts, so the authors advise reading it alongside other measures[18].
In a staggered rollout of a generative AI chat assistant to customer support agents, access to the assistant raised issues resolved per hour by 15% on average across 5,172 agents, with the largest gains for less experienced workers[10].
The same study also tracked customer sentiment and requests to speak to a manager, so speed was not the only outcome measured[10].
A randomised controlled trial gives the cleanest test of perception against measurement.
In a trial of 16 experienced open-source developers completing 246 tasks, each task was randomly assigned to allow or disallow AI tools after the task was defined[4].
Developers forecast a 24% speedup and estimated a 20% speedup afterwards, but were in fact 19% slower with AI allowed[4].
A developer's sense of benefit therefore cannot replace a measured outcome.

Arena natural experiments on a public chatbot compare the same stored answer streamed or replayed instantly, and replayed answers won far fewer decisive blind votes[22].
This design covers one arena and blind-vote judgements, so its results may not transfer directly.
In practice, pick a behavioural outcome tied to the user's goal, such as issues resolved, time to completion or follow-up rate, randomise where you can, and compare perception with measurement.
Always watch quality alongside speed, because a faster result that users must later correct or escalate is not a gain.

## When not to use AI

Some tasks should stay with a person, or with no AI at all, and the evidence points to a few clear cases.
Start with the jagged frontier: in a field experiment with 758 consultants at Boston Consulting Group, AI raised performance on tasks inside the frontier, but on a task outside it AI users were 19% less likely to produce correct solutions[1].
Experienced developers who know a codebase well can also be slowed down: in a randomized trial of 16 developers on mature open-source projects, allowing AI increased completion time by 19%, although developers had forecast a 24% speedup[4].
Avoid AI where users cannot verify output, where errors are costly or irreversible, or where deskilling matters.
In a small exploratory study, navigation performance fell about 48% when assistance was removed, though the 15-person sample is too small for statistical significance[12].
A systematic review finds that automation bias is raised by workload, time pressure and task complexity[14].
Human-AI teams can also do worse than the AI alone: Bansal et al. (2020) report that in earlier studies the AI alone did better than the team[11].

- Is the task inside the frontier, and can you test that on the task itself?
- Can the user verify the output quickly, and are errors cheap and reversible?
- Do the users already know the domain well enough that AI adds little?
- Will the feature erode skills the user needs later?
- Is the team likely to do worse than the AI alone, or than the best person working alone?

The evidence is thin outside a few domains: most of it comes from coding, customer support and management consulting, so the answers for other work remain uncertain.

## Summary and questions to check understanding

The main principles are these.
Set honest expectations about what the system can do, how well it does it, and how often it may be wrong[2].
Make errors cheap to fix, with efficient correction and dismissal[2].
Stream the answer so that the work is visible, and check with real users before replacing streamed output with instant replayed text.
In one public chatbot arena, identical text won 57% of decisive blind votes when streamed and 29% when replayed instantly[8].
Delegate by stakes and verifiability, and keep a person in control where errors are costly or irreversible.
Design trust displays so that users can judge when to rely on the answer.
In a pre-registered experiment, first-person uncertainty wording such as "I'm not sure, but..." reduced overreliance on incorrect answers[16].
Choose the interface for the task, because the options differ in how much work they take over from the user.
Copilots need continuous developer input, while coding agents can autonomously plan multi-step actions[9].
Measure behaviour and outcomes rather than impressions, and sometimes do not use AI at all.

Check your understanding with these questions.

- Why can a team of human and AI perform worse than either alone?
- Why is acceptance rate a useful but incomplete metric?
- Why might explanations increase overreliance?
- When would you choose a background agent over inline suggestions?
- What do citation precision and recall measure?

## References

1. Dell’Acqua, F., McFowland, E., Mollick, E. R., Lifshitz‐Assaf, H., Kellogg, K. C., Rajendran, S., Krayer, L. J., Candelon, F., Lakhani, K. R. (2026). [*Navigating the Jagged Technological Frontier: Field Experimental Evidence of the Effects of Artificial Intelligence on Knowledge Worker Productivity and Quality*](https://policycommons.net/artifacts/60943457/navigating-the-jagged-technological-frontier/61841430). Organization Science.
2. Amershi, S., Weld, D. S., Vorvoreanu, M., Fourney, A., Nushi, B., Collisson, P., Suh, J., Iqbal, S. T., Bennett, P. N., Inkpen, K. M., et al. (2019). [*Guidelines for Human-AI Interaction*](https://doi.org/10.1145/3290605.3300233). CHI Conference on Human Factors in Computing Systems.
3. Vaithilingam, P., Zhang, T., Glassman, E. L. (2022). [*Expectation vs. Experience: Evaluating the Usability of Code Generation Tools Powered by Large Language Models*](https://doi.org/10.1145/3491101.3519665). CHI Conference Extended Abstracts on Human Factors in Computing Systems (CHI EA). Cited at page 1.
4. Becker, J., Rush, N., Barnes, E., Rein, D. (2025). *Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity*. arXiv preprint 2507.09089. Cited at pages 1, 2, 5.
5. UX Pickle (n.d.). [*Undo for AI Actions: Definition and Examples*](https://uxpickle.com/glossary/undo-for-ai-actions). uxpickle.com (guide).
6. Maksom, Z., Mohd, C. K. N. C. K., Shahbodin, F. B. (2026). [*From Trust Repair to Interaction Repairability: A Conceptual Framework for Recoverable Generative AI Experiences*](https://rsisinternational.org/journals/ijriss/download_pdf.php?id=17329). International Journal of Research and Innovation in Social Science.
7. Benner, D., Janson, A., Tan, C. (2025). [*Less is More or More is Better?*](https://alexandria.unisg.ch/server/api/core/bitstreams/80b60d14-18cd-4188-b975-889a1f508a64/content). alexandria.unisg.ch (scholarly).
8. Chen, Z., Zhu, D., Zheng, L. N. (2026). *Worth the Wait? How Response Time and Streaming Shape Judgments of Generative AI Answers and Chatbot Engagement*. arXiv preprint 2611.33050.
9. Chen, V., Talwalkar, A., Brennan, R., Neubig, G. (2025). [*Code with Me or for Me? How Increasing AI Automation Transforms Developer Workflows*](https://arxiv.org/abs/2507.08149?context=cs.SE). arxiv.org (scholarly). Cited at pages 1, 3, 4, 9, 10, 11, 13, 14.
10. Brynjolfsson, E., Li, D., Raymond, L. (2023). *Generative AI at Work*. arXiv preprint 2304.11771. Cited at pages 1, 3, 4.
11. Bansal, G., Wu, T., Zhou, J., Fok, R., Nushi, B., Kamar, E., Ribeiro, M. T., Weld, D. S. (2020). *Does the Whole Exceed its Parts? The Effect of AI Explanations on Complementary Team Performance*. arXiv preprint 2006.14779. Cited at pages 2, 3, 7, 8.
12. Noessel, C. (2026). [*Deskilling and overreliance: Two long‐term risks of AI assistance, and what designers can do about them*](https://onlinelibrary.wiley.com/doi/10.1002/aaai.70096). AI Magazine. Cited at page 1.
13. Alberdi, E., Strigini, L., Povyakalo, A. A., Ayton, P. (2009). [*Why Are People’s Decisions Sometimes Worse with Computer Support?*](https://doi.org/10.1007/978-3-642-04468-7_3). Lecture Notes in Computer Science. Cited at pages 1, 3, 4.
14. Goddard, K., Roudsari, A., Wyatt, J. C. (2011). [*Automation bias: a systematic review of frequency, effect mediators, and mitigators*](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3240751). ncbi.nlm.nih.gov (institutional).
15. Buçinca, Z., Malaya, M. B., Gajos, K. Z. (2021). *To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI in AI-assisted Decision-making*. arXiv preprint 2102.09692. Cited at pages 1, 2.
16. Kim, S. S. Y., Liao, Q. V., Vorvoreanu, M., Ballard, S., Vaughan, J. W. (2024). *"I'm Not Sure, But...": Examining the Impact of Large Language Models' Uncertainty Expression on User Reliance and Trust*. arXiv preprint 2405.00623. Cited at pages 1, 2, 3, 4, 6, 8, 10.
17. Liu, N. F., Zhang, T., Liang, P. (2023). *Evaluating Verifiability in Generative Search Engines*. arXiv preprint 2304.09848. Cited at pages 1, 2, 3, 7.
18. Ziegler, A., Kalliamvakou, E., Simister, S., Sittampalam, G., Li, A., Rice, A., Rifkin, D., Aftandilian, E. (2022). *Productivity Assessment of Neural Code Completion*. arXiv preprint 2205.06537. Cited at pages 1, 2, 4, 5, 6, 9.
19. cacm.acm.org (n.d.). [*Measuring GitHub Copilot’s Impact on Productivity*](https://cacm.acm.org/research/measuring-github-copilots-impact-on-productivity). cacm.acm.org (scholarly). Cited at page 1.
20. nebuly.com (n.d.). [*User intent and implicit feedback in AI agents: what every enterprise leader needs to know - Nebuly - The ROI platform for Enterprise AI*](https://www.nebuly.com/blog/explicit-implicit-llm-user-feedback-quick-guide). nebuly.com (commercial).
21. pmsynapse.in (n.d.). [*Implicit vs Explicit Feedback for AI Models*](https://www.pmsynapse.in/blog/implicit-vs-explicit-feedback-signals). pmsynapse.in (blog).
22. Saetab (2026). [*How Generative AI Chatbot Response Speed and Streaming Affect Preference Ratings and Engagement*](https://saetab.com/en/s/worth-wait-how-response-time-streaming). saetab.com (blog).
