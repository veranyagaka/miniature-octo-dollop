# Voice Check-in Bot

A Telegram bot that replaces text forms with natural voice conversations.
Send a voice note → bot listens → asks smart follow-ups → returns structured insights.

## Setup

### 1. Clone and install

```bash
cd voicebot
pip install -r requirements.txt
```

### 2. Add your API keys

```bash
cp .env.example .env
```

Edit `.env` and fill in:
- `TELEGRAM_BOT_TOKEN` — from @BotFather on Telegram
- `OPENAI_API_KEY` — from platform.openai.com
- `ANTHROPIC_API_KEY` — from console.anthropic.com

### 3. Run

```bash
python bot.py
```

The bot uses long-polling so no server or webhook needed to run locally.

---

## How it works

```
User sends voice note
        ↓
   Whisper transcribes
        ↓
   Claude decides:
   follow-up needed?
      ↙        ↘
   Yes           No
   Ask Q      Extract insights
      ↓              ↓
 User replies    Format + send
      ↓          structured card
  (loop, max 2
   follow-ups)
```

---

## Project structure

```
voicebot/
├── bot.py                  # main entry point
├── requirements.txt
├── .env.example
└── utils/
    ├── transcribe.py       # Whisper speech-to-text
    ├── intelligence.py     # Claude follow-up + extraction
    ├── session.py          # in-memory conversation state
    └── formatter.py        # formats insights into Telegram message
```

---

## Commands

| Command | Description |
|---------|-------------|
| `/start` | Introduction and instructions |
| `/new` | Reset current session and start fresh |

---

## Cost estimate (per session)

| Service | Usage | ~Cost |
|---------|-------|-------|
| Whisper | ~1 min audio | $0.006 |
| Claude (follow-up) | ~500 tokens | $0.002 |
| Claude (extraction) | ~800 tokens | $0.003 |
| **Total** | | **~$0.01/session** |

---

## Next steps

- [ ] Persist sessions to a database (SQLite or Supabase)
- [ ] Agentic; Tools such as calendar
- [ ] Log outputs to Google Sheets or Notion
- [ ] Add topic selection (/journal, /feedback, /reflect)
- [ ] Add weekly summary command
- [ ] Deploy to Railway or Render for 24/7 uptime
