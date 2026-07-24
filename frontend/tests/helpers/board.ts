import type { Page } from "@playwright/test";

export function boardSavePromise(page: Page) {
  return page.waitForResponse(
    (response) =>
      response.url().includes("/api/board") &&
      response.request().method() === "PUT" &&
      response.ok(),
    { timeout: 15_000 }
  );
}

export async function waitForBoardSave(page: Page) {
  await boardSavePromise(page);
}
