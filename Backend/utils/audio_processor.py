import os
import wave

from pathlib import Path

import yt_dlp

from pydub import AudioSegment
<<<<<<< HEAD
from pydub.exceptions import CouldntDecodeError
=======
>>>>>>> f498b27972b7ba243100bb81c92fd569eba2190a


# ==========================================
# Directories
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DOWNLOAD_DIR = BASE_DIR / "downloads"

DOWNLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)


<<<<<<< HEAD
class UnsupportedAudioFormatError(Exception):
    pass


=======
>>>>>>> f498b27972b7ba243100bb81c92fd569eba2190a
# ==========================================
# Check Valid WAV
# ==========================================

def _is_valid_wav(
    path: Path
) -> bool:

    try:

        with wave.open(
            str(path)
        ) as wav_file:

            return (
                wav_file.getnframes() > 0
            )

    except (
        OSError,
        wave.Error
    ):

        return False


# ==========================================
# Download YouTube Audio
# ==========================================

def download_youtube_audio(
    url: str
) -> str:

    output_path = str(
        DOWNLOAD_DIR / "%(title)s.%(ext)s"
    )


    ydl_opts = {

        "format": "bestaudio/best",

        "outtmpl": output_path,

        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
                "preferredquality": "192",
            }
        ],

        "quiet": True,
    }


    with yt_dlp.YoutubeDL(
        ydl_opts
    ) as ydl:

        info = ydl.extract_info(
            url,
            download=True
        )

        downloaded_path = Path(
            ydl.prepare_filename(info)
        )


    wav_path = downloaded_path.with_suffix(
        ".wav"
    )


    if not _is_valid_wav(
        wav_path
    ):

        if not downloaded_path.exists():

            raise RuntimeError(
                f"WAV conversion failed: {wav_path}"
            )


        audio = AudioSegment.from_file(
            str(downloaded_path)
        )


        audio.export(
            wav_path,
            format="wav"
        )


    if not _is_valid_wav(
        wav_path
    ):

        raise RuntimeError(
            f"Audio conversion failed: {wav_path}"
        )


    return str(wav_path)


# ==========================================
# Convert Audio to WAV
# ==========================================

def convert_to_wav(
    input_path: str
) -> str:

    input_file = Path(
        input_path
    )


    output_path = (
        DOWNLOAD_DIR
        / f"{input_file.stem}_converted.wav"
    )


<<<<<<< HEAD
    try:
        audio = AudioSegment.from_file(
            input_path
        )
    except CouldntDecodeError as exc:
        raise UnsupportedAudioFormatError(
            f"Unsupported or unreadable audio file: {input_file.name}. "
            "Upload a valid file in a format supported by FFmpeg."
        ) from exc

    if len(audio) == 0:
        raise UnsupportedAudioFormatError(
            f"The uploaded file contains no audio: {input_file.name}."
        )
=======
    audio = AudioSegment.from_file(
        input_path
    )
>>>>>>> f498b27972b7ba243100bb81c92fd569eba2190a


    # Mono
    audio = audio.set_channels(
        1
    )


    # 16 KHz
    audio = audio.set_frame_rate(
        16000
    )


    audio.export(
        str(output_path),
        format="wav"
    )


    return str(
        output_path
    )


# ==========================================
# Chunk Audio
# ==========================================

def chunk_audio(
    wav_path: str,
    chunk_minutes: int = 10
) -> list:

    audio = AudioSegment.from_wav(
        wav_path
    )


    chunk_ms = (
        chunk_minutes
        * 60
        * 1000
    )


    chunks = []


    for i, start in enumerate(
        range(
            0,
            len(audio),
            chunk_ms
        )
    ):

        chunk = audio[
            start : start + chunk_ms
        ]


        chunk_path = (
            f"{wav_path}_chunk_{i}.wav"
        )


        chunk.export(
            chunk_path,
            format="wav"
        )


        chunks.append(
            chunk_path
        )


    return chunks


# ==========================================
# Main Processing Function
# ==========================================

def process_input(
    source: str
) -> list:

    # --------------------------------------
    # YouTube URL
    # --------------------------------------

    if (
        source.startswith("http://")
        or source.startswith("https://")
    ):

        print(
            "Detected YouTube URL."
        )

        print(
            "Downloading audio..."
        )


        wav_path = download_youtube_audio(
            source
        )


        wav_path = convert_to_wav(
            wav_path
        )


    # --------------------------------------
    # Local / Uploaded File
    # --------------------------------------

    else:

        print(
            "Detected local/uploaded file."
        )

        print(
            "Converting to WAV..."
        )


        wav_path = convert_to_wav(
            source
        )


    # --------------------------------------
    # Chunk Audio
    # --------------------------------------

    print(
        "Chunking audio..."
    )


    chunks = chunk_audio(
        wav_path
    )


    print(
        chunks
    )


    print(
        f"Audio ready — "
        f"{len(chunks)} chunk(s) created."
    )


    return chunks