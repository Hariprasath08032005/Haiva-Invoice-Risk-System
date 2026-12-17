import { apiFetch } from "@/services/api";
import {
  PaginatedResponse,
  ReviewActionRequest,
  RiskInvestigation,
  RiskInvestigationCreate,
} from "@/types/risk";

export function getInvestigations(skip = 0, limit = 50) {
  return apiFetch<PaginatedResponse<RiskInvestigation>>(
    `/api/v1/investigations?skip=${skip}&limit=${limit}`
  );
}

export function getInvestigation(investigationId: number) {
  return apiFetch<RiskInvestigation>(
    `/api/v1/investigations/${investigationId}`
  );
}

export function saveInvestigation(payload: RiskInvestigationCreate) {
  return apiFetch<RiskInvestigation>("/api/v1/investigations", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function submitFinanceReview(
  investigationId: number,
  payload: ReviewActionRequest
) {
  return apiFetch<RiskInvestigation>(
    `/api/v1/investigations/${investigationId}/finance-review`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    }
  );
}

export function submitSecondPersonReview(
  investigationId: number,
  payload: ReviewActionRequest
) {
  return apiFetch<RiskInvestigation>(
    `/api/v1/investigations/${investigationId}/second-person-review`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    }
  );
}
