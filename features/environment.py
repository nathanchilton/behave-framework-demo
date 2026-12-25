from behave import *
import time
from playwright.sync_api import sync_playwright

# "chrome" means Playwright's bundled Chromium, not an installed Google Chrome
BROWSER_TYPES = {
    "chrome": "chromium",
    "chromium": "chromium",
    "firefox": "firefox",
    "webkit": "webkit",
}

# Kept here rather than on the context, which drops anything set during a scenario
playwright = None
browser = None


def launch_browser(userdata):
    global playwright, browser

    if browser is None:
        name = userdata.get("browser", "chromium")
        if name.lower() not in BROWSER_TYPES:
            raise ValueError(
                f"Unsupported browser '{name}', expected one of: {', '.join(BROWSER_TYPES)}"
            )
        headless = userdata.getbool("headless", True)

        if playwright is None:
            playwright = sync_playwright().start()
        browser_type = getattr(playwright, BROWSER_TYPES[name.lower()])
        browser = browser_type.launch(headless=headless)

    return browser


def before_scenario(context, scenario):
    if "ui" in (tag.lower() for tag in scenario.effective_tags):
        context.browser = launch_browser(context.config.userdata)
        context.browser_context = context.browser.new_context()
        context.page = context.browser_context.new_page()


def after_scenario(context, scenario):
    # not set if the scenario needed no browser, or the browser failed to start
    if "browser_context" in context:
        context.browser_context.close()


def after_all(context):
    if playwright is not None:
        playwright.stop()
