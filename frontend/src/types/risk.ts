export interface PaginatedResponse<T> {
  total: number;
  skip: number;
  limit: number;
  items: T[];
}

export interface Supplier {
  id: number;
  supplier_code: string;
  name: string;
  tax_id: string | null;
  email: string | null;
  ifsc: string | null;
  country: string | null;
  status: string;
  risk_score: number | null;
  bank_name: string | null;
  bank_account_last4: string | null;
  masked_bank_account: string | null;
  created_at: string;
  updated_at: string;
}

export interface Invoice {
  id: number;
  invoice_number: string;
  supplier_id: number;
  po_number: string | null;
  item_name: string | null;
  quantity: number | null;
  unit_price: string | null;
  subtotal: string | null;
  tax_rate: string | null;
  tax_amount: string | null;
  amount: string;
  currency: string;
  invoice_date: string | null;
  due_date: string | null;
  status: string;
  risk_level: string | null;
  created_at: string;
  updated_at: string;
}

export interface PurchaseOrder {
  id: number;
  po_number: string;
  supplier_id: number;
  item_name: string | null;
  quantity: number | null;
  unit_price: string | null;
  subtotal: string | null;
  tax_rate: string | null;
  tax_amount: string | null;
  total_amount: string;
  currency: string;
  order_date: string | null;
  status: string;
  created_at: string;
}

export interface HistoricalInvoiceMatch {
  id: number;
  invoice_number: string;
  supplier_id: number;
  amount: string;
  currency: string;
  invoice_date: string | null;
  payment_status: string;
}

export interface DuplicateCheckResponse {
  invoice_id: number;
  invoice_number: string;
  has_matching_records: boolean;
  duplicate_assessment_status: string;
  matching_records: HistoricalInvoiceMatch[];
}

export interface SupplierTransaction {
  id: number;
  transaction_ref: string;
  supplier_id: number;
  invoice_number: string | null;
  amount: string;
  currency: string;
  transaction_type: string;
  status: string | null;
  transaction_date: string | null;
  created_at: string;
}

export interface BankChangeHistory {
  id: number;
  supplier_id: number;
  previous_account_last4: string | null;
  new_account_last4: string;
  previous_ifsc: string | null;
  new_ifsc: string | null;
  bank_name: string | null;
  change_reason: string | null;
  verified: string;
  changed_at: string;
  masked_previous_account: string | null;
  masked_new_account: string | null;
}

export interface SupplierDocument {
  id: number;
  supplier_id: number;
  document_name: string;
  document_type: string;
  external_file_id: string | null;
  verification_status: string;
  uploaded_at: string;
}

export interface RiskInvestigation {
  id: number;
  investigation_code: string;
  invoice_id: number | null;
  supplier_id: number;
  overall_risk_level: string;
  risk_score: number | null;
  summary: string | null;
  recommendation: string | null;
  status: string;
  finance_review_status: string | null;
  finance_reviewed_by: string | null;
  finance_reviewed_at: string | null;
  finance_review_notes: string | null;
  second_person_review_status: string | null;
  second_person_reviewed_by: string | null;
  second_person_reviewed_at: string | null;
  second_person_review_notes: string | null;
  created_at: string;
}

export interface ReviewActionRequest {
  reviewer_name: string;
  review_decision: "reviewed" | "requires_follow_up";
  review_notes?: string | null;
}

export interface RiskInvestigationCreate {
  supplier_code: string;
  invoice_number?: string | null;
  overall_risk_level: string;
  summary: string;
  recommendation?: string | null;
  risk_score?: number | null;
  investigation_code?: string | null;
}

export function formatINR(amount: string | number | null | undefined): string {
  if (amount === null || amount === undefined || amount === "") {
    return "—";
  }
  const num = typeof amount === "string" ? Number(amount) : amount;
  if (Number.isNaN(num)) {
    return String(amount);
  }
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(num);
}
