"use client";

import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ChatSidebar } from "@/components/ChatSidebar";
import { initialData } from "@/lib/kanban";
import * as api from "@/lib/api";

vi.mock("@/lib/api");

describe("ChatSidebar", () => {
  const onClose = vi.fn();
  const onBoardUpdate = vi.fn();

  beforeEach(() => {
    vi.resetAllMocks();
  });

  it("renders nothing when closed", () => {
    const { container } = render(
      <ChatSidebar open={false} onClose={onClose} onBoardUpdate={onBoardUpdate} />
    );
    expect(container).toBeEmptyDOMElement();
  });

  it("renders empty state when open", () => {
    render(
      <ChatSidebar open onClose={onClose} onBoardUpdate={onBoardUpdate} />
    );
    expect(screen.getByRole("heading", { name: "AI Chat" })).toBeInTheDocument();
    expect(screen.getByText(/add a card called ship docs/i)).toBeInTheDocument();
  });

  it("sends a message and shows the reply", async () => {
    vi.mocked(api.sendChatMessage).mockResolvedValue({
      reply: "Added the card.",
      board: initialData,
    });

    render(
      <ChatSidebar open onClose={onClose} onBoardUpdate={onBoardUpdate} />
    );

    await userEvent.type(
      screen.getByLabelText("Message"),
      "Add a card called Ship docs to Backlog"
    );
    await userEvent.click(screen.getByRole("button", { name: /^send$/i }));

    expect(await screen.findByText("Add a card called Ship docs to Backlog")).toBeInTheDocument();
    expect(await screen.findByText("Added the card.")).toBeInTheDocument();
    expect(api.sendChatMessage).toHaveBeenCalledWith(
      "Add a card called Ship docs to Backlog",
      []
    );
    expect(onBoardUpdate).toHaveBeenCalledWith(initialData);
  });

  it("shows an error and restores the draft on failure", async () => {
    vi.mocked(api.sendChatMessage).mockRejectedValue(
      new Error("AI is not configured.")
    );

    render(
      <ChatSidebar open onClose={onClose} onBoardUpdate={onBoardUpdate} />
    );

    await userEvent.type(screen.getByLabelText("Message"), "Hello");
    await userEvent.click(screen.getByRole("button", { name: /^send$/i }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "AI is not configured."
    );
    expect(screen.getByLabelText("Message")).toHaveValue("Hello");
    expect(screen.queryByTestId("chat-message-user")).not.toBeInTheDocument();
    expect(onBoardUpdate).not.toHaveBeenCalled();
  });

  it("closes when the close button is clicked", async () => {
    render(
      <ChatSidebar open onClose={onClose} onBoardUpdate={onBoardUpdate} />
    );

    await userEvent.click(screen.getByRole("button", { name: /close chat/i }));
    expect(onClose).toHaveBeenCalled();
  });

  it("includes prior turns in history on the next send", async () => {
    vi.mocked(api.sendChatMessage)
      .mockResolvedValueOnce({
        reply: "First reply",
        board: initialData,
      })
      .mockResolvedValueOnce({
        reply: "Second reply",
        board: initialData,
      });

    render(
      <ChatSidebar open onClose={onClose} onBoardUpdate={onBoardUpdate} />
    );

    await userEvent.type(screen.getByLabelText("Message"), "First");
    await userEvent.click(screen.getByRole("button", { name: /^send$/i }));
    await screen.findByText("First reply");

    await userEvent.type(screen.getByLabelText("Message"), "Second");
    await userEvent.click(screen.getByRole("button", { name: /^send$/i }));
    await screen.findByText("Second reply");

    await waitFor(() => {
      expect(api.sendChatMessage).toHaveBeenLastCalledWith("Second", [
        { role: "user", content: "First" },
        { role: "assistant", content: "First reply" },
      ]);
    });
  });
});
