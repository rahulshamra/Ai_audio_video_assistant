import os

from dotenv import load_dotenv

from pinecone import Pinecone, ServerlessSpec

from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import (
    RunnableParallel,
    RunnablePassthrough
)
from langchain_core.output_parsers import StrOutputParser


# =========================================================
# LOAD ENV
# =========================================================

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")


# =========================================================
# PINECONE
# =========================================================

INDEX_NAME = "transcript-rag"

pc = Pinecone(
    api_key=PINECONE_API_KEY
)


# =========================================================
# CREATE INDEX
# =========================================================

existing_indexes = [
    index.name
    for index in pc.list_indexes()
]

if INDEX_NAME not in existing_indexes:

    pc.create_index(
        name=INDEX_NAME,
        dimension=384,
        metric="cosine",
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1"
        )
    )

    print("Pinecone index created.")


# =========================================================
# EMBEDDINGS
# =========================================================

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# =========================================================
# VECTOR STORE
# =========================================================

vector_store = PineconeVectorStore(
    index_name=INDEX_NAME,
    embedding=embeddings,
    pinecone_api_key=PINECONE_API_KEY
)


# =========================================================
# LLM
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
    # Split transcript
    # -----------------------------------------

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_text(transcript)

    print(f"Total chunks created: {len(chunks)}")


    # -----------------------------------------
    # Store transcript chunks in Pinecone
    # -----------------------------------------

    vector_store.add_texts(
    texts=chunks,
    metadatas=[
        {
            "document_id": document_id,
            "chunk_index": i
        }
        for i in range(len(chunks))
    ]
    )

    print("Transcript stored successfully in Pinecone.")


    # -----------------------------------------
    # Retriever
    # -----------------------------------------

    retriever = vector_store.as_retriever(
    search_kwargs={
        "k": 4,
        "filter": {
            "document_id": document_id
        }
    }
     )


    # -----------------------------------------
    # Prompt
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
            context=retriever,
            question=RunnablePassthrough()
        )

        | prompt

        | llm

        | StrOutputParser()
    )


    return rag_chain