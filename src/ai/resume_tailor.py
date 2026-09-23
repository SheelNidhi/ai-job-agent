def tailor_resume(base_resume: str, job_description: str) -> str:
    prompt = f"""
Rewrite this resume to better match the job description.
Keep all facts accurate — only reorder, rephrase, and emphasise relevant skills.
Return the full resume text only.

BASE RESUME:
{base_resume}

JOB DESCRIPTION:
{job_description}
"""
    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )
    return msg.content[0].text