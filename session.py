"""
In-memory session store.
Each user gets a session dict while their conversation is active.

Session shape:
{
    "topic": str,                        # the opening question asked
    "conversation": [                    # full message history
        {"role": "assistant", "content": "..."},
        {"role": "user",      "content": "..."},
    ],
    "followup_count": int,               # how many follow-ups have been asked
    "active": bool                       # whether session is still collecting input
}
"""

_sessions: dict[int, dict] = {}

OPENING_QUESTIONS = [
    "How has your day been so far? You can just talk — no need to structure it.",
    "What's been on your mind today? Take your time.",
    "Tell me about your day. What stood out to you?",
]

import random

def get_opening_question() -> str:
    return random.choice(OPENING_QUESTIONS)


def create_session(user_id: int, topic: str) -> None:
    _sessions[user_id] = {
        "topic": topic,
        "conversation": [{"role": "assistant", "content": topic}],
        "followup_count": 0,
        "active": True,
    }


def get_session(user_id: int) -> dict | None:
    return _sessions.get(user_id)


def add_user_message(user_id: int, text: str) -> None:
    _sessions[user_id]["conversation"].append({"role": "user", "content": text})


def add_assistant_message(user_id: int, text: str) -> None:
    _sessions[user_id]["conversation"].append({"role": "assistant", "content": text})
    _sessions[user_id]["followup_count"] += 1


def close_session(user_id: int) -> None:
    if user_id in _sessions:
        _sessions[user_id]["active"] = False


def clear_session(user_id: int) -> None:
    _sessions.pop(user_id, None)
