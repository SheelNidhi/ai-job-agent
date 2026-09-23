import re
import secrets
from loguru import logger
from storage.db import get_credential, save_credential


async def handle_auth(page, profile: dict, url: str):
    domain = re.sub(r"https?://(www\.)?", "", url).split("/")[0]
    cred   = get_credential(domain)
    password_field = await page.query_selector('input[type="password"]')
    if not password_field:
        return
    if cred:
        logger.info(f"Logging in to {domain}")
        await _login(page, cred["email"], cred["password"])
    else:
        logger.info(f"Creating new account on {domain}")
        await _signup(page, profile, domain)


async def _login(page, email: str, pwd: str):
    for sel in ['input[name*="email"]', 'input[type="email"]', 'input[name*="user"]']:
        el = await page.query_selector(sel)
        if el:
            await el.fill(email)
            break
    for sel in ['input[type="password"]']:
        el = await page.query_selector(sel)
        if el:
            await el.fill(pwd)
            break
    for sel in ['button[type="submit"]', 'button:has-text("Sign in")', 'button:has-text("Login")']:
        btn = await page.query_selector(sel)
        if btn:
            await btn.click()
            await page.wait_for_timeout(2000)
            break


async def _signup(page, profile: dict, domain: str):
    p   = profile["personal"]
    pwd = secrets.token_urlsafe(14) + "!A1"
    fields = {
        'input[name*="first"]':   p["first_name"],
        'input[name*="last"]':    p["last_name"],
        'input[type="email"]':    p["email"],
        'input[type="password"]': pwd,
        'input[name*="phone"]':   p["phone"],
    }
    for sel, val in fields.items():
        el = await page.query_selector(sel)
        if el and val:
            await el.fill(val)
    for sel in ['button:has-text("Sign up")', 'button:has-text("Register")', 'button[type="submit"]']:
        btn = await page.query_selector(sel)
        if btn:
            await btn.click()
            await page.wait_for_timeout(2000)
            save_credential(domain, p["email"], pwd)
            logger.info(f"Account created on {domain}")
            break
