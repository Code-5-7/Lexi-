import { useI18n } from "@/hooks/useI18n";

export function Footer() {
  const { t } = useI18n();

  return (
    <footer className="border-t border-slate-200 bg-white px-4 py-6">
      <div className="mx-auto max-w-7xl text-center">
        <p className="text-xs text-slate-400">
          © {new Date().getFullYear()} {t.common.appName}.{" "}
          {t.common.disclaimer}
        </p>
      </div>
    </footer>
  );
}
