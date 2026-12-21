import os
import psycopg #provides the connection between Python and PostgreSQL
from pathlib import Path
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

def save_document(filename):
    with psycopg.connect(DATABASE_URL) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """INSERT INTO documents (filename) 
                VALUES (%s)
                RETURNING id;
                """,
                #insert into
                #insert a new row into the documents table
                #returning id
                #after inserting a document, we need its database ID to associate its text chunks with it
                (filename,) #one valued tuple
            )
            document_id = cursor.fetchone()[0]#fetchone() retrieves the returned row, [0] for 1st col-doc id
            return document_id


def save_chunks(document_id, chunks):
    with psycopg.connect(DATABASE_URL) as connection:
        with connection.cursor() as cursor:
            for chunk in chunks:
                cursor.execute(
                    """
                    INSERT INTO document_chunks
                    (document_id, content, page_number, embedding)
                    VALUES (%s, %s, %s, %s::vector);
                    """,
                    (
                        document_id,
                        chunk["content"],
                        chunk["page_number"],
                        str(chunk["embedding"])
                    )
                )
    return len(chunks)


def save_message(session_id, role, message):
    with psycopg.connect(DATABASE_URL) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO chat_history (session_id, role, message)
                VALUES (%s, %s, %s);
                """,
                (session_id, role, message)
            )


def get_chat_history(session_id):
    with psycopg.connect(DATABASE_URL) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT role, message
                FROM chat_history
                WHERE session_id = %s
                ORDER BY created_at ASC, id ASC;
                """,
                (session_id,)
            )
            return cursor.fetchall()
