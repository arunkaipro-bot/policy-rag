# M-11 — fresh clone to running app

Measured 14 Dec 2026, Windows 11, Python 3.12, Intel i5-9500 (6c/6t), 32 GB RAM, no GPU.
Source: `git clone https://github.com/arunkaipro-bot/policy-rag` into an empty directory.
Procedure: clone -> venv -> `pip install -r requirements.txt` -> copy `.env.example` to `.env`
-> `python -m src.ingest` -> `streamlit run app/streamlit_app.py --server.headless=true`
-> poll `http://localhost:8520/` until HTTP 200 -> ask one real question through `src.answer`.

| Phase | Seconds |
|---|---|
| clone | 0.6 |
| venv | 8.3 |
| dependencies | 277.3 |
| ingest + embed (26 docs) | 17.6 |
| Streamlit to first HTTP 200 | 2.7 |
| **Total to running app** | **306.5 (5.1 min)** |
| First answer, cold model | 56.9 |

Raw log:

```
clone	0.6s
venv	8.3s
dependencies	277.3s
ingest+embed	17.6s
app-launch	2.7s
first-answer	56.9s
TOTAL_SECONDS	363.5
```

Proof the pipeline was wired end to end, not just the server:

```json
{
  "answer": "Medication administration must be documented within 15 minutes of administration in the electronic medication administration record (eMAR).",
  "citations": [
    {
      "doc_id": "MED-001",
      "section": "5. Documentation standards",
      "quote": "Medication administration must be documented in the electronic medication administration record (eMAR) within 15 minutes of administration",
      "repaired": true,
      "reattributed": false
    }
  ],
  "abstain": false,
  "confidence": "high"
}
```

Caveats, because the headline number is otherwise flattering:

- Ollama and the 1.9 GB `qwen2.5:3b-instruct` model were already installed and pulled. A first-ever
  run adds that download, which is the one step the README cannot time.
- The pip cache was warm. A cold cache spends longer than 277 s on dependencies.
- 4.6 of the 5.1 minutes is dependency installation, not this project's code.
