import assert from "node:assert/strict";
const { chromium } = await import(process.env.PLAYWRIGHT_MODULE || "playwright");
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  page.setDefaultTimeout(4000);
  await page.goto("http://127.0.0.1:3000/", { waitUntil: "networkidle" });
  await page.getByRole("button", { name: "Spending trajectory" }).click();
  const points = page.locator(".chart-inspect");
  await points.first().waitFor();
  const visible = async () => page.locator(".point-inspector").evaluateAll(items =>
    items.map(e => getComputedStyle(e).opacity === "1"));
  await page.getByRole("button", { name: "Budget availability" }).press("Tab");
  assert.deepEqual(await visible(), [true, false, false]);
  await page.keyboard.press("Escape");
  assert.deepEqual(await visible(), [false, false, false]);
  assert(await points.first().evaluate(e => e === document.activeElement));
  await page.keyboard.press("Tab");
  await points.last().hover();
  await page.waitForFunction(() => getComputedStyle([...document.querySelectorAll(".point-inspector")].at(-1)).opacity === "1");
  assert.deepEqual(await visible(), [false, false, true]);
  await page.getByLabel("Through period").selectOption("2026-05");
  await page.waitForURL(/period=2026-05/);
  const shared = await browser.newPage();
  await shared.goto(page.url(), { waitUntil: "networkidle" });
  assert.equal(await shared.locator(".amount-reading").innerText(), "155,300");
  await page.goBack();
  await page.getByText("243,100", { exact: true }).first().waitFor();
  await page.goForward();
  await page.getByText("155,300", { exact: true }).first().waitFor();

  const mobile = await browser.newContext({ viewport: { width: 390, height: 844 },
    hasTouch: true, isMobile: true, reducedMotion: "reduce" });
  mobile.setDefaultTimeout(4200);
  const home = await mobile.newPage();
  await home.goto("http://127.0.0.1:3000/", { waitUntil: "networkidle" });
  await home.getByRole("button", { name: "Spending trajectory" }).tap();
  await home.locator(".chart-inspect").last().tap();
  assert.equal(await home.locator(".point-inspector").last().evaluate(e => getComputedStyle(e).opacity), "1");
  await home.locator(".attention").tap();
  assert.equal(await home.locator(".point-inspector").last().evaluate(e => getComputedStyle(e).opacity), "0");
  const actual = home.locator(".reading.actual");
  const scope = new URL(await actual.evaluate(link => link.href)).searchParams;
  const [detail] = await Promise.all([mobile.waitForEvent("page"), actual.tap()]);
  await detail.getByRole("link", { name: "Records", exact: true }).tap();
  await detail.waitForURL(/#records$/);
  const destination = new URL(detail.url());
  assert.deepEqual(Object.fromEntries(destination.searchParams), Object.fromEntries(scope),
    "Opening Records immediately must preserve the selected expense");
  await detail.waitForFunction(() => {
    const top = document.querySelector("#records").getBoundingClientRect().top;
    return top >= document.querySelector(".topline").getBoundingClientRect().bottom && top < innerHeight / 3;
  });
  const first = detail.locator(".record-line").first();
  assert.match(await first.innerText(), /Nimbus Works/);
  assert.match(await first.innerText(), /2026-06/);
  await first.getByRole("button").tap();
  await detail.locator(".invoice-detail").waitFor();
  const reopened = await mobile.newPage();
  await reopened.goto(detail.url(), { waitUntil: "networkidle" });
  assert(await reopened.locator(".record-line.is-open").evaluate(e => {
    const box = e.getBoundingClientRect();
    return box.top >= document.querySelector(".topline").offsetHeight && box.bottom <= innerHeight;
  }), "A shared invoice must be in view after hydration");
  await reopened.close();
  await detail.keyboard.press("Escape");
  await detail.locator(".invoice-detail").waitFor({ state: "hidden" });
  assert(await first.getByRole("button").evaluate(e => e === document.activeElement));
  for (const width of [1440, 1280, 1024, 768, 390, 320]) {
    await detail.setViewportSize({ width, height: 820 });
    assert.deepEqual(await detail.evaluate(() => [
      document.documentElement.scrollWidth - innerWidth,
      ...Array.from(document.querySelectorAll(".unit-comparison .table-scroll,#records .table-scroll"),
                    e => e.scrollWidth - e.clientWidth),
    ]), [0, 0, 0], `Unexpected overflow at ${width}px`);
  }
  console.log("Escape, one inspector, overview history, touch navigation and mobile record layout passed.");
} finally {
  await browser.close();
}
