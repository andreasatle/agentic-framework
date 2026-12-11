# Resume - Andreas Atle

Houston, TX (Remote)

- Phone: (832) 488-9813
- Email:
  <a href="mailto:atle.andreas@gmail.com" class="nav-link">
    atle.andreas@gmail.com
  </a>
- GitHub:
  <a href="https://github.com/andreasatle" class="nav-link">
    https://github.com/andreasatle
  </a>
- LinkedIn:
  <a href="https://linkedin.com/in/andreasatle/" class="nav-link">
    https://linkedin.com/in/andreasatle/
  </a>
- Website:
  <a href="https://atle.dev" class="nav-link">
    https://atle.dev
  </a>
---

## Senior AI Engineer — Agentic Systems

Senior AI Engineer with extensive experience building **production‑grade, governed AI systems**. Specialized in **LLM‑based agent architectures** with strict schema validation, bounded execution, and enterprise‑ready safety controls. Proven ability to **design, ship, and iterate** on AI agents that integrate into real business workflows with measurable impact, cost awareness, and security.

**Agent Architecture Focus:** planner–executor–critic loops, supervisor orchestration, schema‑enforced I/O, bounded retries, deterministic state transitions, and auditable outputs.

---

## Core Skills

**AI & Agents**
LLM‑based agents, multi‑agent orchestration, RAG architectures (hybrid keyword + vector search), embeddings, evaluation harnesses, agent governance & safety, open‑weight and local models

**Programming**
Python (primary), Go, C/C++, SQL

**Frameworks & APIs**
LangChain, LangGraph, FastAPI, Flask, gRPC, REST, Pydantic v2

**Infrastructure & Data**
AWS, Docker, Kubernetes, ChromaDB, MySQL, SQLite

**Practices**
Schema‑driven design, cost‑aware inference, deterministic workflows, CI/CD, Git

---

## Professional Experience

### Independent AI Engineer — Enterprise Agents

**Houston, TX · 2021–Present**

* Designed and deployed **production LLM agent pipelines** using OpenAI Agent SDK and **strict Pydantic schemas**, processing 1,300+ legal documents with **deterministic validation, bounded retries, and auditable outputs**, reducing manual review effort by 70%.
* Implemented **agent governance safeguards**, including planner isolation, schema enforcement, and explicit ACCEPT/REJECT evaluation steps to prevent hallucinations, prompt injection, and uncontrolled state mutation.
* Built embedding‑based **RAG systems** (ChromaDB) enabling secure, structured retrieval across legal and financial corpora, optimized for accuracy and inference cost.
* Collaborated with non‑technical stakeholders to redesign document‑review workflows with agents at the center, balancing automation gains with operational reliability.

### Software Developer — Spectacle LLC

**Remote · 2022–2023**

* Deployed ML models (BERT‑based classifiers, translation, content moderation) into **AWS EKS**, supporting production workloads.
* Built high‑throughput APIs using **gRPC and Python**, emphasizing reliability, observability, and operational correctness.

### Scientific Researcher — Total E&P USA

**Houston, TX · 2009–2020**

* Developed **high‑performance numerical algorithms** for seismic imaging and inversion, deployed on HPC clusters.
* Accelerated production workflows using **MPI and CUDA**, emphasizing numerical stability, performance guarantees, and reproducibility.

### Postdoctoral Researcher — Memorial University of Newfoundland

**St. John’s, Canada · 2006–2009**

* Developed advanced finite‑difference and eikonal solvers adopted in seismic inversion workflows.

---

## Selected Projects

**AgentSwarm — a research framework for multi‑agent software and document work**
(<a href="https://github.com/andreasatle/agentswarm" class="nav-link">github.com/andreasatle/agentswarm</a>, 2026) Independent agent teams (executors, testers, red teams, planners) coordinate through a shared, append‑only blackboard instead of calling each other, and move work through gated maturity levels to a git merge queue. Python, Pydantic, LangChain/LangGraph, Docker sandboxes, SQLite; ~30k lines with 950+ tests.

* On problems with a full test suite, the swarm built a CommonMark converter and a TOML parser from empty stubs to **100% of the spec tests and of held‑out tests** no agent had seen; harder targets (jq, YAML) reached 94–98% held out. Producers can never write or change their own acceptance checks.
* **Cost‑aware model routing:** each step is sent to the cheapest model whose measured success rate meets a threshold; every model call has typed, schema‑validated input and output.
* **Benchmarked eight open‑weight coding models** (local and hosted) at equal cost, and found and fixed two flaws in the measure itself (a score inflated by rejecting everything, and a check bypassed through dynamic imports).
* A **document pipeline** with source retrieval, citation audits and red‑team review, run from a FastAPI web studio with human approval steps.

**JEPA World Model + CEM/MPC Planner (2026)**
Self-supervised world model trained from pixels on dm_control ball-in-cup; CEM planner in a closed MPC loop. Fixed long-horizon drift with unrolled training and predictor stride; raised task success from 60% to 97% from random starts. [Details](/work/jepa-ball-in-cup)

**Hyperbolic Latent Spaces for Branching Futures (2026)**
Controlled Euclidean vs. hyperbolic comparison on a grid maze; hyperbolic wins broadly at latent dim 8, Euclidean at dim 32. [Details](/work/hyperbolic-jepa)

**Multi-Engine OCR for Title Documents (2026)**
Tesseract, Textract, Claude and GPT reconciled per page with aligned voting and domain verifiers, for verbatim text with reliable numbers. [Details](/work/title-ocr)

**Enterprise Agentic Workflow for Legal Documents**
OCR → schema‑validated JSON → RAG → structured outputs pipeline using OpenAI SDK and Pydantic, designed for auditability and cost control.

---

## Education

* **Ph.D., Applied Mathematics** — Stockholm University
* **M.Sc., Scientific Computing** — KTH Royal Institute of Technology
* **B.Sc., Computer Science** — Stockholm University

---

## Certifications

* AWS Certified Cloud Practitioner
* Professional Scrum Master I (PSM I)