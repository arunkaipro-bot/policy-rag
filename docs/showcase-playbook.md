# Showcase Playbook — how to present AI projects as a PM (not an ML engineer)

**Audience:** hiring managers, recruiters, programme directors.
**Your constraint:** 25 years of delivery credibility, new to AI. You are not selling model expertise — you are selling **judgement under uncertainty**, which is scarcer.

---

## 1. The one principle

> **Evidence beats enthusiasm.**

Every artefact must answer one of four questions a hiring manager is silently asking:

1. Can this person scope something ambiguous and keep it in bounds?
2. Can they tell whether the thing actually works — with numbers, not vibes?
3. Do they understand the risk well enough to be trusted in a regulated business?
4. Would I put them in front of an executive or a client?

A repo full of tutorials answers none of these. One small project with a charter, a measured evaluation and an honest limitations section answers all four.

---

## 2. The six layers (build in this order)

| Layer | Artefact | Audience | Read time | Bar |
|---|---|---|---|---|
| 0 | **Positioning line** | Everyone | 5 s | States who you are and what you prove |
| 1 | **GitHub README** | Recruiter, engineer | 60 s | Problem → demo → numbers → how to run |
| 2 | **3-minute demo video** | Hiring manager | 3 min | Shows the refusal, not just the happy path |
| 3 | **One-page case study** | Hiring manager, director | 5 min | Decision → build → result → limitation |
| 4 | **LinkedIn post** | Network, recruiters | 45 s | One insight + one number + repo link |
| 5 | **Resume section** | ATS + screener | 15 s | 2–3 XYZ bullets with links |

Supporting layer: **the PDF portfolio brief** — one page you attach to applications, because most hiring managers will not click a link.

---

## 3. What a hiring manager checks in 90 seconds

They open your repo and look for, in this order:

- [ ] Does the README say what problem this solves, in one paragraph, without jargon?
- [ ] Is there a screenshot or GIF above the fold?
- [ ] Is there a numbers table (not a claim like "highly accurate")?
- [ ] Is there a "Limitations" section? *(Absence is a red flag.)*
- [ ] Can I see a human decision behind the design?
- [ ] Is the code theirs or a copied tutorial? *(Commit history, unusual choices, custom eval set tell you.)*

If those six are present, you are in the top 5% of PM portfolios.

---

## 4. Anti-patterns (what marks you as a novice)

| Don't | Do instead |
|---|---|
| "I built a chatbot using RAG" | "I cut policy lookup from 12 minutes to 30 seconds, with citations an auditor can verify" |
| Listing tools (LangChain, Chroma, GPT-4) | Describing the decision and its consequence |
| Reporting accuracy with no method | Stating the test set, the rubric and the reviewer |
| Hiding failures | Publishing the failure taxonomy and the false-abstention rate |
| One giant dump at the end | Build-in-public: one post per milestone |
| Claiming you coded it all | "AI-assisted build; I owned design, evaluation, governance and adoption" |
| Screenshots of chat windows | A running app with a live URL or a video |
| Certificates as proof of capability | Certificates as table stakes; projects as proof |

---

## 5. Templates

### 5.1 Positioning line (use everywhere)

> "Delivery leader with 25 years in regulated enterprise technology — POS/payments and healthcare EHR — now building and evaluating applied AI in regulated settings. I ship small, measured AI systems with the governance that makes them deployable."

Shorter variant for LinkedIn headline:
> "AI Programme & Product Leader | Regulated AI delivery | Healthcare & payments | PMP, PRINCE2"

### 5.2 GitHub README skeleton

```markdown
# <project> — <one-line outcome>

> One-sentence hook that names the problem, not the tech.

![demo](docs/demo.gif)

**What it does:** 3 bullets max.
**Why it matters:** 2 lines with the cost of the status quo.
**Result:** a table — metric | baseline | target | actual.
**How it works:** one small diagram.
**Run it:** 3 commands, ≤10 minutes.
**Limitations:** 3 honest bullets.
**Docs:** charter · business case · RAID · governance · decision log
```

### 5.3 One-page case study skeleton

| Section | Content | Length |
|---|---|---|
| Context | The operational problem and who feels it | 3 lines |
| Scope decision | What you included and explicitly excluded, and why | 4 lines |
| Approach | Architecture in plain language; one non-obvious choice | 6 lines |
| Evidence | Table of metrics with method | 1 table |
| Risk & governance | What could go wrong; what you put in place | 4 lines |
| What I'd do next | With a team, a budget and a real user group | 3 lines |
| Links | Repo, demo, governance doc | 3 links |

### 5.4 Demo video script (3 minutes)

1. **0:00–0:20** Problem, in the user's words.
2. **0:20–0:40** What you built, one sentence.
3. **0:40–1:30** Happy path — answer with a visible citation.
4. **1:30–2:00** **The refusal** — this is the moment that distinguishes you.
5. **2:00–2:40** Controls: privacy, role filter, redaction.
6. **2:40–3:00** One number, one limitation, and where to find the code.

Record in one take, no edits except trimming the start. Captions on. No real data on screen.

### 5.5 LinkedIn post — two formats that work

**Format A — build log (during the project)**

> I gave an AI assistant 50 healthcare policy questions and told it to refuse when unsure.
>
> It refused 9 out of 10 out-of-scope questions and made 0 unsupported claims in audit.
>
> The hard part wasn't the model. It was deciding what "correct" means before I wrote any code.
>
> Week 1 of 3. Repo in comments.

**Format B — lesson learned (after)**

> Most AI demos fail in regulated settings for one reason: they always answer.
>
> In healthcare, a confident wrong answer is a liability, not a bug.
>
> So I built the opposite: an assistant that cites the clause or says "insufficient evidence."
>
> Result: 0 unsupported claims across 50 audited questions, 90% correct refusal, under $0.01 per query.
>
> Three things I'd tell any PM starting an AI project: [1] [2] [3]
>
> Full write-up and code in comments.

Rules: first line is the hook (only ~2 lines show before "see more"), one idea per post, no hashtag walls, link in the first comment, reply to every comment for 2 hours.

### 5.6 Resume section

Place a **Selected AI Projects** block immediately under the summary — it reframes a 25-year career as "and now AI" rather than burying it at the bottom.

```
SELECTED AI PROJECTS
Citation-first Healthcare Policy Assistant (github.com/... | demo)
  - Scoped and delivered a RAG assistant over 50+ policy documents with enforced
    citations, PHIPA-aligned redaction and role-based retrieval; 0 unsupported
    claims across a 50-question audit, 90%+ correct abstention, <$0.01/query.
  - Produced charter, business case, RAID log, governance assessment and adoption
    plan; shipped v1.0 in 3 weeks on a $15 budget.
```

Rules: two bullets max per project; every number traceable to a published table; link on the project line, not in the bullet text.

### 5.7 Interview story bank (prepare six)

| Question | Your story |
|---|---|
| "Tell me about an AI project you ran" | Charter → eval design → measured result → limitation |
| "How do you know it works?" | Golden set, rubric, automated citation validation, human spot-check |
| "What went wrong?" | Error taxonomy + the decision you changed because of it |
| "How did you control scope?" | MoSCoW requirements, stop conditions, pre-agreed cut list |
| "How do you handle risk in a regulated setting?" | Abstention over guessing, redaction, governance gaps list |
| "You're not an ML engineer — why should we hire you?" | "You don't need me to train a model. You need someone who can tell whether one is safe to deploy, and get it adopted." |

---

## 6. Build in public — 5 posts across 3 weeks

| When | Post | Purpose |
|---|---|---|
| Day 3 | "I wrote 50 test questions before writing any code" | Shows evaluation-first thinking |
| Day 7 | "My AI refuses to answer 1 in 10 questions — on purpose" | The differentiator |
| Day 11 | Results table with the honest miss | Credibility through transparency |
| Day 15 | Full case study + repo + demo | Conversion |
| Day 18 | "What I'd do differently with a team and a budget" | Seniority signal |

Cadence matters more than volume. Five focused posts beat one launch announcement.

---

## 7. Discoverability checklist

- [ ] GitHub **profile README** (a 6-line bio + three pinned project cards)
- [ ] Three repos pinned, each with a description and topics
- [ ] Portfolio page (Notion is fine; GitHub Pages later) linking all projects in one place
- [ ] LinkedIn **Featured** section: demo video, case study, portfolio page
- [ ] LinkedIn headline and About section mention AI delivery + regulated domain
- [ ] One-page **PDF portfolio brief** attached to applications
- [ ] Resume links resolve (test them logged-out)
- [ ] Consistent naming across GitHub, LinkedIn, portfolio

---

## 8. Honesty about AI-assisted work

You will be asked. Have this ready — it is a strength, not an admission:

> "I used AI to write the code, the same way I used offshore teams for 20 years: I specified, reviewed, tested and owned the outcome. What I personally did was pick the problem, define correctness, design the evaluation, decide the abstention tradeoff, run the governance assessment and plan adoption. Those are the decisions that determine whether an AI system is safe — and they're the ones I'd be accountable for as a programme lead."

Then show the decision log. It is the evidence that the judgement was yours.

---

## 9. Metrics that impress vs metrics that don't

| Impresses | Doesn't |
|---|---|
| "0 unsupported claims across 50 audited answers" | "95% accuracy" (undefined) |
| "90% correct refusal, 8% false refusal" | "Works well" |
| "< $0.01 per query, measured over 50 runs" | "Cheap to run" |
| "p50 2.4 s, p95 4.1 s" | "Fast" |
| "Reduced lookup time 40% in a timed comparison" | "Saves time" |
| "Evaluated 12 vendors on 40 criteria" | "Researched options" |

The pattern: **number + method + scope**. Never a number without its test.

---

## 10. 30-day showcase calendar

| Week | Focus | Output |
|---|---|---|
| 1 | Build the evidence | Charter, corpus, eval set, working baseline, 1 build post |
| 2 | Build the trust | Citation validation, abstention, first metrics, 1 build post |
| 3 | Build the narrative | Case study, README, demo video, LinkedIn launch post |
| 4 | Distribute | Portfolio page, PDF brief, resume update, 20 targeted messages to people in AI PM roles |

Distribution is the part everyone skips. Twenty thoughtful messages to people doing the job you want will outperform a hundred silent repo visits.
