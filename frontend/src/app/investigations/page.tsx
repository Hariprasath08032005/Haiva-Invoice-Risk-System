"use client";

import { useEffect, useState } from "react";
import { DashboardShell } from "@/components/DashboardShell";
import { StatusBadge } from "@/components/StatusBadge";
import { getInvestigations } from "@/services/investigationService";
import { RiskInvestigation } from "@/types/risk";

export default function InvestigationsPage() {
  const [investigations, setInvestigations] = useState<RiskInvestigation[]>([]);
  const [selected, setSelected] = useState<RiskInvestigation | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        setLoading(true);
        setError(null);
        const res = await getInvestigations(0, 50);
        if (!active) return;
        setInvestigations(res.items);
        if (res.items.length > 0) {
          setSelected(res.items[0]);
        }
      } catch (err) {
        if (!active) return;
        setError(
          err instanceof Error
            ? err.message
            : "Failed to load risk investigations."
        );
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, []);

  return (
    <DashboardShell title="Risk Investigations" breadcrumb="Risk Investigations">
      <div className="mb-6 rounded-lg border border-sky-200 bg-sky-50 px-4 py-3 text-xs text-sky-900">
        <strong>Governance Notice:</strong> High-risk cases require authorized
        human finance review before any payment or supplier approval decision.
      </div>

      {error && (
        <div className="mb-4 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
          <strong>API Error:</strong> {error}
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs lg:col-span-1">
          <h2 className="text-base font-semibold text-slate-900">
            Investigation Queue
          </h2>
          {loading ? (
            <p className="mt-6 text-center text-sm text-slate-500">
              Loading investigations...
            </p>
          ) : investigations.length === 0 ? (
            <div className="mt-6 rounded-lg border border-dashed border-slate-300 bg-slate-50 p-6 text-center">
              <p className="text-sm font-medium text-slate-800">
                No Investigation Records
              </p>
              <p className="mt-2 text-xs leading-relaxed text-slate-500">
                No risk investigation records have been saved in the database
                yet.
              </p>
            </div>
          ) : (
            <ul className="mt-4 space-y-2">
              {investigations.map((item) => (
                <li key={item.id}>
                  <button
                    type="button"
                    onClick={() => setSelected(item)}
                    className="w-full rounded-lg border border-slate-200 p-3 text-left text-sm hover:bg-slate-50"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-medium text-slate-900">
                        {item.investigation_code}
                      </span>
                      <StatusBadge status={item.status} />
                    </div>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs lg:col-span-2">
          <h2 className="text-base font-semibold text-slate-900">
            Investigation Details
          </h2>
          {selected ? (
            <div className="mt-4 space-y-3 text-sm">
              <p>
                <strong>Code:</strong> {selected.investigation_code}
              </p>
              <p>
                <strong>Risk Level:</strong> {selected.overall_risk_level}
              </p>
              <p>
                <strong>Risk Score:</strong>{" "}
                {selected.risk_score !== null ? selected.risk_score : "N/A"}
              </p>
              <p>
                <strong>Summary:</strong> {selected.summary ?? "—"}
              </p>
            </div>
          ) : (
            <div className="mt-6 rounded-lg border border-dashed border-slate-300 bg-slate-50 p-8 text-center">
              <p className="text-sm font-medium text-slate-700">
                Select an investigation to view findings
              </p>
              <p className="mt-2 text-xs text-slate-500">
                Consolidated Haiva Risk Investigation Coordinator reports will
                appear here once investigations are executed and persisted.
              </p>
            </div>
          )}
        </section>
      </div>
    </DashboardShell>
  );
}
