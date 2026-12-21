from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
from uuid import uuid4 #generates unique identifiers
from pydantic import BaseModel
from db import save_chunks, save_document,save_message, get_chat_history
from rag import index_document, retrieve_chunks
from uuid import UUID, uuid4
from langchain_core.messages import HumanMessage, AIMessage
from graph import graph
from fastapi.middleware.cors import CORSMiddleware

#creating an instance of fastAPI
app = FastAPI(title="AI RAG assistant",)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE = 10 * 1024 * 1024 #10MB

#req format for chat endpt
class ChatRequest(BaseModel):
    question: str
    session_id: UUID | None = None

#homepage endpnt
@app.get("/")
def home():
    return {"message": "Welcome to AI Document Assistant!"}


#upload post endpoint
@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):#asynchronous functions allow Python to
    #wait for operations such as reading uploadedfiles without blocking the server's event loop.
    #... indicate that the field is required
    #check for empty
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file selected") #400 means Bad Request

    #only pdfs allowed
    if Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    #read the file
    content = await file.read(MAX_FILE_SIZE + 1) #await waits for the asynchronous read operation to complete

    #check file size
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File size exceeds the 10 MB limit")
    #HTTP status code 413 means the request content is too large.
    #check for PDF signature
    if not content.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="Invalid PDF file")

    #generate a unique filename
    saved_filename = f"{uuid4().hex}.pdf"

    file_path = Path("uploads") / saved_filename
    #save the file
    file_path.write_bytes(content)
    try:
        #save the document's details in PostgreSQL
        document_id = save_document(file.filename)
        #extract, split, embed and store its chunks
        chunk_count = index_document(file_path, document_id)
    except Exception as error:
        #remove the uploaded file if processing fails
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail=f"Could not process the PDF: {error}"
        )
    return {
        "message": "PDF uploaded and processed successfully!",
        "document_id": document_id,
        "filename": file.filename,
        "chunks_created": chunk_count
    }

@app.post("/chat")
def chat(request: ChatRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    #get the existing session or create a new one
    session_id = request.session_id or uuid4()
    #load previous conversation messages
    previous_messages = get_chat_history(session_id)
    messages = []
    for role, message in previous_messages:
        if role == "user":
            messages.append(HumanMessage(content=message))
        elif role == "assistant":
            messages.append(AIMessage(content=message))

    #add the new user question
    messages.append(HumanMessage(content=question))
    #run the LangGraph workflow
    result = graph.invoke({
        "messages": messages
    })

    # Get Gemini's final response
    answer_content = result["messages"][-1].content
    if isinstance(answer_content, list):
        answer = "".join( #extract the actual text from Gemini's response before saving it
            block["text"] for block in answer_content
            if isinstance(block, dict) and "text" in block
        )
    else:
        answer = answer_content

    #save the new conversation messages
    save_message(session_id, "user", question)
    save_message(session_id, "assistant", answer)

    return {
        "session_id": str(session_id),
        "question": question,
        "answer": answer
    }