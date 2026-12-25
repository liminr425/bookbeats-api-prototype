# BookBeats

BookBeats is a web application that connects books and music. Users can search for books, choose a mood and intensity, and create playlists inspired by their reading experience.

The project focuses on building a complete web application with a frontend, REST API, relational database, external API integrations, authentication, monitoring, and automated tests.

## Features

- Search for books using the Google Books API.
- Generate book-inspired song recommendations using Google Gemini.
- Choose a mood and intensity for each playlist.
- Create, view, update, and delete playlists.
- Register and log in to a personal account.
- Keep playlists private to their owners.
- Store books, playlists, and songs in a relational database.
- Access Spotify links for recommended songs.
- Monitor backend performance using Prometheus metrics.
- Receive Telegram notifications when the configured server-error threshold is exceeded.

## Technologies

| Area | Technology |
|---|---|
| Frontend | React |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentication | JWT |
| Book Search | Google Books API |
| Song Recommendations | Google Gemini |
| Music Links | Spotify |
| Containerization | Docker Compose |
| Testing | Pytest |
| Monitoring | Prometheus |
| Notifications | Telegram |

## System Design

BookBeats follows a client-server architecture.

- **Frontend:** Provides the interface for searching books, generating recommendations, and managing playlists.
- **Backend:** Handles API requests, authentication, book search, recommendation generation, and playlist operations.
- **Database:** Stores user accounts, books, playlists, and songs.
- **External services:** Google Books provides book information, while Google Gemini generates song recommendations.
- **Monitoring:** Prometheus collects backend metrics, and Telegram is used for configured alert notifications.

The backend is organized into separate components so that authentication, book search, recommendation generation, playlist management, and monitoring can be maintained independently.

## Database Structure

The application uses five main tables:

| Table | Purpose |
|---|---|
| `users` | Stores user accounts and roles. |
| `books` | Stores book titles and authors. |
| `playlists` | Stores playlist details and ownership. |
| `songs` | Stores song titles and artists. |
| `playlist_songs` | Connects songs to playlists and stores their order and explanations. |

### Main Relationships

- **Users and Playlists:** One user can own multiple playlists.
- **Books and Playlists:** One book can be associated with multiple playlists.
- **Playlists and Songs:** A playlist can contain multiple songs, and a song can appear in multiple playlists. This many-to-many relationship is implemented through the `playlist_songs` table.

## Getting Started

### Prerequisites

Install the following before running the project:

- Python 3.11 or a compatible version supported by the project dependencies.
- Docker Desktop.
- Git.
- Node.js and npm (for the React frontend).

### 1. Clone the repository

**Windows and macOS:**

```bash
git clone https://github.com/liminr425/bookbeats-api-prototype.git
cd bookbeats-api-prototype
```

### 2. Create a Python virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install backend dependencies

After activating the virtual environment:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a file named `.env` in the project root, using `.env.example` as a template if available.

Configure the required environment variables with your own credentials:

```env
POSTGRES_PASSWORD=your_database_password

DATABASE_URL=postgresql+psycopg://leyla_liaman:your_database_password@localhost:5432/bookbeats

JWT_SECRET_KEY=your_long_random_secret_key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_supported_gemini_model

GOOGLE_BOOKS_API_KEY=your_google_books_api_key

BOOKBEATS_TEST_DATABASE_URL=your_test_database_url
ALEMBIC_DATABASE_URL=your_migration_database_url
```

Use the actual database credentials and connection strings configured for your environment. The Gemini model name must match a model supported by your API configuration.

**Important:**
- Do not commit `.env` to Git.
- Never share API keys or database passwords.
- The test database should be separate from the main database.
- Keep `.env.example` free of real credentials.

### 5. Start PostgreSQL

Make sure Docker Desktop is running.

From the project root:

```bash
docker compose up -d db
```

Check the database container:

```bash
docker compose ps
```

### 6. Apply database migrations

With the virtual environment activated:

```bash
alembic upgrade head
```

To check the current migration:

```bash
alembic current
```

### 7. Start the backend

From the project root:

```bash
uvicorn app.main:app --reload --app-dir backend
```

The API will be available at:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

### 8. Start the frontend

Open a second terminal and navigate to the frontend directory:

```bash
cd frontend
npm install
npm run dev
```

Use the frontend URL printed in the terminal to open the application.

## Running Tests

Activate the Python virtual environment first.

Run the backend test suite from the project root:

```bash
python -m pytest backend/tests -v
```

The tests cover areas including:

- Registration and login.
- Authentication and authorization.
- Playlist creation, retrieval, updating, and deletion.
- Playlist ownership.
- Request validation and error handling.
- Database operations.
- Recommendation response validation.
- External service failures.

## AI Evaluation

The project includes an evaluation script for testing generated recommendations against different book and mood scenarios.

Run it from the project root:

```bash
python backend/evaluation/run_evaluation.py
```

The evaluation uses the external Gemini service, so results may vary depending on service availability.

## Monitoring and Alerting

BookBeats exposes backend metrics through the Prometheus metrics endpoint:

http://127.0.0.1:8000/metrics

The monitoring implementation collects:

- HTTP request counts.
- HTTP request durations.
- Server-error counts.

Prometheus can scrape these metrics to monitor backend activity.

A Telegram alert is configured to trigger when more than five HTTP server errors occur within a five-minute window. A cooldown period helps prevent repeated notifications for the same ongoing error condition.

Telegram notifications require the corresponding bot token and chat ID to be configured in the environment.

## API Documentation

Once the backend is running, visit:

http://127.0.0.1:8000/docs

The Swagger UI allows developers to inspect and test the API endpoints.

## Project Documentation

Additional documentation is available in the `docs/` directory:

- `USE_CASES.md` – Describes the main actors, goals, system flows, alternative flows, and outcomes of the application.
