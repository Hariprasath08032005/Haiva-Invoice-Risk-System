"use client";

import { KeyboardEvent, useEffect, useRef, useState } from "react";
import { DashboardShell } from "@/components/DashboardShell";
import {
  createHaivaSession,
  sendHaivaMessage,
} from "@/services/haivaService";
import { saveInvestigation } from "@/services/investigationService";
import { HaivaAgentType } from "@/types/haiva";

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
}

interface AgentConversation {
  sessionId: string | null;
  userId: string | null;
  messages: ChatMessage[];
  error: string | null;
  failedMessage: string | null;
}

const INITIAL_CONVERSATION: AgentConversation = {
  sessionId: null,
  userId: null,
  messages: [],
  error: null,
  failedMessage: null,
};

const AGENTS: { id: HaivaAgentType; label: string }[] = [
  { id: "coordinator", label: "Risk Investigation Coordinator" },
  { id: "invoice", label: "Invoice Verification" },
  { id: "supplier", label: "Supplier Risk Verification" },
];

function isEligibleConsolidatedReport(
  agent: HaivaAgentType,
  content: string
): boolean {
  if (agent !== "coordinator") return false;
  const lower = content.toLowerCase();
  const hasInvoice =
    lower.includes("invoice verification") || lower.includes("invoice summary");
  const hasSupplier =
    lower.includes("supplier risk verification") ||
    lower.includes("supplier summary");
  const isPromptOrWelcome =
    lower.includes("please choose which one to start with") ||
    lower.includes("reply yes") ||
    lower.includes("let's begin the investigation");
  return hasInvoice && hasSupplier && !isPromptOrWelcome;
}

function extractReportMetadata(content: string): {
  invoiceNumber: string | null;
  supplierCode: string | null;
  riskLevel: string;
} {
  const invMatch = content.match(/\bINV-\d{4}-\d+\b/i);
  const supMatch = content.match(/\bSUP\d+\b/i);
  const lower = content.toLowerCase();
  let riskLevel = "High";
  if (lower.includes("overall risk: low") || lower.includes("low risk")) {
    riskLevel = "Low";
  } else if (
    lower.includes("overall risk: medium") ||
    lower.includes("medium risk")
  ) {
    riskLevel = "Medium";
  }
  return {
    invoiceNumber: invMatch ? invMatch[0].toUpperCase() : null,
    supplierCode: supMatch ? supMatch[0].toUpperCase() : null,
    riskLevel,
  };
}

export default function ChatPage() {
  const [selectedAgent, setSelectedAgent] =
    useState<HaivaAgentType>("coordinator");
  const [conversations, setConversations] = useState<
    Record<HaivaAgentType, AgentConversation>
  >({
    coordinator: { ...INITIAL_CONVERSATION },
    invoice: { ...INITIAL_CONVERSATION },
    supplier: { ...INITIAL_CONVERSATION },
  });
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [savingMessageId, setSavingMessageId] = useState<string | null>(null);
  const [savedByMessageId, setSavedByMessageId] = useState<
    Record<string, string>
  >({});
  const [saveErrorByMessageId, setSaveErrorByMessageId] = useState<
    Record<string, string>
  >({});
  const bottomRef = useRef<HTMLDivElement | null>(null);

  const activeConv = conversations[selectedAgent];
  const currentAgent =
    AGENTS.find((a) => a.id === selectedAgent) ?? AGENTS[0];
  const isConnected = Boolean(activeConv.sessionId && activeConv.userId);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [activeConv.messages, sending]);

  function updateAgentConv(
    agent: HaivaAgentType,
    updater: (prev: AgentConversation) => AgentConversation
  ) {
    setConversations((prev) => ({
      ...prev,
      [agent]: updater(prev[agent]),
    }));
  }

  function handleNewConversation() {
    if (sending) return;
    updateAgentConv(selectedAgent, () => ({ ...INITIAL_CONVERSATION }));
  }

  async function executeSend(messageText: string, appendUserMessage: boolean) {
    if (!messageText || sending) return;

    const targetAgent = selectedAgent;
    const convSnapshot = conversations[targetAgent];

    if (appendUserMessage) {
      const userMsg: ChatMessage = {
        id: `${Date.now()}-user`,
        role: "user",
        content: messageText,
        timestamp: new Date().toLocaleTimeString(),
      };
      updateAgentConv(targetAgent, (prev) => ({
        ...prev,
        messages: [...prev.messages, userMsg],
        error: null,
        failedMessage: null,
      }));
      setInput("");
    } else {
      updateAgentConv(targetAgent, (prev) => ({
        ...prev,
        error: null,
        failedMessage: null,
      }));
    }

    setSending(true);

    try {
      let activeSessionId = convSnapshot.sessionId;
      let activeUserId = convSnapshot.userId;

      if (!activeSessionId || !activeUserId) {
        try {
          const sess = await createHaivaSession(targetAgent);
          if (!sess.sessionId || !sess.userId) {
            throw new Error(
              "Session creation did not return a valid sessionId and userId."
            );
          }
          activeSessionId = sess.sessionId;
          activeUserId = sess.userId;
          updateAgentConv(targetAgent, (prev) => ({
            ...prev,
            sessionId: activeSessionId,
            userId: activeUserId,
          }));
        } catch (sessErr) {
          const msg =
            sessErr instanceof Error
              ? `Session creation failed: ${sessErr.message}`
              : "Session creation failed.";
          updateAgentConv(targetAgent, (prev) => ({
            ...prev,
            error: msg,
            failedMessage: messageText,
          }));
          return;
        }
      }

      try {
        const chatRes = await sendHaivaMessage(
          activeSessionId,
          activeUserId,
          messageText,
          targetAgent
        );

        const replyText =
          typeof chatRes.response === "string" && chatRes.response.trim()
            ? chatRes.response
            : "No response text returned by Haiva agent.";

        const assistantMsg: ChatMessage = {
          id: `${Date.now()}-assistant`,
          role: "assistant",
          content: replyText,
          timestamp: new Date().toLocaleTimeString(),
        };

        updateAgentConv(targetAgent, (prev) => ({
          ...prev,
          messages: [...prev.messages, assistantMsg],
        }));
      } catch (chatErr) {
        const msg =
          chatErr instanceof Error
            ? `Message failed: ${chatErr.message}`
            : "Failed to send message to Haiva agent.";
        updateAgentConv(targetAgent, (prev) => ({
          ...prev,
          error: msg,
          failedMessage: messageText,
        }));
      }
    } finally {
      setSending(false);
    }
  }

  function handleSend() {
    const trimmed = input.trim();
    if (!trimmed) return;
    void executeSend(trimmed, true);
  }

  function handleRetry() {
    if (!activeConv.failedMessage || sending) return;
    void executeSend(activeConv.failedMessage, false);
  }

  function handleKeyDown(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  async function handleSaveReport(msg: ChatMessage) {
    if (savingMessageId || savedByMessageId[msg.id]) return;

    const { invoiceNumber, supplierCode, riskLevel } = extractReportMetadata(
      msg.content
    );
    if (!supplierCode) {
      setSaveErrorByMessageId((prev) => ({
        ...prev,
        [msg.id]:
          "Could not reliably identify supplier code (e.g. SUP001) from this report.",
      }));
      return;
    }

    setSavingMessageId(msg.id);
    setSaveErrorByMessageId((prev) => {
      const next = { ...prev };
      delete next[msg.id];
      return next;
    });

    try {
      const saved = await saveInvestigation({
        supplier_code: supplierCode,
        invoice_number: invoiceNumber,
        overall_risk_level: riskLevel,
        summary: msg.content,
        recommendation:
          "Human finance review and second-person approval required",
      });
      setSavedByMessageId((prev) => ({
        ...prev,
        [msg.id]: saved.investigation_code,
      }));
    } catch (err) {
      setSaveErrorByMessageId((prev) => ({
        ...prev,
        [msg.id]:
          err instanceof Error
            ? err.message
            : "Failed to save investigation report.",
      }));
    } finally {
      setSavingMessageId(null);
    }
  }

  return (
    <DashboardShell
      title="AI Investigation Chat"
      breadcrumb="AI Investigation Chat"
    >
      <div className="flex h-[calc(100vh-9rem)] flex-col rounded-xl border border-slate-200 bg-white shadow-xs">
        {/* Chat Header & Agent Selector */}
        <div className="flex flex-col gap-3 border-b border-slate-200 p-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-base font-semibold text-slate-900">
              AI Investigation Chat
            </h2>
            <p className="text-xs text-slate-500">
              Investigate invoices and supplier risks using Haiva AI agents.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <span
              className={`rounded-full px-2.5 py-1 text-xs font-medium ring-1 ring-inset ${
                isConnected
                  ? "bg-emerald-50 text-emerald-700 ring-emerald-600/20"
                  : "bg-slate-100 text-slate-600 ring-slate-500/20"
              }`}
            >
              {isConnected ? "Connected" : "Not started"}
            </span>
            <span className="rounded-full bg-sky-50 px-3 py-1 text-xs font-medium text-sky-800 ring-1 ring-inset ring-sky-600/20">
              {currentAgent.label}
            </span>
            <select
              value={selectedAgent}
              disabled={sending}
              onChange={(e) =>
                setSelectedAgent(e.target.value as HaivaAgentType)
              }
              aria-label="Select Haiva Agent"
              className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 focus:border-sky-500 focus:outline-none disabled:bg-slate-100"
            >
              {AGENTS.map((agent) => (
                <option key={agent.id} value={agent.id}>
                  {agent.label} ({agent.id})
                </option>
              ))}
            </select>
            <button
              type="button"
              onClick={handleNewConversation}
              disabled={sending}
              className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50"
            >
              New Conversation
            </button>
          </div>
        </div>

        {/* Error Banner with Retry */}
        {activeConv.error && (
          <div className="flex items-center justify-between gap-3 border-b border-rose-200 bg-rose-50 px-4 py-2.5 text-xs text-rose-800">
            <span>
              <strong>Error:</strong> {activeConv.error}
            </span>
            {activeConv.failedMessage && (
              <button
                type="button"
                onClick={handleRetry}
                disabled={sending}
                className="shrink-0 rounded-md bg-rose-700 px-3 py-1 text-xs font-medium text-white hover:bg-rose-800 disabled:opacity-50"
              >
                Retry
              </button>
            )}
          </div>
        )}

        {/* Conversation Area */}
        <div className="flex-1 space-y-4 overflow-y-auto p-4">
          {activeConv.messages.length === 0 ? (
            <div className="flex h-full items-center justify-center">
              <div className="max-w-md rounded-xl border border-dashed border-slate-300 bg-slate-50 p-6 text-center">
                <p className="text-sm font-semibold text-slate-800">
                  Start an AI Risk Investigation
                </p>
                <p className="mt-2 text-xs leading-relaxed text-slate-500">
                  Active agent: <strong>{currentAgent.label}</strong>. Type a
                  message below to start a session. High-risk findings always
                  require authorized human finance review.
                </p>
              </div>
            </div>
          ) : (
            activeConv.messages.map((msg) => (
              <div
                key={msg.id}
                className={`flex ${
                  msg.role === "user" ? "justify-end" : "justify-start"
                }`}
              >
                <div
                  className={`max-w-[80%] rounded-xl px-4 py-2.5 text-sm shadow-xs ${
                    msg.role === "user"
                      ? "bg-sky-600 text-white"
                      : "border border-slate-200 bg-slate-50 text-slate-800"
                  }`}
                >
                  <p className="whitespace-pre-wrap break-words">
                    {msg.content}
                  </p>
                  <p
                    className={`mt-1 text-[10px] ${
                      msg.role === "user" ? "text-sky-100" : "text-slate-400"
                    }`}
                  >
                    {msg.timestamp}
                  </p>
                  {msg.role === "assistant" &&
                    isEligibleConsolidatedReport(selectedAgent, msg.content) && (
                      <div className="mt-3 border-t border-slate-200 pt-2.5">
                        {savedByMessageId[msg.id] ? (
                          <p className="text-xs font-medium text-emerald-700">
                            Saved as {savedByMessageId[msg.id]}
                          </p>
                        ) : (
                          <button
                            type="button"
                            onClick={() => void handleSaveReport(msg)}
                            disabled={savingMessageId === msg.id}
                            className="rounded-md bg-slate-800 px-3 py-1.5 text-xs font-medium text-white hover:bg-slate-900 disabled:cursor-not-allowed disabled:bg-slate-400"
                          >
                            {savingMessageId === msg.id
                              ? "Saving..."
                              : "Save Investigation Report"}
                          </button>
                        )}
                        {saveErrorByMessageId[msg.id] && (
                          <p className="mt-1.5 text-xs text-rose-700">
                            {saveErrorByMessageId[msg.id]}
                          </p>
                        )}
                      </div>
                    )}
                </div>
              </div>
            ))
          )}
          {sending && (
            <div className="flex justify-start">
              <div className="rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-xs text-slate-500">
                Waiting for Haiva agent response...
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {/* Message Composer */}
        <div className="border-t border-slate-200 p-4">
          <div className="flex flex-col gap-2 sm:flex-row sm:items-end">
            <textarea
              rows={2}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={sending}
              placeholder="Ask about INV-2026-001, SUP001, or request a risk investigation... (Enter to send, Shift+Enter for new line)"
              className="w-full resize-none rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-sky-500 focus:outline-none disabled:bg-slate-50"
            />
            <button
              type="button"
              onClick={handleSend}
              disabled={!input.trim() || sending}
              className="rounded-lg bg-sky-600 px-5 py-2.5 text-sm font-medium text-white transition-colors hover:bg-sky-700 disabled:cursor-not-allowed disabled:bg-slate-300"
            >
              {sending ? "Sending..." : "Send"}
            </button>
          </div>
        </div>
      </div>
    </DashboardShell>
  );
}
