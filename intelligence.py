import anthropic
import os
import json


client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

LISTENER_SYSTEM = """You are a warm, thoughtful conversation assistant helping someone reflect on their day or experience.

Your job is to decide what to do next in the conversation. You will receive:
- The original question that was asked
- The conversation so far (what the user has said)

You must respond ONLY with a JSON object in this exact format:
{
  "action": "follow_up" or "done",
  "message": "your follow-up question if action is follow_up, otherwise null"
}

Rules:
- Ask a follow-up if the user's response is vague, very short, or if one natural question would unlock significantly more insight
- Maximum 2 follow-up questions total per session — do not drag it out
- If you have enough to work with, set action to "done"
- Follow-up questions should feel like a curious friend, not a therapist or a form
- Never ask multiple questions at once — pick the single most valuable one
- Keep questions short and conversational"""


EXTRACTOR_SYSTEM = """You are an expert at extracting structured insights from conversational speech.

You will receive a topic/question and the full conversation transcript. Extract the following and return ONLY a JSON object:

{
  "summary": "2-3 sentence summary of what the person expressed, written in second person (you felt...)",
  "themes": ["theme1", "theme2", "theme3"],
  "sentiment": "positive" or "neutral" or "negative" or "mixed",
  "sentiment_score": a number from 1 (very negative) to 10 (very positive),
  "key_insight": "the single most important thing they expressed, in one sentence",
  "follow_up_suggestion": "one optional thing worth reflecting on further, or null"
}

Be specific and honest. Don't over-sanitize or make things sound better than they were."""


def should_follow_up(topic: str, conversation: list[dict], followup_count: int) -> dict:
    """
    Decides whether to ask a follow-up question or end the session.
    conversation is a list of {"role": "user"/"assistant", "content": "..."}
    Returns {"action": "follow_up"/"done", "message": str|None}
    """
    if followup_count >= 2:
        return {"action": "done", "message": None}

    conversation_text = "\n".join(
        f"{m['role'].upper()}: {m['content']}" for m in conversation
    )

    prompt = f"""Topic/question: {topic}

Conversation so far:
{conversation_text}

What should happen next?"""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=300,
        system=LISTENER_SYSTEM,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response.content[0].text.strip()
    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())


def extract_insights(topic: str, conversation: list[dict]) -> dict:
    """
    Extracts structured insights from the full conversation.
    Returns a dict with summary, themes, sentiment, etc.
    """
    conversation_text = "\n".join(
        f"{m['role'].upper()}: {m['content']}" for m in conversation
    )

    prompt = f"""Topic/question: {topic}

Full conversation:
{conversation_text}

Extract the structured insights."""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=600,
        system=EXTRACTOR_SYSTEM,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())
