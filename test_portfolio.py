"""Browser regression checks for Ganesh Thatineni's public portfolio."""
import os
import re
import unittest
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

URL = os.getenv("PORTFOLIO_URL", "https://ganeshthatineni.github.io/Ganesh-Portfolio/")
GITHUB = "https://github.com/ganeshthatineni"


class PortfolioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        driver = sync_playwright().start()
        cls.addClassCleanup(driver.stop)
        cls.browser = driver.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.context = self.browser.new_context(
            viewport={"width": 1366, "height": 900}, reduced_motion="reduce")
        self.addCleanup(self.context.close)
        self.page = self.context.new_page()
        self.page.set_default_timeout(10000)
        response = self.page.goto(URL, wait_until="domcontentloaded", timeout=30000)
        self.assertTrue(response and response.ok, "Portfolio failed to load")
        expect(self.page.locator("#theme")).to_have_attribute("aria-pressed", re.compile("true|false"))

    def tearDown(self):
        if os.getenv("SAVE_SCREENSHOTS"):
            Path("evidence").mkdir(exist_ok=True)
            self.page.screenshot(path=f"evidence/{self._testMethodName}.png")

    def ask(self, prompt):
        self.page.locator("#open-chat").click()
        field = self.page.locator("#question")
        field.fill(prompt)
        field.press("Enter")
        expect(self.page.locator("#messages .user").last).to_have_text(prompt)
        reply = self.page.locator("#messages .bubble").last
        expect(reply).not_to_have_class(re.compile(r"\buser\b"))
        return reply

    def test_01_profile_links(self):
        expect(self.page).to_have_title(re.compile("Ganesh Thatineni"))
        for area in ("home", "contact"):
            expect(self.page.locator(f'#{area} a[href="{GITHUB}"]')).to_be_visible()
            expect(self.page.locator(f'#{area} a[href="https://www.linkedin.com/in/ganeshthatineni/"]')).to_be_visible()

    def test_02_project_filters(self):
        for key in ("qa", "ai", "web", "all"):
            button = self.page.locator(f'[data-filter="{key}"]')
            button.click()
            expect(button).to_have_attribute("aria-pressed", "true")
            expect(self.page.locator('[data-filter][aria-pressed="true"]')).to_have_count(1)
            for category in ("qa", "ai", "web"):
                card = self.page.locator(f'[data-category="{category}"]')
                expect(card).to_have_count(1)
                if key in ("all", category):
                    expect(card).to_be_visible()
                else:
                    expect(card).to_be_hidden()

    def test_03_theme_persists(self):
        theme = self.page.locator("#theme")
        before = theme.get_attribute("aria-pressed")
        after = "true" if before == "false" else "false"
        theme.click()
        expect(theme).to_have_attribute("aria-pressed", after)
        self.page.reload()
        expect(theme).to_have_attribute("aria-pressed", after)

    def test_04_resume_download(self):
        button = self.page.locator("#home a[download]")
        expect(button).to_have_attribute("href", "assets/Ganesh_Resume.pdf")
        with self.page.expect_download() as event:
            button.click()
        file = event.value
        self.assertIsNone(file.failure())
        self.assertTrue(file.path().read_bytes().startswith(b"%PDF-"))

    def test_05_mobile_menu(self):
        self.page.set_viewport_size({"width": 375, "height": 812})
        menu = self.page.locator("#menu")
        menu.click()
        expect(menu).to_have_attribute("aria-expanded", "true")
        self.page.locator('#links a[href="#experience"]').click()
        expect(self.page).to_have_url(re.compile("#experience$"))
        expect(menu).to_have_attribute("aria-expanded", "false")
        expect(self.page.locator("#experience")).to_be_in_viewport()

    def test_06_escape_restores_focus(self):
        launcher = self.page.locator("#open-chat")
        launcher.focus()
        launcher.press("Enter")
        expect(self.page.locator("#assistant")).to_be_visible()
        self.page.keyboard.press("Escape")
        expect(self.page.locator("#assistant")).to_be_hidden()
        expect(launcher).to_be_focused()

    def test_07_github_reply(self):
        response = self.ask("What is Ganesh's GitHub?")
        expect(response.locator("a")).to_have_attribute("href", GITHUB)

    def test_08_spoken_languages(self):
        response = self.ask("What languages does Ganesh speak?")
        expect(response).to_contain_text("Telugu")
        expect(response).to_contain_text("English")

    def test_09_education(self):
        expect(self.ask("When did Ganesh graduate?")).to_contain_text("2025")

    def test_10_programming_languages_QA01(self):
        response = self.ask("What programming languages does Ganesh know?")
        expect(response).to_contain_text("Python")
        expect(response).to_contain_text("Java")
        expect(response.locator("a")).to_have_attribute("href", "#skills")


if __name__ == "__main__":
    unittest.main(verbosity=2)
