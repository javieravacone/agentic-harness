import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
const { chromium } = await import(process.env.PLAYWRIGHT_MODULE || "playwright");
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
try {
  const context = await browser.newContext({ viewport: { width: 1366, height: 900 },
                                            permissions: ["clipboard-write", "clipboard-read"] });
  context.setDefaultTimeout(5000);
  const home = await context.newPage();
  await home.goto("http://127.0.0.1:3000/", { waitUntil: "networkidle" });
  const open = async (target, value) => {
    const [page] = await Promise.all([context.waitForEvent("page"), target.click()]);
    await page.locator(".explorer-total").waitFor();
    assert.equal(await page.locator(".explorer-total").innerText(), `CHF ${value}`);
    assert.equal(await page.evaluate(() => window.opener), null);
    return page;
  };
  const row = home.locator(".allocation").filter({ hasText: "Cloud services" });
  const balance = await open(row.locator(".balance b"), "−4,300");
  assert.match(await balance.locator(".reconciliation").innerText(), /6,200/);
  await balance.getByText("Operations", { exact: true }).first().click();
  const workplace = balance.locator(".centre-row").filter({ hasText: "Workplace" });
  const columns = await balance.locator(".unit-grid").evaluateAll(rows => rows.map(row =>
    Math.round(row.lastElementChild.getBoundingClientRect().right)));
  assert.equal(new Set(columns).size, 1, "Amounts must align with the available column");
  await (await open(workplace.getByText("750", { exact: true }), "750")).close();
  await balance.close();
  for (const v of ["79,300", "10,500", "73,100"]) {
    await (await open(row.getByText(v, { exact: false }).first(), v)).close();
  }
  const matrix = home.locator(".matrix tbody tr").filter({ hasText: "Cloud services" }).first();
  for (const v of ["63,500", "+9,600"]) {
    await (await open(matrix.getByText(v, { exact: true }), v)).close();
  }
  console.log("Scoped metric destinations, reconciliation and department drilldown passed.");
  const detail = await open(row.locator("strong"), "73,100");
  const total = async (value, page = detail) =>
    page.getByRole("heading", { name: `CHF ${value}`, exact: true }).waitFor();
  const choose = async (name, value) => detail.getByLabel(name).selectOption(value);
  await choose(/^Department/, "Operations");
  await total("8,400");
  await choose(/^Cost centre/, "Workplace");
  await total("5,400");
  await detail.getByRole("button", { name: "Committed cost" }).click();
  await total("750");
  const copy = await context.newPage();
  await copy.goto(detail.url());
  await total("750", copy);
  await copy.close();
  await detail.goBack();
  await total("5,400");
  await detail.goForward();
  await total("750");
  await detail.locator(".month-point").filter({ hasText: "2026-05" }).click();
  await total("600");
  await detail.getByText("Open at May 2026 close", { exact: true }).waitFor();
  assert.equal(await detail.locator(".record-line").count(), 1);
  assert.equal(await detail.locator(".invoice-link").count(), 0);
  await detail.close();

  const cloud = await open(row.locator("strong"), "73,100");
  const records = cloud.locator("#records");
  const search = records.getByRole("searchbox");
  const length = await cloud.evaluate(() => history.length);
  await search.pressSequentially("Compute capacity", { delay: 25 });
  await total("35,585", cloud);
  await cloud.waitForFunction(() => new URLSearchParams(location.search).get("search") === "Compute capacity");
  assert.equal(await cloud.evaluate(() => history.length), length + 1);
  assert(await search.evaluate(e => e === document.activeElement && e.getBoundingClientRect().top < innerHeight));
  await cloud.goBack();
  await total("73,100", cloud);
  assert.equal(await search.inputValue(), "");
  const click = async (selector, text, value) => {
    await cloud.locator(selector).filter({ hasText: text }).first().click();
    await total(value, cloud);
  };
  await click(".month-point", "2026-06", "27,000");
  await click(".month-point", "2026-06", "73,100");
  await click(".currency-rank", "USD", "35,585");
  await cloud.locator(".department-row").getByText("35,585").waitFor();
  await click(".currency-rank", "USD", "73,100");
  await click(".ranking", "Nimbus Works", "37,235");
  await click(".ranking", "Nimbus Works", "73,100");
  await click(".ranking", "62010", "64,700");
  await click(".ranking", "62010", "73,100");
  await cloud.getByRole("button", { name: "Cumulative" }).click();
  await cloud.locator(".month-point").last().getByText("73,100", { exact: true }).waitFor();
  await search.fill("compute capacity");
  await total("35,585", cloud);
  await records.getByLabel("Min CHF").fill("13090");
  await total("13,090", cloud);
  assert.equal(await records.locator(".record-line").count(), 1);
  await records.locator(".group-button").first().click();
  const copyInvoice = records.locator(".copy-reference").last();
  await copyInvoice.click();
  await records.locator(".copy-status").filter({ hasText: "Copied INV-" }).waitFor();
  assert.equal(await cloud.evaluate(() => navigator.clipboard.readText()), await copyInvoice.getAttribute("data-copy"));
  await records.getByLabel("Min CHF", { exact: true }).fill("");
  await total("35,585", cloud);
  await records.getByRole("button", { name: "Clear selection" }).click();
  await total("73,100", cloud);
  await records.getByRole("button", { name: "Total amount (CHF)" }).click();
  await records.locator('th[aria-sort="ascending"]').waitFor();
  assert.equal(await records.locator(".record-line").count(), 12);
  await records.getByRole("button", { name: "Next page" }).click();
  await records.getByText("Page 2 of 3").waitFor();
  const [download] = await Promise.all([
    cloud.waitForEvent("download"), records.getByRole("button", { name: "Export CSV" }).click(),
  ]);
  const csv = await readFile(await download.path(), "utf8");
  assert.equal(csv.trim().split("\n").length, 28);
  assert.match(csv, /Compute capacity/);
  await search.fill("this invoice does not exist");
  await records.getByText("No matching records").waitFor();
  assert(await records.getByRole("button", { name: "Export CSV" }).isDisabled());
  console.log("Shared URL, history, chart filters, search, pagination and CSV passed.");
} finally {
  await browser.close();
}
