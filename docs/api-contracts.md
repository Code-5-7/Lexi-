# LexiBridge — API Contracts (`/api/v1/`)

All endpoints are served under `/api/v1/`, accept and return `application/json` (except multipart audio upload / audio binary responses in `/speech/`), and are documented via `drf-spectacular` (`/api/v1/schema/`, `/api/v1/docs/`).

---

## 1. Conventions

### Pagination
List endpoints return standard DRF paginated envelopes:
```json
{
  "count": 25,
  "next": "http://localhost:8000/api/v1/learning/lessons/?page=2",
  "previous": null,
  "results": []
}
```

### Error Envelope
All 4xx/5xx responses use a consistent structure from `apps.common.exceptions`:
```json
{
  "error": {
    "code": "validation_error",
    "message": "Invalid input data.",
    "details": {
      "field": ["Error description."]
    }
  }
}
```

### Authentication & CSRF
- **Cookies**: `access_token` and `refresh_token` are set as `HttpOnly` cookies.
- **CSRF**: All mutating requests (`POST`, `PUT`, `PATCH`, `DELETE`) require `X-CSRFToken`.

---

## 2. Endpoint Inventory by Phase

### System (Phase 1)
- `GET /api/v1/health/` → `{ "status": "healthy", "service": "LexiBridge API", "version": "1.0.0" }`

### Authentication & Users (Phase 2)
- `POST /api/v1/auth/register/` — Register user (with optional guardian-created learner flow)
- `POST /api/v1/auth/login/` — Authenticate and set HttpOnly JWT cookies
- `POST /api/v1/auth/logout/` — Blacklist refresh token and clear cookies
- `POST /api/v1/auth/refresh/` — Rotate refresh cookie and issue new access cookie
- `POST /api/v1/auth/password/change/` — Change authenticated user password
- `POST /api/v1/auth/password/reset/` — Request password reset
- `GET /api/v1/users/me/` — Current user profile + preferences
- `PATCH /api/v1/users/me/` — Update current user profile + preferences

### Learning Content (Phase 4)
- `GET /api/v1/learning/categories/` — Filterable by `language`
- `GET /api/v1/learning/modules/` — Filterable by `language`, `category`, `difficulty`
- `GET /api/v1/learning/lessons/` — Filterable by `language`, `category`, `difficulty`, `target_level`, `search`
- `GET /api/v1/learning/lessons/{id}/` — Lesson detail with ordered `sections`, `materials`, `vocabulary`
- `GET /api/v1/learning/vocabulary/` — Filterable by `language`, `lesson`, `search`

### Reading Assistance (Phase 5)
- `GET /api/v1/reading/preferences/` — Retrieve learner's reading preferences
- `PATCH /api/v1/reading/preferences/` — Update font size, line spacing, speed, highlight colour
- `POST /api/v1/reading/sessions/` — Start reading session
- `PATCH /api/v1/reading/sessions/{id}/` — Update duration / mark completed
- `GET /api/v1/reading/progress/` — List reading progress per lesson
- `PUT /api/v1/reading/progress/{lesson_id}/` — Update reading checkpoint

### Interactive Exercises (Phase 6)
- `GET /api/v1/exercises/` — Filterable by `language`, `category`, `exercise_type`, `difficulty`
- `GET /api/v1/exercises/{id}/` — Exercise detail with questions and options (omits `correct_answer`)
- `POST /api/v1/exercises/{id}/attempts/` — Start a new attempt
- `POST /api/v1/exercises/attempts/{id}/submit/` — Submit answers, validate server-side, return encouraging feedback & `ExerciseResult`
- `GET /api/v1/exercises/results/` — Learner's exercise result history

### Speech Services (Phase 7)
- `GET /api/v1/speech/voices/` — List available TTS voices with verified language support (`en`, `sw`)
- `POST /api/v1/speech/synthesize/` — Convert text to speech audio or return explicit unsupported-voice error
- `POST /api/v1/speech/transcribe/` — Multipart audio upload (validated size & format) → transcription text

### AI Learning Assistant (Phase 8)
- `POST /api/v1/ai/chat/` — Conversational learning support grounded in optional `lesson_id`
- `POST /api/v1/ai/explain/` — Explain a difficult word or phrase in `en` or `sw`
- `POST /api/v1/ai/simplify/` — Simplify a reading passage
- `POST /api/v1/ai/generate-exercise/` — Generate practice questions grounded in lesson content
- `GET /api/v1/ai/conversations/` — List learner's AI conversation history

### Progress & Analytics (Phase 9)
All endpoints accept optional `learner_id` (enforced via guardian/educator authorization) and date range filters (`start_date`, `end_date`, `language`).
- `GET /api/v1/progress/overview/` — Summary KPIs (lessons, sessions, exercises, time spent)
- `GET /api/v1/progress/reading/` — Reading sessions & completion trends
- `GET /api/v1/progress/exercises/` — Performance by exercise category & language
- `GET /api/v1/progress/lessons/` — Lesson completion breakdown
- `GET /api/v1/progress/history/` — Chronological learning activity feed
