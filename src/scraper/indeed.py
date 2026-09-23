from jobspy import scrape_jobs
import pandas as pd
import uuid
from loguru import logger

async def scrape_indeed(prefs: dict) -> list[dict]:
    jobs = []
    for role in prefs["roles"]:
        for loc in prefs["locations"]:
            try:
                df: pd.DataFrame = scrape_jobs(
                    site_name=["indeed"],
                    search_term=role,
                    location=loc,
                    results_wanted=50,
                    hours_old=24,
                    country_indeed="india",
                )
                for _, row in df.iterrows():
                    jobs.append({
                        "id":          str(row.get("id") or uuid.uuid4()),
                        "title":       str(row.get("title", "")),
                        "company":     str(row.get("company", "")),
                        "location":    str(row.get("location", "")),
                        "description": str(row.get("description", "")),
                        "url":         str(row.get("job_url", "")),
                        "source":      "indeed",
                    })
                logger.info(f"Indeed → {len(df)} jobs for '{role}' in {loc}")
            except Exception as e:
                logger.warning(f"Indeed scrape failed [{role}/{loc}]: {e}")
    return jobs