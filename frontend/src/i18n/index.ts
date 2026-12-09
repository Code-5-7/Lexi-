import en from "./locales/en.json";
import sw from "./locales/sw.json";

export type SupportedLocale = "en" | "sw";
export type TranslationDictionary = typeof en;

const dictionaries: Record<SupportedLocale, TranslationDictionary> = { en, sw };

export function getTranslations(locale: SupportedLocale): TranslationDictionary {
  return dictionaries[locale] ?? en;
}

export const SUPPORTED_LOCALES: { code: SupportedLocale; label: string }[] = [
  { code: "en", label: "English" },
  { code: "sw", label: "Kiswahili" },
];
