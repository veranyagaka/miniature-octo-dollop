import openai
import os
import tempfile


def transcribe_audio(ogg_bytes: bytes) -> str:
    """
    Takes raw OGG audio bytes from Telegram voice note,
    saves to a temp file, and transcribes via Whisper.
    Returns the transcribed text string.
    """
    client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
        tmp.write(ogg_bytes)
        tmp_path = tmp.name

    try:
        with open(tmp_path, "rb") as audio_file:
            response = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text"
            )
        return response.strip()
    finally:
        os.unlink(tmp_path)
