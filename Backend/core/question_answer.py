
import os
import hashlib

from dotenv import load_dotenv
from pinecone import Pinecone, EmbedQuery

from langchain_groq import ChatGroq
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import (
    RunnableParallel,
    RunnablePassthrough,
    RunnableLambda
)
from langchain_core.output_parsers import StrOutputParser


# =========================================================
# LOAD ENV
# =========================================================

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")


if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing in .env")

if not PINECONE_API_KEY:
    raise ValueError("PINECONE_API_KEY is missing in .env")


# =========================================================
# PINECONE CONNECTION
# =========================================================

INDEX_NAME = "aivideo"
NAMESPACE = "transcripts"

pc = Pinecone(api_key=PINECONE_API_KEY)

# Connect to your existing Document Schema index
index = pc.Index(INDEX_NAME)


# =========================================================
# LLM - GROQ
# =========================================================

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    groq_api_key=GROQ_API_KEY,
    temperature=0.2
)


# =========================================================
# CREATE RAG CHAIN
# =========================================================

def create_rag_chain(transcript, document_id):

    # -----------------------------------------
    # SPLIT TRANSCRIPT
    # -----------------------------------------

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_text(transcript)

    print(f"Total chunks created: {len(chunks)}")

    if not chunks:
        raise ValueError("Transcript is empty. No chunks created.")

    # -----------------------------------------
    # PREPARE DOCUMENTS
    # -----------------------------------------

    documents = []

    for i, chunk in enumerate(chunks):

        doc_id = hashlib.sha256(
            f"{document_id}:{i}".encode()
        ).hexdigest()

        documents.append({
            "_id": doc_id,
            "chunk_text": chunk,
            "title": "Video Transcript",
            "document_id": document_id,
            "chunk_index": i
        })

    # -----------------------------------------
    # STORE IN PINECONE
    # PINECONE GENERATES EMBEDDINGS AUTOMATICALLY
    # -----------------------------------------

    result = index.documents.batch_upsert(
        namespace=NAMESPACE,
        documents=documents,
        batch_size=50
    )

    print(
        f"Successfully stored: {result.successful_item_count}"
    )

    if result.failed_item_count > 0:
        raise RuntimeError(
            f"Pinecone failed to store "
            f"{result.failed_item_count} documents. "
            f"Errors: {result.errors}"
        )

    print("Transcript stored successfully in Pinecone.")

    # -----------------------------------------
    # RETRIEVER FUNCTION
    # -----------------------------------------

    def retrieve_context(question):

        response = index.documents.search(
            namespace=NAMESPACE,

            top_k=4,

            score_by=[
                EmbedQuery(
                    field="chunk_text",
                    query=question
                )
            ],

            filter={
                "document_id": {
                    "$eq": document_id
                }
            },

            include_fields=["chunk_text"]
        )

        context = "\n\n".join(
            match.get("chunk_text", "")
            for match in response.matches
        )

        return context

    # -----------------------------------------
    # PROMPT
    # -----------------------------------------

    prompt = ChatPromptTemplate.from_template(
        """
You are an assistant answering questions about a transcript.

Answer the question ONLY using the provided context.

If the answer is not available in the context,
say:

"I could not find the answer in the transcript."

Do not invent information.

Context:
-------------------
{context}
-------------------

Question:
{question}

Give a clear and concise answer.
"""
    )

    # -----------------------------------------
    # RAG PIPELINE
    # -----------------------------------------

    rag_chain = (

        RunnableParallel(
            context=RunnableLambda(retrieve_context),
            question=RunnablePassthrough()
        )

        | prompt

        | llm

        | StrOutputParser()
    )

    return rag_chain
