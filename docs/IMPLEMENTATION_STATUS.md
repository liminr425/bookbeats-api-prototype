# Implementation and verification status

## Verified in the build workspace

- `pytest -q`: **7 tests passed**.
- `python -m compileall -q app tests evaluation`: passed.
- Frontend JSX/JavaScript syntax transpilation check: passed.
- Live Uvicorn smoke test using SQLite: health check, user registration, signed-token authentication, AI fallback generation (15 songs), playlist creation, playlist listing, admin login, and admin metrics all passed.
- Git working tree clean after the implementation commits.

## Not verified in this workspace

- Docker Compose / PostgreSQL runtime: Docker is not installed in the build workspace. The Compose configuration is included, but the team must run it on a machine with Docker and confirm the PostgreSQL health check and persistence.
- Vite production build: npm dependencies could not be downloaded because the package registry was unreachable. The JSX syntax was checked, but the team must run `npm install` and `npm run build` where npm registry access is available.
- Live Claude, Google Books, Spotify, and Telegram calls: no external service credentials were supplied. The live generation smoke test correctly used the built-in fallback. The team must configure the optional keys and verify provider success / notification delivery before claiming those live integrations were demonstrated.
- AI evaluation: the 20-book test set and runner are included, but measured accuracy, fallback rate, and latency have not been generated. Run `python evaluation/evaluate_ai.py --email ... --password ...` against a running server and use the actual `results.json` values in the presentation and disclosure.

## Required before submission

1. Copy `.env.example` to `.env`; set strong secrets and real integration credentials.
2. Run `docker compose up --build`; verify PostgreSQL and frontend.
3. Run `pytest -q` and `cd frontend && npm install && npm run build`.
4. Verify a real Claude response, Spotify track matching, and a Telegram notification received in the team channel.
5. Run the 20-book evaluation and complete `AI_DISCLOSURE.md` with actual numbers and tools.
6. Rehearse the `docs/DEMO_SCRIPT.md` and finish within 10 minutes with every member speaking.
