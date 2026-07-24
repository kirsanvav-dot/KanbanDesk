import { expect, test } from "@playwright/test";
import { login } from "./helpers/auth";
import { boardSavePromise } from "./helpers/board";

test("persists a new card after reload", async ({ page }) => {
  const cardTitle = `Persisted card ${Date.now()}`;
  await login(page);

  const firstColumn = page.locator('[data-testid^="column-"]').first();
  await firstColumn.getByRole("button", { name: /add a card/i }).click();
  await firstColumn.getByPlaceholder("Card title").fill(cardTitle);
  const savePromise = boardSavePromise(page);
  await firstColumn.getByRole("button", { name: /add card/i }).click();
  await savePromise;
  await expect(firstColumn.getByText(cardTitle)).toBeVisible();

  await page.reload();
  await expect(page.getByRole("heading", { name: "Kanban Studio" })).toBeVisible();
  await expect(page.getByText(cardTitle)).toBeVisible();
});

test("persists column rename after reload", async ({ page }) => {
  const columnTitle = `Renamed ${Date.now()}`;
  await login(page);

  const firstColumn = page.locator('[data-testid^="column-"]').first();
  const input = firstColumn.getByLabel("Column title");
  const savePromise = boardSavePromise(page);
  await input.fill(columnTitle);
  await savePromise;

  await page.reload();
  await expect(firstColumn.getByLabel("Column title")).toHaveValue(columnTitle);
});

test("persists card edit after reload", async ({ page }) => {
  const cardTitle = `Editable card ${Date.now()}`;
  const updatedTitle = `Edited card ${Date.now()}`;
  await login(page);

  const backlog = page.getByTestId("column-col-backlog");
  await backlog.getByRole("button", { name: /add a card/i }).click();
  await backlog.getByPlaceholder("Card title").fill(cardTitle);
  let savePromise = boardSavePromise(page);
  await backlog.getByRole("button", { name: /add card/i }).click();
  await savePromise;

  const card = backlog.locator('[data-testid^="card-card-"]').filter({ hasText: cardTitle });
  const cardTestId = await card.getAttribute("data-testid");
  if (!cardTestId) {
    throw new Error("Card is missing data-testid.");
  }
  await card.getByRole("button", { name: /^edit /i }).click();

  // Title moves into an input in edit mode, so hasText no longer matches.
  const editingCard = backlog.getByTestId(cardTestId);
  await editingCard.getByLabel("Card title").fill(updatedTitle);
  savePromise = boardSavePromise(page);
  await editingCard.getByRole("button", { name: /^save$/i }).click();
  await savePromise;

  await page.reload();
  await expect(page.getByText(updatedTitle)).toBeVisible();
});

test("persists card move after reload", async ({ page }) => {
  const cardTitle = `Movable card ${Date.now()}`;
  await login(page);

  const backlog = page.getByTestId("column-col-backlog");
  const targetColumn = page.getByTestId("column-col-discovery");

  await backlog.getByRole("button", { name: /add a card/i }).click();
  await backlog.getByPlaceholder("Card title").fill(cardTitle);
  let savePromise = boardSavePromise(page);
  await backlog.getByRole("button", { name: /add card/i }).click();
  await savePromise;

  const card = backlog.locator('[data-testid^="card-card-"]').filter({ hasText: cardTitle });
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
  savePromise = boardSavePromise(page);
  await page.mouse.up();
  await savePromise;
  await expect(targetColumn.getByText(cardTitle)).toBeVisible();

  await page.reload();
  await expect(page.getByTestId("column-col-discovery").getByText(cardTitle)).toBeVisible();
});
