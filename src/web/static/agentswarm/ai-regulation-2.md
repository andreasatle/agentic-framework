# Regulation and Responsible Use of AI for Builders of Language-Model Applications: A Tutorial on the European Union AI Act, Data Protection, Copyright, Liability and the United States Approach

## The map: which rules touch a language-model application, and how to read their status

Several regimes can reach a language-model application: the EU Artificial Intelligence Act (AI Act), the General Data Protection Regulation (GDPR), copyright, liability rules, US federal, state and sector rules, and voluntary documentation frameworks.
Each point carries one of three status labels.
IN FORCE means binding and applying today, so the duty must be met now.
NOT YET APPLICABLE means binding text whose start date has not arrived, so it is worth planning for but does not yet bind the builder.
DISPUTED/PROPOSED means contested, proposed or not final, so it can change and should not be treated as settled.
The example used throughout is a retrieval-based support assistant built on a third-party model, which answers customers from company documents.
Its AI Act tier depends on its intended purpose, not on the model behind it, so a customer-support chatbot is usually a transparency-duty system[1].
The AI Act has applied since 2 August 2026, but its high-risk obligations were postponed by the Digital Omnibus on AI, Regulation (EU) 2026/1744[2].
The dates section holds the details.

## The AI Act's risk classes and where a language-model application falls

The AI Act sorts systems by what they are intended to do and where they are used, not by the model underneath[1].
The same language model can therefore sit in a minimal-risk drafting tool and in a high-risk hiring tool[1].
Intended purpose means the use for which the provider intends the system, including the specific context and conditions of use[3].
Reasonably foreseeable misuse means use not in accordance with that purpose that may result from reasonably foreseeable human behaviour[3].

- Prohibited practices under Article 5 include manipulative techniques that cause significant harm and the exploitation of vulnerabilities due to age, disability or social or economic situation[3].
- Emotion inference in the areas of workplace and education institutions is prohibited, except where the use is intended for medical or safety reasons[3].
- From 2 December 2026, two further prohibitions apply: generating intimate imagery of an identifiable person without consent, and generating child sexual abuse material[4].
- High-risk systems are products or safety components under Annex I that need third-party conformity assessment, or systems used for an Annex III purpose such as employment, education and essential services[1].
- Transparency-duty systems under Article 50 include chatbots that interact with people and generators of synthetic content[1].
- Minimal-risk systems, such as spam filters, carry no specific obligations under the Act[1].

A customer-support chatbot is usually a transparency-duty system, while a CV-ranking assistant used for recruitment is high-risk under Annex III point 4[1].
An Annex III system is not high-risk if it poses no significant risk of harm, for example by performing a narrow procedural task, improving a completed human activity, or being preparatory[3].
AI systems used in high-risk use-cases listed in an annex should be considered to pose significant risks of harm if the AI system implies profiling within the meaning of GDPR Article 4(4)[3].
A provider who considers a system not high-risk under the exception must document the assessment before placing it on the market and register it[3].
General-purpose AI models sit outside these four tiers, in their own chapter of the Act[1].

- First, ask whether the intended use matches a prohibited practice; if so, stop[1].
- Second, ask whether the system is a safety component or product under Annex I that needs third-party conformity assessment[1].
- Third, compare the intended purpose as written in your documentation with the Annex III areas[1].
- Fourth, check whether an Article 6(3) exception applies and whether the system profiles people, then record the tier and reasoning[1].

## Providers versus deployers: who owes what, and what a builder does in practice

The AI Act sets separate duties for providers and deployers of high-risk systems[3].
A provider develops a system, or has it developed, and places it on the market or puts it into service under its own name[3].
A deployer uses a high-risk system in accordance with the instructions for use that accompany it, and the Act requires deployers to take appropriate technical and organisational measures to do so[5].
A company using a third-party model through an application programming interface still carries deployer duties[6].
Under Article 25, a builder becomes a provider by rebranding an existing high-risk system, substantially modifying one while it remains high-risk, or changing a non-high-risk system's intended purpose so it becomes high-risk[3].

High-risk providers must manage risks, retain technical documentation and logs, design human oversight, meet accuracy and robustness requirements, complete conformity assessment and register systems[3].
Under Article 26, deployers must follow instructions, assign competent human oversight, ensure controlled input data is relevant, monitor operation and retain controlled logs for at least six months unless applicable law provides otherwise[5].
They must report serious incidents, inform workers before workplace use and notify people subject to AI-assisted decisions in Annex III areas[5].
Covered public bodies and public-service providers must assess fundamental-rights impacts and notify results to the market surveillance authority[3].

Much of a third-party model deployer's compliance evidence is held by its provider, so secure documentation through procurement and contract before deployment[6].
A builder should request the instructions, accuracy metrics, limitations, logging mechanisms and human-oversight information that the provider must supply.

NOT YET APPLICABLE: these high-risk duties start on 2 December 2027 for Annex III systems and 2 August 2028 for Annex I products, as the section on dates explains[1].

## General-purpose AI models, systemic-risk models and the Code of Practice

The AI Act sets its own duties for general-purpose AI models, because one model can sit inside many downstream AI systems and so places particular responsibilities on its providers[7].
The Commission's guidelines treat a model as general-purpose if its training compute, counted in floating-point operations (FLOP), exceeds $10^{23}$ FLOP and it can generate language, text-to-image or text-to-video[7].
A model is presumed to have systemic risk when its training compute exceeds $10^{25}$ FLOP, and its provider must notify the Commission within two weeks[7].
A builder who fine-tunes a model becomes a provider only in exceptional cases, namely when the modification uses more than one-third of the original model's training compute[7].

All providers of general-purpose models must draw up technical documentation for the AI Office on request, give downstream providers information on the model's capabilities and limitations, put in place a copyright policy, and publish a sufficiently detailed summary of the training content[7].
Free and open-source models may be exempt from the documentation duties, but not from the copyright policy and training-content summary, and never when the model has systemic risk[7].

Providers of models with systemic risk must also perform standardised model evaluations, including adversarial testing, and assess and mitigate systemic risks at Union level[3].
They must report serious incidents without undue delay and ensure adequate cybersecurity for the model and its physical infrastructure[3].

The Code of Practice is a voluntary tool that providers can use to demonstrate compliance, and they may use other adequate means instead[7].
Its copyright chapter asks signatories to identify and comply with machine-readable rights reservations when crawling the web[8].
Its safety and security chapter asks systemic-risk signatories to adopt a framework, run evaluations and allocate clear responsibilities[8].
The Commission's guidelines are not legally binding, and only the Court of Justice can give an authoritative interpretation of the AI Act[7].
The Code itself is not law.

A downstream builder using a third-party model should ask the provider for the documentation intended for downstream providers[7].
The obligations for general-purpose model providers entered into application on 2 August 2025[7].
The guidelines state that from 2 August 2026 the Commission will enforce full compliance with these obligations, including through fines, so that date has passed and the enforcement powers are now in place as of 24 December 2026[7].
Models placed on the market before 2 August 2025 must comply by 2 August 2027[7].

## Transparency duties: chatbots, labelled content and deepfakes

IN FORCE since 2 August 2026: Article 50 sets transparency duties for certain AI systems, and they apply to a language-model builder whatever risk class the system falls in[2].
Providers must design systems that interact directly with people so that those people are told they are dealing with an AI system, unless this is obvious to a reasonably well-informed, observant and circumspect person[3].
A builder that puts its own name on a customer-support chatbot built on a third-party model is the provider for this duty and must make the disclosure clear in the interface.
A deployer-only builder should ask the model provider for the information needed to design the disclosure and to show that the system meets the duty.
Providers of systems that generate synthetic audio, image, video or text must mark outputs in a machine-readable format detectable as artificially generated, as far as technically feasible[3].
Deployers must disclose deepfakes, and AI-generated text published to inform the public on matters of public interest, unless the text has undergone human review or editorial control with a person holding editorial responsibility[3, 6].
The information must be given clearly and at the latest at the first interaction or exposure[3].
A customer service chatbot that is not used for an Annex III purpose is classed as transparency risk, not minimal risk[1].
A separate Code of Practice on transparency of AI-generated content exists, distinct from the Code of Practice for general-purpose AI models[8].
The grace period for machine-readable marking of systems already on the market ended on 2 December 2026[2].
The sources do not say how the Digital Omnibus affects the marking duty beyond that grace period, and they do not give the transparency Code's status, so check the current text before relying on either point.

## When each part applies: the AI Act timeline and the Digital Omnibus

The AI Act entered into force on 1 August 2024, but its obligations switch on in stages, and the Digital Omnibus on AI moved the later high-risk dates[2, 4].
The Omnibus was proposed on 19 November 2025, agreed on 7 May 2026, adopted in June, signed on 8 July as Regulation (EU) 2026/1744, and in force from 27 July 2026[2, 4].

![Timeline from August 2024 to August 2030 with dated markers, those up to December 2026 labelled in force or passed and those from December 2027 onward labelled not yet applicable.](https://atle.dev/static/agentswarm/ai-regulation-2/ai-act-timeline.svg)
*Figure 1. Markers up to 2 December 2026 are already binding; the three later markers are the postponed high-risk dates.*

- 1 August 2024, IN FORCE: the Act enters into force[2].
- 2 February 2025, IN FORCE: prohibited practices, definitions and AI literacy; the Omnibus reworded the literacy duty to a duty to take measures[2, 4].
- 2 August 2025, IN FORCE: duties for general-purpose AI model providers, national authorities, the penalty regime and EU governance[2].
- 2 August 2026, IN FORCE and applicable now: general application, transparency under Article 50, and AI Office enforcement over general-purpose models[2].
- 2 December 2026, passed as of 24 December 2026: the two added prohibitions on non-consensual intimate imagery and child sexual abuse material apply from this date[4].
- 2 December 2026, passed as of 24 December 2026: the grace period for machine-readable marking under Article 50(2) for AI systems already on the market ended on this date[4, 2].
- 2 December 2027, NOT YET APPLICABLE: high-risk obligations for Annex III systems[4].
- 2 August 2028, NOT YET APPLICABLE: high-risk obligations for systems embedded in regulated products under Annex I[4].
- 2 August 2030, NOT YET APPLICABLE: the deadline for high-risk systems used by public authorities[2].

The delay does not change the prohibitions, AI literacy, the general-purpose model duties, the transparency duties or the penalties, which already apply[2].
A high-risk system already on the market is caught only if its design changes significantly, and systems used by public authorities must comply by 2 August 2030[1, 4].
For the worst breaches, fines reach EUR 35 million or 7% of worldwide annual turnover, whichever is higher[1, 2].
The Omnibus is now law as Regulation (EU) 2026/1744, whereas the Commission's high-risk classification guidelines remain a draft[4, 2].

## Personal data under the GDPR: prompts, logs, retrieval and training

The GDPR, the EU's general data protection regulation, is binding law in force, and it applies when a language-model application processes personal data, meaning information relating to an identified or identifiable natural person[9].
The Opinion on AI models is authoritative guidance from the European Data Protection Board, not a court ruling, and it is addressed to supervisory authorities[9].
A company that calls a third-party model through an API still carries duties as a controller under the GDPR, and much of the documentation it needs is held by the provider[6].

The data flow is the right unit of analysis, because each stage can have different roles and legal bases.

![Four connected boxes labelled user prompts, stored logs, retrieval index and fine-tuning and training, each with its GDPR question beneath.](https://atle.dev/static/agentswarm/ai-regulation-2/gdpr-data-flow-stages.svg)
*Figure 2. Read left to right: the same application raises a different question at each stage, so roles and legal bases are assessed stage by stage.*

- User prompts: the builder is usually the controller for personal data users type in, and the provider's role depends on the contract[6].
- Stored logs: logs are a separate processing activity with their own purpose, so the builder should document that purpose and minimise what is kept[9].
- Retrieval index over documents: where the index holds personal data from company files, the builder should assess necessity and consider less intrusive alternatives[9].
- Fine-tuning and training: where personal data shapes model parameters, the Opinion's anonymity and legal-basis questions apply, and a deploying controller should assess whether the model was developed by unlawfully processing personal data[9].

The GDPR establishes no hierarchy between the different legal bases in Article 6(1)[9].
The Opinion applies a three-step test: the interest must be lawful, clearly articulated and real; the processing must be necessary for it, with no less intrusive way to achieve it; and the interest must not be overridden by the interests and fundamental rights of data subjects[9].
Data subjects' reasonable expectations weigh heavily in the balancing step, and a privacy notice that mentions a use does not by itself show that people expect it[9].
Where legitimate interest is the basis, data subjects keep the right to object under Article 21 GDPR[9].
Mitigating measures are safeguards beyond what the GDPR already requires; for web-scraped training data they include excluding sites that object to scraping and offering an opt-out list[9].
For deployment, the Opinion suggests output filters to prevent storage or regurgitation of personal data, and publishing the balancing test[9].
Whether a model is anonymous is a case-by-case assessment, not a presumption, because AI models trained on personal data cannot in all cases be considered anonymous[9].
Information from the training data may remain absorbed in a model's parameters and may ultimately be extractable from the model[9].
Data subjects can request deletion of unlawfully processed personal data under Article 17 GDPR, and supervisory authorities may order erasure on their own initiative[9].
A data protection impact assessment is an important element of accountability where processing is likely to result in a high risk to individuals[9].
A provider's AI Act declaration of conformity may not be conclusive under the GDPR, but authorities may take it into account when investigating a specific model[9].
The sources available for this section do not address international transfers in detail, so transfers should be checked against the GDPR's transfer rules.
Open questions include how authorities will test anonymity claims, how erasure from a model can be shown, and how the Opinion's scenarios apply to specific cases.

![Three-step flow: lawful interest, necessity, balancing, with notes on reasonable expectations and mitigating measures at the balancing step and the right to object at the end.](https://atle.dev/static/agentswarm/ai-regulation-2/legitimate-interest-three-step.svg)
*Figure 3. All three steps must be passed; mitigating measures and reasonable expectations feed into the last step, and the right to object remains afterwards.*

## Copyright and training data: EU exceptions, US fair use and where the cases stand

The EU and the United States start from different designs.
US fair use is decided case by case under four factors in 17 U.S.C. §107: purpose and character of the use, nature of the copyrighted work, amount and substantiality of the part used, and effect on the market for the work[10].
The 2025 US rulings applied this test to large-scale model training[10].

- Thomson Reuters v. Ross Intelligence (US, 2025): decided against Ross, whose competing tool was built from Westlaw content; three of four factors went against it[10].
- Bartz v. Anthropic (US, 2025): training on books was held transformative and fair use; the sources do not say whether the ruling is final[10].
- Kadrey v. Meta (US, 2025): analytical training was held fair use because no market harm was shown; it is a companion ruling to Bartz[10].
- Getty Images v. Stability AI (UK High Court, 4 November 2025): the primary copyright claims were abandoned, the model was held not to be an infringing copy, and Getty won a narrow trade mark point; the appeal was scheduled to be heard on 10 November 2026, and the sources do not report its outcome[11].
- GEMA v. OpenAI (Munich Regional Court I, 11 November 2025): memorised lyrics were held to be reproduction, and the TDM exception was held not to cover memorisation; the judgment is not final[12].
- GEMA v. Suno (Munich, 31 July 2026): the court found memorisation and rejected the TDM defence; the judgment is not final[11].

The Munich Regional Court held that the text and data mining exception in Section 44b of the German Copyright Act (UrhG) permits reproductions to obtain information about patterns, trends and correlations, but does not cover the permanent incorporation of entire works into a model from which they can be retrieved again[12].
The UK and German courts diverge on memorisation, so the outcome depends on the jurisdiction and the model[11].
The Munich court refused the TDM defence to Suno partly because the works were not obtained lawfully, given Suno's circumvention of YouTube's technical protection measure by stream-ripping[11].
The Munich court also held that reproductions within the model do not serve data analysis, so the exception does not reach them[11].
The Munich court held that responsibility for outputs lies with the operators of the model, not the users who enter the prompts, because the operators control the model and its content[12].
Settled law is little: no court has yet settled whether training itself infringes, and each ruling above is final only in part, under appeal, or limited to its facts.
This section is not legal advice; take counsel on specific datasets.

## Who owns or can protect AI-generated output

Copyright protects human creations, and both the EU and the US treat human authorship as the test for who can own a work[13].
The EU has no specific rule on AI outputs, so each output is judged case by case against the human creative input it reflects[13].
The US Copyright Office's January 2025 report says works entirely generated by AI are not copyrightable, and that prompts alone do not make the user an author[14].
A human who selects, arranges or modifies AI-generated material can protect those human contributions, but not the AI-generated parts[14].
The European Parliament research service briefing of October 2026 reports an emerging consensus that purely AI-generated content with minimal human creativity does not qualify for copyright protection[13].
Outputs may still reproduce or reflect protected works used as inputs, even when they are not themselves protected[13].

- Promise customers only what you can deliver: a bare prompt-generated output may be unprotected and free for others to copy, while a human-edited output may be protected[14].
- Set ownership and licence terms in your terms of service: where output is unprotected, a contract is the only way to say who may use it, so state which parts the customer may use and say plainly that you cannot promise more than the law gives you.
- Treat output as a possible infringement risk, because it may reproduce or reflect protected works used as inputs[13].
- In the EU the position is case by case, so do not make absolute promises about ownership of output[13].

## Liability when an AI system causes harm

The AI Act sets no rule on compensation for damage, so a person harmed by an AI system must look to other law[15].
In the EU that chiefly means the revised Product Liability Directive (EU) 2024/2853, which entered into force on 8 December 2024 and applies to products placed on the market or put into service after 9 December 2026[15].
Products placed on the market or put into service earlier stay under Council Directive 85/374/EEC[15].

The directive imposes no-fault liability: a victim does not have to prove that the manufacturer was at fault, only the defect, the damage and the causal link between them[16].
Software, including AI systems, counts as a product[16].
The manufacturer is liable for defects that appear after an update, or through continuous learning, where the system remains under its control[16].
Compensable damage covers death or personal injury, damage to property, and destruction or corruption of data not used for professional purposes[16].
Victims have three years to bring a claim, and businesses remain liable for 10 years after the product was placed on the market, extended to 25 years for latent personal injury[16].

The AI Liability Directive, proposed on 28 September 2022 to ease proof of fault for AI-related claims, was withdrawn and never became law[15].
The withdrawal was published in the Official Journal on 6 October 2025, so a builder should not treat it as pending[15].

In the United States, chatbot liability is disputed and case-based, with no federal statute settling it.
Claims are pleaded in negligence and product liability, and a licensing statute can supply the standard of care, meaning the level of care the defendant must meet[17].
A design defect is a claim that the product's design was faulty, so that it is dangerous as built, rather than that one of its outputs was wrong.
One federal district court held in May 2025 that a chatbot app can be a product for design-defect purposes, a single ruling and not settled law[17].
Section 230 is a US rule that shields online hosts from being treated as the publisher of content posted by others, and whether it protects generated output is unsettled[17].
Liability attaches to companies and people, including the developer, a deployer who configured a custom persona, and a professional who relied on the output[17].

For a builder, the practical step is to keep the records a claimant or court would ask for, because records show what the system was and how it behaved, which decides whether a defect or a fault can be proved[15].
The AI Act requires providers of high-risk systems to keep technical documentation and logs, and the source reads these records as evidence a court can use once a claim is brought[15].

## The United States approach compared with a horizontal statute

The United States has no federal horizontal AI statute, meaning a single law covering AI across all sectors.
Executive Order 14179 of January 23, 2025 revoked Executive Order 14110 and set a policy of sustaining and enhancing America's global AI dominance[18].
Executive Order 14365 of December 11, 2025 targets state AI laws as obstacles and calls for a national policy framework that would preempt conflicting state laws[19].
An executive order is not a statute: it directs federal agencies and does not by itself change the law that private parties and states must follow.

The Federal Trade Commission (FTC) enforces Section 5 of the FTC Act, which prohibits unfair or deceptive acts or practices[20].
In Operation AI Comply, begun in September 2024, the FTC brought cases against companies making false AI claims, and it stated that there is no AI exemption from the laws on the books[21].
The FTC's proposed policy statement of 1 July 2026 says that steering AI outputs toward undisclosed ideological objectives may deceive consumers under Section 5[20].
It is only proposed, and public comment was open until 31 July 2026[22].
The proposed statement says that a state law requiring such alterations is impliedly preempted to the extent it conflicts with a federal regulatory scheme[22].
This preemption claim is disputed and has not been tested in court.

Colorado's Artificial Intelligence Act is not in the form first enacted as SB 24-205, which the FTC's proposed statement says was repealed and reenacted, as amended, by Senate Bill 26-189, enacted May 14, 2026[20].
The sources do not give the current text or effective date of Senate Bill 26-189, so the reader should look up both before relying on any Colorado duty.
The FTC's statement also says that the revised version provides that AI companies can be held liable for discriminatory outcomes caused by their customers' use of their products[20].

A builder serving both markets should map each product's claims to the federal rules that apply and check the state laws where it has users.
It should keep accuracy claims substantiated, and check the status of each state law and proposal before launch.

## Documentation that shows responsible use: model cards, datasheets, risk assessments and the NIST framework

Most duties in the earlier sections ask a builder to show what was done, and a regulator, court or customer can check that only against written records.
Documentation is therefore the common thread of responsible use.
The tools below are voluntary: none is a law, and none is a complete compliance method on its own.

A model card is a short record of one to two pages that accompanies a trained model[23].
The authors propose model cards because no standard procedure exists for reporting the performance characteristics of trained models[23].
They propose sections on intended use, including out-of-scope uses, evaluation across groups and their intersections, and caveats and recommendations[23].
They also say a model card is only as reliable as its creator, so it is one transparency tool among many[24].

A datasheet is a question-based template for a dataset, modelled on the datasheets that accompany electronic components[25].
Its questions follow the dataset life cycle: motivation, composition, collection process, preprocessing, uses, distribution and maintenance[25].
The authors say the questions are not intended to be prescriptive, and that questions that do not apply should be skipped[25].

The NIST AI Risk Management Framework is intended for voluntary use, to help organisations build trustworthiness into the design, development, use and evaluation of AI systems[26].
Its Generative AI Profile (NIST AI 600-1) defines risks that are novel to or exacerbated by generative AI, including data privacy, information integrity and intellectual property[26].
Its suggested actions include documenting model details such as proposed use, assumptions and limitations, data provenance and evaluation data[26].
The copy supplied for this tutorial is the initial public draft of April 2024, which was withdrawn on 26 July 2024 and superseded by the final NIST AI 600-1, published in July 2024[26].
The final text should be checked before it is relied on.

A risk assessment is a documented estimate of how likely each harm is and how large its impact would be.
The NIST measure step asks an organisation to document estimates of likelihood, magnitude of impact and risk for GAI systems in a central repository[26].
Under the AI Act, a risk management process is a provider's duty for high-risk systems, and that duty is not yet applicable.

The AI Act does not name model cards, datasheets or the NIST profile as its required form of documentation.
Under the GDPR, a datasheet's questions on personal data overlap with what a controller documents, but a datasheet does not by itself replace a data protection impact assessment.
The model card sections, datasheet questions and NIST actions are the authors' proposals or suggestions, not legal requirements.

## Side by side: comparing the approaches

The table compares the regimes on the same attributes, with the status as of 24 December 2026.
Voluntary tools carry no legal status, so their status cell is left as a dash.

| Regime | Binding or voluntary; addressed to | Builder action | Status at 24 December 2026 | Open question |
|---|---|---|---|---|
| EU AI Act | Binding; providers and deployers | Classify; disclose; document | IN FORCE: bans and transparency; NOT YET APPLICABLE: high-risk duties | National enforcement[2, 1] |
| GDPR | Binding; controllers and processors | Establish a legal basis | IN FORCE: personal-data obligations | Model anonymity[9] |
| EU copyright | Binding; users of works | Assess training data | DISPUTED: whether training falls within the text and data mining exception | Memorisation as reproduction[12] |
| US copyright and fair use | Binding; users of works | Assess training-data use | IN FORCE: four-factor fair-use test; DISPUTED: training applications | Training as fair use[10] |
| EU product liability | Binding directive; manufacturers | Document updates and evidence | IN FORCE for products placed on the market after 9 December 2026 | Defectiveness[15] |
| US tort and FTC law | Binding; businesses | Avoid deceptive claims | IN FORCE: general law; DISPUTED/PROPOSED: FTC policy statement | State-law preemption[20] |
| US federal and state AI rules | Executive orders and state statutes | Check state duties | IN FORCE: executive order; DISPUTED/PROPOSED: uniform federal legislation | Federal challenges to state laws[19] |
| NIST, model cards, datasheets | Voluntary; builders | Document models and data | — | Evidential weight[26, 23, 25] |

The AI Act sets preventive duties, while product liability addresses compensation after harm[15].

## Summary and questions to check your understanding

The AI Act sorts systems into prohibited, high-risk, transparency-duty and minimal-risk classes, and general-purpose models have their own duties[1].
The high-risk obligations do not apply yet; they have been pushed back to 2 December 2027 and 2 August 2028[2].
The European Data Protection Board's Opinion 28/2024 sets a three-step legitimate interest test: identifying the interest, analysing necessity, and balancing[9].

- IN FORCE: the AI Act prohibitions and AI literacy duties[2].
- IN FORCE: the Federal Trade Commission's enforcement against deceptive AI claims, where there is no AI exemption from the laws on the books[27].
- NOT YET APPLICABLE: the high-risk obligations, moved to 2 December 2027 and 2 August 2028[4].
- DISPUTED/PROPOSED: the Federal Trade Commission's July 2026 proposed policy statement on suppressing accuracy[20].
- DISPUTED: GEMA v. OpenAI, a judgment that is not final[12].

Question 1: Classify a CV-screening assistant and say who is provider and deployer.
Question 2: Say which AI Act duties apply to a chatbot today.
Question 3: Say what legal basis and impact assessment a retrieval assistant over customer emails needs.
Question 4: Say why GEMA v. OpenAI and Bartz v. Anthropic point in different directions.
Question 5: Say what changed with the withdrawn AI Liability Directive and the revised Product Liability Directive.
Question 6: Name three documents you would keep to show responsible use.

## References

1. Moring AI (n.d.). [*EU AI Act Risk Categories and High-Risk Systems (Annex III)*](https://www.moring.ai/learn/eu-ai-act-risk-categories). moring.ai (commercial).
2. admin (2026). [*EU AI Act: the new timeline after the Digital Omnibus*](https://kshuttle.io/en/eu-ai-act-timeline-digital-omnibus). kshuttle.io (commercial).
3. eur-lex.europa.eu (n.d.). [*Regulation (EU) 2024/1689 of the European Parliament and of the Council of 13 June 2024 laying down harmonised rules on artificial intelligence and amending Regulations (EC) No 300/2008, (EU) No 167/2013, (EU) No 168/2013, (EU) 2018/858, (EU) 2018/1139 and (EU) 2019/2144 and Directives 2014/90/EU, (EU) 2016/797 and (EU) 2020/1828 (Artificial Intelligence Act)Text with EEA relevance.*](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng/pdf). eur-lex.europa.eu (official). Cited at pages 60, 61, 62, 66, 67, 69.
4. eur-lex.europa.eu (n.d.). [*Regulation (EU) 2026/1744 of the European Parliament and of the Council of 8 July 2026 amending Regulations (EU) 2024/1689, (EU) 2018/1139 and (EU) 2023/1230 as regards the simplification of the implementation of harmonised rules on artificial intelligence (Digital Omnibus on AI) (Text with EEA relevance)*](https://eur-lex.europa.eu/eli/reg/2026/1744/oj/eng/pdf). eur-lex.europa.eu (official).
5. ai-act-service-desk.ec.europa.eu (n.d.). [*AI Act Service Desk - Article 26: Obligations of deployers of high-risk AI systems*](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-26). ai-act-service-desk.ec.europa.eu (official).
6. mandoslegal.com (n.d.). [*AI Act Deployer Obligations for Third-Party AI and LLMs*](https://mandoslegal.com/en/publications/ai-act-gdpr/ai-act-deployer-obligations-llm). mandoslegal.com (commercial).
7. digital-strategy.ec.europa.eu (n.d.). [*Guidelines on obligations for General-Purpose AI providers*](https://digital-strategy.ec.europa.eu/en/faqs/guidelines-obligations-general-purpose-ai-providers#tumblr). digital-strategy.ec.europa.eu (official).
8. EU AI Act: GPAI Code of Practice (n.d.). [*EU AI Act: General-Purpose AI Code of Practice*](https://code-of-practice.ai/contact). code-of-practice.ai (reference).
9. edpb.europa.eu (n.d.). [*Opinion 28/2024 on certain data protection aspects related to the processing of personal data in the context of AI*](https://www.edpb.europa.eu/system/files/2024-12/edpb_opinion_202428_ai-models_en.pdf). edpb.europa.eu (official). Cited at pages 1, 2, 3, 10, 14, 18, 20, 21, 27, 30, 31, 32, 34.
10. Roberts, P. (2025). [*Training Data on Trial: AI’s First Fair Use Test*](https://www.ipwatchdog.com/2025/10/09/training-data-trial-ai-first-fair-use-test). ipwatchdog.com (press).
11. worldtrademarkreview.com (n.d.). [*Specialist chapter: Contrasting Getty Images v Stability AI in the UK with GEMA v OpenAI and GEMA v Suno AI in the EU*](https://www.worldtrademarkreview.com/review/the-trademark-litigation-review/2027/article/getty-images-v-stability-ai-in-the-uk-contrasting-gema-v-openai-and-gema-v-suno-ai-in-the-eu). worldtrademarkreview.com (press).
12. medienrechtler.com (n.d.). [*LG Munich I, judgment of 11 November 2025: GEMA wins against OpenAI – song lyrics in the language model*](https://www.medienrechtler.com/en/news/lg-munich-gema-openai-song-lyrics-language-model-november-2025). medienrechtler.com (commercial).
13. europarl.europa.eu (n.d.). [*Copyright and artificial intelligence-generated outputs*](https://www.europarl.europa.eu/RegData/etudes/BRIE/2026/796995/EPRS_BRI%282026%29796995_EN.pdf). europarl.europa.eu (official).
14. skadden.com (2025). [*Copyright Office Publishes Report on Copyrightability of AI-Generated Materials | Insights | Skadden, Arps, Slate, Meagher & Flom LLP*](https://www.skadden.com/insights/publications/2025/02/copyright-office-publishes-report). skadden.com (commercial).
15. AI Act Guide Editorial Team (2026). [*AI Liability Directive Withdrawn: PLD (EU) 2024/2853 and AI Act*](https://aiactguide.net/compare/product-liability). aiactguide.net (guide).
16. eur-lex.europa.eu (n.d.). [*Defective products*](https://eur-lex.europa.eu/EN/legal-content/summary/defective-products-liability.html?fromSummary=09). eur-lex.europa.eu (official).
17. schenkadmin (2026). [*AI Chatbot Legal Liability: Who Pays for Bad Medical Advice?*](https://schenklawfirm.com/blog/ai-chatbot-legal-liability). schenklawfirm.com (commercial).
18. Executive Office of the President (2025). [*Removing Barriers to American Leadership in Artificial Intelligence*](https://thefederalregister.org/documents/2025-02172/removing-barriers-to-american-leadership-in-artificial-intelligence). thefederalregister.org (reference).
19. The White House (2025). [*Ensuring a National Policy Framework for Artificial Intelligence*](https://www.whitehouse.gov/presidential-actions/2025/12/eliminating-state-law-obstruction-of-national-artificial-intelligence-policy#:~:text=Sec,national%20policy%20framework%20for%20AI). whitehouse.gov (official).
20. ftc.gov (n.d.). [*ai-policy-statement_0.pdf*](https://www.ftc.gov/system/files/ftc_gov/pdf/ai-policy-statement_0.pdf). ftc.gov (official). Cited at pages 1, 7, 8.
21. sites.law.berkeley.edu (2024). [*FTC Launches Operation AI Comply: When Do AI Claims Cross into Deception?*](https://sites.law.berkeley.edu/thenetwork/2024/11/20/ftc-launches-operation-ai-comply-when-do-ai-claims-cross-into-deception). sites.law.berkeley.edu (institutional).
22. ftc.gov (n.d.). [*FTC Seeks Public Comment on Policy Statement Addressing AI Accuracy*](https://www.ftc.gov/news-events/news/press-releases/2026/07/ftc-seeks-public-comment-policy-statement-addressing-ai-accuracy). ftc.gov (official).
23. Mitchell, M., Wu, S., Zaldivar, A., et al. (2019). *Model Cards for Model Reporting*. FAT* '19: Conference on Fairness, Accountability, and Transparency. Cited at pages 1, 3.
24. Mitchell, M., Wu, S., Zaldivar, A., Barnes, P., Vasserman, L., Hutchinson, B., Spitzer, E., Raji, I. D., Gebru, T. (2018). *Model Cards for Model Reporting*. arXiv preprint 1810.03993. Cited at page 9.
25. Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Daumé, H., Crawford, K. (2018). *Datasheets for Datasets*. arXiv preprint 1803.09010. Cited at pages 1, 3, 4.
26. Standards, N. I. o., (U.S.), T. (2024). *Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile*. University of North Texas Digital Library (University of North Texas). Cited at pages 1, 6, 32, 50.
27. ftc.gov (n.d.). [*FTC Announces Crackdown on Deceptive AI Claims and Schemes*](https://www.ftc.gov/news-events/news/press-releases/2024/09/ftc-announces-crackdown-deceptive-ai-claims-schemes). ftc.gov (official).
