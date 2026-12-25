# BookBeats Use Cases

## UC-01 — Generate a book-inspired soundtrack

**Primary actor:** Authenticated reader.

**Goal:** Generate song recommendations inspired by a selected book.

**Preconditions:**
- The reader is signed in.
- The backend is available.

**Main flow:**
1. The reader opens the playlist-generation page.
2. The reader searches for a book.
3. The application retrieves matching book information from Google Books.
4. The reader selects a book and chooses the available mood and intensity settings.
5. The reader requests a soundtrack.
6. The backend sends the generation request to Google Gemini.
7. The backend validates the generated result and returns the recommendations.
8. The reader reviews the playlist and its song details.

**Alternative flows:**
- If the book cannot be found, the reader can use the book details or description fields supported by the interface.
- If the recommendation provider is unavailable or returns an invalid response, the backend may use its implemented fallback behavior.
- If the reader is not authenticated, the reader must sign in before using protected functionality.

**Result:** The reader receives a generated set of song recommendations with Spotify links where provided by the application.

## UC-02 — Save and revisit a playlist

**Primary actor:** Authenticated reader.

**Goal:** Save a generated playlist and access it later.

**Preconditions:**
- The reader is signed in.
- A playlist has been generated.

**Main flow:**
1. The reader provides or confirms a playlist title.
2. The reader selects the save action.
3. The backend validates the playlist data.
4. The backend saves the playlist and associates it with the authenticated user.
5. The reader opens their saved playlists.
6. The reader selects a playlist to view it again.

**Alternative flows:**
- If the title conflicts with another playlist owned by the same user, the backend returns a conflict response.
- If the request contains invalid data, the backend returns a validation error.
- A user cannot retrieve another user's private playlist.

**Result:** The playlist is stored in the database and can be retrieved by its owner.

## UC-03 — Adjust a playlist

**Primary actor:** Authenticated reader.

**Goal:** Change the mood or intensity of a generated soundtrack.

**Preconditions:**
- The reader is signed in.
- The reader has selected a book or supplied the required book information.

**Main flow:**
1. The reader changes the available mood or intensity setting.
2. The reader requests a new generation.
3. The backend processes the updated input.
4. The reader reviews the resulting recommendations.
5. The reader saves the playlist if desired.

**Alternative flows:**
- Invalid values are rejected by backend validation.
- Missing required book information prevents generation.
- If the recommendation provider fails, the backend's implemented fallback behavior may be used.

**Result:** The reader receives recommendations based on the updated input.

## UC-04 — Monitor backend health and receive a Telegram alert

**Primary actor:** Developer or team member responsible for monitoring.

**Goal:** Observe backend request metrics and receive a notification when the server-error threshold is exceeded.

**Preconditions:**
- The FastAPI backend is running.
- Prometheus is configured to scrape the backend's `/metrics` endpoint.
- Telegram credentials are configured in the root `.env` file.

**Main flow:**
1. The team member opens the Prometheus interface.
2. The team member checks that the BookBeats scrape target is `UP`.
3. The team member queries the request, duration, or server-error metrics.
4. The backend records HTTP 5xx responses.
5. When more than five server errors occur within five minutes, the backend sends a Telegram alert.
6. The team member checks the backend logs and investigates the affected endpoint.

**Alternative flows:**
- If the Prometheus target is down, check that the backend is running and that the scrape target is correct.
- If Telegram delivery fails, check the environment variables, bot permissions, and backend logs.
- Repeated alerts are limited by the configured cooldown.

**Result:** The team can inspect application metrics and receive Telegram notifications about a server-error threshold breach.