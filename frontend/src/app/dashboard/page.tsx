"use client";

import { useAuth } from "@/hooks/useAuth";
import { ProtectedRoute } from "@/components/shared/ProtectedRoute";

export default function DashboardPage() {
  const { user, logout } = useAuth();

  return (
    <ProtectedRoute>
      <main className="flex min-h-screen flex-col bg-slate-50 px-4 py-12">
        <div className="mx-auto w-full max-w-3xl space-y-6">
          <header className="flex items-center justify-between">
            <div>
              <p className="text-sm font-semibold uppercase tracking-wide text-blue-700">
                LexiBridge
              </p>
              <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900">
                Welcome{user?.display_name ? `, ${user.display_name}` : ""}!
              </h1>
            </div>
            <button
              type="button"
              onClick={() => void logout()}
              className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600"
            >
              Sign Out
            </button>
          </header>

          <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-lg font-semibold text-slate-900">
              Your Profile
            </h2>
            <dl className="mt-4 space-y-3 text-sm">
              <div className="flex gap-2">
                <dt className="font-medium text-slate-600 w-36">Username:</dt>
                <dd className="text-slate-900">{user?.username}</dd>
              </div>
              <div className="flex gap-2">
                <dt className="font-medium text-slate-600 w-36">Role:</dt>
                <dd className="text-slate-900 capitalize">{user?.role}</dd>
              </div>
              <div className="flex gap-2">
                <dt className="font-medium text-slate-600 w-36">Email:</dt>
                <dd className="text-slate-900">
                  {user?.email || "Not provided"}
                </dd>
              </div>
              <div className="flex gap-2">
                <dt className="font-medium text-slate-600 w-36">Language:</dt>
                <dd className="text-slate-900">
                  {user?.preferences?.preferred_language === "sw"
                    ? "Kiswahili"
                    : "English"}
                </dd>
              </div>
            </dl>
          </section>

          {/* Placeholder sections for future phases */}
          <section
            aria-labelledby="dashboard-learning"
            className="rounded-xl border border-dashed border-slate-300 bg-white p-6"
          >
            <h2
              id="dashboard-learning"
              className="text-lg font-semibold text-slate-400"
            >
              Continue Learning
            </h2>
            <p className="mt-2 text-sm text-slate-400">
              Lessons and reading activities will appear here once learning
              content is available.
            </p>
          </section>

          <section
            aria-labelledby="dashboard-progress"
            className="rounded-xl border border-dashed border-slate-300 bg-white p-6"
          >
            <h2
              id="dashboard-progress"
              className="text-lg font-semibold text-slate-400"
            >
              Progress Overview
            </h2>
            <p className="mt-2 text-sm text-slate-400">
              Your learning progress will be displayed here as you complete
              activities.
            </p>
          </section>
        </div>
      </main>
    </ProtectedRoute>
  );
}
