export type UserRole = "learner" | "guardian" | "educator" | "admin";
export type SupportedLanguage = "en" | "sw";

export interface UserPreferences {
  preferred_language: SupportedLanguage;
  high_contrast: boolean;
  reduced_motion: boolean;
}

export interface LearnerProfileSummary {
  id: string;
  birth_year: number | null;
  learning_level: "beginner" | "early_reader" | "intermediate" | "advanced";
  preferred_reading_language: SupportedLanguage;
  guardian_consent_given: boolean;
  guardian_consent_at: string | null;
}

export interface AuthUser {
  id: string;
  username: string;
  email: string | null;
  role: UserRole;
  display_name: string;
  date_joined: string;
  preferences: UserPreferences | null;
  learner_profile?: LearnerProfileSummary | null;
}
