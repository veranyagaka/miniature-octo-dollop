import os
import logging
from dotenv import load_dotenv

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from utils.transcribe import transcribe_audio
from utils.intelligence import should_follow_up, extract_insights
from utils.session import (
    create_session,
    get_session,
    add_user_message,
    add_assistant_message,
    close_session,
    clear_session,
    get_opening_question,
)
from utils.formatter import format_insights

load_dotenv()
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# ── /start ────────────────────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Hey! I'm your voice check-in assistant.\n\n"
        "Send me a voice note and I'll listen, ask a follow-up or two if needed, "
        "then give you a structured summary of what you shared.\n\n"
        "Send a voice note whenever you're ready."
    )


# ── /new  (reset session) ─────────────────────────────────────────────────────

async def new_session(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    clear_session(user_id)
    await update.message.reply_text(
        "Session cleared. Send a voice note to start fresh."
    )


# ── voice note handler ────────────────────────────────────────────────────────

async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    session = get_session(user_id)

    # ── Step 1: download the voice note ──────────────────────────────────────
    await update.message.reply_text("🎧 Got it, transcribing...")

    voice = update.message.voice
    file = await context.bot.get_file(voice.file_id)
    ogg_bytes = bytes(await file.download_as_bytearray())

    # ── Step 2: transcribe ───────────────────────────────────────────────────
    try:
        transcript = transcribe_audio(ogg_bytes)
    except Exception as e:
        logger.error(f"Transcription error: {e}")
        await update.message.reply_text(
            "Sorry, I couldn't transcribe that. Try again?"
        )
        return

    if not transcript or len(transcript.strip()) < 5:
        await update.message.reply_text(
            "I didn't catch anything there. Try sending a slightly longer voice note."
        )
        return

    logger.info(f"[{user_id}] Transcript: {transcript[:80]}...")

    # ── Step 3: create session if this is the first message ──────────────────
    if not session or not session["active"]:
        topic = get_opening_question()
        create_session(user_id, topic)
        session = get_session(user_id)

    # ── Step 4: add user's message to conversation ───────────────────────────
    add_user_message(user_id, transcript)

    # ── Step 5: decide — follow up or extract? ───────────────────────────────
    await update.message.reply_text("💭 Thinking...")

    try:
        decision = should_follow_up(
            topic=session["topic"],
            conversation=session["conversation"],
            followup_count=session["followup_count"],
        )
    except Exception as e:
        logger.error(f"Intelligence error: {e}")
        await update.message.reply_text(
            "Something went wrong processing that. Try again?"
        )
        return

    if decision["action"] == "follow_up":
        # ── Ask follow-up ────────────────────────────────────────────────────
        follow_up_q = decision["message"]
        add_assistant_message(user_id, follow_up_q)
        await update.message.reply_text(f"🎙 {follow_up_q}")

    else:
        # ── Extract insights and wrap up ─────────────────────────────────────
        close_session(user_id)
        await update.message.reply_text("✍️ Putting it all together...")

        try:
            insights = extract_insights(
                topic=session["topic"],
                conversation=session["conversation"],
            )
            formatted = format_insights(insights)
        except Exception as e:
            logger.error(f"Extraction error: {e}")
            await update.message.reply_text(
                "I had trouble structuring that. Here's what I transcribed:\n\n"
                + transcript
            )
            return

        await update.message.reply_text(formatted)
        clear_session(user_id)


# ── text fallback ─────────────────────────────────────────────────────────────

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Send me a voice note 🎙 — that's where the magic happens.\n"
        "Use /new to reset, or /start for help."
    )


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN not set in .env")

    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("new", new_session))
    app.add_handler(MessageHandler(filters.VOICE, handle_voice))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    logger.info("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
