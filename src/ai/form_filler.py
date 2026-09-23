import os
from loguru import logger


def answer_form_question(question: str, profile: dict, job: dict) -> str:
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        p = profile["personal"]
        prompt = f"""Answer this job application question on behalf of the candidate.
- Answer in first person, 1-3 sentences
- Use ONLY real info from profile, never invent
CANDIDATE: {p['first_name']} {p['last_name']}
EXPERIENCE: {profile['preferences']['experience_years']} years
SKILLS: {profile['preferences']['skills_must_have']}
QUESTION: {question}
Return ONLY the answer text.
"""
        msg = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}]
        )
        return msg.content[0].text.strip()
    except Exception as e:
        logger.error(f"Form filler failed: {e}")
        return ""
