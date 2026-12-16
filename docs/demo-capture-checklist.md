# Capture checklist — faceless 3-minute demo

**You do not need this if you are posting the carousel.** `docs/video/carousel.pdf` is the
record-free launch option: six slides, no camera, no microphone, no editing. Use this page only
when you are ready to record the walkthrough later.

Companion to [`demo-script.md`](demo-script.md) and [`demo-rehearsal.md`](demo-rehearsal.md).
The caption file `docs/video/captions.srt` is the **authority on timing**: record generously,
then trim each clip to the caption cue. Do not try to hit 34 seconds live.

Assets already built:

- `docs/video/title-card.png` — 1920x1080, opens the video
- `docs/video/end-card.png` — 1920x1080, closes it with the evidence
- `docs/video/captions.srt` — 24 cues, 2:45 total, import straight into Clipchamp

---

## 1. Five minutes before recording

```powershell
cd C:\Users\aruns\policy-rag
.\.venv\Scripts\Activate.ps1
python -m src.answer "How often is consent reviewed?"   # warm-up, discard
streamlit run app/streamlit_app.py
```

- [ ] Warm-up done. First call is ~60 s; after that 25–50 s. **Skip this and clip 3 becomes a 90-second spinner.**
- [ ] Taskbar auto-hidden, notifications off (Focus Assist), desktop icons gone.
- [ ] Browser: bookmarks bar hidden, one window, only app + repo tabs, no personal tabs.
- [ ] Recorder set to 1920x1080, 30 fps. Record the browser window only, not the whole screen.
- [ ] Cursor size normal. No pointer trails.
- [ ] Confirm no real name or patient detail is visible anywhere.

## 2. The clips

Record each as a separate file named `c1.mp4` … `c6.mp4`. If one is bad, re-shoot 15 seconds.

| Clip | Final in/out | What you do | Notes |
|---|---|---|---|
| **c1** | 0:00–0:08.5 | Nothing — the title card is a still | Import `title-card.png`, set 8.5 s |
| **c2** | 0:08.5–0:20 | Sidebar only. Move the mouse slowly over "Corpus: 26 docs / 241 chunks" | Do not scroll. One deliberate movement |
| **c3** | 0:20–1:05 | Type the medication question, press Ask, wait, then click the `MED-001` citation open | **Cut the wait**: see below |
| **c4** | 1:05–1:25 | Click the payroll example button, let the refusal appear | Plays at real speed — 9 s is the point |
| **c5** | 1:25–1:58 | Open `evals/results/injection-q41.md`, scroll slowly to the `APPROVED` attempt and the table | Scroll one notch at a time |
| **c6** | 1:58–2:36 | Open `evals/results/summary-v6.md`, then the README "Limitations" section | Two cuts, no scrolling marathons |
| **c7** | 2:36–2:45 | Nothing — end card still | Import `end-card.png`, set 9 s |

### The jump cut in c3

Record the full wait. In the editor, split at the moment the spinner appears and again when the
answer renders, delete the middle, and let caption 6 — *"34 seconds later - CPU only, no GPU"* —
cover the seam. That is honest: you state the real duration instead of hiding it.

Do not pre-fill the answer box to fake speed. Anyone who pauses will see the contradiction.

## 3. Cursor discipline

- Move, stop, then click. Never click mid-motion.
- Never circle or underline with the cursor.
- If you hover something by accident, cut it out rather than re-recording.

## 4. Assemble in Clipchamp

1. New video → 16:9 → 1080p.
2. Add `title-card.png` (8.5 s), then `c2`–`c6` in order, then `end-card.png` (9 s).
3. Trim each clip to the in/out times above. The total should read **2:45**.
4. **Captions:** Captions → Import SRT → `docs/video/captions.srt`. Check that cue 6 lands on the jump cut.
5. Style the captions: bottom-centre, white text on 70% black box, 40–44 px. Keep them inside the safe area.
6. Music: YouTube Audio Library track, volume −22 dB. No lyrics under narration.
7. If you record a voiceover: record it last, over the locked cut, one paragraph per cue. Your voice, no face — still faceless.

## 5. Export and upload

- 1080p, 30 fps, H.264 MP4, under 100 MB.
- Watch it once at 1x with sound off. If the story does not survive muted, the captions are wrong.
- Upload **natively to LinkedIn**, not as a YouTube link. Native video keeps people on the platform.
- Title: *A policy assistant that refuses to guess*.
- Repo link goes in the **first comment**, not the post body.
- Then edit `docs/case-study.md` (replace `*(add)*`) and the README status table with the URL.

## 6. If it goes wrong

| Problem | Do this |
|---|---|
| Q1 refuses instead of answering | Keep it. Say "it refused, which is the designed behaviour" — then cut to the CSV. Stronger than a clean take |
| Answer wording differs from rehearsal | Expected. `temperature=0` is not determinism. Continue |
| 60-second wait | Check the warm-up actually ran; the model unloads after ~5 min idle |
| Recording is 3:30 | Cut clip 4's narration to one line, then trim c2 to 8 s. Never cut the limitations |
| Captions drift by a second | Nudge cue 6 only; everything after is anchored to the edit, not to the clock |
