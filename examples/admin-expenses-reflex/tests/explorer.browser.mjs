import assert from "node:assert/strict";
const { chromium } = await import(process.env.PLAYWRIGHT_MODULE || "playwright");
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
try {
  const context = await browser.newContext({ viewport: { width: 1440, height: 960 } });
  context.setDefaultTimeout(4500);
  const home = await context.newPage();
  await home.goto("http://127.0.0.1:3000/", { waitUntil: "networkidle" });
  async function openExpense(link, name) {
    const [page] = await Promise.all([context.waitForEvent("page"), link.click()]);
    await page.getByRole("heading", { name, exact: true }).waitFor();
    assert.equal(await page.evaluate(() => window.opener), null);
    return page;
  }
  for (const [name, value] of [["Annual budget", "725,000"], ["Actual cost", "243,100"],
                               ["Committed cost", "24,300"], ["Available budget", "457,600"]]) {
    const link = home.locator(".allocation-totals").getByRole("link", { name: new RegExp(name) });
    const page = await openExpense(link, name);
    assert.equal(await page.locator(".explorer-total").innerText(), "CHF " + value);
    await page.close();
  }
  const cloud = await openExpense(home.locator("#breakdown tbody tr").first().locator("td").nth(2), "Cloud services");
  const total = async value => cloud.getByRole("heading", { name: `CHF ${value}`, exact: true }).waitFor();
  await total("73,100");
  const department = cloud.getByLabel(/^Department/);
  const centre = cloud.getByLabel(/^Cost centre/);
  const category = cloud.getByLabel(/^Category/);
  assert.equal(await category.inputValue(), "Cloud services");
  await department.selectOption("Operations");
  await total("8,400");
  await centre.selectOption("Workplace");
  await total("5,400");
  await category.selectOption("Premises");
  await total("63,200");
  await category.selectOption("Cloud services");
  await department.selectOption("Technology");
  await total("64,700");
  assert.equal(await centre.inputValue(), "");
  assert.equal(await category.inputValue(), "Cloud services");
  assert.equal(await home.locator(".reading.actual strong").innerText(), "243,100");
  const records = cloud.locator(".entry-list");
  assert.deepEqual(await records.locator("thead th").allTextContents(),
    ["General ledger", "Transaction", "Period", "Party name", "Description", "Invoice", "Original amount", "Total amount (CHF)"]);
  assert(await cloud.locator(".currency-group .ranking").count() >= 3);
  const invoice = records.locator("tbody tr").first();
  const expand = invoice.getByRole("button");
  await expand.press("Enter");
  await records.locator(".invoice-detail").waitFor();
  assert.equal(await expand.getAttribute("aria-expanded"), "true");
  assert.equal(await invoice.getByRole("link").getAttribute("href"), "about:blank");
  await expand.press("Space");
  await records.locator(".invoice-detail").waitFor({ state: "hidden" });
  await records.getByLabel("Sort by").selectOption("Highest amount");
  await expand.click();
  await records.locator(".invoice-detail").waitFor();
  await cloud.getByRole("button", { name: "Committed cost" }).click();
  await cloud.getByRole("heading", { name: "CHF 9,300", exact: true }).waitFor();
  assert.equal(await cloud.locator(".entry-list tbody tr").count(), 1);
  await home.getByLabel("Through period").selectOption("2026-05");
  await home.locator(".allocation-totals").getByText("155,300", { exact: true }).waitFor();
  const software = await openExpense(home.locator(".budget-board").getByRole("link", { name: /Software/ }), "Software");
  assert.equal(await software.locator(".explorer-total").innerText(), "CHF 41,800");
  assert.equal(await cloud.locator(".explorer-total").innerText(), "CHF 9,300");
  assert.equal(await home.getByLabel("Through period").inputValue(), "2026-05");
  assert.equal(context.pages().length, 3);
  for (const page of [home, software, cloud]) {
    await page.setViewportSize({ width: 360, height: 800 });
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  }
  await software.emulateMedia({ reducedMotion: "reduce" });
  assert.equal(await software.locator(".rank-fill").first().evaluate(e => getComputedStyle(e).transitionDuration), "0s");
  console.log("Independent expenses, filtered budget, monthly snapshots, mobile and reduced motion passed.");
} finally {
  await browser.close();
}
