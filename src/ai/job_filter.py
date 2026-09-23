import anthropic, json

client = anthropic.Anthropic()

def score_job(job: dict, profile: dict) -> dict:
    prompt = f"""
You are a job match evaluator.

CANDIDATE PROFILE:
{json.dumps(profile, indent=2)}

JOB DESCRIPTION:
Title: {job['title']}
Company: {job['company']}
Description: {job['description']}

Score this job match from 0–100 and explain why.
Return JSON only:
{{"score": 82, "reason": "strong match on Python and AWS", "apply": true}}
"""
    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}]
    )
    return json.loads(msg.content[0].text)