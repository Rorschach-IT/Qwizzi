import random
import time

from faker import Faker
from playwright.sync_api import sync_playwright, Page

fake = Faker("pl_PL")

# ====== Config ======
URL = "http://localhost:5173/login"
ITERATIONS = 20
DELAY_SECONDS = 1.0
SUBMIT_SELECTOR = "button[type=submit], input[type=submit]"
HEADLESS = False # Set to True to run the browser in headless mode
# ==========================

SKIP_TYPES = {"hidden", "submit", "button", "reset", "image", "file"}


def value_for(ftype: str, hint: str) -> str:
    """Dobiera dane na podstawie typu i nazwy/id/placeholdera pola."""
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


def fill_form(page: Page) -> None:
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

        if tag == "select":
            options = field.locator("option").evaluate_all(
                "els => els.map(e => e.value).filter(v => v !== '')"
            )
            if options:
                field.select_option(random.choice(options))

        elif ftype == "checkbox":
            field.check()

        elif ftype == "radio":
            name = field.get_attribute("name")
            if name in done_radio_groups:
                continue
            done_radio_groups.add(name)
            group = page.locator(f'input[type="radio"][name="{name}"]')
            group.nth(random.randrange(group.count())).check()

        elif tag == "textarea":
            field.fill(fake.paragraph(nb_sentences=3))

        else:
            field.fill(value_for(ftype, hint))


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS, slow_mo=50)
        page = browser.new_page()

        for n in range(1, ITERATIONS + 1):
            try:
                page.goto(URL)
                page.wait_for_load_state("domcontentloaded")

                fill_form(page)
                page.click(SUBMIT_SELECTOR)
                page.wait_for_load_state("networkidle")

                print(f"[{n}/{ITERATIONS}] wysłano, URL: {page.url}")
            except Exception as e:
                print(f"[{n}/{ITERATIONS}] błąd: {e}")
                page.screenshot(path=f"error_{n}.png")

            time.sleep(DELAY_SECONDS)

        browser.close()


if __name__ == "__main__":
    main()