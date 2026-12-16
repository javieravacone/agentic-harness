import assert from "node:assert/strict";
const { chromium } = await import(process.env.PLAYWRIGHT_MODULE || "playwright");
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
try {
  const context = await browser.newContext({ viewport: { width: 1366, height: 900 } });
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
} finally {
  await browser.close();
}
