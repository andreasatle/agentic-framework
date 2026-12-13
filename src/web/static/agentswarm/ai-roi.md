# Getting Real Returns from AI: A Tutorial for Business Leaders

## The question and the gap between hype and results

Some companies get real returns from AI while most do not, and this tutorial asks why[1].
Answering it requires separating a task-level gain, where one person does one task faster or better, from a business-level return, where money shows up on the profit and loss statement (the P&L)[2, 1].
The research suggests the first does not automatically become the second[2].

Two headline claims dominate the debate, and they deserve different weight.
The first is that about 5% of AI pilot programs achieve rapid revenue acceleration, while the vast majority stall with little to no measurable P&L impact[1].
The figure comes from an MIT report based on 150 leader interviews, a survey of 350 employees and an analysis of 300 public AI deployments, and the reader meets it through a news interview with the lead author[1].
Success in that research is defined as rapid revenue acceleration[1].
The second is that by some estimates more than 80% of AI projects fail, twice the failure rate of non-AI IT projects[3].
The estimate's source and method are not stated, so treat it as unverified.
The RAND study behind a related article interviewed 65 experienced practitioners to identify causes of failure, not to measure how common failure is[3].

The wider research is more useful than either headline.
Randomized trials, natural experiments and large surveys show that task-level gains are large and uneven, with the biggest gains often going to less-experienced workers[2].
Firm-level studies find that these gains do not automatically become measurable productivity or wage effects, because adoption is uneven and complementary investments matter[2].
The rest of this tutorial covers the evidence on returns, field experiments, readiness, ROI measurement, stalled pilots, governance and where to invest, ending with a summary and self-check questions.

## What the evidence says about actual returns

The research pattern is consistent: AI raises average task performance, but the gains are large and uneven, and they do not automatically become firm-level productivity or wage effects[2].
Adoption is uneven, complementary investments matter, and the workers most exposed to substitution are not the workers who capture augmentation benefits[2].

Research designs differ in how much they can prove.
A randomized trial assigns people to treatment or control groups by chance, and it shows effects on specific tasks in controlled settings[2].
A natural experiment exploits differences that the researchers did not set, such as a staggered rollout or an employer's policy choice[2].
Surveys and interviews show what people report or believe, which is useful for understanding adoption[2].

A Danish study used two adoption surveys covering 25,000 workers across 7,000 workplaces, comparing employers with different AI policies[2].
Using difference-in-differences estimation and employer policies as quasi-experimental variation, the researchers found precise zeros across every occupation studied[2].
Average time savings of 2.8 percent came with weak wage pass-through, and the study found no measurable change in pay or employment[2].
For a manager, a time saving is not automatically a pay or headcount saving.

Who benefits most is the clearest finding across studies.
In the customer-support study, the least-experienced agents gained the most, roughly 34 percent in issues resolved per hour, while experienced agents gained little[2].
In a National Bank of Slovakia field experiment, lower-skilled workers gained most in quality, while higher-skilled workers mainly gained time[2].
Micro and small enterprises showed no statistically significant productivity effect, while medium and large firms captured most of the benefit[2].

Quality stagnates or worsens in specific conditions.
On a complex managerial task outside the model's frontier, subjects with AI were 19 percent less likely to produce correct solutions[2].
Writers who anchored on AI suggestions raised average quality but narrowed the range of creative outcomes[2].
In a randomized trial with 16 experienced open-source developers, AI increased task times by 19 percent, although developers estimated it had saved 20 percent[2].

Early-career employment evidence points the same way, but it is weaker.
The Canaries study reports a 6 percent employment decline from late 2022 to July 2025 for workers aged 22 to 25 in the most AI-exposed occupations, while older workers saw a 6 to 9 percent increase[2].
This is observational labour-market data, not an experiment, and Nunn at The Budget Lab found no strong evidence of impacts as of yet[2].

The '95% of pilots fail' claim deserves little precision.
The reader meets it second-hand, through a Fortune news report on an MIT NANDA report[1].
The sample was 150 interviews with leaders, a survey of 350 employees and an analysis of 300 public AI deployments[1].
The report says about 5% of AI pilot programs achieve rapid revenue acceleration, and the vast majority stall, delivering little to no measurable impact on P&L[1].
So the 95% figure is a share of a dataset under one narrow definition of success, not a measured national failure rate.
By some estimates, more than 80 percent of AI projects fail, twice the rate of failure for information technology projects that do not involve AI[3].

## What field experiments show: the customer-support study

A field experiment compares people who receive a treatment with people who do not, which separates the treatment's effect from other changes over time.
The study follows the staggered introduction of a generative AI chat assistant to 5,172 customer support agents[4].
Access depended on onboarding bottlenecks and a limited licence budget, so agents on the same team received access at different times[4].

The method is difference-in-differences, which compares the change in output for agents after they gained access with the change over the same months for agents not yet given access[4].
Fixed effects are controls for each agent or each month, so that differences between agents, or seasonal shifts over time, do not confound the comparison[4].
Because two-way fixed-effects estimators can be biased when effects change over time, the authors also use an event study estimator from Sun and Abraham (2021), which shows the effect month by month[4].

The main outcome is resolutions per hour, the number of chats an agent successfully resolves in an hour, which combines speed, multitasking and resolution[4].
With agent and tenure fixed effects, access to AI raised resolutions per hour by 0.30 chats, or 15.2%, an effect that appeared in the first month and persisted[4].
Handle time fell by 3.7 minutes (8.5%), while resolution rate and customer satisfaction showed no economically meaningful change[4].

The gains were very uneven across agents[4].
Agents in the lowest pre-treatment skill quintile gained about 36% in resolutions per hour, while the most skilled showed no productivity increase[4].
Agents with less than a month of tenure gained 0.7 resolutions per hour, and the most experienced showed no effect on this measure[4].
For the highest-skilled agents, resolution rates and customer satisfaction fell slightly, which is a measured quality decline[4].
The authors' hypothesis is that AI exposes lower-skill workers to top performers' practices, while top performers gain little from their own best practices; this is an interpretation, not a directly measured mechanism[4].
Agents with two months of tenure and AI access performed as well as agents with more than six months without it[4].

To test learning, the authors compared agents' performance during software outages, when the tool gave no suggestions, with their pre-AI baseline[4].
Agents exposed to AI handled chats faster during outages, and the effect grew with exposure, which the authors read as durable learning, although outage chats were few and not randomly assigned[4].
Gains were largest for relatively uncommon problems, where agents have had less first-hand experience, with handle time falling 14% for the 75th to 90th percentile of rarity[4].
Customer sentiment rose by 0.18 points, about half a standard deviation, and requests to speak to a manager fell by roughly 25% from a baseline of about 6 percentage points[4].

Robustness checks included alternative difference-in-differences estimators, which gave similar or larger effects, and clustering at different levels, which changed standard errors only slightly[4].
Clustering means allowing for results that are correlated within a group, here within an agent, so that standard errors, the measure of how precise an estimate is, are not overstated[4].
An instrumented estimate using team-level adoption gave a larger effect of 0.55 chats per hour[4].

The study's scope is limited to one company, one occupation and one AI tool, with medium-run effects within a single firm[4].
The authors state that the findings should not be generalised across occupations and AI systems[4].
Open questions remain on whether top performers, whose chats train the model, will keep contributing if they over-rely on suggestions, so the authors suggest compensation for training contributions, which is their hypothesis[4].

## Readiness: data, processes, skills and governance

In this tutorial, AI readiness means the ability to deploy AI that is tied to strategic objectives, built on reliable data, compliant with privacy, security and regulatory requirements, and sustainable in daily operations rather than just in pilots[5].
This definition and the guidance below are practitioner advice, not findings from experiments[5].

Data quality comes first because AI learns from examples, so flawed examples produce flawed patterns[5].
If the data behind AI-driven pricing, forecasting or customer service is incomplete, inconsistent or poorly governed, even the most advanced platform gives unreliable results[5].
In one illustrative case, a county chatbot trained on outdated pages and conflicting FAQs was fast but wrong often enough to erode trust, and it improved only after the team built a single curated knowledge base[5].
Before funding a pilot, a leader should ask which systems and fields will feed the model, how complete they are, and where errors sit[5].

Processes matter because a tool pays off only when the surrounding workflow can absorb it.
Complementary investments are the spending and changes a tool needs before its benefit appears, such as software, employee training and redesigned workflows[2].
In a correlational study of European firms, each added percentage point of spending on software was associated with a productivity effect of AI adoption about 2.4 percent larger, and each added percentage point of spending on employee training with one 5.9 percent larger[2].
In Denmark, average time savings of 2.8 percent produced no measurable change in pay or employment, so task-level gains did not automatically reach the firm[2].

Skills and on-the-job learning are the next concern.
In a customer-support field experiment, workers who often followed the AI's suggestions learned more by engaging with them, while agents who frequently deviated showed no such gain during outages[4].
The authors conclude that AI assistance can play a useful role in supplementing existing on-the-job training programs[4].

Governance decides who owns the data and who approves high-risk uses.
The readiness guidance recommends a data owner for definitions and approved uses, a data steward for daily quality checks, and a cross-functional group for high-risk decisions[5].
RAND's interviews with 65 experienced practitioners, a qualitative study rather than an experiment, likewise recommend up-front investment in data governance and deployment infrastructure[3].

Use these questions as a discussion starter; a 'no' to several suggests fixing the data foundation before scaling[5].

- Do we know which datasets will feed this project, and have we checked their quality[5]?
- Have we agreed on shared definitions for the key metrics that drive this use case[5]?
- Is there a named data owner for each critical dataset[5]?
- Can we explain why it is compliant to use this data for this purpose[5]?
- Is there a workflow the tool can be built into[2]?
- Is there training and monitoring after launch[2]?

## Measuring ROI: baselines, costs and productivity effects

Measuring the return on an AI project is harder than measuring the return on a machine or a building[6].
For conventional investments, asset accounting at least provides the cost side, whereas AI benefits arise across business units and the costs recur[6].
So the measurement, its owner and the time horizon should be settled before the first prototype is built[6].

The ROI of an AI project is cumulative benefit minus cumulative cost, divided by cumulative cost, over a defined review period[6].

$$
\text{ROI} = \frac{B_{\text{cum}} - C_{\text{cum}}}{C_{\text{cum}}}
$$

Here $B_{\text{cum}}$ is the cumulative benefit, the proven benefit added up over the review period, and $C_{\text{cum}}$ is the cumulative cost, all costs over the same period[6].
The payback period is the time until cumulative benefit covers cumulative cost, so it shows how long the money is tied up before the project has paid for itself.
The ROI is complemented by the payback period and the net present value at the company's usual cost of capital[6].
The net present value (NPV) discounts each year's net cash flow $CF_t$ (benefit minus cost in year $t$) at the cost of capital $r$; with $r = 10\%$ and illustrative net cash flows of 0, 90,000 and 90,000 euros in years one to three, the NPV is $90{,}000/1.1^2 + 90{,}000/1.1^3$, about 142,000 euros.
A positive NPV means the project beats the cost of capital.

A three-year horizon suits most applications because it captures early introduction costs and the later growth in benefit as business units adopt the tool[6].

The baseline is the set of measurements of the workflow taken before the project starts, and it must be fixed in advance[6].
A baseline collected after introduction mixes the tool's effect with seasonal swings and staff changes[6].
It holds a few process metrics for the affected workflow, such as handling time per case, error and rework rate and case volume[6].
A control group, where one team uses the tool while a comparable team keeps the old workflow, attributes the effect best, and the customer-support field experiment used this logic with agents treated in stages[6, 4].
Where a control group is impossible, a before-and-after comparison over periods of equal length with documented confounding factors is an accepted fallback[6].

Full costs are often understated when only the development budget is counted, so they should include integration, usage costs for models and infrastructure, quality assurance, data maintenance, user training and the time business units spend on testing[6].

The field experiment measured productivity as issues resolved per hour, and it also tracked quality measures such as resolution rate and customer satisfaction, which moved differently across agent groups[4].
Illustratively, suppose a support team's productivity rises by 15%, the freed capacity is worth 150,000 euros a year, and the company redeploys 60% of it, so the annual benefit is 90,000 euros against a three-year cost of 200,000 euros.
Cumulative benefit over three years is 270,000 euros, so ROI = (270,000 - 200,000) / 200,000 = 35%.
A task-level gain is not yet a P&L gain, because a saved hour produces money only when a manager decides how the released capacity is used[6].

## Why pilots fail to scale or pay off, and the common pitfalls

Most AI projects that stall do so for reasons that have little to do with the AI model itself[1].
RAND interviewed 65 experienced data scientists and engineers and identified five leading root causes of AI project failure; this is an interview finding, so it shows what practitioners reported, not how often each cause occurs[3].

- Solving the wrong problem: stakeholders often misunderstand or miscommunicate what problem AI should solve, which RAND calls the most common reason for failure[3].
- Missing or poor data: the organization lacks the data needed to train an effective model[3].
- Chasing technology: the organization focuses on the latest technology rather than on real problems for its intended users[3].
- Weak infrastructure: the organization may lack the tools to manage its data and deploy finished models[3].
- Problems too hard for AI: the technology is applied to problems that current AI cannot solve[3].

The MIT NANDA report makes a related claim: the core issue is not the quality of the AI models but a 'learning gap' in how tools and organizations integrate and adapt to workflows[1].
Its authors say success comes from picking one pain point, executing well and partnering with tool providers, but this is an interview and survey finding, not experimental proof[1].
Treat vendor claims with the same scepticism as the headline figures.
Ask the vendor which metric it used, which population it studied and which comparison group it had, then run the tool on a small slice of your own workflow and measure the same metric before and after against your baseline (the measured starting point for that workflow).
Wrong use cases are a failure mode because, on tasks outside the model's frontier (the boundary of what it does reliably), objective quality can stagnate or worsen[2].
Human-plus-AI combinations can also do worse than either alone: earlier research found that decision-support systems combining AI with human judgment often performed worse than the human or the AI alone[4].
In one writing study, participants anchored on AI suggestions, which raised average quality but narrowed the range of creative outcomes[2].

Change management matters because adoption is uneven, complementary investments matter enormously, and the workers most exposed to AI's substitution potential are not the same workers capturing its augmentation benefits[2].
In the customer-support study, the largest gains went to less-experienced agents, so managers should expect uneven results across a team[2].
Track results by experience level as well as in total, since the early-career employment evidence is labour-market data whose cause is still open[2].

Use this diagnostic list of warning signs to check a project early.

- No one can state the problem in one sentence, or the problem has changed since the project began.
- The data needed to train or check the tool is incomplete, inconsistent or not yet available[3].
- The project was chosen because of a tool or a vendor demonstration rather than a workflow problem.
- Vendor results have not been reproduced against your own baseline.
- Staff are not trained on when to trust or override the tool, or they accept its output without checking.
- Early-career or lower-performing staff gain while experienced staff show little improvement[2].

## Governance and risk management

Governance means the rules, owners and checks that keep an AI tool under control after it is bought or built.
The NIST AI Risk Management Framework 1.0 (AI RMF 1.0) is a voluntary framework, released on January 26, 2023, intended to help organizations build trustworthiness and fairness considerations into the AI development lifecycle while minimizing AI-specific risks[7].
Its trustworthiness qualities include being valid and reliable, safe, secure, explainable, privacy-enhanced, fair and accountable[7].

The framework organizes risk work into four functions that guide risk management throughout the lifecycle: govern, map, measure and manage, and NIST recommends starting with Govern[7].
The Map function asks organizations to understand and weigh the risks and benefits of AI systems and to assess them during design, development and deployment[7].
The Measure function says AI systems should be tested prior to deployment and throughout their operation[7].
The Manage function says that once risks are mapped and measured, an organization can allocate resources and prioritize responses to them[7].
The Govern function calls for organizations to develop accountability structures[7].
Regulators such as the FTC may look to the framework for guidance and may treat it as effectively setting baseline standards for addressing AI risks, although it is not intended to be a compliance checklist[7].

Governance connects to data governance: a readiness guide proposes a data owner for each critical dataset, a data steward for daily quality checks, and a cross-functional group to oversee high-risk decisions[5].
The same guide asks whether data use is compliant with privacy, security and regulatory requirements, and whether gaps or bias in the data might affect different groups[5].
The sources do not give detailed guidance on how a mid-size company should staff these roles or what they cost.

The NIST framework is voluntary guidance, not proof that it improves returns.

## Deciding where to invest: comparing the main approaches side by side

The sources do not settle every one of these choices, and the evidence behind each differs in strength[2].

| Choice | Fits best | Main risk | Evidence and strength |
|---|---|---|---|
| (a) Many pilots vs. one focused pain point | Firms that can run several small tests and keep only what measures well | Many pilots stall with little measurable P&L impact | Interview and survey study; about 5% of pilots reach rapid revenue acceleration, a figure reported through a press account (weak)[1] |
| (b) Build in-house vs. buy or partner | No source says which firms should build; the MIT report favours purchase or partnership | Internal builds reportedly succeed about one-third as often as purchased tools (about 67%) | Interview and survey study reported by press; no detailed build-versus-buy data, so thin[1, 6] |
| (c) Augment workers vs. substitute for them | Tasks where judgment matters and staff are kept and retrained | Gains depend on training; substitution can fall on entry-level jobs | Field experiment for augmentation gains (strong); observational data for early-career declines (weaker)[4, 2] |
| (d) Front-line tools vs. back-office automation | Front-line work with measurable tasks, such as support agents | Back-office gains are reported as largest, but only in a press report | Field experiment for front-line productivity (strong); back-office claim from a press report (weak)[4, 1] |
| (e) Light vs. formal governance | Early low-risk pilots; formal review before scaling | Light rules allow shadow AI and unmanaged risk | Voluntary NIST guidance; regulators may treat it as a baseline, but it is not proof of better returns (weak)[7, 1] |

On build versus buy, the MIT report says that purchased tools and partnerships succeed more often than internal builds, but this comes from interviews and a survey rather than a controlled comparison[1].
Niehues Consulting's ROI method does not compare build and buy, so the sources leave that choice open[6].

For a mid-size company, the sources support a simple decision rule.
First, pick a well-defined problem and commit a team to it for at least a year[3].
Second, profile the data behind your priority AI use case before funding a pilot[5].
Third, fix the baseline before launch, using process metrics for the affected workflow[6].
Fourth, run a small controlled rollout against a comparable team that does not use the tool[6, 4].
Finally, scale only if measured ROI holds at the fixed decision points[6].

## Summary and questions to check your understanding

The main lesson is that AI's task-level gains are large but uneven, and they become firm-level returns only when the organisation changes how work is done around them[2].
In the customer-support study, agents resolved about 15% more issues per hour on average[4].
A task-level gain is not a P&L gain until the freed time is redeployed[6].
Readiness starts with data, because unreliable inputs give unreliable output whatever the platform[5].
ROI should be measured against a baseline fixed before launch, over a defined review period, with full lifecycle costs[6].
Governance means assigning ownership and monitoring systems in operation, but the NIST framework is guidance, not proof of a return[7].

Answer these questions from the tutorial.

- Why must the baseline be fixed before launch? If it is collected only after introduction, the tool's effect gets mixed up with seasonal fluctuations and staff changes[6].
- Who gained most in the support study, and why does it matter for deployment? Less-experienced and lower-skilled agents gained most[4].
- Why is '95% of pilots fail' not a precise measure? It rests on 150 interviews, a 350-employee survey and 300 deployments, and uses rapid revenue acceleration as its test of success[1].
- What does the readiness list ask about data? Whether the datasets feeding the AI have been checked for quality, whether key metrics have shared definitions, and whether each critical dataset has a named owner[5].
- When would you buy rather than build? Purchased or partnered tools succeeded about 67% of the time, against one-third as often for internal builds, according to a news report of the MIT study[1].
- Which gain should you not report as a return? Any productivity gain whose freed time no manager has decided how to use[6].

## References

1. Estrada, S. (2025). [*MIT report: 95% of generative AI pilots at companies are failing*](https://fortune.com/2025/08/18/mit-report-95-percent-generative-ai-pilots-at-companies-failing-cfo). fortune.com (press).
2. aei.org (2026). [*Statement before the Senate Committee on Banking, Housing, and Urban Affairs*](https://www.aei.org/wp-content/uploads/2026/06/The-Evidence-on-Generative-AI-and-the-American-Economy-.pdf?x46528=). aei.org (institutional).
3. healthcarereimagined (2024). [*Why AI Projects Fail and How They Can Succeed*](https://healthcarereimagined.net/2024/08/15/why-ai-projects-fail-and-how-they-can-succeed-rand). healthcarereimagined.net (blog).
4. Brynjolfsson, E., Li, D., Raymond, L. (2023). *Generative AI at Work*. arXiv preprint 2304.11771. Cited at pages 1, 3, 10, 14, 15, 16, 17, 18, 19, 20, 21, 26, 27, 28, 32, 33, 34, 35.
5. CompTIA Staff (2026). [*AI Readiness: Why It Starts with Data Quality Basics*](https://www.comptia.org/en-em/blog/ai-readiness-why-it-starts-with-data-quality-basics). comptia.org (institutional).
6. Niehues, M. (2024). [*Measuring the ROI of AI Projects*](https://www.niehuesconsulting.de/en/blog/measuring-ai-roi). niehuesconsulting.de (commercial).
7. Botts, B. (2023). [*NIST Releases Artificial Intelligence Risk Management Framework 1.0*](https://www.legal500.com/intelligence/united-states/technology/nist-releases-artificial-intelligence-risk-management-framework-10). legal500.com (commercial).
