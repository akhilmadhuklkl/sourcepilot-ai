import { expect, test } from "@playwright/test";

test("renders the SourcePilot research workspace", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveTitle("SourcePilot AI");
  await expect(page.getByRole("heading", { name: "Good morning, Akhil" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Document room" })).toBeVisible();
  await expect(page.getByText("What would you like to find?")).toBeVisible();
});

test("shows authentication controls", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByPlaceholder("Email")).toBeVisible();
  await expect(page.getByRole("button", { name: /sign in/i })).toBeVisible();
});
