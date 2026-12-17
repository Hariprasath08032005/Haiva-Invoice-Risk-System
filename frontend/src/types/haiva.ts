export type HaivaAgentType = "coordinator" | "invoice" | "supplier";

export interface HaivaStatusResponse {
  configured: boolean;
  has_base_url: boolean;
  has_api_key: boolean;
  has_p_key: boolean;
  agents_configured: Record<string, boolean>;
}

export interface HaivaSessionResponse {
  sessionId: string | null;
  userId: string | null;
  agentId: string | null;
  statusCode: number | null;
}

export interface HaivaChatResponse {
  response: string | null;
  agentId: string | null;
  sessionId: string | null;
  userId: string | null;
  timestamp: number | string | null;
  statusCode: number | null;
}
