
import os

from dotenv import load_dotenv
from groq import Groq


# =========================================================
# LOAD ENV
# =========================================================

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


# =========================================================
# GROQ CLIENT
# =========================================================

client = Groq(
    api_key=GROQ_API_KEY
)


# =========================================================
# MODEL CONFIGURATION
# =========================================================

WHISPER_MODEL = "whisper-large-v3"


# =========================================================
# ENGLISH SPEECH TO TEXT
# =========================================================

def transcribe_chunk_whisper(chunk_path: str) -> str:

    with open(chunk_path, "rb") as audio_file:

        transcription = client.audio.transcriptions.create(
            file=(
                os.path.basename(chunk_path),
                audio_file.read()
            ),
            model=WHISPER_MODEL,
            language="en",
            response_format="json",
            temperature=0
        )

    return transcription.text


# =========================================================
# HINDI / HINGLISH TO ENGLISH TRANSLATION
# =========================================================

def translate_chunk_groq(chunk_path: str) -> str:

    with open(chunk_path, "rb") as audio_file:

        translation = client.audio.translations.create(
            file=(
                os.path.basename(chunk_path),
                audio_file.read()
            ),
            model=WHISPER_MODEL,
            response_format="json",
            temperature=0
        )

    return translation.text


# =========================================================
# LANGUAGE BASED TRANSCRIPTION
# =========================================================

def transcribe_chunk(
    chunk_path: str,
    language: str = "english"
) -> str:

    language = language.lower()

    if language in ["hindi", "hinglish"]:

        return translate_chunk_groq(chunk_path)

    return transcribe_chunk_whisper(chunk_path)


# =========================================================
# TRANSCRIBE ALL CHUNKS
# =========================================================

def transcribe_all(
    chunks: list,
    language: str = "english"
) -> str:

    full_transcript = ""

    language = language.lower()

    print("Using Groq Whisper Large V3 API.")

    for i, chunk in enumerate(chunks):

        print(
            f"Transcribing chunk {i + 1}/{len(chunks)}..."
        )

        text = transcribe_chunk(
            chunk,
            language=language
        )

        full_transcript += text + " "

    print("Transcription complete.")

    return full_transcript.strip()
