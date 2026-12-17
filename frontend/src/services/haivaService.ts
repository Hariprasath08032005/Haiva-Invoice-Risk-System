import { apiFetch } from "@/services/api";
import {
  HaivaAgentType,
  HaivaChatResponse,
  HaivaSessionResponse,
  HaivaStatusResponse,
} from "@/types/haiva";

export function getHaivaStatus() {
  return apiFetch<HaivaStatusResponse>("/api/v1/haiva/status");
}

export function createHaivaSession(agentType: HaivaAgentType) {
  return apiFetch<HaivaSessionResponse>("/api/v1/haiva/sessions", {
    method: "POST",
    body: JSON.stringify({ agent_type: agentType }),
  });
}

export function sendHaivaMessage(
  sessionId: string,
  userId: string,
  message: string,
  agentType: HaivaAgentType
) {
  return apiFetch<HaivaChatResponse>("/api/v1/haiva/chat", {
    method: "POST",
    body: JSON.stringify({
      session_id: sessionId,
      user_id: userId,
      message,
      agent_type: agentType,
    }),
  });
}
