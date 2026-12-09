"use client";

import { createContext, useCallback, useState, type ReactNode } from "react";
import {
  getTranslations,
  type SupportedLocale,
  type TranslationDictionary,
} from "@/i18n";

export interface I18nContextValue {
  locale: SupportedLocale;
  t: TranslationDictionary;
  setLocale: (locale: SupportedLocale) => void;
}

export const I18nContext = createContext<I18nContextValue | null>(null);

export function I18nProvider({
  children,
  defaultLocale = "en",
}: {
  children: ReactNode;
  defaultLocale?: SupportedLocale;
}) {
  const [locale, setLocaleState] = useState<SupportedLocale>(defaultLocale);
  const [t, setT] = useState<TranslationDictionary>(
    getTranslations(defaultLocale)
  );

  const setLocale = useCallback((newLocale: SupportedLocale) => {
    setLocaleState(newLocale);
    setT(getTranslations(newLocale));
  }, []);

  return (
    <I18nContext.Provider value={{ locale, t, setLocale }}>
      {children}
    </I18nContext.Provider>
  );
}
