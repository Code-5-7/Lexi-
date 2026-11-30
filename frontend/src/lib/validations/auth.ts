import { z } from "zod";

export const loginSchema = z.object({
  username: z.string().trim().min(1, "Please enter your username."),
  password: z.string().min(1, "Please enter your password."),
});

export const registerSchema = z.object({
  username: z
    .string()
    .trim()
    .min(3, "Username must be at least 3 characters.")
    .max(150, "Username must be 150 characters or fewer.")
    .regex(
      /^[a-zA-Z0-9_.-]+$/,
      "Username may only contain letters, numbers, underscores, dots, or hyphens."
    ),
  password: z
    .string()
    .min(8, "Password must be at least 8 characters."),
  display_name: z.string().trim().max(120).optional().default(""),
  email: z
    .string()
    .trim()
    .email("Please enter a valid email address.")
    .optional()
    .or(z.literal("")),
  role: z.enum(["learner", "guardian", "educator"]).default("learner"),
  preferred_language: z.enum(["en", "sw"]).default("en"),
  guardian_consent_given: z.boolean().optional().default(false),
});

export type LoginFormValues = z.infer<typeof loginSchema>;
export type RegisterFormValues = z.infer<typeof registerSchema>;
