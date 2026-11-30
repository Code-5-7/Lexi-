import { ApiHealthStatus } from "@/components/shared/ApiHealthStatus";

export default function HomePage() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-slate-50 px-4 py-12 text-slate-900">
      <div className="w-full max-w-xl space-y-6">
        <header className="space-y-2">
          <p className="text-sm font-semibold uppercase tracking-wide text-blue-700">
            LexiBridge
          </p>
          <h1 className="text-3xl font-bold tracking-tight text-slate-900">
            Bilingual Reading &amp; Learning Support
          </h1>
          <p className="text-base leading-relaxed text-slate-700">
            Accessible educational support in English and Kiswahili. LexiBridge
            is an educational tool and does not diagnose dyslexia or replace a
            qualified specialist.
          </p>
        </header>

        <ApiHealthStatus />
      </div>
    </main>
  );
}
