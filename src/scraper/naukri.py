import uuid
from loguru import logger


async def scrape_naukri(prefs: dict) -> list:
    jobs = []
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        logger.warning("playwright not installed. Fix: pip install playwright && playwright install chromium")
        return jobs

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless = True,
            args     = ["--no-sandbox", "--disable-dev-shm-usage"],
        )
        page = await browser.new_page()

        for role in prefs["roles"]:
            slug = role.lower().replace(" ", "-")
            url  = f"https://www.naukri.com/{slug}-jobs"
            try:
                logger.info(f"Naukri scraping: '{role}' ...")
                await page.goto(url, timeout=30000)
                await page.wait_for_selector(".jobTuple", timeout=10000)
                cards = await page.query_selector_all(".jobTuple")
                for card in cards[:30]:
                    t    = await card.query_selector(".title")
                    c    = await card.query_selector(".subTitle")
                    link = await card.query_selector("a.title")
                    href = await link.get_attribute("href") if link else ""
                    if not href:
                        continue
                    jobs.append({
                        "id":          str(uuid.uuid4()),
                        "title":       (await t.inner_text()).strip() if t else role,
                        "company":     (await c.inner_text()).strip() if c else "",
                        "location":    ", ".join(prefs["locations"]),
                        "description": "",
                        "url":         href,
                        "source":      "naukri",
                    })
                logger.info(f"Naukri {len(cards)} jobs for '{role}'")
            except Exception as e:
                logger.warning(f"Naukri failed ['{role}']: {e}")

        await browser.close()

    logger.info(f"Naukri total: {len(jobs)}")
    return jobs
