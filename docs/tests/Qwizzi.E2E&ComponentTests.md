# 1. Qwizzi.E2E_And_ComponentTests / Playwright (TypeScript)

**Navigate to `app/client/Qwizzi/tests/Qwizzi.E2E_And_ComponentTests/Playwright`**.

This folder contains end-to-end (E2E) tests written with **Playwright Test** and **TypeScript**, used to validate full user flows across the application in a real browser.

## 1.1 Prerequisites

- Node.js LTS (18.x or newer) installed.
- Verify installation:

```powershell
node --version
npm --version
```

## 1.2 Initialize the project

From the target folder:

```powershell
npm init -y
```

## 1.3 Install Playwright Test

The official init command scaffolds config, example tests, and installs browsers in one step:

```powershell
npm init playwright@latest
```

During setup you'll be prompted to:

- Choose TypeScript (default, and required for this project).
- Choose a tests folder name (e.g. `e2e`).
- Add a GitHub Actions workflow (not necessary, optional).
- Install Playwright browsers (recommended: yes).

This creates:

- `playwright.config.ts` — base URL, browsers, timeouts, reporters, etc.
- `e2e/` — example `.spec.ts` test files.
- `package.json` with Playwright as a dev dependency.

If browsers weren't installed automatically, or need reinstalling:

```powershell
npx playwright install
```

## 1.4 Configuration

### 1.4.1 Environment variables

The application URL is not hardcoded in tests. `playwright.config.ts` loads the `.env` file with `dotenv` and passes `BASE_URL` to Playwright:

```ts
import dotenv from 'dotenv';
import path from 'path';

dotenv.config({ path: path.resolve(__dirname, '../../../.env') });

export default defineConfig({
  use: {
    baseURL: process.env.BASE_URL,
  },
});
```

Required variable in the `.env` file:

```env
BASE_URL=http://localhost:5173
```

- The path in `dotenv.config(...)` is resolved from the folder containing `playwright.config.ts`. Adjust the number of `..` segments if the folder structure changes.
- `BASE_URL` must include the protocol (`http://` or `https://`).
- Tests use relative paths. Playwright appends them to `BASE_URL` automatically:

```ts
await page.goto('/');
await expect(page).toHaveURL('/');
```

If a test fails with an invalid URL error, check whether `BASE_URL` was loaded:

```powershell
npx playwright test --list
```

### 1.4.2 Projects (browsers and devices)

The `projects` section of `playwright.config.ts` defines the browsers and devices on which tests run. **Every test runs once for each active project.** With 7 active projects, 10 tests run 70 times.

Active projects:

| Project          | Group   | Description                            |
| ---------------- | ------- | -------------------------------------- |
| `chromium`       | Desktop | Desktop Chromium                       |
| `firefox`        | Desktop | Desktop Firefox                        |
| `webkit`         | Desktop | Desktop Safari engine                  |
| `Microsoft Edge` | Desktop | Installed Edge (`channel: 'msedge'`)   |
| `Google Chrome`  | Desktop | Installed Chrome (`channel: 'chrome'`) |
| `Mobile Chrome`  | Mobile  | Pixel 5 emulation                      |
| `Mobile Safari`  | Mobile  | iPhone 12 emulation                    |

Edge and Chrome use browsers installed in the system, so they must be available on the machine. Mobile projects emulate screen size, user agent, and touch input. They are not real devices.

Project names are used by the `--project` option. Names containing spaces must be quoted.

### 1.4.3 Updating this documentation

**When `playwright.config.ts` changes significantly, update this document.**

Changes that require a documentation update:

- adding, removing, or renaming a project (browser or device),
- changing `baseURL`, the `.env` path, or required environment variables,
- changing `testDir`, `reporter`, timeouts, retries, or `workers`,
- adding `webServer`, global setup, or authentication state files,
- changing the commands required to run tests.

Update at least these sections:

- 1.4.1 Environment variables,
- 1.4.2 Projects (browsers and devices),
- 1.6.2 Running desktop and mobile projects separately, including the `package.json` scripts,
- 1.6 Running tests, if commands change.

## 1.5 Generating test code with Codegen

Playwright's codegen tool records browser interactions and emits ready-to-use TypeScript test code — a fast way to bootstrap a new E2E test or discover selectors on a page:

```powershell
npx playwright codegen http://localhost:(portNumber)
```

This opens a browser plus the Playwright Inspector. As you click, type, and navigate, the corresponding TypeScript Playwright commands appear in the Inspector, which can be pasted directly into a `.spec.ts` file and refined (e.g. adding assertions, extracting reusable locators, parameterizing data).

Useful variations:

```powershell
# Record against a specific browser engine
npx playwright codegen --browser=webkit http://localhost:(portNumber)

# Record with a mobile device emulation
npx playwright codegen --device="Pixel 5" http://localhost:(portNumber)

# Save output directly to a file
npx playwright codegen --target=playwright-test -o e2e/login.spec.ts http://localhost:(portNumber)
```

### 1.5.1 Adding assertions while recording

The codegen toolbar contains three assertion buttons: **assert visibility**, **assert text**, and **assert value**. Click a button, then click the element on the page. Playwright adds the matching `expect` line to the generated code.

Review generated assertions before saving them. Codegen can choose locators that are too fragile.

## 1.6 Running tests

Run all tests from all folders under `testDir` (`e2e`) in **all** active projects, desktop and mobile:

```powershell
npx playwright test
```

Check which tests Playwright found without running them:

```powershell
npx playwright test --list
```

### 1.6.1 Selecting tests

```powershell
npx playwright test e2e/guest/                 # run all tests in a folder
npx playwright test home.spec.ts               # run a single file
npx playwright test home.spec.ts:15            # run the test starting at line 15
npx playwright test -g "Home page"             # run tests with a matching title
npx playwright test --last-failed              # rerun only failed tests
```

### 1.6.2 Running desktop and mobile projects separately

Desktop and mobile projects are run separately because the application layout differs between them. For example, on a mobile viewport the main navigation is hidden behind the "Open navigation menu" button.

**Desktop projects only:**

```powershell
npx playwright test --project=chromium --project=firefox --project=webkit --project="Microsoft Edge" --project="Google Chrome"
```

**Mobile projects only:**

```powershell
npx playwright test --project="Mobile Chrome" --project="Mobile Safari"
```

The mobile projects share the `Mobile` prefix, so a wildcard can be used instead:

```powershell
npx playwright test --project="Mobile *"
```

**A single project** (recommended during development):

```powershell
npx playwright test --project=chromium
npx playwright test --project="Mobile Chrome"
```

#### npm scripts

To avoid typing long commands, add scripts to `package.json`:

```json
{
  "scripts": {
    "test:desktop": "playwright test --project=chromium --project=firefox --project=webkit --project=\"Microsoft Edge\" --project=\"Google Chrome\"",
    "test:mobile": "playwright test --project=\"Mobile *\"",
    "test:desktop:ui": "playwright test --ui --project=chromium --project=firefox --project=webkit --project=\"Microsoft Edge\" --project=\"Google Chrome\"",
    "test:mobile:ui": "playwright test --ui --project=\"Mobile *\""
  }
}
```

Usage:

```powershell
npm run test:desktop
npm run test:mobile
npm run test:desktop:ui
npm run test:mobile:ui
```

Merge these entries with the existing `scripts` object. Do not create a second `scripts` key.

#### Writing tests for both desktop and mobile

Use the `isMobile` fixture when the layout differs. Example: open the navigation menu on mobile before using the main navigation:

```ts
import { test, expect, type Page } from '@playwright/test';

async function openMainNavigation(page: Page, isMobile: boolean) {
  if (isMobile) {
    await page.getByRole('button', { name: 'Open navigation menu' }).click();
  }
  return page.getByRole('navigation', { name: 'Main navigation' });
}

test('Browse link opens the Browse page', async ({ page, isMobile }) => {
  await page.goto('/');

  const mainNav = await openMainNavigation(page, isMobile);
  await mainNav.getByRole('link', { name: 'Browse' }).click();

  await expect(page).toHaveURL('/browse');
});
```

To skip a test on mobile entirely:

```ts
test('Desktop navigation only', async ({ page, isMobile }) => {
  test.skip(isMobile, 'Desktop navigation only');
  // ...
});
```

### 1.6.3 Visible browser and debugging

```powershell
npx playwright test --headed                   # run with visible browser
npx playwright test --debug                    # run with the Playwright Inspector
```

### 1.6.4 UI Mode (interactive runner)

UI Mode is a graphical test runner. It shows all test files in a sidebar, lets you run individual tests, and displays a timeline of steps, page snapshots, console output, and network requests.

```powershell
npx playwright test --ui
```

Open UI Mode for one file or one project:

```powershell
npx playwright test home.spec.ts --ui
npx playwright test --project=chromium --ui
npx playwright test --project="Mobile Chrome" --ui
```

In UI Mode:

- Click the run icon next to a test or folder to run only that item.
- Click the run-all button at the top to run every visible test.
- Click a step to view the page state at that moment.
- Enable watch mode (eye icon) to rerun tests when files change.
- Use the filter field to show specific tests or projects.

Because every test runs for each active project, select a single project in the UI Mode filter while developing.

### 1.6.5 Reports

Open the HTML report after a run:

```powershell
npx playwright show-report
```

## 1.7 Notes

- Prefer `data-testid` attributes (or accessible roles/labels) as selectors for stability over text/CSS that may change.
- Use `baseURL` from `playwright.config.ts` so tests can use relative paths (`page.goto('/login')`).
- Do not hardcode the application URL in tests. Keep it in `.env`.
- Add assertions after steps that change the page or application state: `toHaveURL` for navigation and `toBeVisible` / `toHaveText` for expected content.
- Run desktop and mobile projects separately. A test that works on desktop can fail on mobile when elements are hidden in a collapsed menu.
- E2E tests here should run against a locally running instance of the application (or a dedicated test/staging environment), not production.
- Do not commit `.env`, `playwright-report/`, or `test-results/`.
