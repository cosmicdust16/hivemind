from pathlib import Path
from functools import lru_cache
import psycopg
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from db import DATABASE_URL, save_chunks

@lru_cache(maxsize=1) #means Python loads the embedding model once and reuses it
def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )

def extract_pdf_text(file_path):
    reader = PdfReader(str(file_path))
    documents = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            documents.append(
                Document(
                    page_content=text,
                    metadata={"page_number": page_number}
                )
            )
    return documents


def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=150)
    return splitter.split_documents(documents)


#process a PDF, save its chunks and embeddings
def index_document(file_path, document_id):
    documents = extract_pdf_text(file_path)
    if not documents:
        raise ValueError("No extractable text found in the PDF")
    chunks = split_documents(documents)
    if not chunks:
        raise ValueError("No text chunks were generated")
    embedding_model = get_embeddings()
    embeddings = embedding_model.embed_documents([chunk.page_content for chunk in chunks])

    #prepare chunks for PostgreSQL
    chunk_data = []
    for chunk, embedding in zip(chunks, embeddings):
        chunk_data.append({
            "content": chunk.page_content,
            "page_number": chunk.metadata["page_number"],
            "embedding": embedding
        })

    #Save chunks and embeddings
    saved_count = save_chunks(document_id, chunk_data)
    return saved_count


def retrieve_chunks(question, k=4):
    #convert the question into an embedding
    embedding_model = get_embeddings()
    question_embedding = embedding_model.embed_query(question)

    #search database using cosine distance
    with psycopg.connect(DATABASE_URL) as connection:
        with connection.cursor() as cursor:
            # Find the most recently uploaded document
            cursor.execute(
                """
                SELECT id
                FROM documents
                ORDER BY id DESC
                LIMIT 1;
                """
            )
            latest_document = cursor.fetchone()
            if latest_document is None:
                return []
            document_id = latest_document[0]
            # Search only chunks belonging to that document
            cursor.execute(
                """
                SELECT content, page_number,
                       embedding <=> %s::vector AS distance
                FROM document_chunks
                WHERE document_id = %s
                ORDER BY distance
                LIMIT %s;
                """,
                #operator <=> calculates cosine distance between two vectors
                #ORDER by distance sorts the chunks
                (str(question_embedding),document_id, k)
            )
            results = cursor.fetchall()
    retrieved_chunks = []
    for row in results:
        retrieved_chunks.append({
            "content": row[0],
            "page_number": row[1],
            "distance": float(row[2])
        })
    return retrieved_chunks
