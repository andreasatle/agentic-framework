# When Cars Drive Themselves: What Could Change in the Next 10 to 20 Years

## The one question that organises everything: what share of cars drive themselves?

For daily life, the useful question is how many cars on the road drive themselves, because a feature that helps only a few cars can do little for traffic as a whole.
The share of cars with a given technology is called penetration.
This document uses three thresholds as a running thread: a few percent of cars, about half, and nearly all.
At a few percent, some benefits, such as improved mobility for affluent non-drivers, may occur when autonomous vehicles are relatively uncommon and costly[1].
At nearly all, many potential benefits require that most or all vehicles on a road operate autonomously[1].

Driving automation comes in levels, and the key difference is whether a human must supervise.
Today, Level 4 means a car that drives itself with no driver involved, but only within limits such as a mapped area, and that can bring itself to a safe stop[2].
Litman's 2015 table lists Level 4 as self-driving in all conditions[1].
That is a wider meaning than today's, and this document uses today's meaning unless it says otherwise.
A 'connected' car exchanges messages with other cars or roadside units, whereas a 'self-driving' car decides how to drive itself.

Every number in this document carries one of three labels: MEASURED when it comes from real roads or tracks, SIMULATED when it comes from a computer model, and PROJECTION when it is a forecast, analyst opinion or survey-based estimate.
For example, the Australian study of connected and automated vehicles is a projection built on many assumptions, with scenarios reaching 30 percent fleet penetration in 2040, 2050 or 2070[3].

Imagine a jam on a busy motorway: one careful driver who keeps a generous gap helps only a little, because the jam is made by all the other drivers.
If the whole road were full of such drivers, the braking waves in the jam could fade and the road would carry more cars at a steadier speed.

## How fast could it happen? Forecasts, fleet turnover and the record of earlier promises

A new technology reaches most cars slowly because of fleet turnover: cars leave the road as they are scrapped, so even a perfect new car takes years to reach a large share[1].
Litman notes that vehicle innovations spread more slowly than other technologies because of high costs, strict safety requirements and slow fleet turnover[1].
He also states that large increases in new vehicle purchase, expenditure and scrappage rates would be required for most vehicles to be autonomous before 2050[1].
The following fleet turnover illustration is the tutorial's own, not a figure from the sources: suppose each year 5% of the cars, one in 20, are scrapped and replaced by new self-driving cars.
The share of the original cars still on the road after $n$ years is then $0.95^n$, where $n$ is the number of years, so about 60% remain after 10 years and about 36% after 20.

$$
S_n = 0.95^n
$$

The World Economic Forum's 2025 report is a projection: it expects only about 4% of new personal cars sold in 2035 to have Level 4 capabilities[2].
That is a share of new sales, not of all cars on the road, which stays far smaller for years because old cars leave slowly.

Bansal and Kockelman's study is a simulation, not a measurement, of Americans' long-term adoption of connected and autonomous vehicle technologies from 2015 to 2045[4].
It was calibrated on a survey of 2,167 Americans, and respondents with a non-zero willingness to pay would pay on average $5,551 for Level 3 automation and $14,589 for Level 4 automation[4].
The model cut technology prices by 5% or 10% a year and raised willingness to pay by 0%, 5% or 10% a year[4].
Under a 5% annual price drop with constant willingness to pay, 24.8% of the privately held light-duty fleet has Level 4 automation by 2045, about a quarter of cars[4].
Under a 10% annual price drop and a 10% annual rise in willingness to pay, the share jumps to 87.2%[4].
This is a simulation calibrated on stated preferences, not a measurement, and it covers privately owned cars only.

Dated promises by companies are projections, and Elon Musk's record shows how often they miss.
In 2013 Musk said Tesla should be able to do 90% of miles driven autonomously within three years, and that prediction was not met[5, 6].
In 2015 he said complete autonomy would come in approximately two years, and that was not met either[5, 6].
A 2026 article reports that Musk has missed four robotaxi timelines since 2025[5].
As of 2024, Tesla's system was still classified as SAE Level 2, which requires constant driver supervision[6].
Litman's predictions were more cautious: the 2020s and perhaps the 2030s would bring expensive novelties with limited abilities[1].

The lesson has two parts.
Dated promises by companies are projections that have often been wrong, and fleet arithmetic is slower than demonstrations.
Driverless Level 4 service already operates in several cities, according to one commentary on Waymo[6].

## Safety on real roads: which crashes disappear, which remain, which are new

Human error is behind most crashes: UK figures quoted by the government put it at about 88%, and US figures at over 90%.
That does not mean a driverless car would remove 88% or 90% of crashes, because a machine makes its own kinds of error.
A fair test compares the driverless car with human benchmarks for the same vehicle types, road types and places, and counts crashes per million miles[7].

The main measured study covers 56.7 million rider-only miles, meaning miles with no one behind the wheel, through January 2025[7].
All its authors work for Waymo, the crashes come from NHTSA Standing General Order reports, and the company supplied the rider-only mileage[7].
For any-injury-reported crashes and airbag-deployment crashes, the rate was statistically significantly lower than the benchmark[7].
For suspected serious injury+ crashes, the aggregate reduction was 85%, with a 95% confidence interval from 39% to 99%, but this rests on only two crashes[7].
By crash type, vehicle-to-vehicle (car-to-car) intersection crashes showed the largest reduction, 96% for any-injury-reported crashes, and pedestrian, cyclist, motorcycle and single-vehicle crashes were also significantly reduced[7].

A second measured study uses insurance claims rather than crash counts.
Over 25.3 million fully driverless miles, Waymo's property damage claims were 88% lower and bodily injury claims 92% lower than for all human drivers[8].
Against newer human-driven cars from 2018 to 2021, the reductions were 86% and 90%[8].
Claims count only crashes where the insured party contributed in some way, so they are not directly comparable to the crash-rate study[7].

Chen and Shladover, of the University of California, Berkeley, compared driverless, supervised and ride-hail driving in San Francisco, all on city streets[9].
Supervised AV driving had almost the same crashes per million miles as Uber human driving, and the driverless Waymo service had a lower rate[9].
The authors say the driverless sample is too small for firm conclusions, and the Cruise driverless service had a higher rate than the human benchmark[9].
The human benchmark is uncertain because Uber's reports were partly redacted and minor crashes may go unreported, so the human rate is probably higher than shown[9].

Some crash types largely disappear: single-vehicle, pedestrian, cyclist and intersection crashes were significantly reduced in the Waymo study[7].
Being struck from behind remains a risk: in Phoenix, the rate of rear-end struck crashes showed a statistically significant increase at the any-injury-reported level[7].
Most of these rear-end struck crashes happened while the Waymo vehicle was stopped or slowing, and the authors could not tell whether the car's own movement contributed[7].
The study does not establish which new kinds of crash, such as sudden braking or odd behaviour, come from the system itself.

The study's limits are that the human benchmark has uncertainty and possible bias, that underreporting was adjusted only for the any-injury-reported outcome, and that police reports have limited specificity[7].
The results come from one company's service in a few cities.
The tutorial's own reading is that at a few percent of cars on the road, the other cars are still human-driven, so the crashes that remain are largely caused by human drivers hitting self-driving cars.

## How do we know a driverless car is safe enough? Statistics, simulation and what changes with share

Before asking how safe a driverless car is, ask how you would know.
The obvious method is to test-drive cars on real roads and count failures, and developers do this, almost always with a trained operator ready to take over[10].
Kalra and Paddock concluded that test-driving alone cannot provide sufficient evidence of safety for fatalities and injuries, because existing fleets would take tens and sometimes hundreds of years to drive the required miles[10].

The argument can be followed in plain steps, as the tutorial's own simplified version of the authors' derivation.
Reliability is 1 minus the failure rate, so a car with a failure rate of $r$ per mile has reliability $R = 1 - r$, the chance that any single mile passes without failure[10].
With $n$ the number of failure-free miles and $C$ the confidence level, the authors write the no-failure relation as $C = 1 - R^n$, and solving for $n$ gives $n = \ln(1-C)/\ln(R)$, where $\ln$ is the natural logarithm[10].

$$
n = \frac{\ln(1-C)}{\ln(1-r)}
$$

For 95% confidence, $1-C = 0.05$, so the numerator is $\ln(0.05) \approx -3$.
For a small failure rate, $\ln(1-r)$ is close to $-r$, so $n \approx 3/r$, the 'rule of three' (the tutorial's own approximation).

$$
n \approx \frac{3}{r}
$$

Take a human fatality rate of about one per 100 million miles, so $r = 10^{-8}$ and $n$ is about $3 \times 10^{8}$, or about 300 million failure-free miles just to match that rate.
The authors' figure is 275 million failure-free miles for 1.09 fatalities per 100 million miles at 95% confidence[10].
Showing a car is better than humans takes far more miles, about 5 billion for a 20% improvement[10].
This is a mathematical result about how much evidence rare events need, not an experiment on any car.

Simulation is one answer: software runs through virtual scenes, and most development happens there before real-world validation[11].
Waymo states that it drives around 20 million miles a day in simulation and has driven over 15 billion miles in total, a company claim rather than on-road evidence[11].
Simulation can test rare scenarios cheaply, but it is only as realistic as its models and logged data, so it cannot by itself prove on-road safety.

The crash mix also changes with share.
Fagnant and Kockelman project, using a model with assumed inputs, that crash reductions grow with market penetration as human errors stop being the primary crash cause[12].
Litman lists new risks such as system failures and riders taking additional risks[1].
At a few percent share, remaining crashes are mostly human drivers striking self-driving cars, while at half or nearly all share, failures shared across many cars matter more.

## Traffic flow: stop-and-go waves and road capacity, and what share each needs

Flow is the number of cars that pass a point on a road each hour.
Write $q$ for flow in cars per hour, $k$ for density in cars per kilometre of lane, and $v$ for average speed, so that $q = k \times v$.
A road has a largest sustainable flow, its capacity, which the Atkins review defines as the maximum sustainable flow passing in one hour under favourable conditions[13].

Traffic waves emerge when the vehicular density exceeds a critical threshold, and small disturbances grow and travel backwards along the road as stop-and-go waves[14].
Earlier experiments reproduced these waves with a ring of about 20 human-driven cars, with no lane change, bottleneck or change of slope to trigger them[14].

Stern et al. ran a measured experiment on a closed circular track of 260 metres with 21 or 22 vehicles, not on public roads[14].
The other drivers were told not to smooth the traffic themselves, so the effect came from the one controlled car[14].
In the best run, compared with the wave under human control, velocity standard deviation fell by 80.8% and fuel consumption by 42.5%[14].
The authors suggest that flow control via a few mobile actuators, under 5% of vehicles, may be possible long before most vehicles are automated; this is their hypothesis, drawn from one track[14].

The controller needs a target speed, and the paper gives the rule as its equation 3[14].
Here $U$ is the desired average speed of traffic, estimated by the controller from its own speed over about one lap; $\Delta x$ is the gap from the car's front bumper to the rear bumper of the car ahead; $g_l$ and $g_u$ are lower and upper gap thresholds, set to 7 m and 30 m; and $v_{\text{catch}}$ is the extra speed, set to 1 m/s, allowed to catch up when the gap is large[14].

$$
v_{\text{target}} = U + v_{\text{catch}} \times \min\left(\max\left(\frac{\Delta x - g_l}{g_u - g_l}, 0\right), 1\right)
$$

The fraction $(\Delta x - g_l)/(g_u - g_l)$ measures where the gap lies between the two thresholds.
The min and max together keep the target between the average speed $U$ and $U + v_{\text{catch}}$, so a small gap gives $U$ and a large gap lets the car close in.
This needs only a very small share of cars, one in about twenty, but it is a specific test with one automated vehicle[14].

Capacity depends on gaps: headway, the average time separation of vehicles, is the reciprocal of traffic flow, so shorter headways allow higher throughput and greater capacity[13].
The following is the tutorial's own illustration, not a result from the sources: if a share $p$ of cars is automated with time gap $h_a$ and the rest human with gap $h_h$, the average gap is $h = p\,h_a + (1-p)\,h_h$, so capacity is about $3600/h$ cars per hour.
With $h_h = 1.4$ s and $h_a = 0.6$ s, the gain is small at $p = 0.05$ and grows only as $p$ approaches 1.

Chen et al. give a capacity formulation for mixed traffic in equilibrium, with lane policies of exclusive lanes and mixed-use lanes[15].
Atkins reports that capacity effects of adaptive and cooperative cruise control are mostly simulated and depend strongly on penetration, and some studies find little or negative effect at low shares[13].

The Federal Highway Administration's prototype used three vehicles on a closed track to test platooning, cooperative merging and speed harmonization[16].
The measured result is that the vehicles could execute front-join, rear-join and speed harmonization operations on a closed track[16].
The larger claims are simulated extrapolations: throughput up to 28% overall and up to 80% at the bottleneck, and travel time down up to 35%[16].

Damping waves was shown in a measured experiment with one controlled car among about 20, while capacity gains are mostly simulated and large only at high shares with vehicle-to-vehicle communication[14, 13].

## Cars that talk to each other and learn from shared data

The word 'connected' covers two different things, and the reader should keep them apart.
The first is radio or network messages passed between cars and roadside units, which the sources treat as part of vehicle-to-everything (V2X) communication[17].
The second is a fleet's shared learning, in which what one vehicle experiences is used to improve every vehicle[18].
A car's own sensors have limits: they have a limited range, and obstacles can block them[17].
Avedisov and colleagues propose collective perception messages, in which a connected car also reports objects its own sensors detect, including unconnected road users that are occluded or out of range[17].
In their simulated lane-change case study, messages from other cars reduced the share of time a car wrongly judged a lane change safe[17].
This result comes from simulation only, not from measurements on real roads.

A platoon is a group of cars following one another at short, coordinated gaps, much as a lorry convoy would.
The sources call such platoons 'road trains'[13].
The SARTRE project showed the need for cooperative adaptive cruise control (CACC), meaning cars that keep a short, automatic gap to the car ahead, to synchronise vehicles within platooning[13].
In a UK-style road study, simulated capacity rose by up to 21% with 20% of cars in road trains, and a driver gained no delay benefit from joining until more than 10% of vehicles had formed road trains[13].
For a US-style roundabout, a simulation found delay savings of 80%, but only with full (100%) penetration of CACC[13].
No research was found for the smaller UK mini roundabout[13].
A car can only benefit from messages that other equipped cars send, so messaging gains depend on how many cars carry the equipment.

Waymo says each software update reaches its entire fleet, so that 'a driving lesson for one teaches the whole fleet'[18].
These are company statements, not independent evidence.
Shared learning works from the first car, whereas vehicle-to-vehicle messaging pays off only when many cars carry it.
The same sharing has a downside: a bug in one software version can spread to every car that runs it, a risk discussed in the section on hacking and shared failure.

## Who gains mobility: older people, disabled people and places with poor transit

Driverless cars may matter most to people who cannot drive or would rather not.
The Valley Metro-Waymo pilot in Phoenix is a real-world test of this, though a small one[19].
Valley Metro's RideChoice program provides Americans with Disabilities Act (ADA) paratransit-certified people with disabilities and older adults age 65 and over with curb-to-curb service through taxi and ride-hail companies such as Lyft and Uber[19].
In the pilot, selected RideChoice participants rode Waymo's fully autonomous vehicles, but a safety operator sat on board for every ride, so the study measures attitudes to rides with a safety net, not unattended ones[19].
Participants were a small, self-selected group who received incentives, and their $3.00 fare was a subsidised fare, not the price a general rider would pay[19].
Participants rated Waymo rides higher than other RideChoice services on wait time, travel time and cost, and 59% said they were taking more trips after AVs were introduced[19].
Trip records showed more Waymo rides between 9:00 PM and 8:00 AM, which the authors suggest may reflect night shifts, a hypothesis since trip purpose was not recorded[19].
Riders reported that pick-up points were not always accurate, a problem for riders who are blind or use wheelchairs[19].
The vehicles offered a horn button to help blind riders find the car, audio cues of manoeuvres, text on in-vehicle displays, and Braille labels on ride buttons[19].
In rural Japan, a Roland Berger report projects that self-driving vehicles could cut the cost of running rural bus services mainly by reducing labour costs, bringing them close to profitability[20].
This is a projection, not a measured result.
The UK government says services could support greater freedom and independence for older and disabled people, but this is its expected benefit, not a measured outcome[21].
Benefits like these start at very low shares of cars because they come from service availability, not from traffic effects, but the small, incentivised sample means the findings describe that group only[19].

## Cities, parking and robotaxis compared with owning a car

A car that sits parked about 95% of the time uses little of its capacity, and a shared fleet tries to make each vehicle carry many more trips.
A self-driving taxi can drive itself to the next passenger, so one vehicle can in principle serve many more trips than a car that waits in one driveway.
Fagnant and Kockelman built an agent-based model, a program that follows each traveller and vehicle step by step, for shared autonomous vehicles in a gridded city; this is a simulation, not a measurement[22].
Preliminary results indicate that each shared vehicle can replace around eleven conventional vehicles, but adds up to 10% more travel than comparable trips[22].
Repositioning empty vehicles adds miles: in the base case, induced travel rose from 4.9% to 10.7% of total vehicle miles[22].
Limiting the fleet degrades service quickly: at 1,600 vehicles 1.1% of travellers waited more than five minutes, but at 1,400 vehicles the share rose to 11.8%[22].

Rodier's review of such simulations includes a Singapore study in which the shared automated fleet fare was 40% of the taxi fare, and that study found one shared automated taxi replacing one to four private cars[23].
The World Economic Forum notes that robotaxis' impact on capacity depends on whether they serve shared or private rides, and that if they primarily serve single riders, empty miles increase[2].
It also notes that most robotaxi operators do not build shared rides into their business models[2].
Neither source measures parking land or the number of cars needed, so the tutorial's own reading is that both depend on people actually sharing rides.
At a few percent of cars, robotaxis are a niche on top of existing cars, so parking and ownership change little.
At about half of cars, parking and ownership start to shrink, but only where rides are shared.
At nearly all cars, cities could in principle reallocate parking space, if the shared service works as the simulations assume.

Measured activity is already real: robotaxi firms in the United States have completed millions of paid rides without safety drivers, and Chinese firms have deployed hundreds of robotaxis in cities such as Wuhan[2].
The World Economic Forum warns that scaling is hard, because each city needs its own regulatory approvals and operators need depots and charging for hundreds or thousands of vehicles[2].

## Freight, driving jobs, insurance and the cost of a trip

Aurora Innovation announced in May 2025 that its driverless trucks had begun commercial service between Dallas and Houston, reporting over 1,200 measured miles without a driver[24].
Treat this company-reported launch as a starting point, not proof of scale.
Autonomous trucks are best suited to long-distance highway driving, while humans will still be needed to navigate local streets and handle non-driving tasks[25].
Viscelli, writing for Working Partnerships USA and the UC Berkeley Labor Center, projects that driverless trucks could replace many of the best long-distance trucking jobs while shifting work toward low-wage local and gig jobs[25].

The UK Automated and Electric Vehicles Act 2018 makes the insurer liable for accidents caused by an automated vehicle, and if the vehicle is uninsured the owner is held liable[26].
Where software is not updated, Channon and Marson consider a claim against the manufacturer more likely than one against the insured person, because the manufacturer likely has deeper pockets[26].
They suggest fewer crashes could lower premiums over time, but mass hacking of vehicles running the same software poses uncertain risks that could need a state-backed reinsurance pool[26].

Futu News reports US ride-hailing costs of $2.50–$3.00 per mile, versus $0.70–$1.06 for private-car ownership[27].
It reports Bank of America's analyst projection that pricing of $1.50–$2.00 per mile and a 20% share within 15 years could produce a $0.9–$1.2 trillion market[27].
Treat this conditional projection cautiously.
Fagnant and Kockelman's model-based projection puts social benefits around $2,000 annually per automated vehicle, rising when comprehensive crash costs are included[12].
Bank of America sees lower prices as a lever for mass adoption and projects that mainstream adoption could increase total miles travelled[27].

## What could go wrong (1): more travel from cheap trips and empty cars, and energy use

Cheaper and less tiring driving can make people drive more, and a driverless car can also drive with nobody in it[28].
Empty running is one route to extra travel: an automated vehicle may drive home or to cheaper parking, or drive empty to pick up passengers[28, 23].
In one simulated shared fleet in a grid city, relocating empty vehicles raised added travel from 4.9% to 10.7% of total miles once relocation strategies were in place[22].
This is a single simulation, and its figures depend on the fleet size and relocation rules chosen.
Rodier's white paper finds that empty relocation travel rises with parking prices and per-mile user costs, and falls with ride-sharing and transit[23].
Shared automated taxis could cut vehicle travel and emissions only if pricing or policy gets people to share[23].

A multiplier is a factor by which a quantity changes, so 1.10 means 10% more, and total energy is the product of several such factors, so a small rise in travel can cancel a large fall in energy per mile.
Wadud, MacKenzie and Leiby combine the effect of each mechanism multiplicatively in such a framework, and they do not predict the net result[28].
Mechanisms that push energy use down include eco-driving, platooning, lighter right-sized vehicles and fewer crashes[28].
Mechanisms that push it up include more travel, higher highway speeds, heavier comfort features, and travel by people who could not drive before[28].
Their scenarios range from a reduction of about 45% in road transport energy to a more than doubling, so the net can be a large decrease or a large increase[28].
These are projections from models and the literature, not measurements of real traffic.

At a few percent of cars, extra empty miles and induced travel are small against the whole road system, and smoother driving can outweigh modest added travel.
Wadud and colleagues find that many energy benefits may come through partial automation, while the largest downside risks appear more likely at full automation[28].
At half of cars or more, extra miles can cancel gains in traffic flow and emissions unless trips are shared or priced[23].

## What could go wrong (2): hacking and one failure shared by a whole fleet

Most road crashes start with one driver making one mistake, and those mistakes are scattered, because each driver errs at their own time and place.
Software changes this pattern, because a flaw in one program is copied into every car that runs the same version.
Channon and Marson note that hacking is likely to affect fleets of vehicles operating on the same software version rather than individual vehicles[26].
This is the flip side of the shared learning described in the section on cars that talk to each other and learn from shared data.

As a tutorial illustration, not a figure from any source, suppose one million cars each have a 1 in 1,000,000 chance per year of a crash caused by a random driver error.
The expected number of crashes is the number of cars times the chance per car: $1{,}000{,}000 \times \frac{1}{1{,}000{,}000} = 1$, or one crash a year across the group.
Now suppose one flawed update is installed in all one million cars.
The bug does not change the average: each car's chance stays at 1 in 1,000,000, so the expected count stays at one a year.
What changes is that the failures are correlated: if a shared condition triggers the bug, many cars can fail at the same moment instead of the failures being spread across the year.
Simultaneous failures in one place are much harder for roads, insurers and emergency services to absorb than the same number of scattered crashes.

KPMG, a consultancy, frames the risk as 'car hack times one million' and argues that fleetwide attacks are the next big disruptive threat to the automotive industry[29].
It states that the average car contains more than 150 million lines of code and a vast number of wireless connections[29].
In a KPMG consumer survey, 82 percent of consumers would be wary of, or never buy from, an automaker whose brand experienced a car hack[29].
This is a projection from a consultancy's analysis and survey, not a record of measured fleet attacks.

Known attacks on current cars are real: in 2015 researchers took control of an unaltered vehicle over a cellular connection[30].
Relay attacks have also stolen cars with wireless keyless entry, by relaying the signal from a key fob inside a building to an accomplice beside the car[30].
A single signal opening a whole fleet is a hypothetical extension of these single-car attacks, not a recorded event.

Channon and Marson argue that the liability question after a mass hack needs a strategy, and they recommend a national compensatory body with a guarantee fund from which victims can seek redress[26].
KPMG also says that the question of who is liable for a cyber breach is unsolved, with the driver, the insurer, the manufacturer and the technology supplier all possible candidates[29].

The effect depends on share.
At a few percent of cars, an attack or bad update reaches only the few self-driving cars on that software version, so the harm stays local.
At about half, or at nearly all, a common failure could stop a large part of traffic, so redundancy, controls on who can push updates, and sharing of threat information become public-safety questions.

## The three thresholds side by side: a few percent, about half, nearly all

The ideas in this section come together in one picture: each benefit of self-driving cars appears at a different share of cars on the road, and the three thresholds mark roughly where each kind of benefit becomes possible.
Here 'share' means penetration, the fraction of cars on the road that carry the technology.

| Benefit | Share needed | Evidence type |
|---|---|---|
| Wave damping by one automated car on a ring track | A few percent (one car in about twenty) | Measured on a closed track[14] |
| Capacity gains in mixed traffic | About half, depending on lane policy and gaps | Formulated, not measured on roads[15] |
| Australian net benefits: about $26 billion a year at 50%, $65 billion at 100% | About half versus nearly all | Projection resting on many assumptions[3] |
| Throughput up to 80% at a bottleneck, 28% overall | Nearly all | Simulated, from a three-vehicle closed-track prototype[16] |

At a few percent, the benefits are mostly individual and local: access for people who cannot drive, and lessons shared across a fleet.
On a circular track with more than 20 human-driven vehicles, controlling a single vehicle dampened stop-and-go waves, and the authors suggest flow control may be possible through fewer than 5% of vehicles[14].
That is one test on one track, not evidence about public roads, and at this share the effect on overall traffic is small.

At about half, the first capacity gains appear, but only where lanes and gaps are managed, because human and automated vehicles share lanes and their gaps interact.
Chen et al. formulate capacity for mixed traffic as a function of the penetration rate, the spacing of each vehicle type and the lane policy, such as exclusive automated lanes or mixed-use lanes[15].
An Australian projection, resting on many assumptions rather than measurement, estimates net benefits of about $26 billion (USD) a year at 50% penetration and about $65 billion (USD) a year at 100%[3].
The sources reviewed here do not quantify changes in parking, car ownership and jobs at about half.

At nearly all cars, the largest capacity gains and full cooperation between cars become possible.
Simulation studies of a three-vehicle closed-track prototype suggest throughput up to 28% overall and up to 80% at a bottleneck, with travel times down by up to 35%[16].
These figures are simulated extrapolations from a small closed-track test, not measured road results.
In the tutorial's own illustration, the fleet turnover arithmetic means 'nearly all' comes far later than 'about half', and even the fastest scenario reaches only about 38% of all cars in 2046, so both thresholds come after 2046.

## Comparing the main approaches side by side

The sources judge the approaches in different ways, so this section sets the main ones side by side.
The World Economic Forum (WEF) splits the field into personal vehicles, robotaxis and autonomous trucks[2].

| Approach | Limitation it fixes | Who benefits | Share needed | Strongest evidence (type) | Still lacks or main risk |
|---|---|---|---|---|---|
| 1. Human driving (baseline) | None; the reference the others are judged against | Everyone who drives today | Already the whole fleet | Not applicable | Human error remains the main cause of crashes |
| 2. Driver assistance, supervised (Level 2) | Adds automatic speed and steering help without removing the driver | Drivers of new cars with these features | Dominant in new sales to 2035 | Projection (WEF) | Driver must keep hands on the wheel and eyes on the road[2] |
| 3. Driverless robotaxis in mapped areas | Removes the human driver within served areas | Riders in served cities, including people who cannot drive | A few percent of cars, in limited areas | Measured paid rides in US and Chinese cities; 40 to 80 cities by 2035 is a projection | Cities must approve service; costly set-up slows scaling[2] |
| 4. Driverless trucks on highways | Addresses driver shortages on fixed routes | Freight operators and cargo owners | Up to 30% of new US truck sales by 2035 (projection) | Projection (WEF analysis) | Cross-border rules in Europe; slower in China[2] |
| 5. Privately owned self-driving cars | Gives each owner the feature without a shared service | Owners who buy the feature | 24.8% Level 4 by 2045 at a 5% annual price drop (simulation) | Simulation calibrated on a survey of 2,167 Americans | Stated willingness to pay may not match purchases[4] |
| 6. Shared fleets | Turns a parked car into an on-demand service, so fewer cars may be needed | Riders without a car; cities with dense demand | About eleven conventional cars replaced per shared vehicle (simulation) | Simulation of a grid city | Empty repositioning trips add extra vehicle miles[22] |
| 7. Standalone versus connected and cooperative automation | Lets cars share what they sense and coordinate gaps, which one car's sensors cannot do alone | Drivers on roads with many equipped cars | Standalone works from one car; cooperation gains depend on share | Mostly simulated; few test-track studies | Little or no benefit at low share in some studies[13] |

The Bansal figures are a simulation calibrated on survey answers, and willingness to pay is stated, not paid[4].
The Fagnant and Kockelman figures come from a simulation of one grid city, and the Atkins findings on cooperation are mostly simulated rather than measured[22, 13].
Proven by experiment are the narrow points: driverless paid service runs in selected cities[2].
Hypotheses include the timing of mass adoption, which the WEF calls a refined forecast for deployment[2].

## Three scenarios for 2036 and 2046, and the signs to watch

These are the tutorial's illustrative scenarios, not forecasts, built on the published sources and the effects explained in earlier sections.
Scenario A, slow burn, shows how little a small share of new sales changes the road by 2046; Scenario B, fleets first, keeps the same share of cars but puts driverless cars where they drive most; Scenario C, mass adoption, is a stress case rather than a likely outcome.

The tutorial's own illustration replaces 5% of all cars each year, starting from almost no driverless cars in 2026.
Let $s_t$ be the driverless share of all cars in year $t$ and $n_t$ the driverless share of that year's new cars; the driverless share of all cars then follows the rule below.

$$
s_t = 0.95\,s_{t-1} + 0.05\,n_t
$$

The driverless share of new cars is assumed to rise evenly between the stated years, which gives the shares in the table.

| Scenario | Driverless share of new cars, 2036 and 2046 | Share of all cars, 2036 | Share of all cars, 2046 |
|---|---|---|---|
| A: Slow burn | 4% in 2036, 10% in 2046 | About 1% | About 4% |
| B: Fleets first | As A for cars; robotaxis and trucks drive far more miles | About 1% | About 4% |
| C: Mass adoption | 50% in 2036, 95% in 2046 | About 12% | About 38% |

The main lesson is that even when nearly every new car drives itself in 2046, most cars on the road still do not, because old cars leave slowly.
The World Economic Forum projects only around 4% of new personal cars sold in 2035 to feature Level 4 capabilities[2].

Worked example by the tutorial, not from a source: if 1% of cars are robotaxis driving 60,000 miles a year and every other car drives 12,000, the robotaxis drive about 5% of all miles, not 4%.
With the 4% of cars of 2046, the same sum gives about 17% of all miles.
Fleets matter for traffic well before they matter as a share of cars.

The tutorial's own illustration of daily life, built on the effects explained in earlier sections, is as follows.
In scenario A, driving looks much as before in 2036, with driverless services an occasional option in a few cities.
By 2046, an older relative who cannot drive still depends mainly on existing transport, and parking and streets change little.
In scenario B, robotaxis are a common sight in the busiest cities and corridors by 2036, but most privately owned cars are still driven by people.
By 2046, driverless freight and robotaxis carry much of the city traffic, parking demand starts to fall, and cheaper trips can mean more travel.
In scenario C, about one in eight cars drives itself by 2036 and more than a third by 2046, so mixed traffic remains common.
Older relatives could be driven on request, driving jobs shrink, and the price of a trip falls as shared rides replace ownership.

Signs to watch are the tutorial's own suggestions, not findings from a source.

- Scenario A: the UK pilot scheme opens to applicants, but services stay within a test area and few driverless miles are reported beyond it.
- Scenario B: driverless taxi and truck services launch in several cities and corridors, and robotaxi fares approach the cost of owning a car.
- Scenario C: new-car sales show a rapidly rising driverless share, and safety data from more than one company accumulates.

## Summary and questions to check your understanding

Benefits arrive in three stages: a few percent, about half, and nearly all of cars.
At a few percent, a lone self-driving car can already help, for example by damping stop-and-go waves in a field test on a closed track[14].
At about half, benefits depend on how human and automated cars interact, and the capacity gains reported so far are mostly simulated[15, 16].
At nearly all, cooperation between cars can bring the largest gains, but also the largest exposure to a common failure.
Every number here carries one of three labels: MEASURED on real roads or tracks, SIMULATED in a model, or PROJECTED by a company, analyst or survey.

Litman projects a fleet share of autonomous vehicles of 20-40% in the 2040s and 40-60% in the 2050s[1].
The tutorial's own reading, not Litman's, is that reaching 'nearly all' comes well after 'about half', and may be past 2046.
In the tutorial's own illustration of the scenarios, even the fastest scenario reaches only about 38% of all cars in 2046.

- Why can a short test drive not demonstrate that a driverless car is safe?
- Using the rule of three, roughly how many failure-free miles are needed to show, at 95% confidence, that a car's fatality rate is below r per mile?
- Which benefits appear at a few percent of cars, and which need about half or nearly all?
- Why does fleet turnover make forecasts of adoption slow, even when a new car is perfect?
- What is the difference between a capacity gain that was measured and one that was simulated?
- How could cheap robotaxis increase traffic rather than reduce it?
- Which three signs would suggest that scenario B, fleets first, is coming true?

## References

1. Litman, T. A. (2015). *Autonomous Vehicle Implementation Predictions: Implications for Transport Planning*. Transportation Research Board 94th Annual MeetingTransportation Research Board.
2. reports.weforum.org (2025). [*Autonomous Vehicles: Timeline and Roadmap Ahead*](https://reports.weforum.org/docs/WEF_Autonomous_Vehicles_2025.pdf). reports.weforum.org (institutional).
3. itskrs.its.dot.gov (n.d.). [*Projections for Connected and Automated Vehicles (CAVs) in Australia Estimated $26 Billion (USD) in Net Benefits per Year at 50 Percent Market Penetration and Roughly $65 Billion (USD) per Year at 100 Percent Penetration.*](https://itskrs.its.dot.gov/2024-b01849). itskrs.its.dot.gov (official).
4. Bansal, P., Kockelman, K. M. (2016). [*Forecasting Americans’ long-term adoption of connected and autonomous vehicle technologies*](https://doi.org/10.1016/j.tra.2016.10.013). Transportation Research Part A: Policy and Practice. Cited at page 1.
5. Vanzo, R. (2026). [*Elon Musk Has Missed His Own Robotaxi Timelines Four Times Since 2025. Should Investors Still Believe the Next One?*](https://www.fool.com/investing/2026/07/31/elon-musk-has-missed-his-own-robotaxi-timelines-fo). fool.com (press).
6. GeekExtreme (2026). [*Elon Musk's Self-Driving Car Predictions: Every Promise And Missed Deadline*](https://www.geekextreme.com/elon-musk-self-driving-car-predictions). geekextreme.com (blog).
7. Kusano, K. D., Scanlon, J. M., Chen, Y., McMurry, T. L., Gode, T., Victor, T. (2025). [*Comparison of Waymo Rider-Only Crash Rates by Crash Type to Human Benchmarks at 56.7 Million Miles*](https://arxiv.org/abs/2505.01515). arxiv.org (scholarly). Cited at pages 1, 11, 16, 19, 41, 44.
8. Waymo (2024). [*Do Autonomous Vehicles Outperform Latest-Generation Human-Driven Vehicles? A Comparison to Waymo's Auto Liability Insurance Claims at 25 Million Miles*](https://waymo.com/research/do-autonomous-vehicles-outperform-latest-generation-human-driven-vehicles-25-million-miles?_gl=1%2Aoimsi5%2A_up%2AMQ..%2A_ga%2AOTA2NjQzMzE4LjE3NzMxNjAwMzU.%2A_ga_KDWQB0N19R%2AczE3NzMxNjAwMzQkbzEkZzAkdDE3NzMxNjAwMzQkajYwJGwwJGgw). waymo.com (commercial).
9. Chen, J. J., Shladover, S. E. (2024). *Initial Indications of Safety of Driverless Automated Driving Systems*. arXiv. Cited at pages 2, 14, 16.
10. Kalra, N., Paddock, S. M. (2016). [*Driving to Safety: How Many Miles of Driving Would It Take to Demonstrate Autonomous Vehicle Reliability?*](https://doi.org/10.7249/rr1478). RAND Corporation eBooks. Cited at pages 1, 2, 3, 7.
11. Waymo (2020). [*Off road, but not offline: How simulation helps advance our Waymo Driver*](https://waymo.com/blog/2020/04/off-road-but-not-offline--simulation27). waymo.com (commercial).
12. Fagnant, D. J., Kockelman, K. M. (2015). [*Preparing a nation for autonomous vehicles: opportunities, barriers and policy recommendations*](https://doi.org/10.1016/j.tra.2015.04.003). Transportation Research Part A: Policy and Practice. Cited at page 1.
13. assets.publishing.service.gov.uk (2016). [*Research on the impacts of connected and autonomous vehicles on traffic flow: evidence review*](https://assets.publishing.service.gov.uk/media/5a8178c2ed915d74e623272e/impacts-of-connected-and-autonomous-vehicles-on-traffic-flow-evidence-review.pdf). assets.publishing.service.gov.uk (official).
14. Stern, R. E., Cui, S., Monache, M. L. D., Bhadani, R. K., Bunting, M., Churchill, M., Hamilton, N. P., Haulcy, R., Pohlmann, H., Wu, F., et al. (2018). [*Dissipation of stop-and-go waves via control of autonomous vehicles: Field experiments*](https://doi.org/10.1016/j.trc.2018.02.005). Transportation Research Part C: Emerging Technologies.
15. Chen, D., Ahn, S., Chitturi, M., Noyce, D. A. (2017). [*Towards vehicle automation: Roadway capacity formulation for traffic mixed with regular and automated vehicles*](https://ideas.repec.org/a/eee/transb/v100y2017icp196-221.html). ideas.repec.org (scholarly).
16. itskrs.its.dot.gov (n.d.). [*Simulations suggest cooperative driving automation could increase bottleneck throughput by up to 80 percent and cut travel times by up to 35 percent.*](https://www.itskrs.its.dot.gov/2026-b02076). itskrs.its.dot.gov (official).
17. Avedisov, S. S., Lin, C., Molnár, T. G., Altintas, O., Sakr, A. H., Orosz, G. (2020). [*Perceived Safety: A New Metric for Evaluating Safety Benefits of Collective Perception for Connected Road Users*](https://websites.umich.edu/orosz/articles/2020_VNC_Sergei_Chin-Wei_Tamas_Onur_Ahmed.pdf). IEEE Vehicular Networking Conference (VNC).
18. Waymo (2023). [*The Waymo Driver's Rapid Learning Curve*](https://waymo.com/blog/2023/08/the-waymo-drivers-rapid-learning-curve). waymo.com (commercial).
19. transit.dot.gov (n.d.). [*An Evaluation of the Valley Metro–Waymo Automated Vehicle RideChoice Mobility on Demand Demonstration Report Summary*](https://transit.dot.gov/research-innovation/evaluation-valley-metro-waymo-automated-vehicle-ridechoice-mobility-demand-0). transit.dot.gov (official). Cited at page 8.
20. weforum.org (n.d.). [*The autonomous vehicle capital of the world is not where you'd expect*](https://www.weforum.org/stories/supply-chains-and-transportation/forget-autonomous-cars-rural-japan-is-betting-on-self-driving-buses). weforum.org (institutional).
21. Department for Transport (2026). [*Passengers one step closer to booking taxi and bus-style self-driving vehicles*](https://www.gov.uk/government/news/passengers-one-step-closer-to-booking-taxi-and-bus-style-self-driving-vehicles). gov.uk (official).
22. Fagnant, D. J., Kockelman, K. M. (2014). [*The travel and environmental implications of shared autonomous vehicles, using agent-based model scenarios*](https://doi.org/10.1016/j.trc.2013.12.001). Transportation Research Part C: Emerging Technologies. Cited at pages 2, 4, 19.
23. Rodier, C. J., Michaels, J. (2018). [*Travel Effects and Associated Greenhouse Gas Emissions of Automated Vehicles*](https://efiling.energy.ca.gov/GetDocument.aspx?DocumentContentId=68625&tn=235678). RePEc: Research Papers in Economics.
24. Aurora Innovation, Inc. (n.d.). [*Aurora Begins Commercial Driverless Trucking in Texas, Ushering in a New Era of Freight*](https://ir.aurora.tech/news-events/press-releases/detail/119/aurora-begins-commercial-driverless-trucking-in-texas-ushering-in-a-new-era-of-freight). ir.aurora.tech (commercial).
25. Viscelli, S. (2018). [*Driverless? Autonomous Trucks and the Future of the American Trucker*](http://www.driverlessreport.org). eScholarship (California Digital Library).
26. Channon, M., Marson, J. (2021). [*The Liability for Cybersecurity Breaches of Connected and Autonomous Vehicles*](https://shura.shu.ac.uk/29083/3/Marson-LiabilityCybersecurityBreaches%28AM%29.pdf). Computer law & security review. Cited at page 1.
27. news.futunn.com (n.d.). [*BofA In-Depth Report on Autonomous Driving: Robotaxi Market Could Reach Trillions, with $2 Per Mile Cost as the Tipping Point*](https://news.futunn.com/en/post/66010566/bofa-in-depth-report-on-autonomous-driving-robotaxi-market-could). news.futunn.com (press).
28. Wadud, Z., MacKenzie, D., Leiby, P. N. (2016). [*Help or hindrance? The travel, energy and carbon impacts of highly automated vehicles*](https://doi.org/10.1016/j.tra.2015.12.001). Transportation Research Part A: Policy and Practice.
29. assets.kpmg.com (n.d.). [*Protecting the fleet…and the car business*](https://assets.kpmg.com/content/dam/kpmg/jm/pdf/protecting-the-fleet-webfile.pdf). assets.kpmg.com (commercial). Cited at pages 1, 10, 18.
30. wrap.warwick.ac.uk (n.d.). [*Cybersecurity Engineering in Connected and Automated Mobility:*](https://wrap.warwick.ac.uk/id/eprint/159767/1/WRAP-Cybersecurity-engineering-connected-automated-mobility-cyber-resilience-transportation-2021.pdf). wrap.warwick.ac.uk (scholarly). Cited at page 2.
