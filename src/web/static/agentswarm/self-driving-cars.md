# How Self-Driving Cars Work: Models, Safety and the Road to Scale

## What 'self-driving' means: levels, operational design domain and approved areas

The SAE taxonomy defines the automation level in terms of the driver's remaining driving tasks and responsibilities[1].
Level 0 provides warnings or momentary assistance; Level 1 supports either steering or braking and acceleration; Level 2 supports both, as with lane centering and adaptive cruise control[1].
From Level 3 the human is not driving while the system is engaged, but must drive whenever the system requests it, so the human is the fallback[1].
Levels 4 and 5 never request a takeover; Level 4 may be restricted to limited conditions, whereas Level 5 has an unlimited operational design domain[1].

Two systems at the same level can differ greatly: one Level 4 vehicle might drive at night while another might not[1].
The operational design domain (ODD) is the set of operating conditions within which an automated driving system (ADS) can perform the dynamic driving task safely during a trip[1].
These conditions include road types, other road users, weather, daylight, speed limits and geographic restrictions[1].
In Betz et al.'s own test, a highway pilot needed a vehicle ahead and requested handover before construction sites or upon detecting wet roads, cold temperatures or glare[1].
Their 2024 taxonomy instead describes Waymo's San Francisco robotaxis as Level 4 within a specified area, operating at night and in rain[1].

Operating permission comes from regulators: Arizona granted Waymo a permit in February 2018, and California regulators authorized paid driverless rides in San Francisco in August 2023[2].
Advanced driver assistance systems (ADAS) can prevent or mitigate accidents but are designed to assist an engaged driver, not replace one[3].

A 2020 House Energy and Commerce Committee memorandum said fully automated cars handling the whole driving task were not expected within several years, owing to technological and regulatory hurdles[3].
By contrast, Wikipedia records Waymo operating public commercial robotaxi services in 10 US metropolitan areas as of June 2026[2].

## Sensors and maps: what the car sees with, and the camera-only argument

Each sensor measures the world by a different physical principle, and each has conditions where it struggles.
A camera captures light on an image plane, giving high-resolution colour and texture for reading signs, lights and lane markings, but a single camera lacks native depth, and image quality falls with glare, snow, rain and haze[4].
Lidar emits laser pulses and times their reflections to build a three-dimensional point cloud, giving direct geometry but no colour, and spinning units are strongly affected by intense illumination, adverse weather and heavy fog[4].
Radar uses the Doppler shift to measure relative speed and position and works in fog, snow and darkness, but its resolution is coarse for object recognition, and metal objects such as road signs can produce false detections[4].
Sensor fusion combines these modalities to reduce uncertainty compared with any single sensor, and calibration, which tells the system each sensor's position and orientation, must come first[4].
High-level fusion combines each sensor's own detections, which is simple but discards low-confidence classifications; low-level fusion integrates raw data and keeps the most information but needs precise calibration; mid-level fusion combines extracted features as a compromise[4].
Traditional HD semantic maps are built by capturing LiDAR point clouds beforehand, building globally consistent maps and annotating semantics, and the HDMapNet authors describe this manual pipeline as laborious and costly to maintain[5].
HDMapNet instead aims to provide local semantic maps for real-time motion prediction and planning, predicting vectorized map elements such as lane dividers, lane boundaries and pedestrian crossings in the bird's-eye view from surrounding cameras and/or LiDAR point clouds[5].
On nuScenes, the camera-LiDAR fusion model outperforms both single-sensor versions, and the authors suggest the two sensors carry complementary information: LiDAR does better on lane boundaries, where elevation changes help, while cameras do better on dividers and pedestrian crossings[5].
The camera-only case rests on a human analogy: people drive with two eyes and a brain, so a neural network using eight cameras should be able to do the same[6].
A 2024 analysis estimated Tesla's camera setup at about $400 per vehicle, against about $12,700 for Waymo's fifth-generation suite of cameras, lidar and radar[6].
The pseudo-LiDAR study argues that the gap between stereo-based and LiDAR-based 3D detection comes mainly from how depth is represented, not from depth accuracy[7].
The authors back-project each pixel of an estimated depth map into a 3D point cloud that existing LiDAR detectors can process, and on KITTI, for moderate cars at IoU 0.7, they report 45.3% 3D AP on the validation set[7].
Feeding the same disparity estimates as frontal-view image channels gave far lower accuracy, which the authors read as evidence that representation matters[7].
Waymo's position is that lidar, radar and cameras are needed together, since radar and lidar provide backup when camera visibility drops[6].
In June 2025, Ford's CEO Jim Farley said Ford considers lidar mission critical, because where the camera is blinded the lidar system still sees what is in front of the car[8].
NHTSA opened a probe into Tesla's system covering about 2.4 million vehicles, examining performance in fog, dust and sun glare; the article does not give the probe's date[9].
The depth-representation gain and the camera-lidar fusion gain are experiments on KITTI and nuScenes.
Tesla's claim that cameras and software are enough, and Waymo's and Ford's claim that lidar is needed, are company positions.
Whether a camera-only stack can match fused sensing in fog, darkness and glare at scale remains open, and the reviewed sources do not settle it.

## Perception: from camera images to a bird's-eye view and occupancy

Multi-camera perception must turn separate images into a unified representation of the surroundings suitable for perception and planning[10].
A common answer is the bird's-eye view (BEV), a top-down representation that clearly presents object locations and scales[10].
Monocular frameworks with cross-camera post-processing cannot capture information across cameras, while BEV methods that lift image features using depth are sensitive to depth accuracy[10].

BEVFormer starts from grid-shaped learnable BEV queries, each responsible for one grid cell[10].
Deformable attention, on which BEVFormer's attention layers build, computes a weighted sum of features sampled around a reference point, where the sampling offsets and attention weights are predicted and the features at sampled locations are extracted by bilinear interpolation[10].
In spatial cross-attention, each query is lifted to a pillar of 3D reference points at several heights, projected into camera views to sample nearby image features[10].
In temporal self-attention, the previous BEV is aligned using ego-motion, the car's own movement, and each query attends to current queries and aligned history[10].
This aggregates spatial and temporal information with little extra computational cost, rather than simply stacking past BEV maps[10].

On the nuScenes test set, the authors report a nuScenes detection score (NDS) of 56.9%, 9.0 points above the camera-based detector DETR3D[10].
NDS combines mean average precision with error terms for translation, scale, orientation, velocity and attributes[10].
Temporal information improves velocity estimation and recall of heavily occluded objects in the authors' experiments[10].

A 3D bounding box erases geometric detail, such as a construction vehicle's protruding arm, while predefined detection categories often omit uncommon objects[11].
Occupancy prediction instead estimates whether every voxel, a small volume of space, is free, occupied or unobserved, assigns occupied voxels a semantic class, and labels out-of-vocabulary objects as General Objects[11].

Occ3D builds its labels from lidar scans and annotations, because images alone do not give accurate depth and geometry[11].
Its visibility-aware labels separate unobserved from free: a voxel is occupied if it reflects a lidar point, free if a ray traverses it, and unobserved if neither holds[11].
Unseen is therefore not the same as empty, and evaluation uses only voxels observed in both lidar and camera views[11].
The Occ3D-Waymo and Occ3D-nuScenes benchmarks evaluate predictions with intersection over union (IoU) and its mean across classes (mIoU)[11].

## Prediction and planning: what others will do and where to go

A self-driving car must predict other road users’ behavior and plan its own maneuver[12].
Behavior prediction is multimodal forecasting: a road user may have several possible intentions, requiring a distribution over diverse, disjoint possible futures for each agent[13].
The forecast is conditioned on road geometry, lane connectivity, time-varying traffic light state, and the history and interactions of agents[13].

Wayformer is an attention-based forecasting model with a scene encoder and a decoder; the decoder’s learned queries attend to the scene encoding and produce $k$ possible trajectories, where $k$ is the number of output trajectories[13].
The encoder fuses modalities late (one encoder per modality), early (one cross-modal encoder) or hierarchically (a split of both)[13].
To control cost, the authors explore factorized attention, which attends along each dimension separately, and latent query attention, which maps the input to a shorter latent sequence[13].
The authors report state-of-the-art leaderboard results on the Waymo Open Motion Dataset and Argoverse using early fusion[13].
In the authors’ qualitative example at a T intersection, the MultiPath++ baseline predicts a cyclist’s left turn running off the road, while Wayformer predicts several speed profiles that follow the road rules[13].
The authors note that each agent is modeled independently, so the joint futures of interacting agents are only partly captured[13].

In UniAD, planning produces future waypoints for the ego vehicle—the self-driving car—using its motion-prediction query and navigation commands[12].
The planner also uses predicted occupancy to push the trajectory away from occupied regions and avoid collisions[12].

The developmental Uber system first detected the pedestrian 5.6 seconds before impact, but changed her classification several times between vehicle, bicycle and other[14].
Its design discarded tracking history when an object’s classification changed, leaving a static prediction or one based on an assigned goal[14].
The National Transportation Safety Board found that the system never correctly predicted her path: its design did not consider jaywalking pedestrians, and reclassification prevented use of tracking history[14].

## Modular stacks versus end-to-end driving, vision-language-action models and world models

The classic self-driving stack factorises the task into perception, prediction, planning and control, with hand-engineered algorithms at each step[15].
Its appeal is modularity, since each component can be engineered, tested and improved in isolation[15].
Its weakness is that strict decoupling fragments information: upstream errors propagate without correction, and misaligned objectives across modules hinder end-to-end optimisation[15].

UniAD argues that every preceding task should be chosen and organised to serve the final goal of planning[12].
It connects tracking, mapping, motion forecasting, occupancy prediction and planning through query interfaces, and jointly trains these modules end-to-end[12].
The authors argue that queries have a larger receptive field than bounding boxes, which softens compounding error from upstream predictions[12].
On nuScenes, adding both motion forecasting and occupancy prediction reduces planning $L_2$ error and collision rate compared with naive end-to-end planning[12].
Against the ST-P3 baseline on that benchmark, the authors report 51.2% and 56.3% reductions in average planning $L_2$ error and collision rate[12].

End-to-end driving maps raw sensor streams directly to trajectories or control commands, bypassing hand-crafted modular pipelines[15].
Its internal reasoning is opaque, which makes safety auditing and verification harder[15].
The survey also reports diminishing returns from data scaling in closed-loop evaluations, arguing that scaling alone is insufficient for Level 4+ autonomy[15].

Vision-language-action (VLA) models fuse camera streams, natural language instructions and low-level actuation within a single policy[15].
They promise to follow free-form commands such as yielding to an ambulance, to verbalise their rationale for checking, and to use commonsense priors in rare situations[15].
Earlier vision-language models explained scenes but left the action gap unresolved, because their language output stayed loosely coupled to control[15].
The survey reports early prototype gains in simulation and closed-loop tests, while calling for evaluation that jointly measures control reliability and language fidelity[15].
Open problems include hallucinated hazards, real-time performance and formal verification of language-conditioned policies[15].

GAIA-1 is a generative world model: it encodes video, text and actions as tokens, and an autoregressive transformer predicts the next image token[16].
Actions represent speed and curvature, allowing generation to be conditioned on the self-driving vehicle's behaviour[16].
A video diffusion decoder renders the predicted tokens as high-resolution, temporally consistent video[16].
The authors suggest using it to anticipate reactions to manoeuvres and generate training and validation data[16].
They present geometry understanding, causality and extrapolation as 'emerging properties', illustrated through qualitative examples[16].
Their 2023 report states that autoregressive generation did not run in real time[16].

## Training and simulation: data, imitation, reinforcement learning, rare cases, closed-loop testing and onboard compute

Imitation learning fits a policy to logged human driving, so it can use high-quality human data collected at scale to produce human-like behaviour[17].
The simplest form, behavioral cloning (BC), maximizes a log-likelihood, $\mathbb{E}_{s,a\sim\mathcal{D}}[\log \pi(a\mid s)]$, where $\pi$ is the policy, $s$ a state, $a$ an action and $\mathcal{D}$ the demonstration dataset[17].
BC is open-loop: it is trained and scored on logged states, and its actions do not change what happens next[17].
Open-loop imitation, such as behavioral cloning, suffers from covariate shift[17].
Imitation also lacks explicit knowledge of what constitutes good driving, such as collision avoidance[17].

Reinforcement learning (RL) learns from an explicit reward through trial and error in closed loop, so the policy's actions change the states it meets next and it can learn the consequences of its actions[17].
The authors use simple rewards: a collision term $R_{\text{collision}}=\min(d_{\text{collision}}-d_{c\,\text{offset}},0)$, where $d_{\text{collision}}$ is the Euclidean distance in metres between the ego vehicle and the nearest bounding box of another vehicle, and $d_{c\,\text{offset}}$ is an offset that encourages keeping a distance from nearby objects, with a default of 1.0[17].
The off-road term is clipped to $[-2,0]$ and penalises the vehicle's distance to the road edge[17].
RL alone is hard because it depends heavily on reward design, which is an open challenge in autonomous driving, and RL-only policies may be technically safe but unnatural[17].

BC-SAC maximizes a weighted mixture of the RL and imitation objectives, $\max_\pi \mathbb{E}\big[\sum_t \gamma^t R(s_t,a_t)\big] + \lambda\,\mathbb{E}_{s,a\sim\mathcal{D}}[\log\pi(a\mid s)]$, where $\gamma$ is the discount factor, $R$ the reward and $\lambda$ the weight of the imitation term[17].
The actor maximizes the soft actor-critic objective plus the imitation term, $\mathbb{E}_{s,a\sim\pi}[Q(s,a)+\mathcal{H}(\pi(\cdot\mid s))]+\lambda\,\mathbb{E}_{s,a\sim\mathcal{D}}[\log\pi(a\mid s)]$, where $Q$ is the critic and $\mathcal{H}$ is the policy entropy[17].
The critic minimizes $\mathbb{E}_{s,a,s'\sim\pi}[(Q(s,a)-\hat{Q}(s,a,s'))^2]$, with target $\hat{Q}(s,a,s')=r(s,a)+\gamma\,\mathbb{E}_{a'\sim\pi}[\bar{Q}(s',a')-\log\pi(a'\mid s')]$, where $r$ is the reward, $s'$ the next state, $a'$ an action sampled from the policy at $s'$, and $\bar{Q}$ a target network, a copy of the critic through which gradients do not pass[17].
With an appropriate $\lambda$, the policy mimics expert data within the data distribution, while in out-of-distribution states it relies mainly on reward[17].
Trained on over 100k miles of San Francisco driving data, the authors report over 38% fewer safety events on the most difficult bucket than imitation-only and RL-only baselines, in log-replay simulation on their own data[17].

Open-loop evaluation replays logged scenes and compares the predicted trajectory with the recorded one, usually using L2 error and collision rate[18].
Such scores can mislead: they ignore distribution shift and causal confusion, and on nuScenes about 75% of frames only require driving straight, so encoding only the ego status reaches a similar L2 error to sensor-based methods[18].
Closed-loop evaluation, by contrast, is one where the AD system's actions directly influence the environment[18].
Bench2Drive is a closed-loop benchmark in CARLA with 44 interactive scenarios and 220 routes of about 150 m each[18].
Its results show UniAD-Base with a lower L2 error than VAD yet worse closed-loop performance, and merging, overtaking and emergency braking remain unsatisfying for all evaluated models[18].

The authors warn of a simulation-reality gap, since CARLA rendering differs from the real world, and present simulation as complementary to on-road testing[18].

The onboard computer must finish each control step before a deadline, and the deadline shrinks as speed rises[19].
As a simple example, a vehicle at speed $v$ metres per second whose pipeline takes latency $L$ seconds travels $d = vL$ metres before the new action takes effect: at 15 m/s with 100 ms latency this is 1.5 m, and at 5 m/s it is 0.5 m.
TimelyNet replaces the image encoder of the TCP pipeline with a supernet, a single over-parameterized network from which subnets with different latency can be sampled without fine-tuning[19].
A lookup table and an invertible neural network (INN) predict the subnet for the current latency, and the subnet with fewer weights is chosen[19].
In hardware-in-the-loop CARLA experiments, the search takes about 2.5 ms against an inference latency of over 41.1 ms, and TimelyNet reports the lowest wrong-lane rate of 4% with zero collisions[19].

## How these systems fail: failure modes and what real incidents taught

Failure modes fall into a few classes, and the three incidents below show several of them at once.
Perception can miss an object or misclassify it, and the planner then reasons about the wrong object[14].
Prediction can fail even when detection works, because it depends on a consistent object history and an assumed goal[14].
Planner and software errors include suppressed emergency braking and conflicting control commands[14].
Sensor limits such as fog, dust and sun glare reduce what a camera-based system can see[9].
Unhandled situations are cases the design does not cover, and the Williston report shows the cost of use outside the intended design domain[20].
Weak safety culture and human factors, such as operator distraction and removed oversight, turn technical limits into crashes[14].

The first lesson is Tempe, Arizona, on March 18, 2018, where a developmental Uber system struck and killed a pedestrian crossing outside a crosswalk[14].
The system was designed to suppress braking for one second after detecting a hazard if the required braking exceeded 0.71 g, so emergency braking was suppressed in this crash[14].
The factory forward collision warning and automatic emergency braking of the Volvo had been deactivated to avoid radar interference, and the NTSB concluded that this removed a layer of safety redundancy[14].
The operator was visually distracted by a streaming video on her personal phone for much of the trip, and the NTSB found that Uber had removed the second operator and rarely reviewed inward-facing camera videos[14].
At the time of the crash, Uber had no corporate safety plan and no dedicated safety division, and the NTSB attributed the crash in part to an inadequate safety culture[14].

The second lesson is Williston, Florida, on May 7, 2016, where a Tesla Model S using Traffic-Aware Cruise Control and Autosteer struck the side of a crossing semitrailer[20].
The system did not detect the truck, so Autopilot did not slow the car, and the forward collision warning and automatic emergency braking did not activate[20].
The NTSB's probable cause was the truck driver's failure to yield, combined with the car driver's inattention due to overreliance on automation[20].
The lesson concerns the design domain and detection capability: Tesla's manual said traffic-aware cruise control was primarily intended for dry, straight roads such as highways[20].

The third lesson is a later probe that InsideEVs reported into about 2.4 million Tesla vehicles after four documented accidents, one fatal, in low-visibility conditions such as fog, dust and sun glare[9].
The article does not give the probe's date.
Robotaxi services have also been blocked when their vehicles lost connectivity, and Wikipedia reports such blockages in 2023[2].

The Cruise accident in San Francisco on October 2, 2023 shows what a robotaxi does after it has already hit someone[21].
A human-driven Nissan struck a pedestrian first, and the Cruise vehicle braked hard but could not avoid contact[21].
The vehicle then attempted a pullover maneuver to reach a minimal risk condition, dragging the pedestrian about 20 feet at speeds up to 7.7 mph[21].
The California DMV suspended Cruise's driverless testing and deployment permits on October 24, 2023, and the suspension order stated that the company had failed to disclose the pullover maneuver and dragging[22, 23].
NHTSA fined Cruise $1.5 million under a consent order for crash reports that omitted the dragging, with the consent order signed on September 26, 2024[24, 25].
The outside analysis concludes that a minimal risk condition is not a guarantee of minimal risk, and that concealing a mishap caused more harm than the mishap itself[21].

A later federal action concerns Waymo rather than Cruise: on October 17, 2025, NHTSA opened Preliminary Evaluation 25013 into Waymo vehicles driving around stopped school buses[26].
Waymo filed a recall on December 10, 2025, and NHTSA then closed that evaluation and opened a recall query because most incidents came after the remedy date[26].

## Overtrust, remote assistance and cyberattacks

Overtrust is the risk that a driver relies on a system beyond what it was designed to do.
In the Williston crash, the NTSB concluded that the Tesla driver's pattern of Autopilot use indicated an overreliance on the automation and a lack of understanding of system limitations[20].
The NTSB also found that the way Autopilot monitored steering-wheel interaction was not an effective method of ensuring driver engagement[20].
Because driving is an inherently visual task, a driver may touch the wheel without assessing the roadway, so steering-wheel torque is a poor surrogate for engagement[20].

The Tempe crash shows the same problem on the developer side.
The NTSB found that Uber's Advanced Technologies Group ran its developmental system with one operator after the second was removed, which increased that operator's task demands and reduced the safety redundancy[14].
After the crash, Uber restarted testing with two operators and installed an inward-facing camera that alerts the operator and a supervisor when the operator looks away from the road for several seconds[14].

Remote help spans a spectrum from remote assistance, where the vehicle stays the decision-maker and a human answers its questions, to remote driving, where a human directly controls the vehicle over a network[27].
The term teleoperation covers this whole spectrum, so a 'driverless' claim should be checked for where the humans sit on it[27].
This account is a single secondary explainer, so its claims about remote operators should be read as its own, not as published figures.

An adversarial example is an input changed by a small, deliberate perturbation so that a deep network misclassifies it[28].
Robust Physical Perturbations (RP2) generates perturbations that survive changes in the camera's distance and angle and that alter only the object, not its background[28].
The final attack uses black and white stickers, designed to resemble graffiti, that make a Stop sign read as Speed Limit 45[28].
In stationary lab tests across distances and angles, the poster attack reached 100% targeted success and the graffiti sticker 66.67% on LISA-CNN[28].
In drive-by field tests, the subtle poster attack succeeded on 100% of sampled frames and the camouflage art attack on 84.8%[28].
These results show that a single image classifier can be fooled by physical stickers under controlled variation.
They do not show that a full driving stack is fooled, because a production vehicle also uses other sensors and context, which these tests did not cover.
Waymo's methodology treats cybersecurity as part of the hardware layer, with a process to identify, prioritise and mitigate threats[29].

Attacks beyond road-sign stickers have been shown over the network link and against sensors.
Valasek and Miller demonstrated remote attacks against an unaltered 2014 Jeep Cherokee and similar vehicles that gave physical control of some aspects of the vehicle, against the earlier view that injecting messages into a car's bus needed close physical access[30].
Petit et al. showed that replayed laser pulses can create fake LiDAR points farther away than the spoofer, and Shin et al. showed fake points closer than the spoofer[31].
Cao et al. (2019) spoofed LiDAR points into Baidu Apollo's perception, reaching about 75% success in faking a front-near obstacle with 60 points, and in simulation the resulting stop decision could trigger a hard brake[31].
Sun et al. (2020) built a black-box LiDAR spoofing attack that reached about 80% mean success on KITTI across three detector designs, reduced to 2.3% with their SVF architecture[32].
Cao et al. (2021) attacked camera and LiDAR fusion together with a 3D-printed adversarial traffic cone, which caused a 100% collision rate in the LGSVL simulator on Apollo[33].
Kamal et al. (2021) detected constant-bias GPS spoofing in the CARLA simulator by comparing GPS readings with a GPS-free location estimate, with F1 scores up to about 0.97 at the largest bias[34].

## Proving it is safe: crash rates, the limits of comparison, safety cases and standards

Kusano et al. compare Waymo's rider-only (RO) crash rates with human benchmarks built from state police-reported crashes and vehicle-miles-traveled data[35].
Benchmarks are aligned by vehicle type, road type and location, then spatially reweighted to where the fleet drove[35].
Outcomes are tiered: any injury reported, airbag deployment, and suspected serious injury or worse[35].
Rarer outcomes need more miles or larger relative differences before statistical significance can be established[35].

Over 56.7 million RO miles through January 2025, Kusano et al. report statistically significant reductions of 79% for any-injury-reported crashes (confidence interval 71%–85%), 81% for airbag deployments (69%–90%) and 85% for suspected serious injury or worse (39%–99%)[35].
All authors are Waymo employees[35].
Waymo's safety hub, through June 2026, reports 271.3 million RO miles and 95% fewer serious-injury-or-worse crashes than its human benchmark[36].
It reports 0.01 such crashes per million miles against the benchmark's 0.21[36].

The study examines passenger vehicles on surface streets in Phoenix, San Francisco, Los Angeles and Austin, with benchmarks weighted to Waymo's operating areas[35].
The authors note that police-reported benchmarks may suffer from systematic underreporting, especially in California[35].
Only the any-injury benchmark receives an underreporting correction; its 1.47 weighting factor for non-fatal injury crashes uses a national estimate rather than a local one[36, 35].
The authors applied no multiple-comparison correction across outcomes, locations and crash types[35].
Waymo says it still lacks sufficient mileage for a statistically significant fatalities-only comparison[36].

Waymo distinguishes retrospective validation from a claim of being “safe enough,” which it makes through its Safety Framework and Safety Case before release[36].
A safety case explains how a developer determines readiness for driverless deployment, including the system, validation methods, metrics and test results as evidence of absence of unreasonable risk[36].
Waymo's layered methodology covers hardware, behavioral software and operations; behavioral evaluation combines hazard analysis, scenario-based verification and large-scale simulated deployments[29].
Release candidates are evaluated against acceptance criteria[36].

ISO 26262 addresses functional safety: avoiding or mitigating hazards caused by electrical or electronic system malfunctions[29].
ISO/PAS 21448 addresses safety of the intended functionality (SOTIF), including hazards from performance limitations and foreseeable misuse[29].
UL 4600 requires a safety argument, including risk analysis and testing, but sets neither safety pass/fail criteria nor acceptable risk levels[37].

The National Highway Traffic Safety Administration's (NHTSA) Standing General Order requires automated-driving operators to report crashes, including physical impacts resulting or allegedly resulting in property damage, injury or fatality[35].
Kusano et al. extract Waymo crash data from these reports; Waymo supplies mileage separately through its public website[35].

## Comparing the main approaches side by side

The table sets the main options side by side, separating what is tested from what is claimed.

| Choice | Assumes | Good at | Main failure mode and cost | Evidence |
|---|---|---|---|---|
| Camera-only sensing | Vision plus a neural network can replace lidar | Low cost, about $400 per vehicle (2024 analysis) | Weak direct depth; glare, darkness, heavy weather | Company claim (Tesla)[6] |
| Camera, radar and lidar | Each sensor covers the others' weak spots | Backup when camera visibility drops; lidar gives 3D structure | About $12,700 per vehicle (2024 analysis) | Company position (Waymo)[6] |
| Modular stack | Each module can be engineered and tested in isolation | Engineering and testing in isolation | Upstream errors propagate without correction | Industry practice[15] |
| Unified planning-oriented stack (UniAD) | All tasks trained for the planning goal through query interfaces | Designed to reduce accumulated errors across modules | Still multi-module; failure cases exist | Tested on nuScenes only; authors' claim[12] |
| Pure end-to-end driving | Sensors map directly to trajectory or control | Scales with data; no hand-built interfaces | Harder to inspect; struggles with rare cases | Closed-loop gains show diminishing returns[15] |
| Vision-language-action | A language model maps sensing and reasoning to control | Instruction following, explanations, long tail | Hallucination, latency, weak spatial awareness | Early work; mostly unproven in driving[15] |
| World-model training (GAIA-1) | Future scenes can be predicted from actions | Anticipating outcomes; generating training data | Realistic video does not prove driving quality | Authors' claim of emergent properties[16] |
| Imitation (BC) | Human logs are good demonstrations | Scales with data; human-like behaviour | Rare, dangerous cases; no notion of consequences | Measured on logged data[17] |
| Reinforcement learning (SAC) | A reward can encode safety | Penalises collisions and off-road driving | Reward design; unnatural driving | Closed-loop on logged scenarios[17] |
| BC-SAC (combined) | Imitation gives realism; reward covers rare cases | Over 38% fewer failures on hardest bucket | Trade-off between IL and RL terms must be chosen | Authors' closed-loop result on over 100k miles[17] |

Closed-loop evaluation lets the policy change what happens next, and the BC-SAC result was measured this way[17].

## The world around it: regulation, liability, companies, cost and what still holds it back

Regulators grant permits for robotaxi service, and each service runs only in a geofenced area of designated zones, which is its operational design domain[2].
In February 2018 Arizona granted Waymo a Transportation Network Company permit[2].
In August 2023 the California Public Utilities Commission approved commercial driverless service for Cruise and Waymo in San Francisco, and California later enlarged Waymo's permitted area to the Bay Area and, after an additional permit, to Sacramento[2].
NHTSA's Standing General Order on Crash Reporting was first issued in 2021 and amended in 2021, 2023 and 2025, and its third amendment, effective June 16, 2025, requires the most severe crashes to be reported within five days[38].
In March 2018 Uber paused self-driving vehicle testing after a pedestrian was struck and killed in Tempe, Arizona[2].

The European Union type-approves automated driving systems under Commission Implementing Regulation (EU) 2022/1426, adopted on 5 August 2022 and published in the Official Journal on 26 August 2022, which covers fully automated vehicles[39, 40].
A JRC interpretation document published in 2024 explains that the regulation requires the manufacturer to show that the ADS is free from unreasonable risks within the declared operational design domain, and that type-approval authorities must conduct or witness physical tests[39].
The regulation is the first worldwide type-approval rule for fully automated vehicles, and it also allows Member States to regulate local transport services[39, 41].

China piloted market access for intelligent connected vehicles in a notice issued on 17 November 2023 by four ministries, including the Ministry of Industry and Information Technology and the Ministry of Transport[42, 43].
The notice allows qualified Level 3 and Level 4 vehicles to go on road in restricted areas of qualified cities, and the User must be a legal entity registered in China[43].
On 15 December 2025 the Ministry of Industry and Information Technology granted conditional Level 3 permits to two models, one for Chongqing and one for Beijing[44].
In Wuhan, Baidu's Apollo Go was permitted to offer fully unmanned ride-hailing from August 2022, a permit reported by CnEVPost[45].

Zoox, owned by Amazon, received a temporary exemption from NHTSA on July 30 or 31, 2026, allowing it to manufacture and commercially deploy a purpose-built robotaxi with no steering wheel, driver-operated brakes or conventional mirrors[46, 47].
The exemption waives portions of eight Federal Motor Vehicle Safety Standards, runs from July 31, 2026 to July 31, 2028, and caps introductions at 2,500 vehicles in any 12-month period[46].
The exemption also requires that Zoox not sell the vehicles to the public, that remote operators be located in the United States, and that crashes and some stops be reported[47].
Zoox began paid public rides in Las Vegas on August 10, 2026, according to Global Fleet, and the Yahoo Finance report of the launch quotes its chief executive saying that the company agrees it needs to be regulated[48, 49].
Before the paid launch, Zoox recalled 105 vehicles in July 2026 after a June 20 incident in which a vehicle entered smoke obscuring a Las Vegas fire scene, as Yahoo Finance reported[49].
Zoox's California service remains free: on December 18, 2026 it asked the California Public Utilities Commission for a driverless deployment permit, and no decision date is set, according to DockDuty[50].

Tesla's robotaxi service has run in Austin since June 22, 2025, with a safety monitor in the front passenger seat at first[2, 51].
Tesla's Q4 2025 shareholder update, filed with the SEC on January 28, 2026, said it had begun removing the safety monitor from Robotaxis in Austin in January[52].
By June 3, 2026, TechTimes reported that the unsupervised service covered the entire Austin metro area of about 245 square miles, with about 20 active unsupervised cars according to Robotaxi Tracker data[53].
Electrek reported on January 22, 2026 that the cars seen without a safety monitor were followed by trailing Tesla cars that carried safety monitors, which Electrek called moving the monitor rather than removing it[54].
Wikipedia reports that in April 2026 the service expanded unsupervised to Dallas and Houston, and in July 2026 to Miami, Orlando and Tampa[2].
Motoring Chronicle reported that unsupervised rides began in Orlando and Tampa on July 21, 2026, after Miami on July 14, with no safety monitor in the car[51].
The Robotaxi Tracker reports Phoenix and Las Vegas as not yet open and Austin as the only city with unsupervised service, a count dated to January 2026 and therefore out of date[55].
Reports disagree on the later state of the service: Teslaunpacked, dated October 2026, lists unsupervised service in Austin, Dallas, Houston, Miami, Orlando and Tampa, with Las Vegas, Phoenix, Jacksonville and San Antonio named as next, while its Bay Area service runs with drivers[56].
Tesla's own filings say the Bay Area service needs an active driver, and Teslaunpacked states that the California utilities commission confirmed in March 2026 that Tesla holds a charter-party permit rather than an autonomous-vehicle permit[52, 56].

Waymo's year-end 2026 summary, as reported by Seeking Alpha via TradingView, cites 15 cities, more than 7,000 vehicles, more than 925K rides in one week and more than 420M autonomous miles, with plans for 2027[57].
Waymo's own safety hub reports 271.3M rider-only miles through June 2026 and compares its crash rates with human benchmarks on surface streets[36].
Tesla's approach is camera-only, and the 2024 cost comparison is given in the section on sensors and maps.

Cost is still high: according to Wikipedia, Baidu's Apollo Go base fares in Wuhan started at 4 yuan in July 2024, against 18 yuan for a human-driven taxi[2].
Robotaxi services operated at a loss as of 2025, with operating costs of about $7 to $9 a mile, against about $1 a mile for personal cars[2].
McKinsey estimated that bringing costs below $2 a mile would take until 2035[2].
Removing the driver lowers operating costs in principle, but the fleet still needs remote staff, and the sources do not give a figure for that staff cost.

Liability after a crash depends on whether a human is still responsible for the driving task.
In the United Kingdom, the Automated Vehicles Act 2024 makes the authorised self-driving entity responsible for accidents caused while a vehicle is self-driving[58, 59].
For a vehicle with no user in charge, a licensed operator must oversee it and is responsible for detecting and responding to problems the vehicle cannot handle itself[58].
In the United States, a Miami federal jury held Tesla liable for $242.5 million in damages over a 2019 Key Largo, Florida crash involving Autopilot, and Tesla has moved to appeal, arguing that the driver caused the crash[60].

Remaining obstacles include expanding the operational design domain, handling rare cases, verifying safety, remote support and public trust.
According to one secondary source, Wikipedia's account, consumers doubt the reliability and safety of self-driving taxis and doubt that robotaxis can cope with complex urban environments or severe weather[2].
Figures in this section are company-reported or reported by news outlets, change quickly, and are dated.

## Summary and questions to check your understanding

The SAE level describes the driver's remaining tasks and responsibilities and says nothing about the conditions or area a system works in, which the operational design domain (ODD) covers[1].
The ODD is the set of conditions in which a system is designed to operate, and two Level 4 systems can differ greatly in it[1].
Sensors trade cost against robustness: conventional RGB monocular cameras lack native depth information, while lidar gives direct 3D geometry[4].
The modular pipeline suffers from accumulated errors at module boundaries, while end-to-end driving trades inspectability against scale[12].
The planning-oriented paper criticises the design that predicts the planned trajectory directly as inadequate in safety guarantee and interpretability, yet it champions an end-to-end framework, UniAD, as the desirable planning-oriented design[12].
Open-loop metrics are insufficient for showing planning proficiency, so closed-loop evaluation is needed[18].
Safety is argued by safety cases plus carefully limited crash-rate comparisons, and a lower crash rate alone does not settle whether a system is safe enough.

- Why does the SAE level alone not tell you where a car can drive?
- Why is occupancy prediction more general than 3D bounding boxes?
- Why can open-loop scores mislead about a driving policy?
- What does BC-SAC add over pure imitation learning?
- What does the Tempe crash teach about tracking and monitoring?
- Why does a lower crash rate not by itself prove that a system is safe enough?

## References

1. Betz, J., Lutwitzi, M., Peters, S. (2024). [*A new Taxonomy for Automated Driving: Structuring Applications based on their Operational Design Domain, Level of Automation and Automation Readiness*](https://doi.org/10.1109/iv55156.2024.10588711). IEEE Intelligent Vehicles Symposium. Cited at pages 1, 2, 4, 6.
2. Contributors to Wikimedia projects (2015). [*Robotaxi*](https://en.wikipedia.org/wiki/Robotaxi). en.wikipedia.org (reference).
3. docs.house.gov (2020). [*Memorandum*](https://docs.house.gov/meetings/IF/IF17/20200211/110513/HHRG-116-IF17-20200211-SD002.pdf). docs.house.gov (official).
4. Yeong, D. J., Velasco-Hernandez, G., Barry, J., Walsh, J. (2021). [*Sensor and Sensor Fusion Technology in Autonomous Vehicles: A Review*](https://doi.org/10.3390/s21062140). Sensors. Cited at pages 7, 8, 9, 11, 13, 24.
5. Li, Q., Wang, Y., Wang, Y., Zhao, H. (2021). *HDMapNet: An Online HD Map Construction and Evaluation Framework*. arXiv preprint 2107.06307. Cited at pages 1, 2, 5, 6.
6. Roe, S. (2026). [*Lidar vs. Cameras: The Tesla and Waymo Showdown*](https://lidarnews.com/lidar-vs-cameras-tesla-waymo-self-driving-debate). lidarnews.com (press).
7. Wang, Y., Chao, W., Garg, D., Hariharan, B., Campbell, M., Weinberger, K. Q. (2018). *Pseudo-LiDAR from Visual Depth Estimation: Bridging the Gap in 3D Object Detection for Autonomous Driving*. arXiv preprint 1812.07179. Cited at pages 1, 2, 6.
8. Mathews, J. (2025). [*Ford CEO Jim Farley says Waymo’s approach to self-driving makes more sense than Tesla’s*](https://fortune.com/2025/06/27/ford-ceo-jim-farley-waymo-self-driving-lidar-more-sense-than-tesla-aspen-ideas). fortune.com (press).
9. insideevs.com (n.d.). [*Tesla Bet On 'Pure Vision' For Self-Driving. That's Why It's In Hot Water*](https://insideevs.com/news/738204/tesla-pure-vision-camera-only). insideevs.com (press).
10. Li, Z., Wang, W., Li, H., Xie, E., Sima, C., Lu, T., Yu, Q., Dai, J. (2022). *BEVFormer: Learning Bird's-Eye-View Representation from Multi-Camera Images via Spatiotemporal Transformers*. arXiv preprint 2203.17270. Cited at pages 2, 3, 4, 5, 6, 7, 8, 10.
11. Tian, X., Jiang, T., Yun, L., Mao, Y., Yang, H., Wang, Y., Wang, Y., Zhao, H. (2023). *Occ3D: A Large-Scale 3D Occupancy Prediction Benchmark for Autonomous Driving*. arXiv preprint 2304.14365. Cited at pages 2, 3, 5, 8.
12. Hu, Y., Yang, J., Chen, L., Li, K., Sima, C., Zhu, X., Chai, S., Du, S., Lin, T., Wang, W., et al. (2022). *Planning-oriented Autonomous Driving*. arXiv preprint 2212.10156. Cited at pages 1, 2, 3, 5, 6, 7.
13. Nayakanti, N., Al-Rfou, R., Zhou, A., Goel, K., Refaat, K. S., Sapp, B. (2022). *Wayformer: Motion Forecasting via Simple & Efficient Attention Networks*. arXiv preprint 2207.05844. Cited at pages 1, 3, 4, 5, 8, 15.
14. ntsb.gov (2019). [*Collision Between Vehicle Controlled by Developmental Automated Driving System and Pedestrian, Tempe, Arizona, March 18, 2018*](https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf?blm_aid=0). ntsb.gov (official). Cited at pages 14, 17.
15. Jiang, S., Kong, M., Tang, Y., Sun, L., Qian, K., Luo, Z., Zhu, T., Wang, Y., Zhao, X., Wen, T., et al. (2025). [*A Survey on Vision-Language-Action Models for Autonomous Driving*](https://doi.org/10.1109/iccvw69036.2025.00476). IEEE International Conference on Computer Vision Workshops. Cited at pages 1, 2, 3, 10.
16. Hu, A., Russell, L., Yeo, H., Murez, Z., Fedoseev, G., Kendall, A., Shotton, J., Corrado, G. (2023). *GAIA-1: A Generative World Model for Autonomous Driving*. arXiv preprint 2309.17080. Cited at pages 1, 2, 3, 4, 6, 13, 14, 19.
17. Lu, Y., Fu, J., Tucker, G., Pan, X., Bronstein, E., Roelofs, R., Sapp, B., White, B., Faust, A., Whiteson, S., et al. (2022). [*Imitation Is Not Enough: Robustifying Imitation with Reinforcement Learning for Challenging Driving Scenarios*](https://arxiv.org/html/2212.11419). arxiv.org (scholarly). Cited at pages 1, 2, 3, 4, 5.
18. Jia, X., Yang, Z., Li, Q., Zhang, Z., Yan, J. (2024). *Bench2Drive: Towards Multi-Ability Benchmarking of Closed-Loop End-To-End Autonomous Driving*. arXiv preprint 2406.03877. Cited at pages 1, 2, 3, 8, 9, 10.
19. Chen, J., Van Le, D., Li, Y., Liu, Y., Tan, R. (2025). [*TimelyNet: Adaptive Neural Architecture for Autonomous Driving with Dynamic Deadline*](https://tanrui.github.io/pub/TimelyNet-EMSOFT.pdf). ACM Transactions on Embedded Computing Systems. Cited at pages 2, 10.
20. Poland, K. M., McKay, M. P., Bruce, D., Becic, E. (2018). [*Fatal crash between a car operating with automated control systems and a tractor-semitrailer truck*](https://doi.org/10.1080/15389588.2018.1532211). Traffic Injury Prevention. Cited at pages 46, 51.
21. Koopman, P. J. (2024). [*Anatomy of a Robotaxi Crash: Lessons from the Cruise Pedestrian Dragging Mishap*](https://doi.org/10.65391/r1934). Lecture Notes in Computer Science.
22. Contributors to Wikimedia projects (2017). [*Cruise (autonomous vehicle)*](https://en.wikipedia.org/wiki/Cruise_(autonomous_vehicle)). en.wikipedia.org (reference).
23. docs.cpuc.ca.gov (2024). [*R.12-12-011 ALJ/POD-RIM/jnf*](https://docs.cpuc.ca.gov/PublishedDocs/Published/G000/M536/K692/536692537.pdf). docs.cpuc.ca.gov (official).
24. nhtsa.gov (n.d.). [*Consent Order: Cruise; Standing General Order Reporting*](https://www.nhtsa.gov/document/consent-order-cruise-standing-general-order-reporting). nhtsa.gov (official).
25. nhtsa.gov (n.d.). [*GM’s Cruise Failed to Fully Report Pedestrian Crash*](https://www.nhtsa.gov/press-releases/consent-order-cruise-crash-reporting). nhtsa.gov (official).
26. static.nhtsa.gov (2026). [*Office of Defects Investigation Odi Resume*](https://static.nhtsa.gov/odi/inv/2025/INCLA-PE25013-57429.pdf). static.nhtsa.gov (official).
27. Polli, R. (2026). [*Explainer: what "driverless" actually means — teleoperation, and the humans behind the machine*](https://autonomoussystemsreview.com/articles/explainer-what-driverless-actually-means-teleoperation-and-the-humans-behind-the). autonomoussystemsreview.com (press).
28. Eykholt, K., Evtimov, I., Fernandes, E., Li, B., Rahmati, A., Xiao, C., Prakash, A., Kohno, T., Song, D. X. (2018). [*Robust Physical-World Attacks on Deep Learning Visual Classification*](https://doi.org/10.1109/cvpr.2018.00175). IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings. Cited at pages 1, 2, 7, 8.
29. Webb, N., Smith, D., Ludwick, C., Victor, T., Hommes, Q., Favaro, F., Ivanov, G., Daniel, T. (2020). *Waymo's Safety Methodologies and Safety Readiness Determinations*. arXiv preprint 2011.00054. Cited at pages 4, 11, 13, 19.
30. Valasek, C., Miller, C. (2015). [*Remote Exploitation of an Unaltered Passenger Vehicle*](http://www.ioactive.com/remote-exploitation-of-an-unaltered-passenger-vehicle). ioactive.com (commercial).
31. Cao, Y., Xiao, C., Cyr, B., Zhou, Y., Park, W., Rampazzi, S., Chen, Q. A., Fu, K., Mao, Z. M. (2019). *Adversarial Sensor Attack on LiDAR-based Perception in Autonomous Driving*. arXiv preprint 1907.06826. Cited at pages 2, 10.
32. Sun, J., Cao, Y., Chen, Q. A., Mao, Z. M. (2020). *Towards Robust LiDAR-based Perception in Autonomous Driving: General Black-box Adversarial Sensor Attack and Countermeasures*. arXiv. Cited at pages 1, 16.
33. Cao, Y., Wang, N., Xiao, C., Yang, D., Jin, F., Yang, R., Chen, Q. A., Liu, M., Li, B. (2021). [*Invisible for both Camera and LiDAR: Security of Multi-Sensor Fusion based Perception in Autonomous Driving Under Physical-World Attacks*](https://doi.org/10.1109/sp40001.2021.00076). IEEE Symposium on Security and Privacy (S&P). Cited at pages 1, 10.
34. Kamal, M., Barua, A., Vitale, C., Laoudias, C., Ellinas, G. (2021). [*GPS Location Spoofing Attack Detection for Enhancing the Security of Autonomous Vehicles*](https://doi.org/10.1109/vtc2021-fall52928.2021.9625567). IEEE Vehicular Technology Conference. Cited at pages 1, 6.
35. Kusano, K. D., Scanlon, J. M., Chen, Y., McMurry, T. L., Gode, T., Victor, T. W. (2025). [*Comparison of Waymo Rider-Only crash rates by crash type to human benchmarks at 56.7 million miles*](https://doi.org/10.1080/15389588.2025.2499887). Traffic Injury Prevention. Cited at pages 1, 4, 6, 7, 9, 20, 21, 22, 26, 29.
36. Waymo (n.d.). [*Safety Impact*](https://waymo.com/safety/impact). waymo.com (commercial).
37. UL Standards & Engagement (2020). [*Underwriters Laboratories Publishes UL 4600 Autonomous Vehicle Standard*](https://ulse.org/news/news-underwriters-laboratories-publishes-ul-4600-autonomous-vehicle-standard). ulse.org (institutional).
38. nhtsa.dot.gov (n.d.). [*Standing General Order on Crash Reporting*](https://nhtsa.dot.gov/laws-regulations/standing-general-order-crash-reporting). nhtsa.dot.gov (official).
39. Joint Research Centre (2024). [*Interpretation of EU Regulation 2022/1426 on the type approval of Automated Driving Systems*](https://doi.org/10.2760/86028).
40. eur-lex.europa.eu (n.d.). [*Implementing regulation*](https://eur-lex.europa.eu/legal-content/en/PIN?uri=oj%3AJOL_2022_221_R_0001). eur-lex.europa.eu (official).
41. Donà, R., Ciuffo, B., Tsakalidis, A., Di Cesare, L., Sollima, C., Sangiorgi, M., Galassi, M. C. (2022). [*Recent Advancements in Automated Vehicle Certification: How the Experience from the Nuclear Sector Contributed to Making Them a Reality*](https://www.mdpi.com/1996-1073/15/20/7704). mdpi.com (scholarly).
42. 孙美真 (n.d.). [*China to trial market access of intelligent connected vehicles*](https://english.www.gov.cn/news/202311/18/content_WS65580fd2c6d0868f4e8e15fb.html). english.www.gov.cn (official).
43. pdf.hoganlovells.com (n.d.). [*Insights and Analysis*](https://pdf.hoganlovells.com/en/publications/china-opens-road-for-l3-and-l4-autonomous-driving-under-pilot-scheme). pdf.hoganlovells.com (commercial).
44. 郑成琼 (2025). [*China's first L3 autonomous driving permits pave way for smarter mobility*](http://english.scio.gov.cn/m/chinavoices/2025-12/17/content_118232360.html). english.scio.gov.cn (official).
45. Zhang, P. (2022). [*Baidu begins offering fully unmanned self-driving ride-hailing services in China*](https://cnevpost.com/2022/08/08/baidu-expands-self-driving-ride-hailing-service-without-safety-officers-to-more-cities). cnevpost.com (press).
46. CenterConsulting (2026). [*NHTSA Grants Zoox the First Commercial Exemption for a Robotaxi Without Driver Controls*](https://www.centerconsulting.com/ai-library/milestones/2026-zoox-nhtsa-part-555-exemption). centerconsulting.com (commercial).
47. Lemberg, E. (2026). [*Regulators Waived Eight Safety Standards for Zoox. The One That Grounded 105 of Its Cars Was Never Written.*](https://www.goodcarbadcar.net/zoox-nhtsa-part-555-exemption-paid-robotaxi-vegas). goodcarbadcar.net (press).
48. Global Fleet (2026). [*Zoox launches its first paid robotaxi rides in Las Vegas*](https://www.globalfleet.com/en/technology-and-innovation/europe/article/zoox-launches-its-first-paid-robotaxi-rides-las-vegas). globalfleet.com (press).
49. Bhattacharjee, S. S. (2026). [*Amazon's Zoox Launches Paid Robotaxi Service In Las Vegas and Says 'We Need To Be Regulated'— The Smoke Incident That Prompted a Recall Explains Why*](https://finance.yahoo.com/technology/ai/articles/amazons-zoox-launches-paid-robotaxi-131548115.html). finance.yahoo.com (press).
50. dockduty.com (2026). [*How much does a Zoox ride cost? Las Vegas fares, and why San Francisco is free*](https://dockduty.com/blog/how-much-does-a-zoox-ride-cost.html). dockduty.com (blog).
51. Partridge, J. (2026). [*Why Tesla's Robotaxi Now Runs With No Safety Monitor in Orlando and Tampa*](https://motoringchronicle.com/why-teslas-robotaxi-now-runs-with-no-safety-monitor-in-orlando-and-tampa). motoringchronicle.com (blog).
52. sec.gov (n.d.). [*Tesla, Inc. (TSLA), 8-K, filed 2026-01-28, EX-99.1*](https://www.sec.gov/Archives/edgar/data/1318605/000162828026003837/exhibit991.htm). sec.gov (official).
53. Wells, R. L. (2026). [*Tesla Robotaxi Covers Entire Austin Metro: 245 Square Miles, About 20 Driverless Cars*](https://www.techtimes.com/articles/317890/20260605/tesla-robotaxi-covers-entire-austin-metro-245-square-miles-about-20-driverless-cars.htm). techtimes.com (press).
54. Lambert, F. (2026). [*Tesla didn't remove the Robotaxi 'safety monitor' – it just moved them to a trailing car*](https://electrek.co?p=452526). electrek.co (press).
55. Robotaxi Safety Tracker (n.d.). [*Tesla Robotaxi Cities*](https://robotaxi-safety-tracker.com/expansion.html). robotaxi-safety-tracker.com (guide).
56. Tesla Unpacked (2026). [*Tesla Robotaxi cities and Cybercab: price, availability, safety*](https://teslaunpacked.com/robotaxi). teslaunpacked.com (blog).
57. TradingView (2026). [*Waymo ends 2026 in 15 cities and with nearly a million rides per week*](https://www.tradingview.com/news/seekingalpha:a5df5da14094b:0-waymo-ends-2026-in-15-cities-and-with-nearly-a-million-rides-per-week). tradingview.com (press).
58. Addleshaw Goddard (n.d.). [*The UK's Automated Vehicles Act 2024*](https://www.addleshawgoddard.com/en/insights/insights-briefings/2024/transport/passing-self-driving-test-uks-automated-vehicles-act-2024). addleshawgoddard.com (commercial).
59. Contributors to Wikimedia projects (2025). [*Automated Vehicles Act 2024*](https://en.wikipedia.org/wiki/Automated_Vehicles_Act_2024). en.wikipedia.org (reference).
60. Campbell, J. (2025). [*Wrongful Death Verdict In Tesla Autopilot Crash Appeal*](https://www.cbtnews.com/tesla-appeals-242-5m-wrongful-death-verdict-over-autopilot-crash). cbtnews.com (press).
