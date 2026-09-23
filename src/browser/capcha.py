
from playwright.async_api import Page
from twocaptcha import TwoCaptcha
import os
from loguru import logger

async def solve_captcha_if_present(page: Page):
    # Check for Google reCAPTCHA
    captcha_el = await page.query_selector(".g-recaptcha, iframe[src*='recaptcha']")
    if not captcha_el:
        return  # no captcha detected

    logger.warning("reCAPTCHA detected — attempting automated solve via 2captcha")
    site_key = await page.get_attribute(".g-recaptcha", "data-sitekey")
    api_key  = os.getenv("TWOCAPTCHA_API_KEY")

    if site_key and api_key:
        try:
            solver = TwoCaptcha(api_key)
            result = solver.recaptcha(sitekey=site_key, url=page.url)
            token  = result["code"]
            # Inject the solved token into the hidden textarea
            await page.evaluate(
                f'document.getElementById("g-recaptcha-response").innerHTML = "{token}"'
            )
            logger.info("CAPTCHA solved successfully via 2captcha")
        except Exception as e:
            logger.error(f"CAPTCHA solve failed: {e} — application may fail")
    else:
        logger.warning("No 2captcha API key or sitekey found — skipping CAPTCHA solve")