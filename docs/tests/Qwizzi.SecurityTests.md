# 1. Qwizzi.SecurityTests / Playwright (Python)

**Navigate to `app/client/Qwizzi/tests/Qwizzi.SecurityTests/Playwright`**.

This folder contains security-oriented automation scripts (form fuzzing, input validation checks, rate-limit checks, etc.) built on **Playwright for Python**, running against local instances of our applications. All instructions below assume **Windows + PowerShell**.

## 1.1 Prerequisites

- Python 3.9+ installed, with **"Add python.exe to PATH"** checked during installation.
- Verify installation:

```powershell
py --version
```

## 1.2 Create and activate a virtual environment

A virtual environment keeps this project's dependencies isolated from the rest of the system.

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Once activated, the prompt will show `(.venv)` at the start of the line.

> If PowerShell blocks the activation script with an execution-policy error, run (once, per session):
>
> ```powershell
> Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
> ```
>
> Then re-run the activation command.
>
> If using classic `cmd` instead of PowerShell, activate with:
>
> ```cmd
> .venv\Scripts\activate.bat
> ```

## 1.3 Install dependencies

```powershell
python -m pip install --upgrade pip
pip install playwright faker
python -m playwright install chromium
```

- `playwright` — browser automation library.
- `faker` — generates realistic fake data (names, emails, addresses, etc.) for form-filling scripts.
- `python -m playwright install chromium` — downloads the Chromium browser binary Playwright drives.

## 1.4 Freeze dependencies

To make the environment reproducible for other machines/CI:

```powershell
pip freeze > requirements.txt
```

To restore the same environment elsewhere:

```powershell
pip install -r requirements.txt
```

## 1.5 Inspecting a page / generating selectors

Before writing a script against a new page, use Playwright's code generator to record interactions and discover correct selectors (example: login page):

```powershell
npx playwright codegen http://localhost:(portNumber))/login
```

This opens a browser window plus an Inspector panel; manual interactions (clicks, typing) are translated into Playwright code in real time, which can be copied into a script.

## 1.6 Running a script

With the virtual environment active:

```powershell
python fill_form.py
```

## 1.7 Notes

- Field-matching logic in these scripts should account for both English and Polish field names/attributes (`name`, `id`, `placeholder`, `autocomplete`, `aria-label`), since application UI/labels may be localized to Polish (e.g. `haslo`/`hasło` alongside `password`).
- Scripts in this folder are intended to run **only against local/test instances**, for input-validation fuzzing and defensive checks (e.g. rate-limiting behavior) — not for credential discovery against real accounts.
