"use client";

import { useEffect, useState } from "react";
import { ApiClientError } from "@/lib/api/client";
import { fetchApiHealth } from "@/lib/api/health";
import type { HealthResponse } from "@/types/api";

type StatusState =
  | { kind: "loading" }
  | { kind: "success"; data: HealthResponse }
  | { kind: "error"; message: string };

export function ApiHealthStatus() {
  const [state, setState] = useState<StatusState>({ kind: "loading" });

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const data = await fetchApiHealth();
        if (!cancelled) {
          setState({ kind: "success", data });
        }
      } catch (err) {
        if (!cancelled) {
          const message =
            err instanceof ApiClientError
              ? err.message
              : "Failed to verify API health.";
          setState({ kind: "error", message });
        }
      }
    }

    void load();
    return () => {
      cancelled = true;
    };
  }, []);

  async function handleRefresh() {
    setState({ kind: "loading" });
    try {
      const data = await fetchApiHealth();
      setState({ kind: "success", data });
    } catch (err) {
      const message =
        err instanceof ApiClientError
          ? err.message
          : "Failed to verify API health.";
      setState({ kind: "error", message });
    }
  }

  return (
    <section
      aria-labelledby="api-status-heading"
      className="w-full max-w-xl rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
    >
      <div className="flex items-center justify-between gap-4">
        <h2
          id="api-status-heading"
          className="text-lg font-semibold text-slate-900"
        >
          Backend API Connection
        </h2>
        <button
          type="button"
          onClick={() => void handleRefresh()}
          className="rounded-lg border border-slate-300 bg-slate-50 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-100 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600"
        >
          Refresh
        </button>
      </div>

      <div className="mt-4" aria-live="polite">
        {state.kind === "loading" && (
          <p className="text-sm text-slate-600">
            Checking connection to LexiBridge API...
          </p>
        )}

        {state.kind === "success" && (
          <div className="rounded-lg bg-emerald-50 p-4 text-sm text-emerald-900">
            <p className="font-medium">
              Connected: {state.data.service} (v{state.data.version})
            </p>
            <p className="mt-1 text-emerald-800">Status: {state.data.status}</p>
          </div>
        )}

        {state.kind === "error" && (
          <div
            role="alert"
            className="rounded-lg bg-red-50 p-4 text-sm text-red-900"
          >
            <p className="font-medium">API Unavailable</p>
            <p className="mt-1 text-red-800">{state.message}</p>
          </div>
        )}
      </div>
    </section>
  );
}
