# LexiBridge — System Architecture

## 1. Overview

**LexiBridge** is a bilingual (English `en` and Kiswahili `sw`) reading and learning support platform designed for learners who experience reading difficulties, including dyslexia.

> **Educational Boundary**: LexiBridge is an educational support tool. It **never** diagnoses dyslexia or replaces qualified specialists, clinicians, or educators.

The system follows a **modular monolithic architecture** with a strict separation between the presentation layer (Next.js) and the domain/data layer (Django REST Framework + PostgreSQL). Microservices are intentionally avoided at this stage to keep development, debugging, and deployment simple and resource-efficient.

---

## 2. High-Level Communication Architecture

```text
+--------------------+       HTTPS / REST JSON        +---------------------------+       SQL        +------------------+
|  Next.js Frontend  | -----------------------------> |  Django REST Framework    | -------------->  |   PostgreSQL     |
|  (App Router, TS)  | <----------------------------- |  (/api/v1/*)              | <--------------  |   Database       |
+--------------------+   HttpOnly Cookies + CSRF      +---------------------------+                  +------------------+
                                                               |         |
                                                               |         | Server-side only
                                                               v         v
                                                      +-------------+  +----------------+
                                                      | Speech      |  | AI Provider    |
                                                      | Providers   |  | Abstraction    |
                                                      | (TTS / STT) |  | (Ollama / API) |
                                                      +-------------+  +----------------+
```

### Core Rules
1. **Single Source of Truth**: Django is the sole source of truth for business logic, validation, permissions, and persisted data.
2. **No Duplicated Logic in Next.js**: Next.js API routes must not reimplement backend business rules or talk directly to PostgreSQL.
3. **Server-Side AI & Speech**: All AI, TTS, and STT integrations run server-side behind Django endpoints. Secret keys and model credentials are never exposed to the browser.
4. **Versioned REST API**: All endpoints live under `/api/v1/`.

---

## 3. Responsibilities

### Frontend (`frontend/` — Next.js App Router)
- Accessible, responsive UI for phones, tablets, and desktops.
- Client-side form validation with **Zod** (mirrored by authoritative backend validation in DRF).
- Centralised **Axios** client (`withCredentials: true`) with request/response interceptors, timeouts, and typed responses.
- Internationalisation (`en` and `sw` UI strings, extensible to more locales).
- Reading workspace UX: adjustable font size, line spacing, reading speed, colour themes/contrast, and word/segment highlighting synchronized with TTS playback.
- Audio recording capture (with explicit user action & permission) and playback controls.
- Handling loading, empty, error, and success states consistently across all views.

### Backend (`backend/` — Django & DRF)
- Custom `User` model (`users.User`) with role-based access control (`learner`, `guardian`, `educator`, `admin`).
- Authentication via **Simple JWT** stored in **HttpOnly cookies** paired with Django CSRF protection.
- Educational Content Management System (`learning` app) separating curated content from application logic.
- Reading session tracking and preference persistence (`reading` app).
- Interactive phonics, syllable, vocabulary, and comprehension exercises with server-side answer validation (`exercises` app).
- Independent, provider-abstracted Speech (`speech` app) and AI Learning Assistant (`ai` / `learning` assistant) services.
- Server-side progress aggregation (`progress` app) so analytics are never computed inconsistently across frontend components.
- OpenAPI 3 schema and Swagger/ReDoc documentation via `drf-spectacular`.

---

## 4. Modular Django Applications (`backend/apps/`)

| App | Responsibility |
| :--- | :--- |
| `common` | Shared base models (`TimeStampedModel`), custom exception handler, pagination classes, health check endpoint, shared permissions. |
| `users` | Custom `User` model, `UserPreferences`, authentication endpoints (register, login, logout, refresh, password reset/change). |
| `learners` | `LearnerProfile`, `GuardianLearnerRelationship`, `EducatorLearnerRelationship`, guardian consent tracking, scoped access rules. |
| `learning` | `LearningCategory`, `LearningModule`, `Lesson`, `LessonSection`, `LearningMaterial`, `VocabularyItem` (bilingual, extensible). |
| `reading` | `ReadingSession`, `ReadingProgress`, `ReadingPreferences`, `ReadingHistory`. |
| `exercises` | `Exercise`, `ExerciseQuestion`, `ExerciseOption`, `ExerciseAttempt`, `ExerciseResponse`, `ExerciseResult`, server-side scoring. |
| `speech` | Provider-abstracted TTS (`synthesize`, `voices`) and STT (`transcribe`) services, audio upload validation, temp file cleanup. |
| `ai` | Provider-abstracted AI learning assistant (`chat`, `explain`, `simplify`, `generate-exercise`), safety guardrails, `AIConversation`, `AIMessage`, `AIUsageRecord`. |
| `progress` | Aggregated learner analytics (`overview`, `reading`, `exercises`, `lessons`, `history`) with guardian/educator authorization checks. |

---

## 5. Folder Structures

### Repository Root
```text
lexibridge/
├── frontend/
├── backend/
├── docs/
├── .gitignore
└── README.md
```

### Backend (`backend/`)
```text
backend/
├── config/
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── development.py
│   │   └── production.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── apps/
│   ├── common/
│   ├── users/
│   ├── learners/
│   ├── learning/
│   ├── reading/
│   ├── exercises/
│   ├── speech/
│   ├── ai/
│   └── progress/
├── requirements/
│   ├── base.txt
│   ├── development.txt
│   └── production.txt
├── manage.py
├── .env.example
└── requirements.txt
```

### Frontend (`frontend/`)
```text
frontend/
├── public/
├── src/
│   ├── app/
│   ├── components/
│   │   ├── ui/
│   │   ├── shared/
│   │   └── layout/
│   ├── features/
│   ├── lib/
│   │   ├── api/
│   │   ├── utils/
│   │   └── validations/
│   ├── hooks/
│   ├── contexts/
│   ├── i18n/
│   │   ├── locales/
│   │   │   ├── en.json
│   │   │   └── sw.json
│   │   └── index.ts
│   └── types/
├── .env.example
└── package.json
```

---

## 6. Internationalisation (`en` & `sw`) Strategy

1. **UI Translation**: All frontend interface strings live in structured locale dictionaries (`src/i18n/locales/en.json`, `sw.json`) accessed via an i18n context/hook, allowing new languages to be added by registering a new locale file without duplicating pages.
2. **Educational Content Separation**: Lessons, vocabulary, and exercises are stored with explicit `language` codes (`en`, `sw`, extensible `Language` choices/table) and optional `translation_group_id` links rather than automatic machine translation. Content is authored and reviewed per language to preserve pedagogical and linguistic accuracy (including Kenyan Kiswahili vs. other variants).
3. **Speech & AI Language Awareness**: TTS voices and STT language hints explicitly validate language support; if a verified Kiswahili voice is unavailable, the system reports this transparently instead of falling back to an English voice.

---

## 7. Authentication & API Communication Strategy

- **JWT in HttpOnly Cookies**: Access tokens (short-lived, e.g. 15 min) and refresh tokens (e.g. 7 days, rotated and blacklisted on logout/refresh) are set as `HttpOnly`, `SameSite=Lax` (or `Strict`/`None; Secure` in cross-site prod) cookies by Django.
- **CSRF Protection**: State-changing requests (`POST`, `PUT`, `PATCH`, `DELETE`) require Django's CSRF token (`X-CSRFToken` header read from `csrftoken` cookie by Axios).
- **Pagination & Errors**: Consistent DRF pagination (`count`, `next`, `previous`, `results`) and a centralised exception handler returning structured `{ "error": { "code", "message", "details" } }` payloads.

---

## 8. Resource & Free-First Constraints

- Open-source tools and locally runnable models are prioritised (e.g., `faster-whisper` tiny/base on CPU, Piper TTS or browser Web Speech API fallback for English, Ollama or free-tier APIs behind the AI abstraction).
- Speech and AI models are loaded lazily/independently on demand rather than all at once, keeping memory usage low in constrained development environments.
