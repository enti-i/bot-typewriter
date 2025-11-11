"""Core automation workflow for AT4 Typewriter."""

from __future__ import annotations

import contextlib
import logging
from dataclasses import dataclass
from typing import AsyncGenerator, Optional

from playwright.async_api import Browser, Page, async_playwright

from .config import BotConfig, SelectorConfig, comma_separated

LOGGER = logging.getLogger(__name__)


@dataclass
class LessonResult:
    """Outcome of a processed lesson."""

    title: Optional[str]
    completed: bool
    message: Optional[str] = None


async def launch_browser(config: BotConfig) -> Browser:
    playwright = await async_playwright().start()
    browser = await playwright.chromium.launch(
        headless=config.headless, slow_mo=config.slow_mo_ms
    )

    async def _close() -> None:
        await browser.close()
        await playwright.stop()

    browser.close_chain = _close  # type: ignore[attr-defined]
    return browser


async def login(page: Page, config: BotConfig) -> None:
    selectors = config.selectors
    await page.goto(f"{config.base_url}/")
    LOGGER.info("Navigated to %s", page.url)

    username_locator = page.locator(selectors.username)
    password_locator = page.locator(selectors.password)
    login_button = page.locator(selectors.login_button)

    await username_locator.first.fill(config.credentials.username)
    await password_locator.first.fill(config.credentials.password)
    await login_button.first.click()
    LOGGER.info("Submitted login form")

    await page.wait_for_load_state("networkidle")
    LOGGER.info("Login complete; current url: %s", page.url)


async def ensure_download_dir(page: Page, config: BotConfig) -> None:
    if not config.download_dir:
        return
    config.download_dir.mkdir(parents=True, exist_ok=True)
    await page.context.set_default_downloads_path(str(config.download_dir))


async def run_lessons(page: Page, config: BotConfig) -> AsyncGenerator[LessonResult, None]:
    selectors = config.selectors
    lesson_index = 0

    while True:
        if config.max_lessons is not None and lesson_index >= config.max_lessons:
            LOGGER.info("Reached lesson limit (%s)", config.max_lessons)
            break

        result = await complete_current_lesson(page, selectors)
        if result is None:
            LOGGER.info("No more lessons detected; stopping")
            break

        yield result
        lesson_index += 1

        if not result.completed:
            LOGGER.warning("Lesson %s may be incomplete: %s", lesson_index, result.message)
            break

        next_button = page.locator(selectors.next_button)
        with contextlib.suppress(Exception):
            await next_button.first.click()
            LOGGER.info("Navigated to next lesson")
            await page.wait_for_load_state("networkidle")


async def complete_current_lesson(
    page: Page, selectors: SelectorConfig
) -> Optional[LessonResult]:
    text = await extract_target_text(page, selectors)
    if text is None:
        LOGGER.info("Could not identify lesson text on %s", page.url)
        return None

    title = await get_lesson_title(page)
    LOGGER.info("Completing lesson: %s", title or "(untitled)")

    inputs = page.locator(selectors.text_input)
    input_count = await inputs.count()
    if input_count == 0:
        LOGGER.warning("No text input controls detected")
        return LessonResult(title=title, completed=False, message="No input elements found")

    for index in range(input_count):
        locator = inputs.nth(index)
        tag_name = await locator.evaluate("(node) => node.tagName.toLowerCase()")
        if tag_name == "textarea" or tag_name == "input":
            await locator.fill(text)
        else:
            await locator.fill("")
            await locator.type(text)

    LOGGER.info("Filled %s input controls", input_count)
    return LessonResult(title=title, completed=True)


async def extract_target_text(page: Page, selectors: SelectorConfig) -> Optional[str]:
    for selector in selectors.lesson_text_candidates:
        locator = page.locator(selector)
        if await locator.count() == 0:
            continue
        with contextlib.suppress(Exception):
            text_content = (await locator.first.inner_text()).strip()
            if text_content:
                LOGGER.debug("Found lesson text via selector %s", selector)
                return normalize_text(text_content)
    LOGGER.debug(
        "Unable to identify lesson text; tried selectors: %s",
        comma_separated(selectors.lesson_text_candidates),
    )
    return None


async def get_lesson_title(page: Page) -> Optional[str]:
    locator = page.locator("h1, h2, header h1")
    with contextlib.suppress(Exception):
        if await locator.count() > 0:
            return (await locator.first.inner_text()).strip()
    return None


def normalize_text(text: str) -> str:
    return " ".join(text.split())


async def automate(config: BotConfig) -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")
    browser = await launch_browser(config)
    page = await browser.new_page(storage_state=config.storage_state)
    await ensure_download_dir(page, config)
    try:
        await login(page, config)
        async for result in run_lessons(page, config):
            LOGGER.info("Lesson completed: %s", result)
    finally:
        close_chain = getattr(browser, "close_chain", None)
        if close_chain:
            await close_chain()
        else:
            await browser.close()

