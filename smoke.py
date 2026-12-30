"""Cross-platform Playwright end-to-end smoke test for BriefReady."""
import os
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright


def find_browser_path() -> str | None:
    if os.name == "nt":
        for candidate in (
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        ):
            if Path(candidate).exists():
                return candidate
        return None
    try:
        return subprocess.check_output(
            ["node", "-e", "import('@sparticuz/chromium').then(async m=>console.log(await m.default.executablePath()))"],
            text=True,
        ).strip()
    except Exception:
        return None


exec_path = find_browser_path()
with sync_playwright() as p:
    launch_opts = {"headless": True, "args": ["--disable-gpu"]}
    if exec_path:
        launch_opts["executable_path"] = exec_path
    browser = p.chromium.launch(**launch_opts)
    for width in (1366, 375):
        page = browser.new_page(viewport={"width": width, "height": 850}, permissions=["clipboard-read", "clipboard-write"])
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.goto("http://127.0.0.1:8765/")
        page.set_default_timeout(25000)

        page.get_by_text("Try turf", exact=False).click()
        page.get_by_text("Review request", exact=False).click()
        page.locator("#review").wait_for()

        draft = page.locator("#draft")
        body = draft.input_value()
        assert "[ ]" in body and "Partial-team" in body, body
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")

        # Interactive turf scope simulation
        page.get_by_text("Open match", exact=True).click()
        page.get_by_text("Join last place").click()
        page.get_by_text("10 of 10 · Full", exact=False).wait_for()
        page.get_by_text("Leave example match").click()
        page.get_by_text("Find teammates", exact=True).click()
        assert draft.input_value() == body
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")

        # Edit and copy
        edited = body.replace("CLIENT QUESTIONS\n", "CLIENT QUESTIONS\nPlease clarify the following.\n") + " EDIT"
        draft.fill(edited)
        page.get_by_text("Copy questions only").click()
        page.get_by_text("Questions copied").wait_for()
        clip_q = page.evaluate("navigator.clipboard.readText()").replace("\r\n", "\n")
        expected_q = edited.split("CLIENT QUESTIONS\n")[1].split("\n\nORIGINAL REQUEST")[0]
        assert clip_q == expected_q, (clip_q, expected_q)

        page.get_by_text("Copy brief").click()
        page.get_by_text("Draft copied").wait_for()
        assert page.evaluate("navigator.clipboard.readText()").replace("\r\n", "\n") == edited

        # Conflict check
        page.on("dialog", lambda dialog: dialog.accept())
        page.locator("#input").fill("Include payments. No payments.")
        page.get_by_text("Review request", exact=False).click()
        page.wait_for_function("document.querySelector('#draft').value.includes('CONFLICTING REQUIREMENTS')")
        assert page.locator(".scope").count() == 0
        assert not errors, errors
        print(f"PASS smoke width={width}")
        page.close()
    browser.close()
