import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import BaseModel, Field


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()


# ==========================================
# STRUCTURED OUTPUT 1
# Title + Summary
# ==========================================

class SummaryOutput(BaseModel):

    title: str = Field(
        description="Short professional meeting title, maximum 8 words"
    )

    summary: str = Field(
        description="Professional meeting summary in bullet points"
    )


# ==========================================
# STRUCTURED OUTPUT 2
# Action Items + Decisions + Questions
# ==========================================

class MeetingDetails(BaseModel):

    action_items: list[str] = Field(
        description="Action items with task, owner and deadline if mentioned"
    )

    key_decisions: list[str] = Field(
        description="Important decisions made during the meeting"
    )

    open_questions: list[str] = Field(
        description="Unresolved questions or topics requiring follow-up"
    )


# ==========================================
# LLM - GROQ
# ==========================================

def get_llm():

    return ChatGroq(
        model="openai/gpt-oss-20b",
        groq_api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.2
    )


# ==========================================
# SPLIT TRANSCRIPT
# ==========================================

def split_transcript(transcript: str):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=3000,
        chunk_overlap=200
    )

    return splitter.split_text(transcript)


# ==========================================
# TITLE + SUMMARY
# ==========================================

def generate_summary(transcript: str):

    llm = get_llm()

    chunks = split_transcript(transcript)

    summaries = []

    # ------------------------------------------
    # Summarize each chunk
    # ------------------------------------------

    for chunk in chunks:

        prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                """
                You are an expert meeting summarizer.

                Analyze this part of the meeting transcript.

                Generate:

                1. Important points from this part.
                2. Do not invent information.

                Return only the important information.
                """
            ),
            ("human", "{transcript}")
        ])

        chain = prompt | llm

        result = chain.invoke({
            "transcript": chunk
        })

        summaries.append(result.content)

    # ------------------------------------------
    # Combine chunk summaries
    # ------------------------------------------

    combined = "\n\n".join(summaries)

    # ------------------------------------------
    # Final Title + Summary
    # ------------------------------------------

    final_prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are an expert meeting summarizer.

            From the provided partial summaries:

            1. Generate a short professional meeting title.
               Maximum 8 words.

            2. Generate a concise professional meeting summary.
               Use bullet points.

            Do not invent information.
            Only use information from the provided summaries.
            """
        ),
        ("human", "{text}")
    ])

    # Structured output
    structured_llm = llm.with_structured_output(
        SummaryOutput
    )

    chain = final_prompt | structured_llm

    return chain.invoke({
        "text": combined
    })


# ==========================================
# ACTION ITEMS + DECISIONS + QUESTIONS
# ==========================================

def extract_meeting_details(transcript: str):

    llm = get_llm()

    chunks = split_transcript(transcript)

    all_details = []

    # ------------------------------------------
    # Process each chunk
    # ------------------------------------------

    for chunk in chunks:

        prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                """
                You are an expert meeting analyst.

                From this part of the meeting transcript, extract:

                1. Action Items
                   - Task
                   - Owner
                   - Deadline
                   - If deadline is not mentioned,
                     write "Not specified".

                2. Key Decisions
                   - Extract important decisions.

                3. Open Questions
                   - Extract unresolved questions
                     or topics needing follow-up.

                Do not invent information.
                """
            ),
            ("human", "{transcript}")
        ])

        # Structured output
        structured_llm = llm.with_structured_output(
            MeetingDetails
        )

        chain = prompt | structured_llm

        result = chain.invoke({
            "transcript": chunk
        })

        all_details.append(result)

    # ------------------------------------------
    # Combine results from all chunks
    # ------------------------------------------
    # print(all_details)

    action_items = [] 
    key_decisions = []
    open_questions = []

    for result in all_details:

        action_items.extend(result.action_items)

        key_decisions.extend(result.key_decisions)

        open_questions.extend(result.open_questions)

    # ------------------------------------------
    # Return final structured result
    # ------------------------------------------

    return MeetingDetails(
        action_items=action_items,
        key_decisions=key_decisions,
        open_questions=open_questions
    )

