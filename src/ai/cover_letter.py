import anthropic
import os
from loguru import logger

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def answer_form_question(question: str, profile: dict, job: dict) -> str:
    p = profile["personal"]
    prompt = f"""Answer this job application form question on behalf of the candidate.

Instructions:
- Answer in first person
- Be concise: 1–3 sentences unless a specific word/character limit is given
- Use ONLY real information from the candidate profile — never invent details
- If the question asks for a number (years of experience, salary), give a direct number

CANDIDATE:
- Name      : {p['first_name']} {p['last_name']}
- Experience: {profile['preferences']['experience_years']} years
- Skills    : {profile['preferences']['skills_must_have']}
- Location  : {p['location']}
- Resume    : {profile['resume']['text'][:500]}

JOB: {job.get('title', '')} at {job.get('company', '')}

FORM QUESTION: {question}

Return ONLY the answer text. Nothing else.
"""
    try:
        msg = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}]
        )
        return msg.content[0].text.strip()
    except Exception as e:
        logger.error(f"Form filler failed for '{question}': {e}")
        return ""