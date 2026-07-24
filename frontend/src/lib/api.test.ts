import { initialData } from "@/lib/kanban";
import { fetchBoard, saveBoard, sendChatMessage } from "@/lib/api";

describe("board api", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("fetchBoard returns board data", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => initialData,
    });

    const board = await fetchBoard();
    expect(board.columns).toHaveLength(5);
    expect(global.fetch).toHaveBeenCalledWith(
      "/api/board",
      expect.objectContaining({ credentials: "include" })
    );
  });

  it("saveBoard sends PUT with board json", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => initialData,
    });

    await saveBoard(initialData);

    expect(global.fetch).toHaveBeenCalledWith(
      "/api/board",
      expect.objectContaining({
        method: "PUT",
        body: JSON.stringify(initialData),
      })
    );
  });

  it("saveBoard throws on failure", async () => {
    global.fetch = vi.fn().mockResolvedValue({ ok: false });

    await expect(saveBoard(initialData)).rejects.toThrow("Failed to save board");
  });
});

describe("chat api", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("sendChatMessage posts message and history", async () => {
    const payload = { reply: "Done", board: initialData };
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => payload,
    });

    const result = await sendChatMessage("Hello", [
      { role: "user", content: "Earlier" },
      { role: "assistant", content: "Hi" },
    ]);

    expect(result).toEqual(payload);
    expect(global.fetch).toHaveBeenCalledWith(
      "/api/ai/chat",
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({
          message: "Hello",
          history: [
            { role: "user", content: "Earlier" },
            { role: "assistant", content: "Hi" },
          ],
        }),
      })
    );
  });

  it("sendChatMessage throws a clear error when AI is unavailable", async () => {
    global.fetch = vi.fn().mockResolvedValue({ status: 503, ok: false });

    await expect(sendChatMessage("Hello", [])).rejects.toThrow(
      "AI is not configured."
    );
  });
});
