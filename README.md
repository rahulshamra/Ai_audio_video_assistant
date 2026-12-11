# AI Audio/Video Assistant

An application that transcribes audio from YouTube videos or uploaded audio files, creates a meeting summary, extracts action items and decisions, and lets users ask questions about the transcript.

See [ARCHITECTURE.md](./ARCHITECTURE.md) for the component architecture and request/data flows.

## Features

- Process a YouTube URL or upload an audio file.
- Convert audio to mono, 16 kHz WAV and split it into 10-minute chunks.
- Transcribe English audio with Groq Whisper `whisper-large-v3`.
- Translate Hindi/Hinglish audio to English with Groq Whisper.
- Generate a title, summary, action items, key decisions, and open questions with Groq.
- Store transcript chunks in Pinecone and retrieve relevant context for follow-up questions.
- Display results and processing errors in the React frontend.

Uploaded formats depend on what the installed FFmpeg build can decode. Unsupported or unreadable uploads return an HTTP 400 error, which the frontend displays.

## Project flow

```mermaid
flowchart TD
    User[User] --> UI[React frontend]
    UI -->|YouTube URL: POST /process| API[FastAPI backend]
    UI -->|Audio upload: POST /process-file| API

    API --> Source{Input source}
    Source -->|YouTube| YT[yt-dlp downloads audio]
    Source -->|Uploaded file| Save[Save upload]
    YT --> Convert[FFmpeg / Pydub converts to WAV]
    Save --> Convert
    Convert --> Chunk[Mono 16 kHz WAV, split into 10-minute chunks]
    Chunk --> STT[Groq Whisper transcription]
    STT --> Transcript[Transcript text]

    Transcript --> Summary[Groq creates title and summary]
    Summary --> Details[Groq extracts action items decisions and questions]
    Details --> Split[Split transcript for retrieval]
    Split --> Pinecone[Pinecone stores transcript chunks]
    Pinecone --> Response[Return results to frontend]
    Response --> UI

    UI -->|Question: POST /ask| API
    API --> Retrieve[Pinecone retrieves relevant transcript context]
    Retrieve --> Answer[Groq answers using the retrieved context]
    Answer --> UI
```

### Processing details

1. The frontend submits a YouTube URL or an audio file with a selected language.
2. The backend downloads or saves the input and uses FFmpeg/Pydub to convert it to mono, 16 kHz WAV.
3. The WAV is split into 10-minute chunks. English uses Groq transcription; Hindi/Hinglish uses Groq translation to English.
4. Groq generates a meeting title, summary, action items, key decisions, and open questions.
5. The transcript is split into overlapping text chunks and upserted into the configured Pinecone index. Pinecone's index configuration supplies integrated embeddings.
6. When the user asks a question, Pinecone searches the current transcript's chunks. Groq answers using the retrieved context.

The current RAG chain is held in backend memory. Restarting the backend clears the active chat context; process a video or audio file again before asking questions.

## Repository layout

```text
Backend/
  main.py                 FastAPI routes and processing orchestration
  requirements.txt        Python dependencies
  core/
    transcriber.py        Groq Whisper transcription and translation
    summarizer.py         Summary and meeting-detail generation
    question_answer.py    Pinecone retrieval and Groq Q&A chain
  utils/
    audio_processor.py    Download, convert, and chunk audio
Frontend/
  src/
    App.jsx               App state and error display
    components/           Upload form, results, and chat UI
    services/api.js       Requests to the backend
```

## Requirements

- Python and pip
- Node.js and npm
- FFmpeg installed and available on `PATH`
- Groq API key
- Pinecone API key and a Pinecone index named `aivideo` configured for integrated text embeddings, with a `chunk_text` field

The backend requirements include `audioop-lts` for Python 3.13 and newer. FFmpeg is a separate system executable and is not installed by pip.

## Configuration

Create `Backend/.env` and add your API keys:

```dotenv
GROQ_API_KEY=your_groq_api_key
PINECONE_API_KEY=your_pinecone_api_key
```

Keep `.env` private and do not commit real API keys.

The Pinecone code uses index `aivideo` and namespace `transcripts`. The integrated embedding model is selected in the Pinecone index configuration; it is not named in the application code.

## Run locally (Windows PowerShell)

### Backend

From the project root:

```powershell
cd Backend
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

The API is available at `http://127.0.0.1:8000`. Interactive API documentation is at `http://127.0.0.1:8000/docs`.

### Frontend

In a second terminal, from the project root:

```powershell
cd Frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (normally `http://localhost:5173`). The frontend currently sends API requests to `http://127.0.0.1:8000`.

## API routes

| Method | Route | Purpose |
| --- | --- | --- |
| `GET` | `/` | Backend health message |
| `POST` | `/process` | Process a YouTube URL; JSON body: `{"url": "...", "language": "english"}` |
| `POST` | `/process-file` | Process an uploaded file using multipart fields `file` and optional `language` |
| `POST` | `/ask` | Ask about the active transcript; JSON body: `{"question": "..."}` |

`/process` and `/process-file` return a title, summary, action items, key decisions, and open questions. `/ask` returns an answer based on retrieved transcript context. Unsupported or unreadable uploaded audio returns HTTP 400; other processing failures return HTTP 500.

## Runtime files

When run from the `Backend` directory, uploaded files are saved under `Backend/uploads/`, and downloaded, converted, and chunked audio is written under `Backend/downloads/`.
