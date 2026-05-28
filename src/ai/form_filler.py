import anthropic, json, os

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def answer_form_question(question: str, profile: dict, job: dict) -> str:
    p = profile["personal"]
    prompt = f"""Answer this job application question on behalf of the candidate.
Be concise (1–3 sentences unless a word limit is specified).
Answer in first person. Be honest — use only real info from the profile.

CANDIDATE PROFILE:
Name: {p['first_name']} {p['last_name']}
Experience: {profile['preferences']['experience_years']} years
Skills: {profile['preferences']['skills_must_have']}
Resume: {profile['resume']['text'][:500]}

JOB: {job['title']} at {job['company']}

QUESTION: {question}

Return ONLY the answer text, nothing else.
"""
    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=200,
        messages=[{"role": "user", "content": prompt}]
    )
    return msg.content[0].text.strip()
