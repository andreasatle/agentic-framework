# Is abc Proved? The abc Conjecture, Mochizuki's IUT, and What Lean Can and Cannot Settle

## The short answer

The abc conjecture is not accepted as proved, and the mainstream mathematical community still regards it as unproven[1].
Shinichi Mochizuki's 2012 proof, built on inter-universal Teichmüller theory (IUT), is a claim that has not gained broad acceptance[1].
Scholze and Stix say the dispute turns on one step, Corollary 3.12 of IUT III, where an identification is made that they judge fatal, while Mochizuki and Hoshi dispute that this is a gap at all; each side's view is its own opinion[2, 3].
Lean could help record the argument, but it cannot by itself decide whether those identifications are legitimate.
Each statement in this piece is labelled as proved, as claimed by its authors, or as someone's opinion, and the holder of any opinion is named.

## What the abc conjecture says

For a positive integer $n$, the radical $\operatorname{rad}(n)$ is the product of the distinct primes dividing $n$, so $\operatorname{rad}(16)=2$ and $\operatorname{rad}(18)=2\cdot 3=6$[1].
Three positive integers $a$, $b$, $c$ form a coprime triple when they are relatively prime and satisfy $a+b=c$[1].
Oesterlé and Masser proposed the conjecture in 1985[4].

In its epsilon form, the conjecture says that for every positive real number $\varepsilon$ there are only finitely many coprime triples with $a+b=c$ such that $c > \operatorname{rad}(abc)^{1+\varepsilon}$[1, 4].
An equivalent form says that there is a constant $K_\varepsilon$ with $c < K_\varepsilon \cdot \operatorname{rad}(abc)^{1+\varepsilon}$ for all coprime triples[1].
The quality of a triple is $q(a,b,c)=\dfrac{\log c}{\log \operatorname{rad}(abc)}$, so the conjecture says that only finitely many coprime triples have $q(a,b,c) > 1+\varepsilon$ for each $\varepsilon>0$[1].
A typical triple has $c < \operatorname{rad}(abc)$ and hence $q<1$, while infinitely many triples have $q>1$[1].

The equation $a+b=c$ ties additive structure (sums) to multiplicative structure (prime factorizations), and the conjecture limits how small the prime content of such a sum can be[1].
As a worked example, take $a=2$, $b=3^{10}\cdot 109$ and $c=23^5$, so that $2+6436341=6436343=23^5$.
The three numbers are coprime, and their distinct primes are $2$, $3$, $109$ and $23$, so $\operatorname{rad}(abc)=2\cdot 3\cdot 109\cdot 23=15042$.
Therefore $q = \dfrac{\log 6436343}{\log 15042} \approx 1.63$, which is close to the record quality of 1.6299 that the source reports for a different triple, $a=2$, $b=310\cdot 109$, $c=235$[1].
Such triples are rare because a large $c$ needs $a$, $b$ or $c$ to be divisible by high powers of a few small primes, here $3^{10}$, so that $\operatorname{rad}(abc)$ stays small compared with $c$[1].

Scholze and Stix describe abc as the special case of Vojta's height inequality for the projective line over $\mathbb{Q}$ with respect to the divisor $D=0+1+\infty$[2].
Vojta's inequality is conjectured more generally for the height of points on any hyperbolic curve $(X,D)$, meaning one where $\omega_X(D)$ is ample[2].
Scholze and Stix note that, by Belyi maps, the general inequality reduces to elliptic curves, where a form of it is Szpiro's conjecture[2].
The abc conjecture arose from attempts by Oesterlé and Masser to understand the Szpiro conjecture about elliptic curves, and it was shown to be equivalent to the modified Szpiro conjecture[1].

## Why it matters

The abc conjecture matters because many known and conjectured results follow from it, and the sources list them without proof[1].
Dorian Goldfeld called abc "The most important unsolved problem in Diophantine analysis", which is his own opinion as the sources report it[1].

The first consequence is Fermat's Last Theorem for large exponents.
Suppose $a^n+b^n=c^n$ with $a,b,c$ coprime positive integers and $n \geq 6$; since $c$ is the largest term, the quality $q(a,b,c)=\log c/\log \operatorname{rad}(abc)$ comes out near $n$, a step of our own sketch from the definition rather than a quoted result[1].
The source states that FLT for $n \geq 6$ follows easily from an effective form of a weak version of abc, and that a finite upper bound of 2 on qualities suffices for a very short proof[1].
This is a conditional consequence, since abc itself is not proved, and FLT is proved by Wiles and Taylor–Wiles using heavy machinery[4].

The second consequence is Faltings' theorem on the finiteness of rational points on curves, the Mordell conjecture[1].
Noam Elkies showed in 1991 that the abc conjecture implies Mordell's conjecture, which is Faltings' theorem.
The sources do not give Elkies' argument, so this reduction is stated as background rather than as sourced.
The sources say that Roth's theorem and Faltings' theorem both follow from abc, but do not give the argument[4].

The third consequence concerns Szpiro's conjecture on elliptic curves, the source of abc[1].
Oesterlé and Masser arrived at abc by trying to understand the Szpiro conjecture, and abc was shown to be equivalent to the modified Szpiro conjecture[1].

Other listed consequences include the Beal conjecture, where abc would give finitely many counterexamples, the Fermat–Catalan conjecture, Roth's theorem, and Tijdeman's theorem[1].

## What is proved without IUT

The epsilon form of abc is not known to be proved, and the sources give only weaker unconditional bounds on $c$ in terms of $R=\operatorname{rad}(abc)$, the product of the distinct primes dividing $abc$[1].
Each known bound makes $c$ at most the exponential of a power of $R$: Stewart and Tijdeman (1986) give $c < \exp(K_1 R^{15})$, Stewart and Yu (1991) give $c < \exp(K_2 R^{2/3+\varepsilon})$, and Stewart and Yu (2001) give $c < \exp(K_3 R^{1/3} (\log R)^3)$, with $K_1$ and $K_3$ absolute constants and $K_2$ depending only on $\varepsilon$[1].
Pasten's 2023 preprint, which its author presents as a claim, improves the Stewart–Yu bound with a subexponential form[5].
Under the extra hypothesis $a \le c^{1-\eta}$ for some $\eta>0$, the preprint gives $\log c \le \eta^{-1}\exp(\kappa\sqrt{(\log R)\log_2 R})$, where $\log_2$ is the iterated logarithm $\log\log$[5].
Without that hypothesis, with $q=\min\{P(a),P(b),P(c)\}$ and $P(m)$ the largest prime factor of $m$, it gives $\log c \le q\exp(\kappa\sqrt{(\log R)\log_2 R})$, which the author calls the first improvement on Stewart–Yu in more than two decades[5].
These are the author's claims in a preprint, not results accepted by the sources as settled[5].
The sources do not give an exact exponent for the earlier subexponential bound beyond the forms quoted, and they do not state the exact Stewart–Tijdeman or Stewart–Yu exponents beyond those listed above[5].
The method combines linear forms in logarithms with a modular approach based on Shimura curves, the author's own connection between Shimura curves and abc[5].
As an application, the preprint claims $P(n^2+1) \ge \kappa(\log_2 n)^2/\log_3 n$ for an absolute constant $\kappa>0$, improving Chowla's 1934 estimate of size $\log_2 n$[5].

The Mason–Stothers theorem is the function-field analogue of abc: for nonzero, pairwise coprime polynomials $a,b,c\in k[t]$ over a field $k$ with $a+b+c=0$, either $a'=b'=c'=0$ (formal derivatives) or $\max\{\deg a,\deg b,\deg c\}<\deg\operatorname{rad}(abc)$, where the radical of a polynomial is the product of its distinct monic irreducible factors[4].
For coprime polynomials with $a+b=c$ this gives $\max\deg \le \deg\operatorname{rad}(abc)-1$[4].
The proof is short: the Wronskian $W(a,b)=ab'-a'b$ takes the same value for the pairs $(a,b)$, $(b,c)$, $(c,a)$ when $a+b+c=0$, and $a/\operatorname{rad}(a)$ divides $a'$, so the pairwise coprime factors $a/\operatorname{rad}(a)$, $b/\operatorname{rad}(b)$, $c/\operatorname{rad}(c)$ all divide $W$[4].
If $W\ne0$, then $\deg(abc/\operatorname{rad}(abc))\le\deg W<\deg a+\deg b$, which gives $\deg c<\deg\operatorname{rad}(abc)$; the same argument on the other two Wronskians gives the full bound, and $W=0$ forces $a'=b'=c'=0$[4].
Corollaries include nonsolvability of $ua^p+vb^q+wc^r=0$ when $1/p+1/q+1/r\le1$, polynomial Fermat's Last Theorem for $n\ge3$, and Davenport's theorem $\deg(f^3-g^2)\ge\tfrac12\deg f+1$[4].
Baek and Lee formalized the theorem in Lean 4 for fields of arbitrary characteristic, and the formalization has been integrated into mathlib[4].

Computational searches are a separate line of evidence: ABC@Home, launched in 2006 by Leiden University with Kennislink, seeks triples with $\operatorname{rad}(abc)<c$, and as of May 2014 it had found 23.8 million triples[1].
The highest-quality triple listed, $a=2$, $b=3^{10}\cdot109$, $c=23^5$, has $\operatorname{rad}(abc)=15042$ and quality $\log c/\log\operatorname{rad}(abc)\approx1.6299$[1].
Numerical evidence of this kind is experimental: no finite set of examples or counterexamples can resolve an asymptotic conjecture, though patterns may lead to insights[1].
None of the unconditional bounds, the Mason–Stothers theorem, or the computational searches proves the abc conjecture[1, 4, 5].

## A brief history

The dates below record events in the IUT dispute. Each entry says whether it is a dated fact or a statement that one party makes, in ordinary words.
Masser and Oesterlé formulated the abc conjecture in 1985, and nobody disputes this date[1].
Mochizuki made his work public in August 2012, posting four IUT preprints to his institution's preprint server and website without announcing them to colleagues[6].
Workshops on IUT were held at RIMS in March 2015, in Beijing in July 2015, in Oxford in December 2015 and at RIMS again in July 2016, and these events did not change the status of the claimed proof[6].
In March 2018, Scholze and Stix visited Kyoto University for discussions with Mochizuki and Hoshi, which did not resolve the differences[6, 7].
Scholze and Stix's report, dated May 2018 and updated in September 2018, identifies a gap in the proof of Corollary 3.12 of IUT III, the step the abc argument depends on; this is a fact about the report's content, and whether the gap is real is a matter of dispute[6, 7].
Scholze and Stix state that the gap is so severe that small modifications will not rescue the proof strategy, which is their own assertion[6].
Mochizuki's comments of July 2018 dispute the Scholze–Stix manuscript and maintain that the gap results from their simplifications, which is his own assertion[8].
The four IUT papers were published in PRIMS in 2021[6].
Kirti Joshi's 2024 'Arithmetic Teichmüller spaces' papers claim a repair of the theory and a proof of abc, which is Joshi's own assertion[9].
Joshi's 2025 final report states that every assertion of Scholze and Stix is mathematically false and that Mochizuki's proof is incomplete, which is Joshi's own assertion[9].
Mochizuki's October 2025 report states that IUT is well established and that the Scholze–Stix manuscript contains no proof of its main assertion, which is his own assertion[10].
The 2026 developments are the Project LANA interim report and Mochizuki's April 2026 formalization progress report, which the sections on the dispute and on formalizing IUT cover.

## What the dispute is actually about: identifications

The dispute turns on one identification step, and the sources describe its logical shape but disagree about whether the identification is legitimate.
Put plainly, what is proved is the shape of the argument, while whether the identification is legitimate is someone's opinion.

Anabelian geometry, in plain terms, is the idea that some geometric objects can be recovered from their symmetry data alone, meaning the Galois or fundamental group data[11].
Scholze and Stix note that, for the objects in the IUT papers, geometry and group theory are equivalent in this sense, so the anabelian input concerns which group isomorphisms come from isomorphisms of curves[2].

IUT works with many parallel copies of the same arithmetic data, called Hodge theaters, and each Hodge theater is a certain amount of data that abstractly comes from the fixed once-punctured elliptic curve[2].
A pilot is a single marked element of a structure that is carried across a link, and the q-pilot is the collection of Tate parameters q at the bad places[2].
A Θ-link is a full poly-isomorphism between the prime-strips built from the two sides, where a poly-isomorphism is the set of all isomorphisms between two objects rather than one chosen isomorphism[2, 11].
The Θ-link forgets the concrete embeddings of the pilot elements into the rings and keeps only the abstract prime-strip data[2].
Mochizuki's comments state that the Θ-link depends essentially on fixing the multiplicative structures of the rings involved, so it cannot be invariant under identifying its domain and codomain[8].
The multiradial algorithm of Theorem 3.11 relates the distinct ring structures on the two sides by embedding objects from both sides into a common container, at the cost of indeterminacies[8].

Log-shells are sets of logarithms of local unit data, and volume containers are the common containers in which log-volumes are compared[11].
The q-pilot log-volume is computed by the native holomorphic structure as $-|\log(q)|$[11].

The crux lies between Theorem 3.11 and Corollary 3.12: the question is whether the object computed from the q-pilot in its native structure and the object obtained through the multiradial, Kummer-theoretic procedure are legitimately identified, so that the inequality $-|\log(q)| \le -|\log(\Theta)|$ holds[11, 2].
Scholze and Stix note that the symbols in this inequality have a distinct meaning defined in IUTT-3 and are not simply minus absolute values of logarithms[2].
Scholze and Stix argue that the identification forces the two sides to coincide, so that the inequality is empty, and that the gap they find cannot be repaired by small modifications[2].
Their argument is that the diagram of identifications of real lines commutes only up to a factor growing like $O(\ell^2)$, and such a factor would make the resulting inequality too weak to yield abc[2].
Mochizuki's July 2018 comments reject this, stating that the argument in the Scholze–Stix section misrepresents Step (xi) of the proof of Corollary 3.12, and that the loop they require to commute does not occur in that proof[8].
Mochizuki further argues that the objection confuses distinct ring structures and labels, and that such a contradiction, arising from an arbitrarily modified version of the argument, differs from a gap in the logical structure[8].

Project LANA's 2026 report agrees that the Scholze–Stix diagram does not commute and that repairing it would need a factor too large to prove abc[11].
LANA locates the real question in a compatibility condition, labelled (9-1), asserting that the map from the q-pilot and the map from anabelian methods agree for some suitable choice of integral structure, and it reports that this compatibility is not manifestly false[11].
LANA states that it does not have a proof of this compatibility[11].
The report does not offer a final verdict on the validity of IUT theory, and many LANA members hold that the original paper does not contain at least a formalizable proof, although they could not reach consensus on this[11].

The logical shape of the argument from Theorem 3.11 to Corollary 3.12 is a matter of record in these sources, though the LANA authors say they have not been able to fully follow the reasoning[11].
Whether the identification across the Θ-link is legitimate is an opinion: Scholze and Stix hold that it is not, while Mochizuki holds that the objection confuses distinct objects[2, 8].

## Joshi's repair and the responses

Joshi's 2025 final report says that his own work gives a robust version of the theory Mochizuki claimed, that every mathematical assertion of Scholze and Stix is false, and that Mochizuki's own proof is incomplete[9].
Joshi also says that the abc conjecture therefore 'stands established' by the combination of his papers and Mochizuki's[9].
These are Joshi's own claims, and the sources do not show them accepted by anyone else.
The gap Joshi names is that Mochizuki's notion of an arithmetic holomorphic structure is not shown to yield two or more such structures[9].
Joshi argues that this must be shown because the proof compares and averages over quantities arising from many such structures[9].

Mochizuki's March 2024 report, written on two of Joshi's preprints, rejects them as a whole[12].
It states that the preprints show their author to be profoundly ignorant of the actual mathematical content of inter-universal Teichmüller theory[12].
It also argues that Joshi's central assertion, that the plurality of arithmetic holomorphic structures is not proven in the IUT papers and so Corollary 3.12 is incorrect, is mathematically false[12].
Whether the preprints have any meaningful content is Mochizuki's opinion, and Joshi's own papers reject his reading[13].
Mochizuki's October 2025 report also refers to this exchange, as the sources record it[10].

Project LANA's 2026 interim report records that attempts at reformulation or alternative explanation by Taylor Dupuy, Kirti Joshi, and others appeared, together with criticisms of those attempts[11].
The report does not give a final verdict on the validity of IUT theory and says it has not reconstructed a proof of the compatibility problem it isolates[11].
Its own reading, that the remaining point concerns diagrammatic commutativity or the identity of a specific isomorphism, is the analysis of the LANA authors and not a verdict[11].
The report says this reading is close to the criticism by Scholze and Stix but differs from it in several respects[11].

Neither Mochizuki nor Scholze and Stix accepts Joshi's claims, as the sources give them[12].
No independent acceptance of Joshi's repair is documented in the sources.

## Lean, mathlib and the size of comparable projects

Formal verification works by having a small program, the proof kernel, check every inference from the definitions and axioms, so a machine-checked proof is only as trustworthy as the statement and definitions that humans accept.
Lean's type theory is dependent and adds a choice axiom and propositional extensionality[14].

Mathlib is a community-driven library of formalized mathematics for Lean, with no central organization, that grew from 15k to 140k lines of code in two years and had 73 contributors and 11 maintainers in 2019[14].
It is designed as a basis for research-level mathematics and as a standard library, much of its content is undergraduate-level mathematics, and analysis is described as a weaker point[14].
Its structure uses type classes to organize algebraic and order structures, and it relies on tactic automation, including the simplifier simp[14].
The 2019 paper does not discuss anabelian geometry, Teichmüller theory or Grothendieck-universe technology, so for IUT the reader should infer a gap from these missing prerequisites rather than from a stated shortfall[14].
Mathlib does build cardinals from a universe, so some universe machinery exists, but how IUT's universes would be encoded is a choice the sources do not discuss[14].

Buzzard's Fermat's Last Theorem project uses Patrick Massot's blueprint software and follows a 21st-century route built on the R = T idea rather than the original Wiles proof[15].
Before the 2026 claim, the project was expected to take years, and the blueprint for its initial phase alone runs to 86 pages[16].
Anthropic's September 2026 blog post claims that Claude, working largely autonomously over 11 days, wrote the first complete computer-checked proof of Fermat's Last Theorem in Lean; this is the company's claim, and the sources do not verify it independently[16].
The post reports 13 million lines of Lean, over five times the size of mathlib, and says a comparator confirmed that the theorem's statement matches mathlib's statement of FLT[16].
If the claim holds, it shows that a well-specified existing theorem with an agreed statement can be autoformalized quickly against mathlib.
It does not show that IUT can be formalized the same way, because the IUT dispute concerns whether the definitions capture the intended objects, which an FLT statement does not; this is my analysis, not a source's finding.
The Liquid Tensor Experiment is not covered by these sources and is mentioned only as general background.

The Mason–Stothers formalization by Baek and Lee formalizes an elementary proof for arbitrary fields, has been integrated into mathlib, and covers the polynomial Fermat–Catalan, elliptic curve and Davenport corollaries[4].
The authors report that the elliptic-curve corollary requires a large body of code for algebraic manipulation, so even a short polynomial result took substantial formal work[4].

## Formalizing IUT: efforts and whether it could settle the dispute

Two statements of inter-universal Teichmüller theory (IUT) sit at the centre of the dispute: Theorem 3.11 and Corollary 3.12 of IUT III, from which the inequality that would yield abc is derived[11].
Mochizuki's October 2025 report states that the significance of Lean for IUT lies in producing a precise record of the logical structure of IUT, one that can be used to communicate its simplicity to other mathematicians[10].
The same report is sceptical that Lean-style formalization can resolve social and political disputes, yet calls it the best and perhaps only available technology for that purpose[10].
It names the lack of professional mathematicians with both a thorough understanding of IUT and professional Lean expertise as the main practical obstacle to formalization[10].

The April 2026 preliminary progress report, written jointly with Hoshi, Yamashita and Yang, describes Lean formalization as a communication tool and calls the logic of the final portion of IUT simple[3].
It plans five stages, with Stage 1 being the implication from Theorem 3.11 to Corollary 3.12, which the report says has received the most public attention[3].
The later stages cover the proof of Theorem 3.11 itself, earlier IUT results, and earlier anabelian results, and the report suggests that groups outside its own research group could take up the most routine of these[3].
Its skeletal Lean code for the implication from Theorem 3.11 to Corollary 3.12 moves the operation 'hull+det' into an intermediate statement, so that the core task becomes a simultaneous comparison of the q-pilot and the Θ-pilot[3].
The report describes this code as skeletal and says that work on the algorithmic parallel transport aspect is ongoing[3].
Project LANA states that its objective regarding the verification of IUT lies in its Lean formalization[11].
The sources examined for this section contain no statements on IUT formalization by Scholze, Buzzard or Joshi.

As analysis, a Lean proof that the stated steps imply Corollary 3.12 would settle a narrow question: whether those steps, given their definitions, logically entail the conclusion.
It could not settle whether the formal definitions of Hodge theaters, log-shells and the Θ-link capture the informal objects, which is where the dispute lies.
A skeleton with abstract axioms could therefore encode the contested identification as an assumption, so a successful proof would show only that the axioms suffice.
The LANA report locates the open point in the compatibility between the construction from the q-side and the construction through the multiradial procedure, and says the project does not yet have a proof of that compatibility[11].
The LANA report also states that the Lean code produced so far still contains many black boxes and is not a complete formal proof[11].

As opinion, the objection that a failed formalization can be blamed on the translation is a fair point of method, since a failure may reflect a faulty encoding rather than a faulty argument.
Its mirror image is that a successful formalization can be blamed on a wrong formalization of the key definitions, so success alone would not settle the dispute.
Mochizuki raises a related concern that Lean code verifies only what it says, not the human intentions attached to it[10].
As analysis, an acceptable test would need statements agreed in advance by both sides, definitions checked independently by people who did not write them, and an explicit treatment of universes and indeterminacies.

## Side-by-side: the positions and approaches compared

The table sets the main positions side by side, and each row says whether a statement is established, asserted, or a named person's judgment.
In ordinary words, a statement is proved when a checked argument establishes it, claimed when its author asserts it without the community having accepted it, and someone's opinion when a named person judges it.
Mochizuki and a few other mathematicians claim that IUT yields a proof of abc, but the mathematical community has not accepted this[6].

| Position | Claim about abc | Status and whose view | Main evidence | Role of Lean | Key weakness |
|---|---|---|---|---|---|
| Mason–Stothers (function fields) | A polynomial analogue, not the integer conjecture | Proved and formalized in Lean 4 | Derivative-based argument | Formalized and merged into mathlib | Does not transfer directly to integers[4] |
| Pasten and earlier unconditional bounds | Bounds on c in terms of rad(abc), weaker than the epsilon form | Pasten's 2023 preprint: a claim by its author | Linear forms in logarithms; Shimura-curve methods | None reported | Bounds are not the epsilon form[5] |
| Mochizuki's IUT | Proves abc | Claimed by Mochizuki and a few others; not accepted by the community | Four 2012 preprints, published in PRIMS in 2021 | Mochizuki's opinion: formalization is straightforward in principle | Gap at Corollary 3.12 identified by Scholze and Stix; Mochizuki's opinion is that they simplified the theory[6, 10] |
| Scholze–Stix | No proof; the Corollary 3.12 gap is, in their opinion, severe | Their opinion | Analysis of identifications between Hodge theaters | No Lean role; the gap is conceptual | Simplifications disputed by Mochizuki[2] |
| Joshi's repair | abc is proved by a rebuilt theory | Joshi's claim; Joshi's opinion that Mochizuki's proof is incomplete | Joshi's arXiv series and 2025 report | Not described in the sources | Mochizuki's proof is incomplete, in Joshi's opinion[9] |
| Project LANA's neutral analysis | No verdict on IUT | Neither proved nor claimed; no verdict given | Reconstruction of the step from Theorem 3.11 to Corollary 3.12 | Lean formalization in progress | A compatibility problem is isolated but no proof is reconstructed[11] |
| Lean-formalization route | Would check stated lemmas, not abc itself | Mochizuki's stated plan; no completed formalization in the sources | Skeletal Lean code for the step from 3.11 to 3.12 | Central role as a shared record | Trusted definitions and faithful translation of identifications[3] |

Joshi's claims and the objections of Mochizuki and Scholze–Stix are not reconciled in the sources, so each cell should be read with its attribution[9, 10].

## Verdict and open questions

In plain words, abc is not accepted as proved, and the mainstream mathematical community still regards it as unproven[1].
That view is the community's, as Wikipedia reports it, and Mochizuki's claimed proof has not convinced the number theory community at large[1].
Scholze and Stix's view that the gap is so severe that small modifications will not rescue the proof strategy is their own opinion, which Mochizuki disputes[2].
Project LANA has not reconstructed a proof of the required compatibility and gives no final verdict, so it neither accepts the proof nor settles the matter against it[11].
Mochizuki presents a Lean formalization as a communication tool, which is his own opinion about what such a formalization is for[3].
Joshi's claimed repair is not accepted in the sources reviewed here, and no independent acceptance of it is documented there.

The open questions are as follows.

- Is the identification at Corollary 3.12 legitimate, so that the inequality holds, or does it make the inequality vacuous as Scholze and Stix claim[2, 11]?
- Can IUT's statements be encoded in Lean faithfully[3]?
- Will Mochizuki's Lean project be completed and independently reviewed[3]?
- Can Pasten-type unconditional bounds approach the conjecture's epsilon form[5]?
- Is Joshi's theory a real alternative, or does it remain an unaccepted claim?

## Summary and self-check questions

The abc conjecture is not accepted as proved, and the mainstream view still treats it as a conjecture[1].
Mochizuki's claimed proof through inter-universal Teichmüller theory (IUT) has not been widely accepted, because at least one specific point in the argument has been identified as a gap by some other experts[1].
For each $\varepsilon>0$, the conjecture says that only finitely many coprime triples with $a+b=c$ satisfy $c>\operatorname{rad}(abc)^{1+\varepsilon}$, where $\operatorname{rad}(n)$ is the product of the distinct primes dividing $n$[1].
The Mason–Stothers theorem, the polynomial analogue, has an elementary proof and has been formalized in Lean 4 and integrated into mathlib[4].

As a worked check, take the triple $(3,125,128)$: here $3\cdot125\cdot128=2^7\cdot3\cdot5^3$, so $\operatorname{rad}(abc)=2\cdot3\cdot5=30$ and $q(3,125,128)=\dfrac{\log 128}{\log 30}\approx 1.4266$[1].

- Pick a different coprime triple with $a+b=c$, compute $\operatorname{rad}(abc)$ by listing the distinct primes of $abc$, and then compute $q(a,b,c)=\log c/\log\operatorname{rad}(abc)$[1].
- Why is Mason–Stothers provable by an elementary argument while abc is not, and what role do derivatives and the Wronskian play[4]?
- What exactly is disputed at Corollary 3.12: whether the object computed from the q-pilot and the object from the multiradial procedure may be legitimately identified[3]?
- What separates proved from claimed in the IUT story[1]?
- Why would a failed or a successful Lean formalization of IUT each be contestable[3]?
- What does the size of the FLT formalization suggest about IUT[16]?

## References

1. Contributors to Wikimedia projects (2003). [*abc conjecture*](https://en.wikipedia.org/wiki/Abc_conjecture). en.wikipedia.org (reference).
2. Scholze, P., Stix, J. (2018). *Why abc is still a conjecture*. Manuscript. Cited at pages 1, 2, 3, 4, 5, 6, 8, 9, 10.
3. Mochizuki, S. (2026). *On the Formalization of IUT: A Preliminary Progress Report [Joint work in progress with Y. Hoshi, G. Yamashita, Y. Yang, ...]*. Progress report, RIMS Kyoto University, April 2026. Cited at pages 2, 4, 9, 11.
4. Baek, J., Lee, S. (2024). [*Formalizing Mason-Stothers Theorem and its Corollaries in Lean 4*](https://arxiv.org/pdf/2408.15180). arxiv.org (scholarly). Cited at pages 1, 2, 3, 4, 10, 16.
5. Pasten, H. (2023). *The largest prime factor of $n^2+1$ and improvements on subexponential $ABC$*. arXiv preprint 2312.03566. Cited at pages 1, 2.
6. Contributors to Wikimedia projects (2012). [*Inter-universal Teichmüller theory*](https://en.wikipedia.org/wiki/Inter-universal_Teichmuller_theory). en.wikipedia.org (reference).
7. Klarreich, E. (2018). *Titans of Mathematics Clash Over Epic Proof of ABC Conjecture*. Quanta Magazine, 20 September 2018.
8. kurims.kyoto-u.ac.jp (2018). [*Comments on the Manuscript By Scholze-stix Concerning Inter-universal Teichmüller Theory (iutch)*](https://www.kurims.kyoto-u.ac.jp/~motizuki/Cmt2018-05.pdf). kurims.kyoto-u.ac.jp (institutional). Cited at pages 3, 6, 7.
9. Joshi, K. (2025). *Final Report on the Mochizuki-Scholze-Stix Controversy*. arXiv preprint 2505.10568. Cited at pages 1, 6.
10. Mochizuki, S. (2025). *Report on the Current Situation Surrounding Inter-Universal Teichmüller Theory (IUT)*. Report, RIMS Kyoto University, October 2025. Cited at pages 1, 2, 19, 21, 28.
11. Project LANA (2026). *Project LANA Interim Report on IUT Theory*. Interim report. Cited at pages 1, 2, 4, 5, 7, 17, 19, 43, 46, 49.
12. Mochizuki, S. (2024). *Report on the Recent Series of Preprints by K. Joshi*. Report, RIMS Kyoto University, March 2024. Cited at pages 1, 5.
13. Joshi, K. (2024). *Construction of Arithmetic Teichmuller Spaces IV: Proof of the abc-conjecture*. arXiv preprint 2403.10430. Cited at page 4.
14. The mathlib Community (2019). *The Lean mathematical library*. arXiv preprint 1910.09336. Cited at pages 1, 2, 3.
15. Lean FLT project web page (no author shown) (n.d.). *Formalizing Fermat's Last Theorem in Lean: A Landmark Mathematical Project*. Web page.
16. Anthropic (2026). *Formalizing Fermat's Last Theorem*. Anthropic blog post (Science), 4 September 2026.
