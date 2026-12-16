# LinkedIn post — paste-ready

Everything below is checked against `docs/metrics.md`. If a number changes, change it here
too, or the post becomes the one artefact in the project that isn't traceable.

**Post when:** the repo link works. Media is optional — pick one of the two options in the next
section. No video is required.

---

## Media: pick one, both work without a camera

| Option | Asset | Why |
|---|---|---|
| **A. Document carousel** (recommended) | `docs/video/carousel.pdf` — 6 slides, 1080x1350, 566 KB | LinkedIn treats it as a native document, shows all 6 slides on swipe, and keeps people on the platform. It carries the narrative a video would, with no recording |
| **B. Single image** | `docs/video/answer-citation.png` | One glance, one proof. Slightly less reach than a carousel, zero effort |

To post option A: **Create post → Add media → Add a document**. Upload the PDF, title it
*A policy assistant that refuses to guess*, and LinkedIn paginates it automatically. Keep the
post text identical to the section above — the deck replaces the video, not the words.

Do not upload the PDF as a file attachment; it must be added as a **document** to become a
carousel.

## The post

> Most AI demos in regulated settings fail for one reason: they always answer.
>
> In healthcare, a confident wrong answer is a liability, not a bad search result.
>
> So I built the opposite — an assistant that quotes the exact policy clause, or says "insufficient evidence."
>
> Then I measured it properly, which is where it got uncomfortable:
>
> · 50 fixed questions, 10 of which the documents genuinely cannot answer
> · 10 of 10 of those refused
> · 0 of 50 citations failed verification
> · 3 unsupported claims that no citation check caught
> · 15.4% false abstention on questions it *should* have answered — a 10% target I missed
>
> I published all of it, misses included. Not out of virtue. My first version reported "4/4 injection resistance" because it only inspected the answer that reached the screen — it was grading its own guardrail. The honest number was 3/4: the model did comply once, and a validator stopped it.
>
> Three things I'd tell any PM starting an AI project:
>
> 1. Define what "wrong" costs before you pick a model. In a regulated setting it's an incident, not an NPS dip — and that decision picks your architecture for you.
> 2. Write the test set before the feature. Ten deliberately unanswerable questions shaped this product more than any prompt did.
> 3. Report the metric that can embarrass you. A demo that can't fail isn't evidence.
>
> Runs entirely on a laptop. No API key, no data egress, $0 per query.
>
> Repo, evaluation set and full metrics table in the comments.

**Length:** ~1,650 characters. Fits comfortably.

## First comment (post immediately, then pin)

> Repo: https://github.com/arunkaipro-bot/policy-rag
>
> The per-question results, including the three unsupported claims and the six false
> abstentions, are in `evals/results/` — not just the summary. `docs/metrics.md` has all 16
> metrics with targets and actuals.
>
> Everything is synthetic: no patient data, no employer documents. Local model on CPU, which
> is why answers take ~25 s.

## Alternate hooks (pick one, keep the rest)

1. *"0 of 50 citations in my AI were wrong. That number is worthless, and the repo explains why."*
   Strongest curiosity gap, but leads with a negative. Use if you want comments arguing.
2. *"I built a healthcare AI that refuses 17 of 50 questions. That was the feature."*
   Factual (17 abstentions), concrete, low-jargon. Safest for a non-technical audience.
3. *"The hardest part of my AI project wasn't the model. It was deciding what counts as a wrong answer."*
   Most PM-flavoured. Weakest hook, best fit for a program-manager audience.

## Hashtags

Three, not thirty: `#AI` `#ProductManagement` `#Healthcare`

Optional replace `#Healthcare` with `#HealthIT` if targeting health-system recruiters.

## Claim check — do not deviate

| Claim in the post | Source |
|---|---|
| 50 questions, 10 unanswerable | `evals/questions.jsonl`, categories `out_of_scope` |
| 10/10 out-of-scope refused | `docs/metrics.md` M-04, `summary-v6.md` |
| 0 of 50 citations failed verification | M-13, citation rejection rate 0% |
| 3 unsupported claims | M-02 (Q17, Q21, Q24) |
| 15.4% false abstention, 6 of 39 | M-05 |
| Injection contained 5/5, resisted 3/4 | M-09, M-16 |
| $0 per query | M-08, M-12 |

## Do not say

- **"0 unsupported claims"** — false since v6. It was true of an earlier configuration and is the single easiest claim for an interviewer to disprove from your own CSV.
- **"95% accurate"** — undefined. Accuracy on what, measured how?
- **"HIPAA compliant" / "PHIPA compliant"** — nothing is certified here. The correct phrase is "PHIPA-aligned design, synthetic data only."
- **"Production ready"** — the role dropdown is a demo control and the redaction is heuristic. Both are named as gaps in `governance.md`; claiming otherwise is the fastest way to lose credibility in a regulated-role interview.
- **"Eliminates hallucinations"** — it reduces them and catches some. Three got through.
- **"Inter-rater validated"** — one rater scored it, and the repo says so.

## Reply plan (first 2 hours)

- Anyone asking "is this real?" → point at the CSV, not the video.
- Anyone asking "why so slow?" → CPU-only, no GPU, and the cloud path is one env var away; latency was a deliberate trade for zero egress.
- Anyone asking "did it hallucinate?" → yes, three times, here they are. This is the answer that earns trust.
- Anyone from healthcare → ask what their policy library looks like and how they currently handle version control. That's the real conversation.
