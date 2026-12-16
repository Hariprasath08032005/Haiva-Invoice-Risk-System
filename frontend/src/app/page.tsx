"use client";

import { useEffect, useState } from "react";
import { DashboardShell } from "@/components/DashboardShell";
import { StatusBadge } from "@/components/StatusBadge";
import { getInvoices } from "@/services/invoiceService";
import { getInvestigations } from "@/services/investigationService";
import { getSuppliers } from "@/services/supplierService";
import { formatINR, Invoice, RiskInvestigation, Supplier } from "@/types/risk";

export default function OverviewPage() {
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [supplierTotal, setSupplierTotal] = useState(0);
  const [invoices, setInvoices] = useState<Invoice[]>([]);
  const [invoiceTotal, setInvoiceTotal] = useState(0);
  const [investigations, setInvestigations] = useState<RiskInvestigation[]>([]);
  const [investigationTotal, setInvestigationTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function loadOverview() {
      try {
        setLoading(true);
        setError(null);
        const [supRes, invRes, invgRes] = await Promise.all([
          getSuppliers(0, 50),
          getInvoices(0, 50),
          getInvestigations(0, 50),
        ]);
        if (!active) return;
        setSuppliers(supRes.items);
        setSupplierTotal(supRes.total);
        setInvoices(invRes.items);
        setInvoiceTotal(invRes.total);
        setInvestigations(invgRes.items);
        setInvestigationTotal(invgRes.total);
      } catch (err) {
        if (!active) return;
        setError(
          err instanceof Error ? err.message : "Failed to load dashboard data."
        );
      } finally {
        if (active) setLoading(false);
      }
    }
    loadOverview();
    return () => {
      active = false;
    };
  }, []);

  const supplierMap = new Map(suppliers.map((s) => [s.id, s.supplier_code]));

  const summaryCards = [
    { label: "Suppliers", value: supplierTotal, sub: "From PostgreSQL" },
    { label: "Invoices", value: invoiceTotal, sub: "From PostgreSQL" },
    {
      label: "Investigations",
      value: investigationTotal,
      sub: investigationTotal === 0 ? "None saved yet" : "From PostgreSQL",
    },
  ];

  return (
    <DashboardShell title="Risk & Verification Overview" breadcrumb="Overview">
      {error && (
        <div className="mb-6 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
          <strong>API Error:</strong> {error}
        </div>
      )}

      {loading ? (
        <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
          Loading live data from FastAPI backend...
        </div>
      ) : (
        <>
          <section className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            {summaryCards.map((card) => (
              <div
                key={card.label}
                className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs"
              >
                <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
                  {card.label}
                </p>
                <p className="mt-2 text-3xl font-semibold text-slate-900">
                  {card.value}
                </p>
                <p className="mt-1 text-xs text-slate-500">{card.sub}</p>
              </div>
            ))}
          </section>

          <div className="mt-6 grid grid-cols-1 gap-6 xl:grid-cols-3">
            <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs xl:col-span-2">
              <h2 className="text-base font-semibold text-slate-900">
                Recent Invoices
              </h2>
              <div className="mt-4 overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                      <th className="pb-3 pr-4">Invoice ID</th>
                      <th className="pb-3 pr-4">Supplier</th>
                      <th className="pb-3 pr-4">PO Number</th>
                      <th className="pb-3 pr-4">Amount</th>
                      <th className="pb-3">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {invoices.map((inv) => (
                      <tr key={inv.id}>
                        <td className="py-3 pr-4 font-medium text-slate-900">
                          {inv.invoice_number}
                        </td>
                        <td className="py-3 pr-4 text-slate-600">
                          {supplierMap.get(inv.supplier_id) ??
                            `#${inv.supplier_id}`}
                        </td>
                        <td className="py-3 pr-4 text-slate-600">
                          {inv.po_number ?? "—"}
                        </td>
                        <td className="py-3 pr-4 font-medium text-slate-900">
                          {formatINR(inv.amount)}
                        </td>
                        <td className="py-3">
                          <StatusBadge status={inv.status} />
                        </td>
                      </tr>
                    ))}
                    {invoices.length === 0 && (
                      <tr>
                        <td
                          colSpan={5}
                          className="py-6 text-center text-slate-500"
                        >
                          No invoices found in database.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </section>

            <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <h2 className="text-base font-semibold text-slate-900">
                Risk Review Information
              </h2>
              <p className="mt-2 text-xs leading-relaxed text-slate-600">
                Saved investigations: <strong>{investigations.length}</strong>.
              </p>
              <p className="mt-3 text-xs text-slate-500">
                High-risk findings require authorized human finance review
                before payment approval.
              </p>
            </section>
          </div>
        </>
      )}
    </DashboardShell>
  );
}
