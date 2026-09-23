import os
from loguru import logger


async def solve_captcha_if_present(page):
    captcha_el = await page.query_selector(".g-recaptcha, iframe[src*='recaptcha']")
    if not captcha_el:
        return
    logger.warning("reCAPTCHA detected")
    site_key = await page.get_attribute(".g-recaptcha", "data-sitekey")
    api_key  = os.getenv("TWOCAPTCHA_API_KEY")
    if site_key and api_key:
        try:
            from twocaptcha import TwoCaptcha
            solver = TwoCaptcha(api_key)
            result = solver.recaptcha(sitekey=site_key, url=page.url)
            token  = result["code"]
            await page.evaluate(
                f'document.getElementById("g-recaptcha-response").innerHTML = "{token}"'
            )
            logger.info("CAPTCHA solved via 2captcha")
        except Exception as e:
            logger.error(f"CAPTCHA solve failed: {e}")
