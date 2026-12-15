# AI Usage Disclosure

BookBeats uses Google Gemini as an external service for generating song recommendations based on selected books and user preferences.

### AI in the Application

The Gemini API is used to generate soundtrack suggestions based on:

- Book title and author.
- Selected mood.
- Selected intensity.

The backend checks the generated response before saving the recommendations as part of a playlist.

### AI-Assisted Development

ChatGPT and Claude were used as development assistance tools during the project.

They were used for:
- Understanding programming concepts and software design decisions.
- Troubleshooting errors and debugging code.
- Discussing API and database implementation.
- Reviewing test cases.

The team reviewed and tested the code and made the final implementation decisions.

### External Services

- **Google Gemini API:** Generates song recommendations.
- **Google Books API:** Retrieves book information. This is an external book data service, not an AI generation feature.

### Verification

The team tested the application through automated backend tests and separate recommendation evaluations.
