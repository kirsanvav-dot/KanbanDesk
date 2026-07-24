import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { AppGate } from "@/components/AppGate";
import { initialData } from "@/lib/kanban";
import * as api from "@/lib/api";

vi.mock("@/lib/api");

const mockedApi = vi.mocked(api);

describe("AppGate", () => {
  beforeEach(() => {
    vi.resetAllMocks();
    mockedApi.fetchBoard.mockResolvedValue(initialData);
    mockedApi.saveBoard.mockImplementation(async (board) => board);
  });

  it("shows the login form when unauthenticated", async () => {
    mockedApi.fetchMe.mockResolvedValue(null);

    render(<AppGate />);

    expect(await screen.findByRole("heading", { name: "Sign in" })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Kanban Studio" })).not.toBeInTheDocument();
  });

  it("shows the board when already authenticated", async () => {
    mockedApi.fetchMe.mockResolvedValue({ username: "user" });

    render(<AppGate />);

    expect(await screen.findByRole("heading", { name: "Kanban Studio" })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Sign in" })).not.toBeInTheDocument();
  });

  it("logs in and shows the board", async () => {
    mockedApi.fetchMe.mockResolvedValue(null);
    mockedApi.login.mockResolvedValue({ username: "user" });

    render(<AppGate />);
    await screen.findByRole("heading", { name: "Sign in" });

    await userEvent.type(screen.getByLabelText("Username"), "user");
    await userEvent.type(screen.getByLabelText("Password"), "password");
    await userEvent.click(screen.getByRole("button", { name: /sign in/i }));

    await waitFor(() => {
      expect(screen.getByRole("heading", { name: "Kanban Studio" })).toBeInTheDocument();
    });
  });
});
