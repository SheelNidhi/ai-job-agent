from playwright.async_api import async_playwright
import asyncio


async def apply_to_job(url: str, profile: dict, resume_path: str, cover_letter: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage"]
        )
        ctx  = await browser.new_context(
            user_agent=(
                "Mozilla/5.0 (X11; Linux x86_64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        )
        page = await ctx.new_page()

        logger.info(f"Navigating to: {url}")
        await page.goto(url, timeout=30000, wait_until="domcontentloaded")

        # Step 1 — solve CAPTCHA if present
        await solve_captcha_if_present(page)

        # Step 2 — handle login / account creation
        await handle_auth(page, profile, url)

        # Step 3 — click the Apply button (try multiple selectors)
        apply_selectors = [
            'button:has-text("Apply")',
            'button:has-text("Easy Apply")',
            'a:has-text("Apply Now")',
            'a:has-text("Apply for this job")',
            '[data-control-name="jobdetails_topcard_inapply"]',
        ]
        for sel in apply_selectors:
            btn = await page.query_selector(sel)
            if btn:
                await btn.click()
                await page.wait_for_timeout(2000)
                logger.info(f"Clicked apply button: {sel}")
                break

        # Step 4 — upload resume
        upload = await page.query_selector('input[type="file"]')
        if upload:
            await upload.set_input_files(resume_path)
            await page.wait_for_timeout(1500)
            logger.info("Resume uploaded")

        # Step 5 — fill standard personal info fields
        await _fill_personal_fields(page, profile)

        # Step 6 — fill cover letter textarea
        cover_selectors = [
            'textarea[name*="cover"]',
            'textarea[placeholder*="cover"]',
            'textarea[placeholder*="Cover"]',
            'textarea[name*="message"]',
            'textarea[aria-label*="cover"]',
        ]
        for sel in cover_selectors:
            ta = await page.query_selector(sel)
            if ta and cover_letter:
                await ta.fill(cover_letter[:2000])
                logger.info("Cover letter filled")
                break

        # Step 7 — answer unknown custom questions using LLM
        await _fill_custom_questions(page, profile, url)

        # Step 8 — submit the application
        submit_selectors = [
            'button[type="submit"]',
            'button:has-text("Submit application")',
            'button:has-text("Submit Application")',
            'button:has-text("Send application")',
            'button:has-text("Apply now")',
        ]
        for sel in submit_selectors:
            sub = await page.query_selector(sel)
            if sub:
                await sub.click()
                await page.wait_for_timeout(3000)
                logger.info("✅ Application submitted!")
                break

        await browser.close()


async def _fill_personal_fields(page: Page, profile: dict):
    """Fill known personal info fields by common name/type selectors."""
    p = profile["personal"]
    known_fields = {
        'input[name*="firstName"], input[name*="first_name"]': p["first_name"],
        'input[name*="lastName"],  input[name*="last_name"]':  p["last_name"],
        'input[name*="email"],     input[type="email"]':       p["email"],
        'input[name*="phone"],     input[name*="mobile"]':     p["phone"],
        'input[name*="linkedin"]':                             p.get("linkedin", ""),
        'input[name*="github"],    input[name*="GitHub"]':     p.get("github", ""),
        'input[name*="website"],   input[name*="portfolio"]':  p.get("portfolio", ""),
        'input[name*="city"],      input[name*="location"]':   p.get("location", ""),
    }
    for sel, val in known_fields.items():
        if not val:
            continue
        for s in sel.split(","):
            el = await page.query_selector(s.strip())
            if el:
                await el.fill(val)
                break


async def _fill_custom_questions(page: Page, profile: dict, job_url: str):
    """
    Find unlabelled text inputs and textareas, ask LLM to answer them
    based on their placeholder/aria-label text.
    """
    job_stub = {"title": "", "company": "", "description": ""}  # minimal job context

    # Text inputs with a meaningful placeholder
    inputs = await page.query_selector_all('input[type="text"]')
    for inp in inputs:
        label = (
            await inp.get_attribute("placeholder") or
            await inp.get_attribute("aria-label")  or
            await inp.get_attribute("name")         or ""
        )
        # Only invoke LLM for descriptive labels (skip tiny/irrelevant ones)
        if len(label.strip()) > 6:
            answer = answer_form_question(label, profile, job_stub)
            if answer:
                await inp.fill(answer)

    # Textareas that aren't the cover letter
    textareas = await page.query_selector_all('textarea:not([name*="cover"]):not([name*="message"])')
    for ta in textareas:
        label = (
            await ta.get_attribute("placeholder") or
            await ta.get_attribute("aria-label")  or ""
        )
        if len(label.strip()) > 6:
            answer = answer_form_question(label, profile, job_stub)
            if answer:
                await ta.fill(answer)