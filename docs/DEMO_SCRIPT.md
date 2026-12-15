# 10-minute presentation and demo plan

**Hard stop: 10:00.** Rehearse with a timer. Do not add slides or explanation after the demo begins if time is running short.

| Time | Speaker | Content / on-screen proof |
|---|---|---|
| 0:00–0:45 | Leyla | Problem and solution: readers manually search for reading music; BookBeats turns a book's atmosphere into a playlist. Show title slide and app. |
| 0:45–1:45 | Liaman | Four use cases and architecture: React → FastAPI → PostgreSQL; Claude, Google Books, Spotify and Telegram integrations. Show architecture slide. |
| 1:45–3:15 | Leyla | UC-01 live: sign in, search a known book, select it, show description and adjust intensity. Generate playlist; point out mood, themes and 10–20 tracks. Mention safe fallback accurately if it is active. |
| 3:15–4:30 | Liaman | UC-02/UC-03: save playlist, open library, change intensity and regenerate. Show saved data remains after refresh. |
| 4:30–6:15 | Liaman | Working system: show API docs, PostgreSQL-backed saved playlist, server-side auth/ownership and automated test results. Show database constraints in schema or source. |
| 6:15–7:30 | Leyla | AI feature: explain defined input/output, JSON/mood/song-count validation, server-side API key, safe fallback, and measured evaluation results from `evaluation/results.json` (only if actually run). |
| 7:30–8:45 | Liaman | Monitoring: show system/business/AI metrics and threshold reasons; trigger Telegram test alert and show the received message. Explain response runbook. |
| 8:45–9:30 | Both | Briefly state what each member contributed and what remains. Every member speaks clearly. |
| 9:30–10:00 | Leyla | Closing and questions only if time remains; finish before 10:00. |

## Pre-demo checklist

- [ ] Start Docker Compose and wait for PostgreSQL health check.
- [ ] Open frontend, `/docs`, and admin dashboard in browser tabs.
- [ ] Confirm Google Books works; prepare a manual book description in case external search is unavailable.
- [ ] Confirm `ANTHROPIC_API_KEY` is valid and server logs show provider success; otherwise present fallback honestly.
- [ ] Confirm Spotify credentials if claiming real Spotify track matching.
- [ ] Confirm Telegram bot is in the team channel and can send a message; test before presentation.
- [ ] Register a reader account and bootstrap admin account before the demo; never expose secrets on slides.
- [ ] Run `pytest -q` and save the actual terminal output.
- [ ] Prepare 20-book evaluation results; do not invent accuracy or latency numbers.
- [ ] Each member rehearses their speaking part. No member can remain silent.
- [ ] Keep the presentation and demo under 10 minutes.
