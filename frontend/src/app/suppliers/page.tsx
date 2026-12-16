"use client";

import { useEffect, useMemo, useState } from "react";
import { DashboardShell } from "@/components/DashboardShell";
import { StatusBadge } from "@/components/StatusBadge";
import {
  getSupplierBankHistory,
  getSupplierDocuments,
  getSuppliers,
  getSupplierTransactions,
} from "@/services/supplierService";
import {
  BankChangeHistory,
  formatINR,
  Supplier,
  SupplierDocument,
  SupplierTransaction,
} from "@/types/risk";

export default function SuppliersPage() {
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");

  const [selectedSupplier, setSelectedSupplier] = useState<Supplier | null>(
    null
  );
  const [transactions, setTransactions] = useState<SupplierTransaction[]>([]);
  const [bankHistory, setBankHistory] = useState<BankChangeHistory[]>([]);
  const [documents, setDocuments] = useState<SupplierDocument[]>([]);
  const [detailLoading, setDetailLoading] = useState(false);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        setLoading(true);
        setError(null);
        const res = await getSuppliers(0, 50);
        if (!active) return;
        setSuppliers(res.items);
      } catch (err) {
        if (!active) return;
        setError(
          err instanceof Error ? err.message : "Failed to load suppliers."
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

  const filtered = useMemo(() => {
    return suppliers.filter(
      (sup) =>
        sup.supplier_code.toLowerCase().includes(search.toLowerCase()) ||
        sup.name.toLowerCase().includes(search.toLowerCase()) ||
        (sup.tax_id ?? "").toLowerCase().includes(search.toLowerCase()) ||
        (sup.ifsc ?? "").toLowerCase().includes(search.toLowerCase())
    );
  }, [suppliers, search]);

  async function handleSelectSupplier(sup: Supplier) {
    setSelectedSupplier(sup);
    setDetailLoading(true);
    try {
      const [txnRes, bankRes, docRes] = await Promise.all([
        getSupplierTransactions(sup.id),
        getSupplierBankHistory(sup.id),
        getSupplierDocuments(sup.id),
      ]);
      setTransactions(txnRes.items);
      setBankHistory(bankRes.items);
      setDocuments(docRes.items);
    } finally {
      setDetailLoading(false);
    }
  }

  return (
    <DashboardShell title="Suppliers" breadcrumb="Suppliers">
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
            placeholder="Search by Supplier ID, Name, GSTIN, or IFSC..."
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-sky-500 focus:outline-none sm:max-w-sm"
          />
          <p className="text-xs text-slate-500">
            Bank account numbers are masked and never exposed in full.
          </p>
        </div>

        {loading ? (
          <p className="py-8 text-center text-sm text-slate-500">
            Loading suppliers...
          </p>
        ) : (
          <div className="mt-5 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                  <th className="pb-3 pr-4">Supplier ID</th>
                  <th className="pb-3 pr-4">Supplier Name</th>
                  <th className="pb-3 pr-4">GSTIN</th>
                  <th className="pb-3 pr-4">IFSC</th>
                  <th className="pb-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filtered.map((sup) => (
                  <tr
                    key={sup.id}
                    onClick={() => handleSelectSupplier(sup)}
                    className="cursor-pointer hover:bg-slate-50"
                  >
                    <td className="py-3 pr-4 font-medium text-sky-700">
                      {sup.supplier_code}
                    </td>
                    <td className="py-3 pr-4 text-slate-700">{sup.name}</td>
                    <td className="py-3 pr-4 font-mono text-xs text-slate-600">
                      {sup.tax_id ?? "—"}
                    </td>
                    <td className="py-3 pr-4 font-mono text-xs text-slate-600">
                      {sup.ifsc ?? "—"}
                    </td>
                    <td className="py-3">
                      <StatusBadge status={sup.status} />
                    </td>
                  </tr>
                ))}
                {filtered.length === 0 && (
                  <tr>
                    <td colSpan={5} className="py-6 text-center text-slate-500">
                      No matching suppliers found.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {selectedSupplier && (
        <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
          <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <h2 className="text-base font-semibold text-slate-900">
              Transactions ({selectedSupplier.supplier_code})
            </h2>
            {detailLoading ? (
              <p className="mt-3 text-sm text-slate-500">Loading...</p>
            ) : transactions.length === 0 ? (
              <p className="mt-3 text-sm text-slate-500">
                No transactions found.
              </p>
            ) : (
              <ul className="mt-4 space-y-2 text-xs">
                {transactions.map((t) => (
                  <li
                    key={t.id}
                    className="flex items-center justify-between rounded-lg border border-slate-100 bg-slate-50 p-3"
                  >
                    <span>
                      <strong>{t.transaction_ref}</strong> •{" "}
                      {t.invoice_number ?? "—"}
                    </span>
                    <span className="font-semibold">
                      {formatINR(t.amount)} ({t.status ?? "—"})
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <h2 className="text-base font-semibold text-slate-900">
              Bank Change History (Masked)
            </h2>
            {detailLoading ? (
              <p className="mt-3 text-sm text-slate-500">Loading...</p>
            ) : bankHistory.length === 0 ? (
              <p className="mt-3 text-sm text-slate-500">
                No bank changes recorded.
              </p>
            ) : (
              <ul className="mt-4 space-y-2 text-xs">
                {bankHistory.map((b) => (
                  <li
                    key={b.id}
                    className="rounded-lg border border-slate-100 bg-slate-50 p-3"
                  >
                    <p>
                      Account: {b.masked_previous_account ?? "—"} →{" "}
                      <strong>{b.masked_new_account ?? "—"}</strong>
                    </p>
                    <p className="mt-1 text-slate-600">
                      IFSC: {b.previous_ifsc ?? "—"} → {b.new_ifsc ?? "—"}
                    </p>
                    <p className="mt-1 text-slate-600">
                      Verification:{" "}
                      <strong>
                        {b.verified.toLowerCase() === "verified"
                          ? "Verified"
                          : "Not Verified"}
                      </strong>{" "}
                      • Change status: <strong>{b.verified}</strong>
                    </p>
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs lg:col-span-2">
            <h2 className="text-base font-semibold text-slate-900">
              Supplier Documents ({selectedSupplier.supplier_code})
            </h2>
            {detailLoading ? (
              <p className="mt-3 text-sm text-slate-500">Loading...</p>
            ) : documents.length === 0 ? (
              <p className="mt-3 text-sm text-slate-500">
                No supplier documents have been saved in the database.
              </p>
            ) : (
              <ul className="mt-4 space-y-2 text-xs">
                {documents.map((doc) => (
                  <li
                    key={doc.id}
                    className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-100 bg-slate-50 p-3"
                  >
                    <div>
                      <p className="font-semibold text-slate-900">
                        {doc.document_name}
                      </p>
                      <p className="mt-0.5 text-slate-600">
                        Type: {doc.document_type || "—"} • Uploaded:{" "}
                        {doc.uploaded_at
                          ? new Date(doc.uploaded_at).toLocaleDateString()
                          : "—"}
                      </p>
                    </div>
                    <StatusBadge status={doc.verification_status} />
                  </li>
                ))}
              </ul>
            )}
          </section>
        </div>
      )}
    </DashboardShell>
  );
}
