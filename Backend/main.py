from dotenv import load_dotenv
import uuid
load_dotenv()

import os
import shutil

from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Form
)


from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

<<<<<<< HEAD
from utils.audio_processor import (
    UnsupportedAudioFormatError,
    process_input
)
=======
from utils.audio_processor import process_input
>>>>>>> f498b27972b7ba243100bb81c92fd569eba2190a
from core.transcriber import transcribe_all
from core.summarizer import (
    generate_summary,
    extract_meeting_details
)
from core.question_answer import create_rag_chain


# ==========================================
# FastAPI App
# ==========================================

app = FastAPI(
    title="AI Video Assistant API",
    description="Backend API for transcription, summary and Q&A",
    version="1.0.0"
)


# ==========================================
# CORS
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# Upload Folder
# ==========================================

UPLOAD_DIR = "uploads"

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True
)


# ==========================================
# RAG Chain
# ==========================================

rag_chain = None


# ==========================================
# Request Models
# ==========================================

class ProcessRequest(BaseModel):
    url: str
    language: str


class QuestionRequest(BaseModel):
    question: str


# ==========================================
# Home Route
# ==========================================

@app.get("/")
def home():

    return {
        "message": "AI Video Assistant Backend is running"
    }


# ==========================================
# Process YouTube Video
# ==========================================

@app.post("/process")
def process_video(request: ProcessRequest):

    global rag_chain

    try:

        print("\n" + "=" * 50)
        print("PROCESSING YOUTUBE VIDEO")
        print("=" * 50)

        print("YouTube URL:", request.url)
        print("Language:", request.language)

        # ----------------------------------
        # Step 1: Download + Process Audio
        # ----------------------------------

        print("\nDownloading and processing audio...")

        chunks = process_input(
            request.url
        )

        print("Audio processing completed.")


        # ----------------------------------
        # Step 2: Transcription
        # ----------------------------------

        print("\nStarting transcription...")

        transcript = transcribe_all(
            chunks,
            language=request.language
        )

        print("Transcription completed.")


        # ----------------------------------
        # Step 3: Generate Summary
        # ----------------------------------

        print("\nGenerating summary...")

        summary = generate_summary(
            transcript
        )


        # ----------------------------------
        # Step 4: Extract Meeting Details
        # ----------------------------------

        print("\nExtracting meeting details...")

        details = extract_meeting_details(
            transcript
        )


        # ----------------------------------
        # Step 5: Create RAG Chain
        # ----------------------------------

        print("\nCreating RAG pipeline...")

        document_id = str(uuid.uuid4())

        rag_chain = create_rag_chain(
          transcript,
           document_id
          )

        print("RAG pipeline ready.")


        # ----------------------------------
        # Response
        # ----------------------------------

        return {
            "success": True,
            "title": summary.title,
            "summary": summary.summary,
            "action_items": details.action_items,
            "key_decisions": details.key_decisions,
            "open_questions": details.open_questions
        }

<<<<<<< HEAD
=======

>>>>>>> f498b27972b7ba243100bb81c92fd569eba2190a
    except Exception as e:

        print("ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# Process Uploaded Audio File
# ==========================================

@app.post("/process-file")
async def process_audio_file(
    file: UploadFile = File(...),
    language: str = Form("english")
):

    global rag_chain

    try:

        print("\n" + "=" * 50)
        print("PROCESSING UPLOADED AUDIO")
        print("=" * 50)
        print("File:", file.filename)
        print("Language:", language)


        # ----------------------------------
        # Step 1: Save Uploaded File
        # ----------------------------------

        file_path = os.path.join(
            UPLOAD_DIR,
            file.filename
        )

        print("\nSaving file...")

        with open(
            file_path,
            "wb"
        ) as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )

        print(
            "File saved:",
            file_path
        )


        # ----------------------------------
        # Step 2: Process Audio
        # ----------------------------------

        print("\nProcessing uploaded audio...")

        chunks = process_input(
            file_path
        )

        print(
            "Audio processing completed."
        )


        # ----------------------------------
        # Step 3: Transcription
        # ----------------------------------

        print("\nStarting transcription...")

        transcript = transcribe_all(
            chunks,
            language=language
        )

        print(
            "Transcription completed."
        )


        # ----------------------------------
        # Step 4: Generate Summary
        # ----------------------------------

        print("\nGenerating summary...")

        summary = generate_summary(
            transcript
        )


        # ----------------------------------
        # Step 5: Extract Details
        # ----------------------------------

        print("\nExtracting meeting details...")

        details = extract_meeting_details(
            transcript
        )


        # ----------------------------------
        # Step 6: Create RAG
        # ----------------------------------

        print("\nCreating RAG pipeline...")
        document_id = str(uuid.uuid4())

        rag_chain = create_rag_chain(
            transcript,
            document_id
        )

        print(
            "RAG pipeline ready."
        )


        # ----------------------------------
        # Response
        # ----------------------------------

        return {
            "success": True,
            "title": summary.title,
            "summary": summary.summary,
            "action_items": details.action_items,
            "key_decisions": details.key_decisions,
            "open_questions": details.open_questions
        }


<<<<<<< HEAD
    except UnsupportedAudioFormatError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e

=======
>>>>>>> f498b27972b7ba243100bb81c92fd569eba2190a
    except Exception as e:

        print("ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# Ask Question
# ==========================================

@app.post("/ask")
def ask_question(
    request: QuestionRequest
):

    global rag_chain


    # ----------------------------------
    # Check RAG
    # ----------------------------------

    if rag_chain is None:

        raise HTTPException(
            status_code=400,
            detail="Please process a video or audio file before asking questions."
        )


    try:

        print(
            f"\nQuestion: {request.question}"
        )


        # ----------------------------------
        # Ask RAG
        # ----------------------------------

        answer = rag_chain.invoke(
            request.question
        )


        print(
            f"Answer: {answer}"
        )


        # ----------------------------------
        # Response
        # ----------------------------------

        return {
            "success": True,
            "question": request.question,
            "answer": answer
        }


    except Exception as e:

        print(
            "ERROR:",
            str(e)
        )

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )