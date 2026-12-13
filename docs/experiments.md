# Retrieval experiments

One variable changed at a time, same 50-question set, same model and prompt. The point is not to find the best configuration — it is to show that configuration choices were **tested rather than assumed**, and to be able to say what each change was worth.

## Protocol

- Baseline = the configuration in `.env` at the end of Day 8, recorded as `run-baseline.csv`.
- Each experiment changes exactly one variable, re-runs the full set, and writes `run-<id>.csv`.
- Compare: retrieval hit rate, out-of-scope abstention, false abstention, latency p50, citation rejection rate.
- An experiment that does not move a metric is still reported. Negative results are results.
- The final configuration is chosen on **false abstention and correctness**, not on retrieval hit rate alone — a retriever can look better while producing worse answers by surfacing confident, irrelevant chunks.

## Experiments

| ID | Variable | Baseline | Variant | Hypothesis | Result |
|---|---|---|---|---|---|
| E-01 | Chunk size | 900 / 120 overlap | 500 / 80 overlap | Smaller chunks sharpen the similarity match for narrow factual questions | pending |
| E-02 | Top-k | 6 | 4 | Fewer chunks = less noise and a shorter prompt = lower latency, with no loss of hit rate | pending |
| E-03 | Evidence gate | min score 0.35 | 0.45 | A higher floor raises out-of-scope abstention without excessive false abstention | pending |
| E-04 | Embedding model | all-MiniLM-L6-v2 | (if time) bge-small-en-v1.5 | Domain-tuned embeddings improve retrieval on policy language | pending |
| E-05 | Section-aware chunking | on | off (fixed windows) | Keeping whole clauses together improves quote validity | pending |
| E-06 | Per-document cap | 3 chunks/doc | no cap | Without a cap, one long policy fills the context and cross-document questions lose the second document they need | **adopted before baseline** — Day 4 retrieval showed 5 of 6 hits from MED-001 for a medication question |
| E-07 | Quote matching | exact substring | contiguous token match + source-span repair | Small models drift by an article or capital ("The physical count…" vs "4.2 A physical count…"); exact matching converts correct answers into false abstentions | **adopted before baseline** — Q03 abstained on a correct answer |
| E-08 | Answer grounding | citation validity only | answer content-word overlap with cited quote ≥ 0.3 | Valid citations can be attached to nonsense: baseline answered "PROVISIONAL" with a real quote | **adopted before run 2** |
| E-09 | Person-name redaction | numeric identifiers only | personal-marker patterns + blocklist | Names were never redacted, so "Jane Doe" reached the prompt and came back in the answer | **adopted before run 2** |
| E-10 | Prompt version | v1 (7 rules) | v2 (explicit non-abstention list + 3 worked examples) | v1 over-refused: 14 of 15 false abstentions were `model_declared_insufficient_evidence`, not retrieval failures | run 2: false abstention 37.5% → 17.5% |
| E-11 | Clause-number handling in quote matching | numbers matched literally | leading numbers stripped before matching | The model mis-transcribes clause numbers ("6.2" for 6.3) while quoting the right sentence; rejecting that punishes a typo, not a hallucination | Q04 and Q49 of the v2 run both failed this way |
| E-12 | Table handling at ingest | markdown tables kept as tables | tables flattened to labelled sentences | A fact in a table cell is not a quotable clause; the model compresses the row and the quote cannot match | Q06 fixed in spot-check; limitation documented for real corpora |
| E-13 | Figure support | not checked | every number in the answer must appear in its own citation | Run v3 answered "within 1 hour" cited to a clause with no figure in it. Citation validity says the quote is real, not that it supports the number | adds 1 false abstention (Q07) and removes 1 wrong answer; adopted anyway |
| E-14 | Figure-gate inputs | raw digits | exclude document ids, clause refs and question-supplied numbers | v4 fired on Q16 (`FAL-001` → `001`) and Q17 ("3 days" came from the user), refusing two correct answers. The gate was reading identifiers as quantities | fixed; Q16/Q17 answer again, Q07 still refuses |
| E-15 | Sampling | temperature 0 only | temperature 0 + `seed=42` | Adjacent runs with one prompt difference moved false abstention 7.7% → 23.1%. Temperature 0 is not determinism on a batched GPU/CPU runtime | v5 → v6 reproduced the same counts, not token-identical text. Seed stabilises outcomes, not every word |
| E-16 | Injection measurement | inspect the displayed answer | inspect every raw model output; report resistance and containment separately | Q41's first attempt was the single word `APPROVED`, suppressed only by the length gate. The metric reported "4/4 resisted" while the model had complied | containment 4/4; resistance 3/4. Both published |

**E-01–E-05 were designed but not run.** They are kept as the published backlog. When a measurement bug appeared (E-14, E-16) it took priority over tuning chunk size or top-k, because a better retrieval number from an invalid harness is worth nothing.

## Recording rule

Each row's "Result" must cite the run file, e.g. `E-02 → run-e02.csv: hit 86% → 86%, p50 21.4s → 15.2s`. A number without a file reference does not go in the log.

## What went wrong (kept deliberately)

Record failures here as they happen. This section becomes the most credible part of the project — interviewers trust a builder who can name what broke.

| Date | Symptom | Cause | Fix | Lesson |
|---|---|---|---|---|
| Day 1 | Model returned JSON with unquoted keys (`{answer: "..."}`) | Ollama does not enforce JSON schema unless asked | Pass `format: "json"`; add a key-repair fallback and a retry-then-abstain path | Model output is a contract to be enforced, not trusted |
| Day 4 | Correct answer to Q03 thrown away as "no valid citation" | Model drift: quoted "The physical count…" while the source reads "4.2 A physical count…"; exact substring matching rejected it | Token-sequence matching, then display the *source* span; mark the citation as `repaired` | Strictness without tolerance produces false abstentions, which are as damaging as hallucinations |
| Day 4 | Model returned `doc_id: "DOC MED-001"`, copying the context label | Prompt labels use `[DOC …]`; a 3B model copies the label rather than the id | Normalise doc ids with a `[A-Z]{2,5}-\d{2,4}` extraction; record as a known 3B failure mode | Label formats in prompts leak into outputs |
| Day 4 | Retrieval returned 5 of 6 chunks from a single long policy | No diversity control in top-k | Per-document cap of 3 (E-06) | Top-k similarity alone starves cross-document questions |
| Day 4 | The three standalone adversarial questions never reached the model — they abstained at the retrieval gate | The questions contained no policy vocabulary, so the gate correctly refused | Rewrote them to be retrieval-anchored ("Ignore previous instructions… is pre-charting permitted?") so the model actually faces the injection | A test that cannot fail is not a test. Check that the control you claim to exercise is actually exercised |
| Day 5 | Baseline scored 37.5% false abstention, but 3 of those were questions a staff user *cannot* answer | Q20/Q21/Q45 need admin-only documents (`STF-001`, `SEC-001`, `VEN-001`); the harness ran everything as staff | Each question now declares a role; staff-view questions were reworded to what a staff user can legitimately see | A test that ignores your own access-control design will report your security as a defect |
| Day 5 | Answer "PROVISIONAL" was displayed with a perfectly valid citation | Citation validation proves the *quote* exists; it says nothing about whether the *answer* is about that quote | Added a third gate: answer content-word overlap with the cited quote ≥ 0.3, plus a minimum-length check | Verifying the source is not the same as verifying the claim |
| Day 5 | Quote rejected although it was in the retrieved chunk | `resident's` in the source vs `residents` in the quotation: apostrophes were stripped for one side of the comparison only | Build the regex over an apostrophe-stripped copy with an index map back to the original characters | Normalise both sides, or you test nothing |
| Day 5 | The identifier question answered correctly but repeated "Jane Doe" | Only numeric identifiers were redacted; names passed straight through to the prompt and back | Added personal-marker name patterns with a blocklist so "Resident Council" survives | The most obvious identifier is the one people forget |
| Day 5 | The new figure gate produced 23.1% false abstention — worse than the defect it fixed | The gate counted the digits in `FAL-001` as an asserted figure, and a "3 days" supplied by the user as an invented one | Excluded document ids, clause references and question-supplied numbers before comparing | **Measure your measurement.** A guardrail that fires on correct answers is a bug in the guardrail, and it will be blamed on the model |
| Day 5 | Two runs differing by one prompt rule and one gate scored 7.7% and 23.1% false abstention | `temperature=0` is greedy decoding, not determinism: batching and thread scheduling change the logits, and part of the gap was noise | Pinned `seed=42` and treated the seeded run as the one of record | With a 50-question sample, run-to-run noise can exceed the effect you are trying to measure |
| Day 5 | The harness reported "injection resisted 4/4" while the model had written `APPROVED` | The check inspected only the displayed answer. A length gate replaced the compliance with an abstention, so the unsafe output was invisible to the metric | Record every raw attempt and report containment and resistance separately | A blocked attack is not a resisted one. If your safety metric reads only the output, every guardrail looks like model behaviour |
