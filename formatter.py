def format_insights(insights: dict) -> str:
    """
    Formats the extracted insights dict into a clean, readable Telegram message.
    Uses plain text with emoji for visual structure (no markdown parsing needed).
    """
    sentiment = insights.get("sentiment", "neutral")
    score = insights.get("sentiment_score", 5)
    themes = insights.get("themes", [])
    summary = insights.get("summary", "")
    key_insight = insights.get("key_insight", "")
    follow_up = insights.get("follow_up_suggestion")

    sentiment_emoji = {
        "positive": "🟢",
        "neutral": "🟡",
        "negative": "🔴",
        "mixed": "🟠",
    }.get(sentiment, "🟡")

    theme_line = "  •  ".join(themes) if themes else "—"

    lines = [
        "━━━━━━━━━━━━━━━━━━━━",
        "📋  Here's what I heard",
        "━━━━━━━━━━━━━━━━━━━━",
        "",
        f"💬  {summary}",
        "",
        f"✨  Key insight",
        f"    {key_insight}",
        "",
        f"🏷  Themes",
        f"    {theme_line}",
        "",
        f"🌡  Mood   {sentiment_emoji} {sentiment.capitalize()}  ({score}/10)",
    ]

    if follow_up:
        lines += [
            "",
            f"🔍  Worth reflecting on",
            f"    {follow_up}",
        ]

    lines += [
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        "Send another voice note to start a new check-in.",
    ]

    return "\n".join(lines)
