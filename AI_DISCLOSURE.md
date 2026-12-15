# AI Use Disclosure

We used AI tools as described below. All output was reviewed, tested and adapted by the team.

## Tools used
1. ChatGPT — initial planning and documentation drafts.
2. Claude / AI coding assistant — generated the React frontend baseline (Space.jsx 3D scene, App.jsx screens, api.js helper, style.css theme). Liaman reviewed every file, ran `npm run build`, tested register/login/search/generate against the local FastAPI backend, fixed errors (empty files, .gitignore, Python dependency versions, Google Books 429) and committed files one by one.

## What was NOT AI-generated
- The backend code (Leyla's part).
- The REST API conspectus assignment (forbidden by assignment rules).
- All commits were made by the team's own GitHub accounts.

## Verification
- `npm run build` passed (30 modules, 1.41s).
- Local test against FastAPI backend: register 201, /auth/me 200, /books 200, /generate 200.
- Manual browser test of Create, Library and System screens.