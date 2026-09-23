import os
import httpx
from loguru import logger

JOB_TRACKER_API_BASE = os.environ.get("JOB_TRACKER_API_BASE", "http://localhost:8080")
SCRAPER_API_KEY = os.environ.get("SCRAPER_API_KEY")


async def ingest_jobs(jobs: list[dict], source: str = "naukri") -> dict:
    """POST scraped jobs to the Spring Boot ingestion endpoint."""
    if not jobs:
        logger.info("No jobs to ingest, skipping POST")
        return {"created": 0, "updated": 0, "unchanged": 0}

    payload = {
        "source": source,
        "jobs": [
            {
                "companyName": job.get("company", "Unknown"),
                "companyCareerPageUrl": job.get("company_url"),
                "title": job["title"],
                "location": job.get("location"),
                "description": job.get("description", ""),
                "externalUrl": job.get("url"),
                "externalJobId": job.get("job_id") or job["url"],  # fallback if no explicit ID
                "postedAt": job.get("posted_at"),  # ISO 8601 string or None
            }
            for job in jobs
        ],
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{JOB_TRACKER_API_BASE}/api/internal/jobs/ingest",
                json=payload,
                headers={"X-API-Key": SCRAPER_API_KEY},
            )
            response.raise_for_status()
            result = response.json()
            logger.info(
                f"Ingested: {result['created']} created, "
                f"{result['updated']} updated, {result['unchanged']} unchanged"
            )
            return result
        except httpx.HTTPStatusError as e:
            logger.error(f"Ingestion failed: {e.response.status_code} {e.response.text}")
            raise
        except httpx.RequestError as e:
            logger.error(f"Could not reach job-tracker API: {e}")
            raise


# Hook into your existing scrape_naukri function:
async def scrape_naukri(prefs: dict) -> list[dict]:
    jobs = []
    # ... your existing Playwright scraping logic stays exactly the same ...

    # At the end, after collecting all jobs:
    await ingest_jobs(jobs, source="naukri")
    return jobs