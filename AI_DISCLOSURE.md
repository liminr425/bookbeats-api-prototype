# BookBeats — AI-use disclosure

**Course:** CSCI 3509 — Intro to Software Engineering  
**Team:** DoubleL  
**Project:** BookBeats

| AI tool | Where it was used | How the output was checked |
|---|---|---|
| ChatGPT (OpenAI) | Assisted with architecture planning, backend/frontend code scaffolding, API integration patterns, tests, README, use cases, demo plan, and rubric checklist. | Team members must review the generated code, run the automated test suite, inspect the API behavior, test the frontend manually, and verify each demo claim. Record any additional edits made by the team. |
| Claude API (Anthropic) — in-app feature, only when configured | Analyzes the book description and generates mood, genre, themes, rationale, and song recommendations. | Backend parses JSON, checks the mood against the allowed list, requires 10–20 songs, bounds text fields, and uses a safe fallback if the provider fails or returns invalid output. The team should run the 20-book evaluation and report actual accuracy, fallback rate, and latency. |
| Other AI tools (if any) | **Add every additional tool actually used and describe the exact files/tasks.** | **Describe the review/test applied to its output.** |

## Evaluation evidence

Complete this section after running the evaluation script:

- Test-set size: ______ books
- Exact-match mood accuracy: ______ / ______ = ______%
- Valid playlist rate (10–20 songs): ______%
- Fallback rate: ______%
- Median generation latency: ______ ms
- 95th-percentile generation latency: ______ ms
- Evaluation date and environment: ____________________

**Important:** Do not claim Claude was used to generate live playlists unless the API key was configured and the provider call succeeded in the demonstrated run. Do not claim accuracy or performance results until the evaluation has actually been run. Update this disclosure to match the tools the team actually used.
