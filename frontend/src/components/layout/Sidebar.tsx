"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useI18n } from "@/hooks/useI18n";

const NAV_ITEMS = [
  { key: "dashboard", href: "/dashboard", icon: "🏠" },
  { key: "reading", href: "/reading", icon: "📖" },
  { key: "learning", href: "/learning", icon: "📚" },
  { key: "exercises", href: "/exercises", icon: "✏️" },
  { key: "progress", href: "/progress", icon: "📊" },
  { key: "settings", href: "/settings", icon: "⚙️" },
] as const;

export function Sidebar({ isOpen, onClose }: { isOpen: boolean; onClose: () => void }) {
  const pathname = usePathname();
  const { t } = useI18n();

  return (
    <>
      {/* Mobile overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/30 lg:hidden"
          onClick={onClose}
          aria-hidden="true"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-slate-200 bg-white pt-16 transition-transform lg:sticky lg:top-16 lg:z-0 lg:h-[calc(100vh-4rem)] lg:translate-x-0 ${
          isOpen ? "translate-x-0" : "-translate-x-full"
        }`}
        aria-label="Main navigation"
      >
        <nav className="flex-1 space-y-1 px-3 py-4">
          {NAV_ITEMS.map((item) => {
            const label = t.nav[item.key as keyof typeof t.nav] ?? item.key;
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.key}
                href={item.href}
                onClick={onClose}
                className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 ${
                  isActive
                    ? "bg-blue-50 text-blue-700"
                    : "text-slate-700 hover:bg-slate-50 hover:text-slate-900"
                }`}
                aria-current={isActive ? "page" : undefined}
              >
                <span className="text-lg" aria-hidden="true">
                  {item.icon}
                </span>
                {label}
              </Link>
            );
          })}
        </nav>

        <div className="border-t border-slate-200 px-4 py-3">
          <p className="text-xs leading-relaxed text-slate-400">
            {t.common.disclaimer}
          </p>
        </div>
      </aside>
    </>
  );
}
