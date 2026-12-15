# BookBeats Alert Runbook

## Alert channels
- Telegram group via bot (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` in `.env`)
- Admin System page: `GET /api/v1/admin/metrics`

## Metrics that trigger alerts
| Metric | Threshold | Meaning | First response |
|---|---|---|---|
| API average response time | > 1000 ms | Backend slow or database overloaded | Check backend logs, restart API container |
| Server errors (5 min) | > 5 | Unhandled exceptions or dependency down | Read stack trace, roll back last commit |
| Playlists saved (24 h) | < 1 | Business drop or broken save endpoint | Test `POST /playlists` as admin |
| AI average response | > 8000 ms | LLM provider slow | Check provider status; fallback is active |
| AI fallback rate | > 25% | LLM unavailable or key invalid | Verify `ANTHROPIC_API_KEY`, model name |
| Failed logins (5 min) | > 10 | Possible brute force | Check IP logs, consider rate limiting |

## Steps when an alert fires
1. Open the System page as admin (`admin@bookbeats.dev`).
2. Identify which threshold fired and read the `reason` text.
3. Check the Uvicorn / Docker logs for the same timeframe.
4. If the issue is AI-related, confirm the fallback playlist is being used.
5. Record what happened and the fix in the team chat.
6. If the alert is a false positive, note the threshold adjustment needed.

## Testing the alert
- Admin only: `POST /api/v1/admin/test-alert`
- Or click **Send test alert to Telegram** on the System page.
- Expected: a Telegram message appears in the configured group.