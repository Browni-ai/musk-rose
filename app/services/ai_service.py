import httpx

from app.core.config import settings


class AiServiceError(Exception):
    pass


async def generate_followup(
    *,
    question: str,
    answer_a: str,
    answer_b: str,
    name_a: str,
    name_b: str,
) -> str:
    if not settings.anthropic_api_key:
        raise AiServiceError("ANTHROPIC_API_KEY is not configured")

    prompt = f"""A Muslim couple is working through pre-marriage questions together.

The question was: "{question}"

{name_a}'s answer: "{answer_a}"
{name_b}'s answer: "{answer_b}"

Write ONE follow-up question that responds specifically to the nuance between their two answers. Make it thought-provoking and personal to what they said — not a generic question. Return only the question itself, no preamble or explanation."""

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "Content-Type": "application/json",
                "x-api-key": settings.anthropic_api_key,
                "anthropic-version": "2023-06-01",
            },
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 200,
                "messages": [{"role": "user", "content": prompt}],
            },
        )

    if response.status_code >= 400:
        raise AiServiceError(f"Anthropic API error: {response.status_code}")

    data = response.json()
    text = (data.get("content") or [{}])[0].get("text", "").strip()
    return text
