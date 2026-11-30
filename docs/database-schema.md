# LexiBridge — Database Schema

All models inherit from `common.TimeStampedModel` (`created_at`, `updated_at`) and use UUIDs or BigAutoField primary keys consistently (UUIDs recommended for externally exposed resources such as learners, lessons, exercises, and sessions to prevent enumeration).

---

## 1. Users & Learners (`users`, `learners`)

### `users.User` (Custom `AbstractBaseUser` + `PermissionsMixin`)
Defined **before** the first Django migration.
- `id`: UUID (PK)
- `username`: CharField(150, unique, indexed) — supports learners without an independent email address
- `email`: EmailField(unique, nullable=True, blank=True)
- `role`: CharField choices (`learner`, `guardian`, `educator`, `admin`)
- `display_name`: CharField(120)
- `is_active`: BooleanField(default=True)
- `is_staff`: BooleanField(default=False)
- `date_joined`: DateTimeField

### `users.UserPreferences`
- `id`: UUID (PK)
- `user`: OneToOneField(`User`, on_delete=CASCADE)
- `preferred_language`: CharField(10, default=`en`, choices=`en`, `sw`, extensible)
- `high_contrast`: BooleanField(default=False)
- `reduced_motion`: BooleanField(default=True)

### `learners.LearnerProfile`
- `id`: UUID (PK)
- `user`: OneToOneField(`User`, on_delete=CASCADE)
- `birth_year`: PositiveSmallIntegerField(nullable=True) — minimal age data; avoid exact DOB unless required
- `learning_level`: CharField(32) (`beginner`, `early_reader`, `intermediate`, `advanced`)
- `preferred_reading_language`: CharField(10, default=`en`)
- `guardian_consent_given`: BooleanField(default=False)
- `guardian_consent_at`: DateTimeField(nullable=True)
- `notes`: TextField(blank=True) — non-clinical educator/guardian support notes only

### `learners.GuardianLearnerRelationship`
- `id`: UUID (PK)
- `guardian`: ForeignKey(`User`, limit `role=guardian`)
- `learner`: ForeignKey(`LearnerProfile`)
- `relationship_type`: CharField (`parent`, `guardian`)
- `is_primary`: BooleanField(default=False)
- UniqueConstraint(`guardian`, `learner`)

### `learners.EducatorLearnerRelationship`
- `id`: UUID (PK)
- `educator`: ForeignKey(`User`, limit `role=educator`)
- `learner`: ForeignKey(`LearnerProfile`)
- `is_active`: BooleanField(default=True)
- UniqueConstraint(`educator`, `learner`)

---

## 2. Learning Content (`learning`)

Educational content is decoupled from application logic and tagged by `language` (`en`, `sw`, extensible).

### `learning.LearningCategory`
- `id`: UUID (PK)
- `slug`: SlugField(unique) — e.g. `alphabet-recognition`, `letter-sounds`, `phonics`, `syllables`, `word-recognition`, `vocabulary`, `sentence-construction`, `reading-comprehension`
- `name`: CharField(100)
- `language`: CharField(10, indexed)
- `description`: TextField(blank=True)
- `display_order`: PositiveSmallIntegerField

### `learning.LearningModule`
- `id`: UUID (PK)
- `category`: ForeignKey(`LearningCategory`)
- `title`: CharField(200)
- `description`: TextField
- `language`: CharField(10, indexed)
- `difficulty_level`: CharField(20) (`beginner`, `intermediate`, `advanced`)
- `is_published`: BooleanField(default=False, indexed)

### `learning.Lesson`
- `id`: UUID (PK)
- `module`: ForeignKey(`LearningModule`)
- `title`: CharField(200)
- `description`: TextField
- `language`: CharField(10, indexed)
- `difficulty_level`: CharField(20, indexed)
- `target_level`: CharField(32, blank=True)
- `learning_objectives`: JSONField(default=list)
- `instructions`: TextField
- `estimated_duration_minutes`: PositiveSmallIntegerField(default=10)
- `publication_status`: CharField(20, default=`draft`, indexed) (`draft`, `reviewed`, `published`, `archived`)
- `display_order`: PositiveIntegerField(default=0)

### `learning.LessonSection`
- `id`: UUID (PK)
- `lesson`: ForeignKey(`Lesson`, related_name=`sections`)
- `title`: CharField(200, blank=True)
- `content`: TextField
- `section_type`: CharField(30) (`passage`, `phonics_rule`, `syllable_breakdown`, `example`)
- `order`: PositiveSmallIntegerField

### `learning.LearningMaterial`
- `id`: UUID (PK)
- `lesson`: ForeignKey(`Lesson`, related_name=`materials`)
- `title`: CharField(200)
- `material_type`: CharField(20) (`audio`, `image`, `document`)
- `file`: FileField(nullable=True)
- `external_url`: URLField(blank=True)
- `alt_text`: CharField(255, blank=True)

### `learning.VocabularyItem`
- `id`: UUID (PK)
- `lesson`: ForeignKey(`Lesson`, nullable=True, related_name=`vocabulary`)
- `word`: CharField(120, indexed)
- `language`: CharField(10, indexed)
- `syllable_breakdown`: CharField(200, blank=True) — e.g. `wa-to-to` or `ba-na-na`
- `phonetic_hint`: CharField(150, blank=True)
- `simple_definition`: TextField
- `example_sentence`: TextField(blank=True)

---

## 3. Reading Assistance (`reading`)

### `reading.ReadingPreferences`
- `id`: UUID (PK)
- `learner`: OneToOneField(`LearnerProfile`)
- `font_size`: PositiveSmallIntegerField(default=18)
- `line_spacing`: DecimalField(max_digits=3, decimal_places=2, default=1.60)
- `reading_speed`: DecimalField(max_digits=3, decimal_places=2, default=1.00)
- `highlight_color`: CharField(20, default=`#FEF08A`)
- `preferred_language`: CharField(10, default=`en`)
- `dyslexia_friendly_font`: BooleanField(default=True)
- `word_highlighting_enabled`: BooleanField(default=True)

### `reading.ReadingSession`
- `id`: UUID (PK)
- `learner`: ForeignKey(`LearnerProfile`)
- `lesson`: ForeignKey(`Lesson`)
- `language`: CharField(10)
- `started_at`: DateTimeField
- `ended_at`: DateTimeField(nullable=True)
- `duration_seconds`: PositiveIntegerField(default=0)
- `completed`: BooleanField(default=False)

### `reading.ReadingProgress`
- `id`: UUID (PK)
- `learner`: ForeignKey(`LearnerProfile`)
- `lesson`: ForeignKey(`Lesson`)
- `last_section_order`: PositiveSmallIntegerField(default=0)
- `completion_percentage`: DecimalField(max_digits=5, decimal_places=2, default=0)
- `is_completed`: BooleanField(default=False)
- `last_read_at`: DateTimeField
- UniqueConstraint(`learner`, `lesson`)

### `reading.ReadingHistory`
- `id`: UUID (PK)
- `learner`: ForeignKey(`LearnerProfile`)
- `lesson`: ForeignKey(`Lesson`)
- `session`: ForeignKey(`ReadingSession`, nullable=True)
- `action`: CharField(30) (`opened`, `paused`, `resumed`, `completed`)
- `recorded_at`: DateTimeField(auto_now_add=True)

---

## 4. Interactive Exercises (`exercises`)

### `exercises.Exercise`
- `id`: UUID (PK)
- `lesson`: ForeignKey(`Lesson`, nullable=True, related_name=`exercises`)
- `category`: ForeignKey(`learning.LearningCategory`)
- `title`: CharField(200)
- `exercise_type`: CharField(40, indexed) (`letter_recognition`, `letter_sound_matching`, `phonics`, `syllable_separation`, `word_formation`, `vocabulary_matching`, `word_pronunciation`, `sentence_completion`, `reading_comprehension`)
- `language`: CharField(10, indexed)
- `difficulty_level`: CharField(20)
- `instructions`: TextField
- `is_published`: BooleanField(default=False)

### `exercises.ExerciseQuestion`
- `id`: UUID (PK)
- `exercise`: ForeignKey(`Exercise`, related_name=`questions`)
- `prompt`: TextField
- `question_data`: JSONField(default=dict) — structured payload (e.g. target word/syllables)
- `correct_answer`: JSONField — stored server-side, never exposed before submission
- `explanation`: TextField(blank=True)
- `points`: PositiveSmallIntegerField(default=1)
- `order`: PositiveSmallIntegerField

### `exercises.ExerciseOption`
- `id`: UUID (PK)
- `question`: ForeignKey(`ExerciseQuestion`, related_name=`options`)
- `label`: CharField(255)
- `value`: CharField(255)
- `order`: PositiveSmallIntegerField

### `exercises.ExerciseAttempt`
- `id`: UUID (PK)
- `learner`: ForeignKey(`LearnerProfile`)
- `exercise`: ForeignKey(`Exercise`)
- `started_at`: DateTimeField(auto_now_add=True)
- `submitted_at`: DateTimeField(nullable=True)
- `status`: CharField(20, default=`in_progress`) (`in_progress`, `submitted`)

### `exercises.ExerciseResponse`
- `id`: UUID (PK)
- `attempt`: ForeignKey(`ExerciseAttempt`, related_name=`responses`)
- `question`: ForeignKey(`ExerciseQuestion`)
- `submitted_answer`: JSONField
- `is_correct`: BooleanField(default=False)
- UniqueConstraint(`attempt`, `question`)

### `exercises.ExerciseResult`
- `id`: UUID (PK)
- `attempt`: OneToOneField(`ExerciseAttempt`)
- `total_questions`: PositiveSmallIntegerField
- `correct_count`: PositiveSmallIntegerField
- `score_percentage`: DecimalField(max_digits=5, decimal_places=2)
- `duration_seconds`: PositiveIntegerField(default=0)

---

## 5. AI Learning Assistant (`ai`)

### `ai.AIConversation`
- `id`: UUID (PK)
- `learner`: ForeignKey(`LearnerProfile`)
- `lesson`: ForeignKey(`learning.Lesson`, nullable=True)
- `language`: CharField(10, default=`en`)
- `title`: CharField(200, blank=True)

### `ai.AIMessage`
- `id`: UUID (PK)
- `conversation`: ForeignKey(`AIConversation`, related_name=`messages`)
- `role`: CharField(20) (`user`, `assistant`)
- `content`: TextField
- `action_type`: CharField(30, default=`chat`) (`chat`, `explain`, `simplify`, `generate_exercise`)

### `ai.AIUsageRecord`
- `id`: UUID (PK)
- `user`: ForeignKey(`users.User`)
- `provider`: CharField(50)
- `model_name`: CharField(100)
- `action_type`: CharField(30)
- `tokens_used`: PositiveIntegerField(default=0)
- `success`: BooleanField(default=True)

---

## 6. Entity Relationship Summary

- `User` 1:1 `LearnerProfile` (for `role=learner`)
- `User` (guardian/educator) M:N `LearnerProfile` via explicit relationship tables
- `LearningCategory` 1:N `LearningModule` 1:N `Lesson` 1:N `LessonSection` / `LearningMaterial` / `VocabularyItem`
- `LearnerProfile` 1:1 `ReadingPreferences`; 1:N `ReadingSession` / `ReadingProgress` / `ReadingHistory`
- `Exercise` 1:N `ExerciseQuestion` 1:N `ExerciseOption`
- `LearnerProfile` 1:N `ExerciseAttempt` 1:N `ExerciseResponse` and 1:1 `ExerciseResult`
- `LearnerProfile` 1:N `AIConversation` 1:N `AIMessage`
