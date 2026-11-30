import random
import time
from datetime import datetime
from pathlib import Path

from faker import Faker
from playwright.sync_api import sync_playwright, Page

fake = Faker("pl_PL")

# ====== Config ======
URL = "http://localhost:5173/login"
ITERATIONS = 20
DELAY_SECONDS = 1.0
SUBMIT_SELECTOR = "button[type=submit], input[type=submit]"
HEADLESS = False  # Set to True to run the browser in headless mode
LOG_FILE = Path(__file__).parent / "fill_form_field_trap_data.txt"
# ==========================

SKIP_TYPES = {"hidden", "submit", "button", "reset", "image", "file"}


def value_for(ftype: str, hint: str) -> str:
    """Picks data based on the field type and its name/id/placeholder."""
    if ftype == "email" or "mail" in hint:
        return fake.email()
    if ftype == "password" or "pass" in hint or "haslo" in hint or "hasło" in hint:
        return "Test!" + fake.password(length=12)
    if ftype == "tel" or "phone" in hint or "tel" in hint:
        return fake.phone_number()
    if ftype == "number":
        return str(random.randint(1, 100))
    if ftype == "date":
        return fake.date_of_birth(minimum_age=18, maximum_age=80).isoformat()
    if ftype == "url" or "url" in hint or "www" in hint:
        return fake.url()
    if "first" in hint or "imie" in hint or "imię" in hint:
        return fake.first_name()
    if "last" in hint or "nazwisk" in hint or "surname" in hint:
        return fake.last_name()
    if "user" in hint or "login" in hint or "nick" in hint:
        return fake.user_name()
    if "zip" in hint or "kod" in hint or "postal" in hint:
        return fake.postcode()
    if "city" in hint or "miast" in hint:
        return fake.city()
    if "address" in hint or "adres" in hint or "ulica" in hint:
        return fake.street_address()
    return fake.word()


def field_label(field, hint: str, index: int) -> str:
    """Returns a readable field name for the log."""
    for attr in ("name", "id", "placeholder", "aria-label"):
        value = field.get_attribute(attr)
        if value:
            return value
    return f"field_{index}"


def fill_form(page: Page) -> dict[str, str]:
    """Fills in the form and returns the entered values (field name -> value)."""
    filled: dict[str, str] = {}
    done_radio_groups = set()
    fields = page.locator("input, select, textarea")

    for i in range(fields.count()):
        field = fields.nth(i)
        if not field.is_visible() or not field.is_enabled():
            continue

        tag = field.evaluate("el => el.tagName.toLowerCase()")
        ftype = (field.get_attribute("type") or "text").lower()

        if ftype in SKIP_TYPES:
            continue

        hint = " ".join(
            (field.get_attribute(a) or "")
            for a in ("name", "id", "placeholder", "autocomplete", "aria-label")
        ).lower()
        label = field_label(field, hint, i)

        if tag == "select":
            options = field.locator("option").evaluate_all(
                "els => els.map(e => e.value).filter(v => v !== '')"
            )
            if options:
                chosen = random.choice(options)
                field.select_option(chosen)
                filled[label] = chosen

        elif ftype == "checkbox":
            field.check()
            filled[label] = "checked"

        elif ftype == "radio":
            name = field.get_attribute("name")
            if name in done_radio_groups:
                continue
            done_radio_groups.add(name)
            group = page.locator(f'input[type="radio"][name="{name}"]')
            idx = random.randrange(group.count())
            group.nth(idx).check()
            filled[f"{name} (radio)"] = group.nth(idx).get_attribute("value") or f"option_{idx}"

        elif tag == "textarea":
            text = fake.paragraph(nb_sentences=3)
            field.fill(text)
            filled[label] = text

        else:
            value = value_for(ftype, hint)
            field.fill(value)
            filled[label] = value

    return filled


def log_attempt(n: int, data: dict[str, str], result: str, post_responses: list[str]) -> None:
    """Appends an entry to the text log file."""
    timestamp = datetime.now().isoformat(timespec="seconds")
    lines = [f"[{timestamp}] Iteracja {n}/{ITERATIONS}"]
    for key, value in data.items():
        lines.append(f"  {key}: {value}")
    lines.append(f"  Odpowiedzi POST: {', '.join(post_responses) if post_responses else 'brak'}")
    lines.append(f"  Wynik: {result}")
    lines.append("-" * 60)

    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS, slow_mo=50)
        page = browser.new_page()

        post_responses: list[str] = []
        page.on(
            "response",
            lambda r: post_responses.append(f"{r.status} {r.url}")
            if r.request.method == "POST"
            else None,
        )

        for n in range(1, ITERATIONS + 1):
            data: dict[str, str] = {}
            post_responses.clear()
            try:
                page.goto(URL)
                page.wait_for_load_state("domcontentloaded")

                data = fill_form(page)
                page.click(SUBMIT_SELECTOR)
                page.wait_for_load_state("networkidle")

                result = f"wysłano, URL: {page.url}"
                print(f"[{n}/{ITERATIONS}] {result}")
                log_attempt(n, data, result, list(post_responses))
            except Exception as e:
                result = f"błąd: {e}"
                print(f"[{n}/{ITERATIONS}] {result}")
                page.screenshot(path=f"error_{n}.png")
                log_attempt(n, data, result, list(post_responses))

            time.sleep(DELAY_SECONDS)

        browser.close()


if __name__ == "__main__":
    main()