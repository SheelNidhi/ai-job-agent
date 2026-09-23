# ============================================================
# FILE: src/scraper/__init__.py
# (leave this empty — just create the file)
# ============================================================


# ============================================================
# FILE: src/scraper/linkedin.py
# ============================================================
import uuid
from loguru import logger


async def scrape_linkedin(prefs: dict) -> list:
    """
    Scrapes LinkedIn jobs using jobspy library.
    Returns list of job dicts.
    """
    jobs = []

    try:
        from jobspy import scrape_jobs
        import pandas as pd
    except ImportError:
        logger.warning("jobspy not installed — skipping LinkedIn. Fix: pip install jobspy")
        return jobs

    for role in prefs["roles"]:
        for loc in prefs["locations"]:
            try:
                logger.info(f"LinkedIn scraping: '{role}' in '{loc}' ...")

                df: pd.DataFrame = scrape_jobs(
                    site_name                  = ["linkedin"],
                    search_term                = role,
                    location                   = loc,
                    results_wanted             = 50,
                    hours_old                  = 24,
                    linkedin_fetch_description = True,
                )

                if df is None or df.empty:
                    logger.warning(f"LinkedIn → 0 results for '{role}' in '{loc}'")
                    continue

                for _, row in df.iterrows():
                    title = str(row.get("title",   "")).strip()
                    url   = str(row.get("job_url", "")).strip()

                    if not title or not url:
                        continue

                    jobs.append({
                        "id":          str(row.get("id") or uuid.uuid4()),
                        "title":       title,
                        "company":     str(row.get("company",     "")).strip(),
                        "location":    str(row.get("location",    "")).strip(),
                        "description": str(row.get("description", "")).strip(),
                        "url":         url,
                        "source":      "linkedin",
                    })

                logger.info(f"LinkedIn → {len(df)} jobs for '{role}' in '{loc}'")

            except Exception as e:
                logger.warning(f"LinkedIn scrape failed ['{role}'/'{loc}']: {e}")

    logger.info(f"LinkedIn total: {len(jobs)} jobs collected")
    return jobs