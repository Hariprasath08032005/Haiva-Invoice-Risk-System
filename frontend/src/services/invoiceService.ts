import { apiFetch } from "@/services/api";
import {
  DuplicateCheckResponse,
  Invoice,
  PaginatedResponse,
  PurchaseOrder,
} from "@/types/risk";

export function getInvoices(skip = 0, limit = 50) {
  return apiFetch<PaginatedResponse<Invoice>>(
    `/api/v1/invoices?skip=${skip}&limit=${limit}`
  );
}

export function getInvoice(invoiceId: number) {
  return apiFetch<Invoice>(`/api/v1/invoices/${invoiceId}`);
}

export function getInvoicePurchaseOrder(invoiceId: number) {
  return apiFetch<PurchaseOrder>(`/api/v1/invoices/${invoiceId}/purchase-order`);
}

export function getInvoiceDuplicateCheck(invoiceId: number) {
  return apiFetch<DuplicateCheckResponse>(
    `/api/v1/invoices/${invoiceId}/duplicate-check`
  );
}
