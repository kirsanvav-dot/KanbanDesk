import { expect, test, type Page } from "@playwright/test";
import { login } from "./helpers/auth";

async function mockChatReply(
  page: Page,
  options: {
    reply: string;
    mutateBoard?: (board: Record<string, unknown>) => void;
  }
) {
  await page.route("**/api/ai/chat", async (route) => {
    const boardResponse = await page.request.get("/api/board");
    const board = await boardResponse.json();

    if (options.mutateBoard) {
      options.mutateBoard(board);
      await page.request.put("/api/board", {
        data: board,
      });
    }

    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        reply: options.reply,
        board,
      }),
    });
  });
}

test("opens sidebar, sends message, and shows reply", async ({ page }) => {
  await mockChatReply(page, { reply: "Hello from mocked AI" });
  await login(page);

  await expect(page.getByTestId("chat-sidebar")).toBeVisible();
  await page.getByLabel("Message").fill("What is on the board?");
  await page.getByRole("button", { name: /^send$/i }).click();

  await expect(page.getByTestId("chat-message-user")).toHaveText(
    "What is on the board?"
  );
  await expect(page.getByTestId("chat-message-assistant")).toHaveText(
    "Hello from mocked AI"
  );
});

test("creates a card via chat and updates the board", async ({ page }) => {
  const cardTitle = `AI card ${Date.now()}`;

  await mockChatReply(page, {
    reply: `Added ${cardTitle} to Backlog.`,
    mutateBoard: (board) => {
      const data = board as {
        cards: Record<string, { id: string; title: string; details: string }>;
        columns: { id: string; cardIds: string[] }[];
      };
      const id = `card-ai-${Date.now()}`;
      data.cards[id] = {
        id,
        title: cardTitle,
        details: "Created by AI chat",
      };
      data.columns[0].cardIds.push(id);
    },
  });

  await login(page);
  await page.getByLabel("Message").fill(`Add a card called ${cardTitle} to Backlog`);
  await page.getByRole("button", { name: /^send$/i }).click();

  await expect(page.getByTestId("chat-message-assistant")).toContainText(cardTitle);
  await expect(
    page.getByTestId("column-col-backlog").getByText(cardTitle)
  ).toBeVisible();
});

test("drag and drop still works with sidebar open", async ({ page }) => {
  await login(page);
  await expect(page.getByTestId("chat-sidebar")).toBeVisible();

  const card = page.getByTestId("card-card-1");
  const targetColumn = page.getByTestId("column-col-discovery");
  const cardBox = await card.boundingBox();
  const columnBox = await targetColumn.boundingBox();
  if (!cardBox || !columnBox) {
    throw new Error("Unable to resolve drag coordinates.");
  }

  await page.mouse.move(
    cardBox.x + cardBox.width / 2,
    cardBox.y + cardBox.height / 2
  );
  await page.mouse.down();
  await page.mouse.move(
    columnBox.x + columnBox.width / 2,
    columnBox.y + 120,
    { steps: 12 }
  );
  await page.mouse.up();

  await expect(targetColumn.getByTestId("card-card-1")).toBeVisible();
});
