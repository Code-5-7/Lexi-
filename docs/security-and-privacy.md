# LexiBridge — Security and Privacy Requirements

Because LexiBridge may be used by children and learners with reading difficulties, privacy, data minimisation, and safety are core architectural requirements.

---

## 1. Child Data Privacy & Data Minimisation

1. **Minimal Personal Information**:
   - Learners may register or be provisioned by a parent/guardian using a `username` without requiring an independent email address.
   - Store `birth_year` only if needed for age-appropriate content filtering; avoid collecting exact dates of birth, home addresses, phone numbers, or school IDs.
2. **Guardian Consent**:
   - `LearnerProfile` records `guardian_consent_given` and `guardian_consent_at` where legally and operationally required.
3. **Strict Access Scoping (No IDOR)**:
   - Learners can access only their own reading sessions, exercise results, AI conversations, and preferences.
   - Guardians can access only learners linked via `GuardianLearnerRelationship`.
   - Educators can access only learners linked via an active `EducatorLearnerRelationship`.
   - Unrelated users receive `403 Forbidden` or `404 Not Found`.
4. **Non-Diagnostic Policy**:
   - LexiBridge must **never** label a learner as dyslexic or present exercise/reading scores as a clinical diagnosis.

---

## 2. Authentication & Session Security

- **HttpOnly JWT Cookies**: Access and refresh tokens are stored in `HttpOnly` cookies (`SameSite=Lax` in dev, `Secure` + `HttpOnly` in production), preventing JavaScript/XSS access to long-lived refresh tokens.
- **Refresh Token Rotation & Blacklisting**: Refreshing issues a new refresh token and blacklists the previous one; logout blacklists the active refresh token and clears cookies.
- **CSRF Protection**: State-changing endpoints enforce Django's CSRF token verification via `X-CSRFToken`.
- **Password Policy**: Django's built-in password validators (`UserAttributeSimilarityValidator`, `MinimumLengthValidator`, `CommonPasswordValidator`, `NumericPasswordValidator`) and Argon2/PBKDF2 hashing.

---

## 3. API, Input & File Upload Security

- **Backend Validation**: Every request payload is validated by DRF serializers regardless of frontend Zod validation.
- **CORS**: Restricted to explicit `CORS_ALLOWED_ORIGINS` (no wildcard `*` with credentials).
- **Audio Upload Hardening (Phase 7)**:
  - Enforce maximum file size (e.g., 10 MB) and duration limits.
  - Validate MIME type and file header/extension (e.g., `audio/wav`, `audio/webm`, `audio/ogg`, `audio/mpeg`).
  - Store temporary audio in isolated non-public storage and delete immediately after transcription (or via short-TTL cleanup).
  - Never record microphone audio without explicit user interaction and browser permission.
- **Rate Limiting**: Apply DRF throttling on authentication, speech, and AI endpoints to prevent abuse and resource exhaustion.

---

## 4. AI Safety & Secret Management

- **Server-Side Keys Only**: All AI and speech provider credentials live in backend environment variables (`.env`), never in `NEXT_PUBLIC_*` variables or frontend bundles.
- **AI Guardrails (Phase 8)**:
  - System prompts prohibit clinical diagnosis, adult/inappropriate content, and requesting personal information.
  - Lesson explanations are grounded in retrieved lesson text rather than fabricated facts.
  - AI usage is logged in `AIUsageRecord` without storing unnecessary PII.
- **No Sensitive Logging**: Never log passwords, JWTs, CSRF tokens, or raw learner audio in application logs.
