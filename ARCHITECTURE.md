# Project Architecture

## System overview

The application has a React/Vite frontend, a FastAPI backend, and two external AI/data services: Groq and Pinecone. The backend coordinates media processing, transcription, summarization, and transcript question answering.

```mermaid
flowchart LR
    User[User] --> Browser[React app in browser]
    Browser --> UI[VideoForm, Result, Chat]
    UI --> Client[Frontend API service]
    Client -->|HTTP JSON or multipart| API[FastAPI application]

    API --> Routes[Processing and question routes]
    Routes --> Media[Audio processing]
    Media -->|YouTube source| YTDLP[yt-dlp]
    Media -->|Decode, convert, chunk| FFmpeg[FFmpeg via Pydub]
    Media --> Files[Backend uploads and downloads]

    Routes -->|Audio chunks| Speech[Groq Whisper API]
    Speech --> Transcript[Transcript text]
    Transcript --> Summary[Groq chat model]
    Transcript --> RAG[Transcript indexing]
    RAG --> Pinecone[Pinecone integrated-embedding index]

    Client -->|POST /ask| API
    API --> Retriever[Transcript retriever]
    Retriever --> Pinecone
    Pinecone -->|Relevant transcript context| Retriever
    Retriever -->|Question and context| ChatModel[Groq chat model]
    ChatModel --> Routes
    Summary --> Routes
    Routes -->|HTTP response| Client
```

## Components

| Component | Location | Responsibility |
| --- | --- | --- |
| User interface | `Frontend/src/components/` | Select YouTube or upload mode, choose language, show results/errors, and submit transcript questions. |
| Frontend API client | `Frontend/src/services/api.js` | Sends requests to the backend at `http://127.0.0.1:8000`. |
| API orchestration | `Backend/main.py` | Exposes FastAPI endpoints, coordinates processing, and returns JSON results. |
| Audio processor | `Backend/utils/audio_processor.py` | Downloads YouTube audio, converts input to mono 16 kHz WAV, and splits it into 10-minute chunks. |
| Transcriber | `Backend/core/transcriber.py` | Uses Groq Whisper `whisper-large-v3` for English transcription or Hindi/Hinglish-to-English translation. |
| Summarizer | `Backend/core/summarizer.py` | Uses Groq chat completions to create a title, summary, action items, decisions, and open questions. |
| RAG pipeline | `Backend/core/question_answer.py` | Writes transcript chunks to Pinecone and retrieves relevant chunks for questions. |
| Local file storage | `Backend/uploads/`, `Backend/downloads/` | Holds uploaded source files and generated audio/chunks while processing. |

## Processing flows

### YouTube URL or uploaded audio

1. The frontend calls `POST /process` with a YouTube URL, or `POST /process-file` with a multipart audio file.
2. The backend downloads YouTube audio with yt-dlp or saves the uploaded file.
3. Pydub uses FFmpeg to decode the media, convert it to mono 16 kHz WAV, and split it into 10-minute chunks.
4. The backend sends chunks to Groq Whisper. English is transcribed; Hindi/Hinglish is translated to English.
5. The summarizer sends the transcript through Groq to produce the response fields shown in the UI.
6. The RAG pipeline splits the transcript into 1,000-character chunks with 200-character overlap and writes them to the Pinecone `aivideo` index in the `transcripts` namespace.
7. The backend returns the title, summary, action items, key decisions, and open questions to the frontend.

### Transcript question answering

1. The frontend calls `POST /ask` with a question.
2. The backend retrieves up to four relevant chunks from Pinecone, filtered by the active document ID.
3. Pinecone's configured integrated-embedding model embeds the query and stored text. The model name is configured on the Pinecone index, not in this code.
4. The backend sends the retrieved context and question to the Groq chat model.
5. The answer is returned to the frontend.

## API boundary

| Endpoint | Input | Output or behavior |
| --- | --- | --- |
| `GET /` | None | Health message. |
| `POST /process` | JSON: `url`, `language` | Processes a YouTube video and returns meeting results. |
| `POST /process-file` | Multipart: `file`, optional `language` | Processes an uploaded audio file and returns meeting results. |
| `POST /ask` | JSON: `question` | Answers using the active transcript; returns HTTP 400 if no transcript has been processed. |

Unsupported or unreadable uploaded media returns HTTP 400 with a detail message for the frontend error banner. Other processing failures return HTTP 500.

## Runtime and configuration

- The frontend is a Vite development server, normally at `http://localhost:5173`.
- The FastAPI backend runs at `http://127.0.0.1:8000`; CORS is configured for the local Vite origins.
- Groq credentials are read from `GROQ_API_KEY`.
- Pinecone credentials are read from `PINECONE_API_KEY`.
- FFmpeg must be installed separately and available on `PATH`.
- The configured Pinecone index is `aivideo`; its integrated embedding configuration must support the `chunk_text` field used by the application.

## State and operational limitations

- The active RAG chain and document ID are held in a module-level variable in the backend. Processing another source replaces the active chain; restarting the backend clears it.
- Transcript chunks are stored in Pinecone, but the application does not provide a transcript-history or multi-user session store.
- Uploaded formats are limited to media that the installed FFmpeg build can decode. The file picker is intended for audio files.
- Generated uploads, converted audio, and chunks are written to local directories and are not automatically cleaned up by the current application.
