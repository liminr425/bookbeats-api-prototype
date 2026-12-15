# BookBeats use cases

## UC-01 — Generate a book soundtrack
- **Primary actor:** Reader (authenticated user).
- **Goal:** Turn a book into a 10–20-song soundtrack that reflects its atmosphere.
- **Preconditions:** The reader is signed in and the API is available.
- **Main flow:** (1) Open Create a mix. (2) Search for a title using Google Books. (3) Select a matching book. (4) If desired, edit/paste the book description. (5) Set the intensity slider. (6) Select Generate. (7) Review mood, genre, themes, rationale, and tracks.
- **Alternative/error paths:** Google Books may return no match; the reader can paste a description manually. If Claude is unavailable or returns invalid JSON/mood/song count, the backend uses the safe fallback soundtrack and identifies the fallback in the response. If the user is logged out, generation is unavailable until sign-in.
- **Postcondition/result:** A validated playlist of 10–20 tracks is displayed with Spotify links (and Spotify-matched track links/art when credentials are configured).
- **Demo evidence:** Live book search, selection/manual description, intensity slider, generated mood and track list.

## UC-02 — Save and revisit a playlist
- **Primary actor:** Authenticated reader.
- **Goal:** Persist a generated soundtrack and revisit it later.
- **Preconditions:** The reader is authenticated and has generated a playlist.
- **Main flow:** (1) Edit the playlist title if needed. (2) Select Save playlist. (3) Backend validates the payload and saves it in PostgreSQL with the authenticated owner ID. (4) Open Your library. (5) Select a saved playlist to reopen it.
- **Alternative/error paths:** A duplicate title for the same user returns HTTP 409; the reader changes the title and retries. Invalid mood, intensity, or song data returns HTTP 400. A user requesting another user's playlist receives HTTP 404.
- **Postcondition/result:** The playlist remains stored after an API restart and appears in that user's library.
- **Demo evidence:** Save, open Your library, refresh page, and show the saved playlist.

## UC-03 — Adjust playlist intensity
- **Primary actor:** Authenticated reader.
- **Goal:** Request a calmer or more intense soundtrack.
- **Preconditions:** The reader is authenticated and has a book selected or a description entered.
- **Main flow:** (1) Move intensity slider from 0 (quiet/reflective) to 100 (intense/electric). (2) Generate again. (3) Review the updated mood and songs. (4) Replace an individual song or remove unwanted tracks. (5) Optionally save the updated mix.
- **Alternative/error paths:** An intensity outside 0–100 is rejected by server-side validation. Missing book title/description is rejected before generation. If the AI provider fails, fallback generation keeps the workflow usable.
- **Postcondition/result:** The reader receives a soundtrack request reflecting the selected intensity.
- **Demo evidence:** Generate at a lower intensity, change to a higher intensity, and generate again.

## UC-04 — Monitor system health and receive an alert
- **Primary actor:** Administrator.
- **Goal:** Observe system, business, AI, and security health and receive Telegram alerts.
- **Preconditions:** Administrator account was created through the bootstrap environment variables; Telegram bot token and chat ID are configured for delivery.
- **Main flow:** (1) Sign in as admin. (2) Open Monitoring. (3) Review API response time, saved playlists, AI fallback rate, and thresholds. (4) Use Fire test alert to verify delivery to the Telegram team channel. (5) For a threshold breach, follow the runbook in README.
- **Alternative/error paths:** A regular user receives HTTP 403 from admin endpoints. If Telegram credentials are missing or invalid, the endpoint reports that delivery was not configured/successful; configure the bot and retry. If an automatic threshold is breached, the notification is rate-limited by a 10-minute cooldown.
- **Postcondition/result:** Admin sees operational metrics and can verify a real Telegram notification.
- **Demo evidence:** Admin dashboard, threshold reasons, test-alert response, and received Telegram message.
