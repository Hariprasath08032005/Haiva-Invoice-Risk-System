import { apiFetch } from "@/services/api";
import {
  BankChangeHistory,
  PaginatedResponse,
  Supplier,
  SupplierDocument,
  SupplierTransaction,
} from "@/types/risk";

export function getSuppliers(skip = 0, limit = 50) {
  return apiFetch<PaginatedResponse<Supplier>>(
    `/api/v1/suppliers?skip=${skip}&limit=${limit}`
  );
}

export function getSupplier(supplierId: number) {
  return apiFetch<Supplier>(`/api/v1/suppliers/${supplierId}`);
}

export function getSupplierTransactions(supplierId: number, skip = 0, limit = 50) {
  return apiFetch<PaginatedResponse<SupplierTransaction>>(
    `/api/v1/suppliers/${supplierId}/transactions?skip=${skip}&limit=${limit}`
  );
}

export function getSupplierBankHistory(supplierId: number, skip = 0, limit = 50) {
  return apiFetch<PaginatedResponse<BankChangeHistory>>(
    `/api/v1/suppliers/${supplierId}/bank-history?skip=${skip}&limit=${limit}`
  );
}

export function getSupplierDocuments(supplierId: number, skip = 0, limit = 50) {
  return apiFetch<PaginatedResponse<SupplierDocument>>(
    `/api/v1/suppliers/${supplierId}/documents?skip=${skip}&limit=${limit}`
  );
}
