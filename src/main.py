import sys
import os

# Add src/ directory to Python path so all imports resolve correctly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import asyncio
from loguru import logger
from dotenv import load_dotenv
load_dotenv()

from scraper.linkedin import scrape_linkedin
from scraper.indeed   import scrape_indeed
from scraper.naukri   import scrape_naukri
from ai.job_filter    import score_job
from ai.resume_tailor import tailor_resume, save_resume_pdf
from ai.cover_letter  import generate_cover_letter
from browser.applicator import apply_to_job
from storage.db       import init_db, is_already_applied, mark_applied
from notify.notifier  import notify, send_daily_summary
from utils            import load_profile

logger.add("logs/agent_{time}.log", rotation="1 day", retention="7 days")

async def run_agent():
    profile = load_profile("config/profile.yaml")
    prefs   = profile["preferences"]
    init_db()

    if prefs.get("dry_run"):
        logger.info("DRY RUN mode — will score jobs but NOT apply")

    all_jobs = []
    if prefs["scrapers"].get("linkedin"):
        all_jobs += await scrape_linkedin(prefs)
    if prefs["scrapers"].get("indeed"):
        all_jobs += await scrape_indeed(prefs)
    if prefs["scrapers"].get("naukri"):
        all_jobs += await scrape_naukri(prefs)

    logger.info(f"Total jobs scraped: {len(all_jobs)}")

    applied = failed = skipped = 0

    for job in all_jobs[:prefs["max_applications_per_day"]]:
        job_id = job["id"]

        if is_already_applied(job_id):
            skipped += 1
            continue

        result = score_job(job, profile)
        score  = result["score"]
        logger.info(f"[{score}/100] {job['title']} @ {job['company']} | {result['reason']}")

        if score < prefs["min_match_score"]:
            mark_applied(job_id, "skipped_score", score)
            skipped += 1
            continue

        tailored    = tailor_resume(profile["resume"]["base_path"], job["description"])
        resume_path = save_resume_pdf(tailored, job_id)
        cover       = generate_cover_letter(job, profile)

        if prefs.get("dry_run"):
            mark_applied(job_id, "dry_run", score)
            logger.info(f"DRY RUN: would apply to {job['title']} @ {job['company']}")
            continue

        try:
            await apply_to_job(job["url"], profile, resume_path, cover)
            mark_applied(job_id, "applied", score)
            notify(f"✅ Applied: {job['title']} @ {job['company']} (score {score})")
            applied += 1
        except Exception as e:
            mark_applied(job_id, "failed", score, str(e))
            notify(f"❌ Failed: {job['title']} @ {job['company']} — {e}", level="error")
            logger.error(f"Apply failed [{job_id}]: {e}")
            failed += 1

    send_daily_summary(applied, failed, skipped)

if __name__ == "__main__":
    asyncio.run(run_agent())
