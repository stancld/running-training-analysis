import { expect, test, type Page } from '@playwright/test';
import DATA from '../src/payload.json' with { type: 'json' };

/* CI builds the page from scripts/synthetic_cache.sh: a race week (31 Aug – 6 Sep 2026,
   240 min RACE_Run), a ride-only week and a 105 km week flagged R2 and R6. Nothing here
   depends on today's date, which moves the current week and the countdown. */

async function open(page: Page) {
  const errors: string[] = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => m.type() === 'error' && errors.push(m.text()));
  // Google Fonts is the only external request; keep CI off the network.
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.fulfill({ contentType: 'text/css', body: '' }));
  await page.goto('/');
  await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex, nofollow');
  return errors;
}

const noOverflow = async (page: Page) =>
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(
    true,
  );

test('laptop: diary weeks expand into sessions with ratios and durations', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  const errors = await open(page);

  const race = page.locator('.wrow', { has: page.getByText(/^31\sAug\s– /) });
  await race.getByRole('button').click();
  await expect(race.getByRole('button')).toHaveAttribute('aria-expanded', 'true');
  await expect(race.locator('.sessions')).toContainText('RACE_Run');
  await expect(race.locator('.sessions')).toContainText('4:00');
  await expect(race.locator('.sessions')).toContainText('47.6 km');
  // No running the week before: WoW is undefined, so it is left out rather than shown as 0.
  await expect(race.locator('.tail')).not.toContainText('WoW');

  const ride = page.locator('.wrow', { has: page.getByText(/^7–13\sSep$/) });
  await ride.getByRole('button').click();
  await expect(ride.locator('.tail')).toContainText('WoW 0.00×');
  await expect(ride.locator('.tail')).toContainText('ACWR 0.00');

  // Each guardrail flag is listed once, not once as a note and again as a flag.
  const big = page.locator('.wrow', { has: page.getByText(/^14–20\sSep$/) });
  await big.getByRole('button').click();
  await expect(big.locator('.verdict li.flag')).toHaveText([/R2.*ACWR/, /R6.*105 km/]);

  // The ledger names the same week by plan week and dates, ISO second, with its flags.
  const row = page.locator('.ledger tbody tr', { has: page.getByText('ISO W38', { exact: true }) });
  await expect(row.getByRole('rowheader')).toHaveText('W3 · 14–20 SepISO W38');
  await expect(row.locator('.chip')).toHaveText(['✕R2', '✕R6']);

  // The goal ladder closes the page: the goal rung carries its time and place, in index order.
  const goal = page.locator('#goal');
  await expect(goal.locator('.rung.goal')).toContainText(/700[\s\S]*13:19[\s\S]*~25th/);
  await expect(goal.locator('.rung > b')).toHaveText(['600', '650', '665', '700', '720', '750', '780']);

  await noOverflow(page);
  expect(errors).toEqual([]);
});

test('laptop: a distant target brings its editor below the jump bar', async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 720 });
  const errors = await open(page);
  const expand = page.locator('.overview .more-weeks');
  test.skip(!(await expand.count()), 'Four or fewer written targets remain');
  await expand.click();
  const last = page.locator('.target').last();
  await last.evaluate(el => el.scrollIntoView({ block: 'center' }));
  await last.click();
  await expect(last).toHaveAttribute('aria-pressed', 'true');
  const input = page.getByLabel('Run hours', { exact: true });
  await expect(input).toBeInViewport({ ratio: 1 });
  const bottom = await page.locator('.jump').evaluate(el => el.getBoundingClientRect().bottom);
  expect(await input.evaluate(el => el.getBoundingClientRect().top)).toBeGreaterThan(bottom);
  expect(errors).toEqual([]);
});

test.describe('phone', () => {
  test.use({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });

  test('a weekly projection keeps the partial week and targets intact', async ({ page }) => {
    const current = DATA.weeks.find(w => w.current);
    const i = DATA.plan.findIndex(p => p.start === current?.start);
    test.skip(i < 0 || !DATA.plan[i + 1]?.committed, 'No next week in the written plan');
    const errors = await open(page);
    await page.getByRole('link', { name: /Compare weeks/ }).tap();
    const target = page.locator('.target').nth(1);
    const original = await target.textContent();
    await target.tap();
    const check = page.locator('#scenario');
    const hours = check.getByLabel('Run hours');
    const reps = check.getByRole('button', { name: 'Intervals / reps' });
    const finish = check.getByLabel(/finish h/);
    await finish.fill('5.76');
    await hours.fill('7.20');
    await expect(check.locator('li.ok').filter({ hasText: 'R1' })).toContainText('limit 7:12');
    await hours.fill('7.201');
    await expect(check.locator('li.flag').first()).toContainText('R1');
    await hours.fill('8.13');
    await check.getByLabel('Climb m').fill('2439');
    await expect(check.locator('li.ok').filter({ hasText: 'R3' })).toContainText('300 m/h');
    await finish.fill('6.4');
    await hours.fill('8');
    await check.getByLabel('Run km').fill('100');
    await check.getByLabel('Climb m').fill('2400');
    await check.getByRole('button', { name: /Z4/ }).tap();
    await expect(check.locator('li.ok')).toHaveText([/R1.*1.25×/, /R3.*300 m\/h/, /R6.*100 of 100/]);
    await expect(check.locator('li.open')).toContainText('R4');
    await check.getByRole('button', { name: 'Flat T' }).tap();
    await expect(check.locator('li.watch')).toContainText('Threshold');
    await reps.tap();
    await expect(check.locator('li.open')).toContainText('R4');
    await check.getByLabel('Session km').fill('12');
    await check.getByLabel('Session climb m').fill('240');
    await expect(check.locator('li.ok').filter({ hasText: 'R4' })).toContainText('20 m/km');
    await check.getByLabel('Session climb m').fill('239');
    await hours.fill('8.1');
    await check.getByLabel('Run km').fill('101');
    await page.locator('.tabbar').getByText('Diary').tap();
    await expect(check).toBeHidden();
    await page.goBack();
    await expect(finish).toHaveValue('6.4');
    // Three empty weeks then an assumed 6.4 h give a 1.6 h baseline, not a four-week mean including 8.1 h.
    await expect(check.locator('li.flag')).toHaveText([
      /R1.*6 min over.*limit 8:00/,
      /R2.*5.06×/,
      /R3.*30 m short/,
      /R4.*Flat/,
      /R6.*1 km over/,
    ]);
    await check.getByRole('button', { name: 'Flat steady' }).tap();
    await expect(check.locator('li.watch')).toContainText('R4');
    expect(await target.textContent()).toBe(original);
    await finish.fill('');
    await expect(check.locator('li')).toHaveCount(0);
    await check.getByRole('button', { name: 'Reset' }).tap();
    await expect(hours).toHaveValue(String(DATA.plan[i + 1].run_h));
    await expect(check.locator('[aria-pressed=true]')).toHaveCount(0);
    await noOverflow(page);
    expect(errors).toEqual([]);
  });

  test('bottom tabs switch sections without horizontal overflow', async ({ page }) => {
    const errors = await open(page);
    const tabs = page.getByRole('navigation', { name: 'Sections' });
    await expect(page.getByRole('heading', { name: 'This week' })).toBeVisible();
    await noOverflow(page);

    for (const [tab, heading] of [
      ['Diary', 'Weekly diary'],
      ['Plan', /-week plan/],
      ['History', 'Week ledger'],
      ['Today', 'This week'],
    ] as const) {
      await tabs.getByRole('link', { name: tab }).tap();
      await expect(tabs.getByRole('link', { name: tab })).toHaveAttribute('aria-current', 'page');
      await expect(page.getByRole('heading', { name: heading })).toBeVisible();
      await expect(page).toHaveURL(new RegExp(`#${tab.toLowerCase()}$`));
      await noOverflow(page);
    }
    await expect(page.getByRole('heading', { name: 'Week ledger' })).toHaveCount(0);
    // On the phone the goal is a table at the end of History, below the ledger.
    await tabs.getByRole('link', { name: 'History' }).tap();
    await expect(page.locator('#goal .ladder-table tr.now')).toContainText(/665[\s\S]*14:01/);
    await expect(page.locator('#goal .ladder')).toHaveCount(0);
    await noOverflow(page);
    await tabs.getByRole('link', { name: 'Today' }).tap();

    // The tab lives in the URL: Back returns to the previous tab and a reload keeps it.
    await page.goBack();
    await expect(page.getByRole('heading', { name: 'Week ledger' })).toBeVisible();
    await page.reload();
    await expect(tabs.getByRole('link', { name: 'History' })).toHaveAttribute('aria-current', 'page');
    // Tapping the open tab again returns to its top rather than jumping to its anchor.
    // Plan has an element with its tab's id, so the browser's own jump would land on it.
    await tabs.getByRole('link', { name: 'Plan' }).tap();
    await page.evaluate(() => window.scrollTo(0, 600));
    await tabs.getByRole('link', { name: 'Plan' }).tap();
    await expect.poll(() => page.evaluate(() => window.scrollY)).toBe(0);

    // A closed diary week still shows its distance and climb.
    await tabs.getByRole('link', { name: 'Diary' }).tap();
    const race = page.locator('.wrow', { has: page.getByText(/^31\sAug\s– /) });
    await expect(race.getByRole('button')).toHaveAttribute('aria-expanded', 'false');
    await expect(race.locator('.wn').first()).toBeVisible();
    await expect(race.locator('.wn')).toHaveText(['70 km', '2,824 m']);
    expect(errors).toEqual([]);
  });
});
