# HiveMind - AI-powered Document Assistant

Demo video link - https://drive.google.com/file/d/1LonHIIT7kJF_XwYwcsg5L9BKFoEPFAEk/view?usp=sharing

An AI-powered document assistant that allows users to upload PDFs and ask questions about their contents. It uses RAG (Retrieval-Augmented Generation) to find relevant information from documents before generating answers.

## Tech Stack

- **FastAPI** – Backend and API endpoints.
- **PostgreSQL + pgvector** – Stores documents, embeddings and chat history.
- **Psycopg** – Connects Python to PostgreSQL.
- **LangChain** – Handles LLM integration, embeddings and tools.
- **LangGraph** – Manages the chatbot workflow.
- **HuggingFace** – Generates document and query embeddings locally.
- **Gemini** – Generates responses.

## API Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Basic welcome endpoint. |
| `/upload` | POST | Uploads and processes PDF files. |
| `/chat` | POST | Handles questions and returns AI-generated answers. |


## Design Choices

### 1. File Upload and Validation

- Only PDF files are accepted.
- Maximum file size is limited to 10 MB.
- We check the file extension as well as the PDF signature (`%PDF-`) to reject invalid files.
- UUIDs are used to generate unique filenames so that uploaded files don't overwrite each other.
- If processing fails, the uploaded file is deleted.

### 2. PDF Processing and Chunking

Instead of sending the entire document to the LLM, we split it into smaller chunks.

- **PyPDF:** Extracts text from PDFs page by page.
- **Page metadata:** Each chunk retains its original page number, allowing the chatbot to reference where the information came from.
- **RecursiveCharacterTextSplitter:** Splits the text into chunks of 700 characters with an overlap of 150 characters.

The overlap helps preserve context between chunks, so information isn't lost when a paragraph gets split.

### 3. Embeddings and Retrieval

We use `sentence-transformers/all-MiniLM-L6-v2` to convert text into numerical vectors (embeddings).

- The model runs locally on CPU, so we don't need an external embedding API.
- `lru_cache` ensures the embedding model is loaded only once instead of reloading it for every request.
- Embeddings are normalized before storage.
- pgvector's cosine distance operator (`<=>`) finds the chunks most similar to the user's question.

We retrieve the top 4 matching chunks by default (`k=4`).

### 4. PostgreSQL and Psycopg

We use PostgreSQL with pgvector to store document information, text chunks, embeddings and chat history.

Psycopg is used instead of an ORM because:
- We can write and control our SQL queries directly.
- It makes working with PostgreSQL-specific features like pgvector straightforward.
- It avoids adding an extra abstraction layer.


### 5. LangGraph and Tool Calling

Instead of making the LLM retrieve documents for every message, we let it decide when retrieval is needed.

Our LangGraph workflow has two main nodes:

- **Chatbot:** Sends the conversation and system instructions to Gemini. The model decides whether to call a tool or respond directly.
- **Tools:** Executes the requested tool using `ToolNode`.

We use `tools_condition` for conditional routing:
- If the model requests a tool, the workflow moves to the tools node.
- After the tool returns its results, the workflow goes back to the chatbot.
- Otherwise, the chatbot returns its final response.

Our main tool is `search_documents`, which retrieves the top 4 relevant chunks and passes their content and page numbers back to the model.

This also allows the chatbot to handle follow-up questions and searches without us having to manually manage the retrieval process.

### 6. Chat Memory

We use PostgreSQL to maintain conversation history instead of relying only on temporary in-memory state.

- Every conversation gets a unique UUID (`session_id`).
- Previous messages are loaded when a new question is received.
- User messages and final AI responses are saved in the `chat_history` table.
- Messages are retrieved in chronological order.

This allows users to continue previous conversations across multiple API requests.


## Error Handling

We use FastAPI's `HTTPException` to return appropriate status codes when something goes wrong.

| Status Code | Meaning | When we use it |
|---|---|---|
| 200 | OK | Request completed successfully. |
| 400 | Bad Request | Empty question, missing filename or invalid PDF. |
| 413 | Payload Too Large | Uploaded file exceeds 10 MB. |
| 500 | Internal Server Error | An error occurs while processing an uploaded PDF. |

## Running the Project

**Backend:**
```bash
uvicorn main:app --reload
```

**Frontend:**
```bash
npm install
npm run dev
```

FastAPI documentation is available at:

`http://localhost:8000/docs`

