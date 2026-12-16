import { apiFetch } from "@/services/api";
import { PaginatedResponse, RiskInvestigation } from "@/types/risk";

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
