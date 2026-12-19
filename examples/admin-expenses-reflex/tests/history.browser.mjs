import assert from "node:assert/strict";
const { chromium } = await import(process.env.PLAYWRIGHT_MODULE || "playwright");
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
try {
  const context = await browser.newContext({ viewport: { width: 1440, height: 960 }, reducedMotion: "reduce" });
  context.setDefaultTimeout(4500);
  const home = await context.newPage();
  await home.goto("http://127.0.0.1:3000/", { waitUntil: "networkidle" });
  const open = async (page, link) => {
    const [tab] = await Promise.all([page.waitForEvent("popup"), link.click()]);
    await tab.waitForLoadState("networkidle");
    assert.equal(await tab.evaluate(() => window.opener), null);
    return tab;
  };
  const page = await open(home, home.getByRole("link", { name: "Cost trend", exact: true }));
  assert.equal(new URL(page.url()).pathname.replace(/\/$/, ""), "/history");
  const table = page.getByRole("table", { name: /CHF in thousands/ });
  await table.waitFor();
  const headers = table.locator("thead th");
  assert.deepEqual(await headers.allInnerTexts(),
    ["Category", "Mar 2026", "Apr 2026", "May 2026", "Jun 2026"]);
  const totals = table.locator("thead .trend-actual");
  assert.deepEqual(await totals.allTextContents(), ["16.8k CHF", "74.4k CHF", "80.9k CHF", "87.8k CHF"]);
  const bars = await table.locator(".month-bar").evaluateAll(elements =>
    elements.map(e => e.getBoundingClientRect().toJSON()));
  assert.equal(bars.length, 4);
  const dates = await headers.evaluateAll(elements => elements.slice(1).map(e => e.getBoundingClientRect().toJSON()));
  for (const [i, amount] of [16.8, 74.4, 80.9, 87.8].entries()) {
    assert(bars[i].width > 0 && bars[i].height > 0, `Visible bar for ${amount}k CHF`);
    assert(Math.abs(bars[i].height / bars[3].height - amount / 87.8) < .002);
    assert(Math.abs(bars[i].bottom - bars[3].bottom) < 1);
    assert(bars[i].bottom <= dates[i].top + 1 && bars[i].left >= dates[i].left && bars[i].right <= dates[i].right);
  }
  const cloud = table.getByRole("row").filter({ hasText: "Cloud services" });
  assert.deepEqual(await cloud.locator(".trend-actual").allTextContents(), ["16.8k CHF", "21.7k CHF", "24.4k CHF", "27.0k CHF"]);
  const budgets = page.getByRole("checkbox", { name: "Show budgets" });
  await budgets.check();
  assert.equal(await cloud.locator(".trend-budget").last().innerText(), "Budget 20.5k CHF");
  await budgets.uncheck();
  assert.equal(await cloud.locator(".trend-budget").last().isVisible(), false);
  const june = cloud.getByRole("link", { name: /June 2026.*27,000/ });
  const detail = await open(page, june);
  await detail.getByRole("heading", { name: "CHF 27,000", exact: true }).waitFor();
  await detail.close();
  for (const [width, visible] of [[390, 2], [320, 1]]) {
    await page.setViewportSize({ width, height: 760 });
    assert(await page.evaluate(() => document.documentElement.scrollWidth === innerWidth));
    const months = await headers.evaluateAll(headers => {
      const [category, ...cells] = headers.map(e => e.getBoundingClientRect());
      return cells.filter(r => r.left >= category.right - 1 && r.right <= innerWidth).length;
    });
    assert.equal(months, visible, `Complete months at ${width}px`);
    assert(await june.evaluate(e => e.getBoundingClientRect().right <= innerWidth), "Keep the latest close visible");
    await cloud.getByRole("link").first().focus();
    await june.focus();
    assert(await cloud.locator("th").evaluate(e => e.getBoundingClientRect().left >= 0));
    assert(await june.evaluate(e => e.getBoundingClientRect().right <= innerWidth));
  }
  await page.getByRole("button", { name: "Cumulative", exact: true }).press("Enter");
  await cloud.getByText("73.1k CHF", { exact: true }).waitFor();
  assert.deepEqual(await headers.allInnerTexts(), ["Category", "Mar 2026", "Apr 2026", "Apr–May 2026", "Apr–Jun 2026"]);
  assert.deepEqual(await totals.allTextContents(), ["16.8k CHF", "74.4k CHF", "155.3k CHF", "243.1k CHF"]);
  await page.getByRole("button", { name: "Monthly", exact: true }).click();
  await june.waitFor();
  await page.getByLabel("Through period").selectOption("2026-05");
  await table.getByText("Jun 2026").waitFor({ state: "detached" });
  assert.equal(await home.getByLabel("Through period").inputValue(), "2026-06");
  assert.equal(await home.locator(".reading.actual strong").innerText(), "243,100");
  await page.goBack();
  await june.waitFor();
  await page.goBack();
  await cloud.getByText("73.1k CHF", { exact: true }).waitFor();
  await page.getByRole("button", { name: "Compare months" }).press("Enter");
  await page.waitForURL(/mode=compare/);
  assert.deepEqual(await totals.allTextContents(), ["80.9k CHF", "87.8k CHF"]);
  assert.match(await page.locator(".trend-summary").innerText(), /6\.9k CHF.*8\.5%.*Cloud services/);
  assert(await page.evaluate(() => document.documentElement.scrollWidth === innerWidth));
  const may = await open(page, cloud.getByRole("link", { name: /May 2026.*24,400/ }));
  await may.getByRole("heading", { name: "CHF 24,400", exact: true }).waitFor();
  await may.close();
  await page.setViewportSize({ width: 1440, height: 960 });
  await page.getByLabel("From month").selectOption("2026-04");
  await page.waitForURL(/from=2026-04/);
  await page.reload({ waitUntil: "networkidle" });
  assert.deepEqual(await totals.allTextContents(), ["74.4k CHF", "87.8k CHF"]);
  assert.equal(await cloud.locator(".trend-change").innerText(), "+5.3k CHF");
  await page.getByLabel("To month").selectOption("2026-05");
  await page.getByText("+6.5k CHF", { exact: true }).waitFor();
  await page.getByLabel("From month").selectOption("2026-03");
  await page.getByText(/missing/i).first().waitFor();
  assert.equal(await table.locator("tr").filter({hasText: "Software"}).locator(".trend-change").innerText(), "—");
  await home.getByText("Report filters", { exact: true }).click();
  await home.getByLabel(/^Department/).selectOption("Operations");
  await home.getByLabel(/^Cost centre/).selectOption("Workplace");
  await home.waitForURL(/centre=Workplace/);
  const scoped = await open(home, home.getByRole("link", { name: "Cost trend", exact: true }));
  const categories = scoped.locator("tbody th");
  assert.deepEqual(await categories.allTextContents(), ["Cloud services", "Premises"]);
  const scopedCloud = scoped.locator("tbody tr").first();
  assert.equal(await scopedCloud.locator(".trend-actual").last().innerText(), "2.1k CHF");
  await scoped.getByRole("button", { name: "Cumulative" }).click();
  await scopedCloud.getByText("5.4k CHF", { exact: true }).waitFor();
  console.log("Monthly bars, units, fiscal ranges, comparison, invoice links and mobile history passed.");
} finally {
  await browser.close();
}
