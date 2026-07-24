import { initialData } from "@/lib/kanban";
import { fetchBoard, saveBoard } from "@/lib/api";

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
