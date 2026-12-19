import assert from "node:assert/strict";
const { chromium } = await import(process.env.PLAYWRIGHT_MODULE || "playwright");
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 960 } });
  await page.goto("http://127.0.0.1:3000/", { waitUntil: "networkidle" });
  const checkLinks = async () => {
    const text = await page.locator("main").innerText();
    assert.equal(text.includes("↗"), false, "Overview links should not repeat new-tab arrows");
    assert.equal(text.match(/new tab/g)?.length, 1, "Explain the link behavior only once");
    const links = page.locator(".reading, .allocation > a, .expense-label, .attention a");
    assert(await links.evaluateAll(items => items.length > 4 && items.every(a =>
      a.target === "_blank" && a.relList.contains("noopener") && a.relList.contains("noreferrer"))));
  };
  await checkLinks();
  const reading = page.locator(".reading.actual");
  await reading.focus();
  assert(await reading.evaluate(a => a.matches(":focus-visible") && getComputedStyle(a).outlineStyle !== "none"));
  await page.getByLabel("Through period").focus();
  await reading.hover();
  assert.equal(await reading.locator("span").evaluate(e => getComputedStyle(e).textDecorationLine), "underline");
  const button = page.getByRole("button", { name: "Cloud services" });
  const row = page.locator(".matrix > tbody > tr").filter({ has: button });
  const cell = row.locator("td").last();
  const marks = row.locator(".actual-bar");
  const geometry = () => marks.evaluate(e => [e.offsetWidth, e.offsetHeight]);
  const original = await geometry();
  const colour = () => cell.evaluate(e => getComputedStyle(e).backgroundColor);
  const rest = await colour();
  await cell.hover();
  await page.waitForFunction(() => getComputedStyle(document.querySelector(".matrix tbody tr:hover .actual-bar"), "::after").opacity === "1", null, { timeout: 2200 });
  assert.notEqual(await colour(), rest);
  assert.deepEqual(await geometry(), original);
  await button.click();
  await page.locator(".detail-panel").waitFor();
  await page.locator(".legend").hover();
  assert.equal(await button.getAttribute("aria-expanded"), "true");
  await button.press("Space");
  await page.locator(".detail-panel").waitFor({ state: "hidden" });
  await page.emulateMedia({ reducedMotion: "reduce" });
  assert.equal(await marks.evaluate(e => getComputedStyle(e,"::after").transitionDuration), "0s");
  await page.getByRole("button", { name: "Spending trajectory" }).click();
  await page.locator(".attention a").waitFor();
  await checkLinks();
  await page.setViewportSize({ width: 390, height: 844 });
  assert(await page.locator(".report-modes .view-switch").evaluate(e =>
    e.offsetWidth === e.parentElement.clientWidth), "The note must not shrink the mobile switch");
  console.log("Overview links, hover, stable bar size, selection, keyboard and reduced motion passed.");
} finally {
  await browser.close();
}
