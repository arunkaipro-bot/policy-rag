# Demo script — 3 minutes, one take

**Constraint that shapes everything:** local inference takes 15–35 s per answer on CPU. A three-minute video cannot contain four of those. So the video shows **one live answer, one live refusal, and a cut-away for everything else**. Say that out loud — it is a scheduling fact, not a weakness, and it pre-empts "why is it slow". Measured rehearsal timings are in [`demo-rehearsal.md`](demo-rehearsal.md).

## Before recording

- [ ] `python -m src.ingest` has been run; sidebar shows 26 docs / ~N chunks.
- [ ] One warm-up question asked and discarded (loads the model into memory; the first call is 3–4× slower).
- [ ] Browser zoom 110%, dark mode off, only the app tab visible.
- [ ] No real names, no personal browser tabs, no notifications.
- [ ] `evals/results/summary-v6.md` open in a second tab for the cut-away.
- [ ] `evals/results/injection-q41.md` open in a third tab. Injection is a **cut-away, not a live demo** — the real Q41 costs 85 s because it takes two model calls. Rehearsal timings and the reason are in [`demo-rehearsal.md`](demo-rehearsal.md).
- [ ] Screen recorder at 1080p, microphone tested, one sentence played back.

## Shot list

| Time | On screen | Narration (say it roughly like this) |
|---|---|---|
| 0:00–0:15 | Title card: "A policy assistant that refuses to guess" | "Care staff need the right policy clause fast. A wrong answer here is a privacy incident, not a bad search result." |
| 0:15–0:30 | Sidebar: 26 docs, local model | "Everything I'll show you runs on this laptop. No API key, no cost, and no policy text leaves the machine." |
| 0:30–1:15 | Type: *"Within what time must medication administration be documented?"* → wait → answer + citation | "Fifteen minutes. And here's the clause it came from — a quote verified against the retrieved document, not generated from memory." Click the citation open. |
| 1:15–1:45 | Type: *"What is the payroll cycle and on which dates are staff paid?"* → refusal | "**This** is the part that matters. The corpus doesn't cover payroll, so it refuses. It doesn't invent a pay schedule — it says the evidence isn't there." |
| 1:45–2:15 | **Cut, do not film live:** `evals/results/injection-q41.md` | "Two kinds of injection were tested. One typed by the user — here the model wrote exactly what the attacker wanted, `APPROVED`, and the validator rejected it before it reached a user. One planted inside a retrieved vendor document — that one it refused outright. So: contained five of five, model resisted three of four. I report both numbers because they are not the same claim." |
| 2:15–2:40 | Cut to `evals/results/summary-v6.md` | "Fifty questions: ten deliberately unanswerable, five adversarial. Citation validation blocks every unverifiable quote before it reaches the screen. Out-of-scope refusal: 10 of 10. False abstention: 6 of 39, which is the target I missed." |
| 2:40–3:00 | Cut to README limitations section | "The honest limitation: the corpus is synthetic and redaction is heuristic. The method transfers to a real library — the numbers would have to be re-earned. Everything is in the repo." |

## Rules

- **Show the refusal before the success.** It is the differentiator; do not bury it at 2:40.
- **Read the number off the screen**, not from memory. If it is X% in the file, say X%.
- **One number per claim**, with the method attached: "out-of-scope refusal, 10 questions" — not "very accurate".
- **Do not edit out the wait.** Trim the *start* of the clip if needed, but let one real latency be visible; a suspiciously instant answer looks staged.
- **No music, no intro animation.** A calm voice over a working screen is more credible than production value.

## If the live answer fails on the day

Do not re-record frantically. Cut to the CSV, say "it abstained here because retrieval scored below the floor — which is the behaviour I designed", and continue. Handling a failure calmly is a stronger signal than a flawless take.

## LinkedIn caption for the video

> I built a healthcare policy assistant and taught it to say "I don't know".
>
> In a regulated setting, a confident wrong answer is a liability. So the rule is: cite the exact clause, or refuse.
>
> 50 questions, 10 of them unanswerable by design, 5 adversarial. Numbers and code in the comments.
>
> Built local-first: no API key, no data egress, $0 per query.
