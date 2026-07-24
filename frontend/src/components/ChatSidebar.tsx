"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import {
  sendChatMessage,
  type ChatMessage,
} from "@/lib/api";
import type { BoardData } from "@/lib/kanban";

type ChatSidebarProps = {
  open: boolean;
  onClose: () => void;
  onBoardUpdate: (board: BoardData) => void;
};

export const ChatSidebar = ({
  open,
  onClose,
  onBoardUpdate,
}: ChatSidebarProps) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [draft, setDraft] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = listRef.current;
    if (!el) {
      return;
    }
    el.scrollTop = el.scrollHeight;
  }, [messages, isSending, open]);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    const text = draft.trim();
    if (!text || isSending) {
      return;
    }

    setDraft("");
    setError(null);
    setIsSending(true);
    setMessages((prev) => [...prev, { role: "user", content: text }]);

    try {
      const history = messages;
      const response = await sendChatMessage(text, history);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: response.reply },
      ]);
      onBoardUpdate(response.board);
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Chat request failed.";
      setError(message);
      setMessages((prev) => prev.slice(0, -1));
      setDraft(text);
    } finally {
      setIsSending(false);
    }
  };

  if (!open) {
    return null;
  }

  return (
    <aside
      className="flex h-full w-full max-w-[380px] shrink-0 flex-col border-l border-[var(--stroke)] bg-white/95 shadow-[var(--shadow)] backdrop-blur"
      data-testid="chat-sidebar"
      aria-label="AI chat"
    >
      <div className="flex items-start justify-between gap-3 border-b border-[var(--stroke)] px-5 py-5">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.3em] text-[var(--primary-blue)]">
            Assistant
          </p>
          <h2 className="mt-2 font-display text-xl font-semibold text-[var(--navy-dark)]">
            AI Chat
          </h2>
          <p className="mt-1 text-sm text-[var(--gray-text)]">
            Ask to create, edit, or move cards.
          </p>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="rounded-full border border-[var(--stroke)] px-3 py-1.5 text-xs font-semibold uppercase tracking-wide text-[var(--gray-text)] transition hover:border-[var(--primary-blue)] hover:text-[var(--navy-dark)]"
          aria-label="Close chat"
        >
          Close
        </button>
      </div>

      <div
        ref={listRef}
        className="flex-1 space-y-3 overflow-y-auto px-5 py-4"
        data-testid="chat-messages"
      >
        {messages.length === 0 ? (
          <p className="rounded-2xl border border-dashed border-[var(--stroke)] bg-[var(--surface)] px-4 py-5 text-sm leading-6 text-[var(--gray-text)]">
            Try: &ldquo;Add a card called Ship docs to Backlog&rdquo;
          </p>
        ) : null}
        {messages.map((message, index) => (
          <div
            key={`${message.role}-${index}`}
            className={
              message.role === "user"
                ? "ml-6 rounded-2xl bg-[var(--primary-blue)] px-4 py-3 text-sm text-white"
                : "mr-6 rounded-2xl border border-[var(--stroke)] bg-[var(--surface)] px-4 py-3 text-sm text-[var(--navy-dark)]"
            }
            data-testid={`chat-message-${message.role}`}
          >
            {message.content}
          </div>
        ))}
        {isSending ? (
          <p
            className="mr-6 text-xs font-semibold uppercase tracking-[0.2em] text-[var(--gray-text)]"
            data-testid="chat-loading"
          >
            Thinking...
          </p>
        ) : null}
      </div>

      <form
        onSubmit={(event) => void handleSubmit(event)}
        className="border-t border-[var(--stroke)] px-5 py-4"
      >
        {error ? (
          <p
            className="mb-3 rounded-xl border border-[var(--stroke)] bg-white px-3 py-2 text-sm text-[var(--secondary-purple)]"
            role="alert"
          >
            {error}
          </p>
        ) : null}
        <label className="sr-only" htmlFor="chat-input">
          Message
        </label>
        <textarea
          id="chat-input"
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          rows={3}
          disabled={isSending}
          placeholder="Message the board assistant..."
          className="w-full resize-none rounded-2xl border border-[var(--stroke)] bg-white px-3 py-3 text-sm text-[var(--navy-dark)] outline-none focus:border-[var(--primary-blue)] disabled:opacity-60"
        />
        <button
          type="submit"
          disabled={isSending || !draft.trim()}
          className="mt-3 w-full rounded-full bg-[var(--secondary-purple)] px-4 py-3 text-xs font-semibold uppercase tracking-wide text-white transition disabled:cursor-not-allowed disabled:opacity-50"
        >
          {isSending ? "Sending..." : "Send"}
        </button>
      </form>
    </aside>
  );
};
