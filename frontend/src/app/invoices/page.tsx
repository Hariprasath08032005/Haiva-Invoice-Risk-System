"use client";

import { useEffect, useMemo, useState } from "react";
import { DashboardShell } from "@/components/DashboardShell";
import { StatusBadge } from "@/components/StatusBadge";
import {
  getInvoiceDuplicateCheck,
  getInvoicePurchaseOrder,
  getInvoices,
} from "@/services/invoiceService";
import { getSuppliers } from "@/services/supplierService";
import {
  DuplicateCheckResponse,
  formatINR,
  Invoice,
  PurchaseOrder,
  Supplier,
} from "@/types/risk";

export default function InvoicesPage() {
  const [invoices, setInvoices] = useState<Invoice[]>([]);
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");

  const [selectedInvoice, setSelectedInvoice] = useState<Invoice | null>(null);
  const [poData, setPoData] = useState<PurchaseOrder | null>(null);
  const [dupData, setDupData] = useState<DuplicateCheckResponse | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailError, setDetailError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        setLoading(true);
        setError(null);
        const [invRes, supRes] = await Promise.all([
          getInvoices(0, 50),
          getSuppliers(0, 50),
        ]);
        if (!active) return;
        setInvoices(invRes.items);
        setSuppliers(supRes.items);
      } catch (err) {
        if (!active) return;
        setError(
          err instanceof Error ? err.message : "Failed to load invoices."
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

  const supplierMap = useMemo(
    () => new Map(suppliers.map((s) => [s.id, s.supplier_code])),
    [suppliers]
  );

  const filtered = useMemo(() => {
    return invoices.filter((inv) => {
      const supCode = supplierMap.get(inv.supplier_id) ?? "";
      const matchesSearch =
        inv.invoice_number.toLowerCase().includes(search.toLowerCase()) ||
        supCode.toLowerCase().includes(search.toLowerCase()) ||
        (inv.po_number ?? "").toLowerCase().includes(search.toLowerCase()) ||
        (inv.item_name ?? "").toLowerCase().includes(search.toLowerCase());
      const matchesStatus =
        statusFilter === "ALL" || inv.status === statusFilter;
      return matchesSearch && matchesStatus;
    });
  }, [invoices, supplierMap, search, statusFilter]);

  async function handleSelectInvoice(inv: Invoice) {
    setSelectedInvoice(inv);
    setPoData(null);
    setDupData(null);
    setDetailError(null);
    setDetailLoading(true);
    try {
      const [poRes, dupRes] = await Promise.all([
        getInvoicePurchaseOrder(inv.id).catch(() => null),
        getInvoiceDuplicateCheck(inv.id),
      ]);
      setPoData(poRes);
      setDupData(dupRes);
    } catch (err) {
      setDetailError(
        err instanceof Error ? err.message : "Failed to load invoice details."
      );
    } finally {
      setDetailLoading(false);
    }
  }

  return (
    <DashboardShell title="Invoices" breadcrumb="Invoices">
      {error && (
        <div className="mb-4 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
          <strong>API Error:</strong> {error}
        </div>
      )}

      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by Invoice ID, Supplier, PO, or Item..."
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-sky-500 focus:outline-none sm:max-w-sm"
          />
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-sky-500 focus:outline-none"
          >
            <option value="ALL">All Statuses</option>
            <option value="Submitted">Submitted</option>
            <option value="Approved">Approved</option>
            <option value="Flagged">Flagged</option>
          </select>
        </div>

        {loading ? (
          <p className="py-8 text-center text-sm text-slate-500">
            Loading invoices...
          </p>
        ) : (
          <div className="mt-5 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                  <th className="pb-3 pr-4">Invoice ID</th>
                  <th className="pb-3 pr-4">Supplier ID</th>
                  <th className="pb-3 pr-4">PO Number</th>
                  <th className="pb-3 pr-4">Item</th>
                  <th className="pb-3 pr-4">Total Amount</th>
                  <th className="pb-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filtered.map((inv) => (
                  <tr
                    key={inv.id}
                    onClick={() => handleSelectInvoice(inv)}
                    className="cursor-pointer hover:bg-slate-50"
                  >
                    <td className="py-3 pr-4 font-medium text-sky-700">
                      {inv.invoice_number}
                    </td>
                    <td className="py-3 pr-4 text-slate-600">
                      {supplierMap.get(inv.supplier_id) ??
                        `#${inv.supplier_id}`}
                    </td>
                    <td className="py-3 pr-4 text-slate-600">
                      {inv.po_number ?? "—"}
                    </td>
                    <td className="py-3 pr-4 text-slate-600">
                      {inv.item_name ?? "—"}
                    </td>
                    <td className="py-3 pr-4 font-medium text-slate-900">
                      {formatINR(inv.amount)}
                    </td>
                    <td className="py-3">
                      <StatusBadge status={inv.status} />
                    </td>
                  </tr>
                ))}
                {filtered.length === 0 && (
                  <tr>
                    <td colSpan={6} className="py-6 text-center text-slate-500">
                      No matching invoices found.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {selectedInvoice && (
        <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
          <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <h2 className="text-base font-semibold text-slate-900">
              Purchase Order Comparison ({selectedInvoice.invoice_number})
            </h2>
            {detailLoading ? (
              <p className="mt-3 text-sm text-slate-500">Loading...</p>
            ) : detailError ? (
              <p className="mt-3 text-sm text-rose-600">{detailError}</p>
            ) : poData ? (
              <dl className="mt-4 grid grid-cols-2 gap-3 text-sm">
                <div>
                  <dt className="text-xs text-slate-500">PO Number</dt>
                  <dd className="font-medium">{poData.po_number}</dd>
                </div>
                <div>
                  <dt className="text-xs text-slate-500">PO Status</dt>
                  <dd>
                    <StatusBadge status={poData.status} />
                  </dd>
                </div>
                <div>
                  <dt className="text-xs text-slate-500">Item</dt>
                  <dd className="font-medium">{poData.item_name ?? "—"}</dd>
                </div>
                <div>
                  <dt className="text-xs text-slate-500">PO Total</dt>
                  <dd className="font-medium">
                    {formatINR(poData.total_amount)}
                  </dd>
                </div>
              </dl>
            ) : (
              <p className="mt-3 text-sm text-slate-500">
                No linked purchase order found.
              </p>
            )}
          </section>

          <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <h2 className="text-base font-semibold text-slate-900">
              Historical Duplicate Check
            </h2>
            {detailLoading ? (
              <p className="mt-3 text-sm text-slate-500">Checking...</p>
            ) : dupData ? (
              <div className="mt-4 space-y-2 text-sm">
                <p>
                  Assessment:{" "}
                  <span className="font-semibold">
                    {dupData.duplicate_assessment_status}
                  </span>
                </p>
                {dupData.matching_records.map((m) => (
                  <div
                    key={m.id}
                    className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs"
                  >
                    {m.invoice_number} • {formatINR(m.amount)} • Status:{" "}
                    <strong>{m.payment_status}</strong>
                  </div>
                ))}
              </div>
            ) : null}
          </section>
        </div>
      )}
    </DashboardShell>
  );
}
