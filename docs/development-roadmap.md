# LexiBridge — Development Roadmap

This roadmap tracks the incremental, phase-by-phase implementation of LexiBridge. Each phase must pass its acceptance criteria before the next phase begins.

| Phase | Name | Key Deliverables | Status |
| :--- | :--- | :--- | :--- |
| **Phase 0** | Project Planning & Architecture | Architecture, DB schema, API contracts, security & privacy, setup guide | In Progress |
| **Phase 1** | Project Foundation & Environment Setup | Django + DRF + PostgreSQL, Next.js + TS + Tailwind + Axios + Zod, `/api/v1/health/`, Swagger | Pending |
| **Phase 2** | Database, Users & Authentication | Custom `User`, `LearnerProfile`, Guardian/Educator links, HttpOnly JWT + CSRF, Auth UI & protected routes | Pending |
| **Phase 3** | Frontend Design & Core Application Interface | Accessible UI shell, 9 core pages, responsive nav, `en`/`sw` i18n, loading/error/empty states | Pending |
| **Phase 4** | Learning Content Management System | Categories, Modules, Lessons, Sections, Vocabulary, Django Admin, filtered APIs & Learning Library UI | Pending |
| **Phase 5** | Reading Assistance Engine | Reading workspace, typography/spacing/speed settings, `ReadingSession` & `ReadingProgress`, word highlighting | Pending |
| **Phase 6** | Phonics, Syllables & Interactive Exercises | 9 exercise types, server-side validation & scoring, encouraging feedback, retries, results history | Pending |
| **Phase 7** | Speech System: STT & TTS | Provider-based TTS & STT, audio validation & cleanup, explicit language/voice handling | Pending |
| **Phase 8** | AI Learning Assistant | Provider abstraction, word explanations, passage simplification, practice generation, safety guardrails | Pending |
| **Phase 9** | Learner Progress & Analytics | Server-side progress aggregation, role-scoped dashboards, date & category filters, non-diagnostic framing | Pending |
| **Phase 10** | Integration, Testing & Security Audit | E2E workflow verification, security & accessibility audits, QA/security/accessibility/known-issues docs | Pending |
| **Phase 11** | Production Preparation & Deployment | Production settings, HTTPS, backups, deployment architecture comparison, operational docs | Pending |

## Phase Gate Policy

1. Inspect existing files before modifying.
2. Implement only the current phase's scope cleanly and completely.
3. Run automated tests and manual verification for the phase.
4. Report implemented items, files changed, dependencies, commands, test results, known limitations, and prerequisites for the next phase.
