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

test("switches to account creation mode", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByRole("button", { name: "Create account", exact: true })).toBeVisible();
});

test("shows the PDF upload affordance", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("button", { name: /add a document/i })).toBeVisible();
  await expect(page.getByText("PDF up to 50 MB")).toBeVisible();
});

test("shows backend service status", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText(/services online|checking services|backend offline/i)).toBeVisible();
});

test("shows the evaluation cockpit", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Evaluation cockpit" })).toBeVisible();
  await expect(page.getByText("Hit rate@3")).toBeVisible();
  await expect(page.getByText("Citation coverage")).toBeVisible();
});

test("shows the document question controls", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("textbox", { name: "Ask your documents" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Search" })).toBeVisible();
});

test("renders a grounded answer with its citation", async ({ page }) => {
  await page.route("**/answer", async (route) => {
    await route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ answer: "Employees receive 18 days [1].", mode: "llm", citations: [{ filename: "policy.pdf", page_number: 4 }], evidence: [{ filename: "policy.pdf", page_number: 4, text: "Employees receive 18 days.", score: 0.88 }] }) });
  });
  await page.goto("/");
  await page.getByRole("textbox", { name: "Ask your documents" }).fill("What is the leave policy?");
  await page.getByRole("button", { name: "Search" }).click();
  await expect(page.getByText("Employees receive 18 days [1].")).toBeVisible();
  await expect(page.getByText("GROUNDED ANSWER · GEMINI")).toBeVisible();
  await expect(page.getByText("[1] policy.pdf · p. 4")).toBeVisible();
});
