// Run against the local dashboard with Playwright available to Node.
import assert from "node:assert/strict";
const { chromium } = await import(process.env.PLAYWRIGHT_MODULE || "playwright");
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 960 }, reducedMotion: "reduce" });
  await page.goto("http://127.0.0.1:3000/", { waitUntil: "networkidle" });
  const nav = page.locator("nav[aria-label='Report sections']");
  const active = () => nav.locator("[aria-current]").textContent();
  const settle = () => page.evaluate(() => new Promise(resolve =>
    requestAnimationFrame(() => requestAnimationFrame(resolve))));
  // Assert the actual destination, not just a new hash or a highlighted tab.
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.getByRole("button", { name: "Spending trajectory" }).click();
  await page.locator(".period-actual").first().waitFor();
  const method = nav.getByText("Method", { exact: true });
  await method.focus();
  await method.press("Enter");
  assert.equal(await page.evaluate(() => getComputedStyle(document.documentElement).scrollBehavior), "auto");
  assert.equal(await nav.evaluate(e => getComputedStyle(e, "::before").transitionDuration), "0s");
  assert.equal(await page.locator(".period-actual").first().evaluate(e => getComputedStyle(e).transitionDuration), "0s");
  await nav.getByText("Overview", { exact: true }).click();
  assert.equal(await page.evaluate(() => getComputedStyle(document.documentElement).scrollBehavior), "smooth");
  for (const [name, id] of [["Breakdown", "breakdown"], ["Method", "calculations"],
                            ["Overview", "report"], ["Breakdown", "breakdown"]]) {
    await nav.getByText(name, { exact: true }).click();
    await page.waitForFunction(id => {
      const target = document.getElementById(id);
      const root = document.documentElement;
      const top = target.getBoundingClientRect().top + scrollY;
      const y = Math.min(root.scrollHeight - innerHeight,
        Math.max(0, top - parseFloat(getComputedStyle(root).scrollPaddingTop)));
      return location.hash === "#" + id && Math.abs(scrollY - y) <= 2;
    }, id, { timeout: 2500 });
  }
  await page.goto("http://127.0.0.1:3000/", { waitUntil: "networkidle" });
  await page.emulateMedia({ reducedMotion: "reduce" });
  assert.equal(await active(), "Overview");
  const [expense] = await Promise.all([
    page.waitForEvent("popup"), page.locator("#breakdown tbody td").nth(1).click(),
  ]);
  await expense.close();
  await settle();
  assert.equal(await active(), "Breakdown", "Clicking a visible breakdown cell should select Breakdown");
  await nav.getByText("Breakdown").click();
  await page.getByRole("button", { name: "Cloud services" }).click();
  await page.locator(".detail-panel").waitFor();
  await settle();
  assert.equal(await active(), "Breakdown", "Opening detail must not reset the selected section");
  await page.getByLabel("Group by").selectOption("Account");
  await page.getByRole("button", { name: "62010 Cloud hosting" }).waitFor();
  assert.equal(await active(), "Breakdown");
  await nav.getByText("Method").click();
  await settle();
  assert.equal(await active(), "Method");
  await page.goBack();
  await settle();
  assert.equal(await active(), "Breakdown");
  await page.mouse.wheel(0, -3000);
  await page.waitForFunction(() => document.querySelector("nav [aria-current]")?.textContent === "Overview");
  console.log("Breakdown interactions, history and scroll tracking passed.");
} finally {
  await browser.close();
}
