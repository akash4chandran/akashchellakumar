# Proposal & Cover Letter Templates

Winning proposals are **short, specific, and about the client** — not about you. The structure
that converts:

1. **Hook** — prove you read the post + restate their goal/pain in one line.
2. **Proof** — one tightly relevant result you've delivered (with a number).
3. **Plan** — 2–4 concrete steps showing you already know how you'd approach it.
4. **CTA** — a low-friction question that invites a reply.

Keep Upwork proposals to ~120–180 words. Lead with *their* problem, never "I am a senior…".

---

## Universal short proposal (Upwork / Contra / PeoplePerHour)

```
Hi [Name],

You're looking to [restate their goal in your words — e.g., "add document Q&A to your app
without slowing it down"]. That's exactly the kind of work I focus on.

Most recently I [one relevant result with a number — e.g., "built a RAG system over 10k+ docs
that returns grounded, cited answers in <2s"]. I work in Java/Spring Boot and integrate LLMs
(OpenAI/Anthropic/Gemini) with vector databases, so the AI ships on a reliable backend.

If I took this on, I'd start by [step 1], then [step 2], then [step 3] — and I'd flag risks
around [the obvious risk] early.

One quick question: [specific question about their stack/scope]? Happy to share a similar
repo/case study. — [Your name]
```

---

## Niche: Java / Spring Boot backend build

```
Hi [Name],

You need [a Spring Boot service / REST API / backend] for [their use case]. I've built
production Spring Boot microservices handling [X req/day] with clean REST APIs and [DB] design.

How I'd approach it: (1) nail the API contract + data model, (2) build the service with tests +
Docker, (3) wire CI/CD so you can deploy confidently. I optimize SQL and endpoints as I go, so
it's fast from day one — I've cut endpoint latency [A→B ms] on past work.

Are you starting fresh or extending an existing codebase? That changes my plan a bit — happy to
scope it precisely once I know. — [Your name]
```

---

## Niche: Microservices migration

```
Hi [Name],

Breaking [a monolith] into microservices is mostly about getting the seams right so you don't
trade one set of problems for another. I've led a migration that enabled independent deploys and
[Z% faster releases] without downtime.

Plan: (1) map domains + identify the first service to carve out (lowest risk, high value),
(2) introduce an API gateway + contracts, (3) migrate incrementally with the strangler pattern,
keeping everything shippable. Spring Boot + Spring Cloud + Docker throughout.

What's driving the migration — scaling, team autonomy, or release speed? Your answer changes
where I'd start. — [Your name]
```

---

## Niche: RAG implementation

```
Hi [Name],

You want [accurate answers over your own content / a docs assistant / internal knowledge search].
The hard part of RAG isn't calling an LLM — it's retrieval quality, grounding, and keeping
hallucinations down. That's where I focus.

Plan: (1) ingestion + smart chunking + embeddings into [pgvector/Pinecone], (2) retrieval with
re-ranking and citations so answers are traceable, (3) an eval loop to measure answer quality
before you ship. Exposed as a clean Spring Boot API.

What does your content look like (format, volume, how often it changes)? That drives the chunking
and update strategy. — [Your name]
```

---

## Niche: AI agent / automation

```
Hi [Name],

You're looking to automate [the workflow], and an LLM agent with tool calling is a great fit —
as long as it has guardrails so it's reliable. I build agents that [do X] using function calling
and orchestration, with fallbacks when the model is unsure.

Plan: (1) define the tools/actions + success criteria, (2) build the agent loop with guardrails +
logging, (3) test against real cases and add human-in-the-loop where stakes are high.

Which steps are most error-prone today? I'd design the guardrails around those first.
— [Your name]
```

---

## Niche: LLM feature into existing SaaS

```
Hi [Name],

Adding [chat / summarization / classification / search] to an existing product is about bolting
AI on cleanly — no rewrite, controlled cost/latency, graceful failure. I do exactly this on
Java/Spring Boot stacks with the OpenAI/Anthropic/Gemini APIs.

Plan: (1) wrap the LLM behind a service with streaming + structured output, (2) add caching +
fallbacks to control cost and stay up when the API hiccups, (3) ship behind a flag and measure.

What's your current backend stack, and is cost or latency the bigger concern? — [Your name]
```

---

## Cover letter (LinkedIn / direct-to-company, longer form)

```
Subject: Senior Backend + AI Engineer (Java/Spring Boot, RAG/LLM) — contract help for [Company]

Hi [Name],

I came across [specific thing — your job post / your product / your LinkedIn note about needing
backend help]. [One specific, genuine observation about their product/problem.]

I'm a senior engineer (6+ yrs) who does two things companies usually need two hires for: build
scalable Java/Spring Boot backends, and integrate real AI (RAG, LLM features, agents) into them.
Recent example: [one quantified result].

For [Company], I could help with [the specific thing they need], on a contract/fractional basis —
[N hrs/week or project scope]. I work async, communicate clearly, and ship.

Would a 20-minute call this week make sense? I can walk through a similar project and how I'd
approach yours.

Best,
[Your name] — [LinkedIn] • [GitHub/Portfolio]
```

---

## Rules that lift response rates
- **First line must reference something specific** to the post/company. Generic = ignored.
- **One number beats three adjectives.** "Cut latency 40%" > "highly experienced."
- **End with a question**, not "looking forward to hearing from you."
- **Attach/link proof** (a repo, a case study) — see `05`.
- **Apply fast** on marketplaces (first hour). **Personalize hard** on direct outreach.
- **Track every send** in `07` so you can see what's actually converting and double down.
