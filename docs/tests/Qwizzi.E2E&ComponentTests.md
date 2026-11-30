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
- Add a GitHub Actions workflow (not necesary, optional).
- Install Playwright browsers (recommended: yes).

This creates:

- `playwright.config.ts` — base URL, browsers, timeouts, reporters, etc.
- `e2e/` — example `.spec.ts` test files.
- `package.json` with Playwright as a dev dependency.

If browsers weren't installed automatically, or need reinstalling:

```powershell
npx playwright install
```

## 1.4 Generating test code with Codegen

Playwright's codegen tool records browser interactions and emits ready-to-use TypeScript test code — a fast way to bootstrap a new E2E test or discover selectors on a page:

```powershell
npx playwright codegen http://localhost:(portNumber)
```

This opens a browser plus the Playwright Inspector. As you click, type, and navigate, the corresponding TypeScript Playwright commands appear in the Inspector, which can be pasted directly into a `.spec.ts` file and refined (e.g. adding assertions, extracting reusable locators, parameterizing data).

Useful variations:

```powershell
 Record against a specific browser engine
npx playwright codegen --browser=webkit http://localhost:(portNumber)

 Save output directly to a file
npx playwright codegen --target=playwright-test -o tests/login.spec.ts http://localhost:(portNumber)
```

## 1.5 Running tests

```powershell
npx playwright test
```

Common options:

```powershell
npx playwright test --headed         run with visible browser
npx playwright test --ui             interactive UI mode (recommended for debugging)
npx playwright test tests/login.spec.ts    run a single file
npx playwright show-report           open the HTML report after a run
```

## 1.6 Notes

- Prefer `data-testid` attributes (or accessible roles/labels) as selectors for stability over text/CSS that may change.
- Use `playwright.config.ts` to define a `baseURL` so tests can use relative paths (`page.goto('/login')`).
- E2E tests here should run against a locally running instance of the application (or a dedicated test/staging environment), not production.

<br>
<br>

---

# 2. Qwizzi.E2E_And_ComponentTests / Cypress (TypeScript)

**Navigate to `app/client/Qwizzi/tests/Qwizzi.E2E_And_ComponentTests/Cypress`**.

This folder contains **Cypress** tests written in **TypeScript**, covering both full end-to-end (E2E) flows and isolated **component testing**.

## 2.1 Prerequisites

- Node.js LTS (18.x or newer).

```powershell
node --version
npm --version
```

## 2.2 Initialize the project

```powershell
cd Qwizzi.E2E_And_ComponentTests\Cypress
npm init -y
```

## 2.3 Install Cypress and TypeScript support

```powershell
npm install --save-dev cypress typescript
```

## 2.4 Open Cypress for first-time setup

```powershell
npx cypress open
```

This launches the Cypress Launchpad, which guides you through choosing a testing type:

- **E2E Testing** — generates `cypress.config.ts`, `cypress/e2e/`, `cypress/support/`, `cypress/fixtures/`.
- **Component Testing** — detects the frontend framework/bundler (React, Vue, etc.) in use and scaffolds the matching configuration (e.g. `cypress/component/`, `cypress/support/component.ts`).

Both can be configured within the same project; Cypress will merge the relevant sections into `cypress.config.ts`.

## 2.5 TypeScript configuration

Add a `tsconfig.json` inside the `cypress` folder (or project root) so Cypress and your editor type-check test files correctly:

```json
{
  "compilerOptions": {
    "target": "ES2019",
    "lib": ["ES2019", "DOM"],
    "types": ["cypress", "node"],
    "module": "CommonJS",
    "moduleResolution": "node",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true
  },
  "include": ["**/*.ts"]
}
```

Ensure spec files use the `.cy.ts` extension (e.g. `login.cy.ts`), which Cypress picks up by default for TypeScript specs.

## 2.6 Configuring E2E testing

Example minimal `cypress.config.ts` for E2E against a local dev server:

```typescript
import { defineConfig } from 'cypress';

export default defineConfig({
  e2e: {
    baseUrl: 'http://localhost:5173',
    specPattern: 'cypress/e2e/**/*.cy.ts',
    supportFile: 'cypress/support/e2e.ts',
  },
});
```

Example E2E spec (`cypress/e2e/login.cy.ts`):

```typescript
describe('Login flow', () => {
  it('logs in with valid test credentials', () => {
    cy.visit('/login');
    cy.get('[data-testid="email"]').type('test.user@example.com');
    cy.get('[data-testid="password"]').type('Test!Password123');
    cy.get('[data-testid="submit"]').click();
    cy.url().should('include', '/dashboard');
  });
});
```

## 2.7 Configuring Component Testing

Component testing mounts individual UI components in isolation (no full app/server needed) to verify rendering, props, and interactions. The `component` block in `cypress.config.ts` specifies the dev server/bundler and framework, e.g. for a Vite + React project:

```typescript
import { defineConfig } from 'cypress';

export default defineConfig({
  component: {
    devServer: {
      framework: 'react',
      bundler: 'vite',
    },
    specPattern: 'cypress/component/**/*.cy.tsx',
  },
});
```

Example component spec (`cypress/component/Button.cy.tsx`):

```typescript
import Button from "../../src/components/Button";

describe("Button component", () => {
  it("renders the given label and handles click", () => {
    const onClick = cy.stub().as("onClick");
    cy.mount(<Button label="Submit" onClick={onClick} />);
    cy.contains("Submit").click();
    cy.get("@onClick").should("have.been.called");
  });
});
```

## 2.8 Running tests

Interactive mode (opens the Cypress UI, pick E2E or Component runner):

```powershell
npx cypress open
```

Headless mode (CI-friendly):

```powershell
npx cypress run                      all E2E specs
npx cypress run --component          all component specs
npx cypress run --spec "cypress/e2e/login.cy.ts"
```

## 2.9 Notes

- Keep E2E specs under `cypress/e2e/**/*.cy.ts` and component specs under `cypress/component/**/*.cy.tsx` (or `.cy.ts` for non-JSX components) to match the default `specPattern`s.
- Use `cypress/fixtures/` for static test data and `cypress/support/commands.ts` for custom reusable commands (e.g. a `cy.login()` helper).
- As with Playwright, E2E specs should target a local/dev/staging instance of the application, never production.

---

# Summary

| Folder                                     | Stack                   | Purpose                                                                        |
| ------------------------------------------ | ----------------------- | ------------------------------------------------------------------------------ |
| `Qwizzi.SecurityTests/Playwright`          | Playwright + Python     | Security-oriented automation: form fuzzing, input validation, local app checks |
| `Qwizzi.E2E_And_ComponentTests/Playwright` | Playwright + TypeScript | Full browser E2E flow testing                                                  |
| `Qwizzi.E2E_And_ComponentTests/Cypress`    | Cypress + TypeScript    | E2E flow testing + isolated component testing                                  |
