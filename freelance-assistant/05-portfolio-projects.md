# Portfolio Projects — high-signal builds that win high-paying work

Clients buy proof. Each project below maps directly to a paid service you sell. Build **2–3
exceptional ones** (great README, architecture diagram, demo/screenshots) rather than many shallow
ones. Each becomes a portfolio item, a proposal attachment, and a LinkedIn post.

For every project, ship: clean repo + README (what/why/architecture/how-to-run) + a 60-sec demo
gif or Loom + a short "what I'd do for a client" note.

---

## Tier 1 — build these first (directly sellable)

### 1. RAG Document Assistant ⭐ (your flagship AI proof)
- **What:** Upload docs → ask questions → get grounded, **cited** answers.
- **Stack:** Spring Boot API + [pgvector/Pinecone] + embeddings + [OpenAI/Anthropic/Gemini];
  chunking, retrieval, re-ranking, citations, a simple eval of answer quality.
- **Why it sells:** RAG is the #1 requested AI feature. Proves you do *production* RAG, not a notebook.
- **Sells:** "Add document Q&A / internal knowledge search to your product."

### 2. Spring Boot Microservices Reference ⭐ (your backend proof)
- **What:** API gateway + auth service + 2–3 domain services + a shared DB layer, Docker Compose, basic observability.
- **Stack:** Spring Boot, Spring Cloud Gateway, PostgreSQL, Redis, Docker, [tests], CI workflow.
- **Why it sells:** Shows you can architect, not just code a single service.
- **Sells:** "Build/extend microservices," "monolith → microservices migration."

### 3. Performance Optimization Case Study ⭐ (rare, very persuasive)
- **What:** Take a deliberately slow endpoint/query → profile → fix → document before/after numbers.
- **Stack:** Spring Boot + [DB]; show the slow query plan, the index/refactor, and the measured win.
- **Why it sells:** Almost no freelancer has a *measured* perf story. Senior signal + easy upsell.
- **Sells:** "Backend performance audit & optimization" (a great productized service — see `06`).

---

## Tier 2 — build next (broadens your range)

### 4. LLM Feature Bolt-On Demo
- A small SaaS-ish app where an AI feature (summarize/classify/extract/chat) is added cleanly to an
  existing backend, with streaming, structured output, caching, and fallback when the API fails.
- **Sells:** "Add an AI feature to your existing product without a rewrite."

### 5. AI Agent with Tool Calling
- An agent that completes a multi-step task (e.g., "research + draft + file a structured record")
  using function calling, with guardrails, logging, and human-in-the-loop on risky steps.
- **Sells:** "Automate [workflow] with a reliable AI agent."

### 6. AI-Powered SaaS Mini-Product
- A tiny but complete product (auth + backend + one AI feature + clean API) — proves you can own a
  product end-to-end.
- **Sells:** "Build an AI-native MVP," startup consulting/fractional CTO-lite.

---

## What makes a portfolio repo "senior" (the README checklist)
- [ ] One-paragraph **problem statement** (what real need this solves).
- [ ] **Architecture diagram** (even a simple boxes-and-arrows image).
- [ ] **Tech choices + why** (shows judgment, not just usage).
- [ ] **How to run** in <5 commands (Docker Compose ideal).
- [ ] **Screenshots / demo gif / Loom.**
- [ ] **Results or characteristics** (latency, throughput, accuracy, cost) where relevant.
- [ ] A **"How I'd adapt this for a client"** section — turns a demo into a sales asset.

---

## Turn each project into 3 assets
1. **Portfolio item** (Upwork/Contra/portfolio site).
2. **Proposal attachment** (link in relevant proposals from `03`).
3. **LinkedIn post / short article** ("I built X — here's the architecture and 3 things I learned").
   This is how the projects generate *inbound*, not just back up *outbound*.
