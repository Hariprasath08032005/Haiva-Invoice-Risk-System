"use client";

import { FormEvent, useEffect, useState } from "react";
import { DashboardShell } from "@/components/DashboardShell";
import { StatusBadge } from "@/components/StatusBadge";
import {
  getInvestigations,
  submitFinanceReview,
  submitSecondPersonReview,
} from "@/services/investigationService";
import { RiskInvestigation } from "@/types/risk";

export default function InvestigationsPage() {
  const [investigations, setInvestigations] = useState<RiskInvestigation[]>([]);
  const [selected, setSelected] = useState<RiskInvestigation | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [finName, setFinName] = useState("");
  const [finDecision, setFinDecision] = useState<
    "reviewed" | "requires_follow_up"
  >("reviewed");
  const [finNotes, setFinNotes] = useState("");
  const [finSubmitting, setFinSubmitting] = useState(false);

  const [secName, setSecName] = useState("");
  const [secDecision, setSecDecision] = useState<
    "reviewed" | "requires_follow_up"
  >("reviewed");
  const [secNotes, setSecNotes] = useState("");
  const [secSubmitting, setSecSubmitting] = useState(false);

  const [reviewMessage, setReviewMessage] = useState<string | null>(null);
  const [reviewError, setReviewError] = useState<string | null>(null);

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

  function updateSelectedRecord(updated: RiskInvestigation) {
    setSelected(updated);
    setInvestigations((prev) =>
      prev.map((item) => (item.id === updated.id ? updated : item))
    );
  }

  async function handleFinanceSubmit(e: FormEvent) {
    e.preventDefault();
    if (!selected || finSubmitting) return;
    setFinSubmitting(true);
    setReviewMessage(null);
    setReviewError(null);
    try {
      const updated = await submitFinanceReview(selected.id, {
        reviewer_name: finName,
        review_decision: finDecision,
        review_notes: finNotes.trim() || null,
      });
      updateSelectedRecord(updated);
      setFinName("");
      setFinNotes("");
      setReviewMessage("Finance review recorded.");
    } catch (err) {
      setReviewError(
        err instanceof Error ? err.message : "Failed to record finance review."
      );
    } finally {
      setFinSubmitting(false);
    }
  }

  async function handleSecondPersonSubmit(e: FormEvent) {
    e.preventDefault();
    if (!selected || secSubmitting) return;
    setSecSubmitting(true);
    setReviewMessage(null);
    setReviewError(null);
    try {
      const updated = await submitSecondPersonReview(selected.id, {
        reviewer_name: secName,
        review_decision: secDecision,
        review_notes: secNotes.trim() || null,
      });
      updateSelectedRecord(updated);
      setSecName("");
      setSecNotes("");
      setReviewMessage("Second-person review recorded.");
    } catch (err) {
      setReviewError(
        err instanceof Error
          ? err.message
          : "Failed to record second-person review."
      );
    } finally {
      setSecSubmitting(false);
    }
  }

  return (
    <DashboardShell title="Risk Investigations" breadcrumb="Risk Investigations">
      <div className="mb-6 rounded-lg border border-sky-200 bg-sky-50 px-4 py-3 text-xs text-sky-900">
        <strong>Governance Notice:</strong> High-risk cases require both human
        finance review and second-person review before any payment decision.
        This is a demonstration workflow; reviewer names are manually entered
        and are not authenticated identities.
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
                    onClick={() => {
                      setSelected(item);
                      setReviewMessage(null);
                      setReviewError(null);
                    }}
                    className={`w-full rounded-lg border p-3 text-left text-sm transition-colors ${
                      selected?.id === item.id
                        ? "border-sky-500 bg-sky-50"
                        : "border-slate-200 hover:bg-slate-50"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-medium text-slate-900">
                        {item.investigation_code}
                      </span>
                      <StatusBadge status={item.status} />
                    </div>
                    <p className="mt-1 text-xs text-slate-500">
                      Risk: {item.overall_risk_level}
                    </p>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs lg:col-span-2">
          <h2 className="text-base font-semibold text-slate-900">
            Investigation Details &amp; Governance Review
          </h2>
          {selected ? (
            <div className="mt-4 space-y-6 text-sm">
              <div className="grid grid-cols-1 gap-4 rounded-lg border border-slate-200 bg-slate-50 p-4 sm:grid-cols-2">
                <div>
                  <p className="text-xs text-slate-500">Investigation Status</p>
                  <p className="mt-1 font-medium text-slate-900">
                    {selected.status}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-slate-500">Overall Risk Level</p>
                  <p className="mt-1 font-semibold text-rose-700">
                    {selected.overall_risk_level}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-slate-500">
                    Finance Review Status
                  </p>
                  <p className="mt-1 font-medium text-slate-900">
                    {selected.finance_review_status ?? "Pending"}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-slate-500">
                    Finance Reviewer / Date
                  </p>
                  <p className="mt-1 text-xs text-slate-700">
                    {selected.finance_reviewed_by ?? "—"}{" "}
                    {selected.finance_reviewed_at
                      ? `(${new Date(selected.finance_reviewed_at).toLocaleString()})`
                      : ""}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-slate-500">
                    Second-Person Review Status
                  </p>
                  <p className="mt-1 font-medium text-slate-900">
                    {selected.second_person_review_status ?? "Pending"}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-slate-500">
                    Second-Person Reviewer / Date
                  </p>
                  <p className="mt-1 text-xs text-slate-700">
                    {selected.second_person_reviewed_by ?? "—"}{" "}
                    {selected.second_person_reviewed_at
                      ? `(${new Date(selected.second_person_reviewed_at).toLocaleString()})`
                      : ""}
                  </p>
                </div>
              </div>

              <div>
                <p className="text-xs font-medium uppercase text-slate-500">
                  Consolidated Report Summary
                </p>
                <p className="mt-2 whitespace-pre-wrap rounded-lg border border-slate-200 bg-white p-3 text-xs leading-relaxed text-slate-700">
                  {selected.summary ?? "—"}
                </p>
              </div>

              {reviewMessage && (
                <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-xs text-emerald-800">
                  {reviewMessage}
                </div>
              )}
              {reviewError && (
                <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-2.5 text-xs text-rose-800">
                  <strong>Error:</strong> {reviewError}
                </div>
              )}

              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                {/* Finance Review Form */}
                <form
                  onSubmit={handleFinanceSubmit}
                  className="space-y-3 rounded-lg border border-slate-200 p-4"
                >
                  <h3 className="text-sm font-semibold text-slate-900">
                    1. Finance Review
                  </h3>
                  {selected.finance_review_status ? (
                    <p className="text-xs text-emerald-700">
                      Completed by {selected.finance_reviewed_by} (
                      {selected.finance_review_status})
                    </p>
                  ) : (
                    <>
                      <input
                        type="text"
                        required
                        value={finName}
                        onChange={(e) => setFinName(e.target.value)}
                        placeholder="Reviewer name (manual demo entry)"
                        className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-xs"
                      />
                      <select
                        value={finDecision}
                        onChange={(e) =>
                          setFinDecision(
                            e.target.value as "reviewed" | "requires_follow_up"
                          )
                        }
                        className="w-full rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs"
                      >
                        <option value="reviewed">reviewed</option>
                        <option value="requires_follow_up">
                          requires_follow_up
                        </option>
                      </select>
                      <textarea
                        rows={2}
                        value={finNotes}
                        onChange={(e) => setFinNotes(e.target.value)}
                        placeholder="Optional review notes..."
                        className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-xs"
                      />
                      <button
                        type="submit"
                        disabled={finSubmitting}
                        className="w-full rounded-md bg-sky-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-sky-700 disabled:bg-slate-300"
                      >
                        {finSubmitting
                          ? "Recording..."
                          : "Record Finance Review"}
                      </button>
                    </>
                  )}
                </form>

                {/* Second-Person Review Form */}
                <form
                  onSubmit={handleSecondPersonSubmit}
                  className="space-y-3 rounded-lg border border-slate-200 p-4"
                >
                  <h3 className="text-sm font-semibold text-slate-900">
                    2. Second-Person Review
                  </h3>
                  {selected.second_person_review_status ? (
                    <p className="text-xs text-emerald-700">
                      Completed by {selected.second_person_reviewed_by} (
                      {selected.second_person_review_status})
                    </p>
                  ) : (
                    <>
                      <input
                        type="text"
                        required
                        disabled={!selected.finance_review_status}
                        value={secName}
                        onChange={(e) => setSecName(e.target.value)}
                        placeholder="Second reviewer name (must differ)"
                        className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-xs disabled:bg-slate-100"
                      />
                      <select
                        disabled={!selected.finance_review_status}
                        value={secDecision}
                        onChange={(e) =>
                          setSecDecision(
                            e.target.value as "reviewed" | "requires_follow_up"
                          )
                        }
                        className="w-full rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs disabled:bg-slate-100"
                      >
                        <option value="reviewed">reviewed</option>
                        <option value="requires_follow_up">
                          requires_follow_up
                        </option>
                      </select>
                      <textarea
                        rows={2}
                        disabled={!selected.finance_review_status}
                        value={secNotes}
                        onChange={(e) => setSecNotes(e.target.value)}
                        placeholder="Optional second-person notes..."
                        className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-xs disabled:bg-slate-100"
                      />
                      <button
                        type="submit"
                        disabled={
                          !selected.finance_review_status || secSubmitting
                        }
                        className="w-full rounded-md bg-slate-800 px-3 py-1.5 text-xs font-medium text-white hover:bg-slate-900 disabled:cursor-not-allowed disabled:bg-slate-300"
                      >
                        {secSubmitting
                          ? "Recording..."
                          : "Record Second-Person Review"}
                      </button>
                    </>
                  )}
                </form>
              </div>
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
