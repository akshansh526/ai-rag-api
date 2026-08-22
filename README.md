# AI RAG Project — Easy Guide

## 1. What this project does

This is a private PDF question-answering application.

Simple flow:

```text
User uploads PDF
        ↓
Text is taken from the PDF
        ↓
Text is split into small chunks
        ↓
Each chunk is converted into an embedding
        ↓
Embedding is saved in PostgreSQL + pgvector
        ↓
User asks a question
        ↓
Relevant chunks are found
        ↓
Ollama/Qwen writes an answer using only those chunks
```

The project also has login, user-wise document security, document management, chat history, source details, and a React frontend.

---

## 2. Main technologies

| Tool | Why it is used |
|---|---|
| FastAPI | Backend API |
| React + Vite | Browser frontend |
| PostgreSQL | Main database |
| pgvector | Saves/searches embeddings |
| Ollama | Runs the local AI models |
| `qwen2.5:1.5b` | Writes answers |
| `embeddinggemma` | Creates embeddings |
| SQLAlchemy | Talks to the database |
| Alembic | Updates database tables safely |

---

## 3. Project folders

```text
Documents/
├── ai-ragapi/                 # FastAPI backend
│   ├── app/
│   │   ├── api/
│   │   │   ├── documents.py   # Upload, list, detail, delete PDFs
│   │   │   └── chats.py       # Create, list, read, delete chats
│   │   ├── routers/auth.py    # Register and login endpoints
│   │   ├── services/          # PDF, chunking, embedding, search, RAG logic
│   │   ├── models.py          # Database tables
│   │   ├── schema.py          # Request/response shapes
│   │   ├── database.py        # Database connection
│   │   ├── config.py          # Reads values from .env
│   │   └── main.py            # Starts FastAPI and all routes
│   ├── alembic/               # Database migration history
│   ├── uploads/               # Uploaded PDFs stored on disk
│   ├── .env                   # Secret local settings; never upload to GitHub
│   └── venv/                  # Python virtual environment
│
└── ai-rag-ui/                 # React + Vite frontend
    ├── src/App.jsx            # Main UI
    ├── src/App.css            # UI styling
    └── package.json           # Frontend packages and commands
```

> Important: In Python files, the **uncommented code at the bottom** is the active code. Earlier commented code is only old history and can be removed later after taking a backup.

---

## 4. Features currently built

### Authentication

- User registration
- User login
- JWT token authentication
- Every API request uses `Authorization: Bearer <token>`

### Document management

- Upload only PDF files
- 10 MB upload limit
- Each physical PDF gets a unique stored filename
- List current user's documents
- Read document details
- Delete a document, its chunks, and its stored PDF file
- One user cannot see another user's documents

### RAG answers

- User-wise semantic search
- Optional document-wise search using `document_id`
- Answers based only on uploaded PDF content
- Source data returned with chunk ID, filename, document ID, and distance
- Short direct answers

### Chat

- Create chats
- View old chats
- Delete chats
- Questions and answers save automatically
- Last few chat messages help with follow-up questions

### Performance and streaming

- Uses top 2 chunks instead of sending too much text
- Limits chunk context and answer length
- Keeps the Qwen model loaded for 10 minutes
- `/ask/stream` sends answer tokens gradually

### Upload processing status

- New uploads start as `processing`
- Embeddings are created in a FastAPI background task
- When complete, status becomes `ready`
- If embedding fails, status becomes `failed`

---

## 5. Requirements before running

Install these first:

1. Python 3.11 or 3.12
2. PostgreSQL with the `vector` extension enabled
3. Ollama
4. Node.js (for the React frontend)

Pull the local AI models:

```bash
ollama pull qwen2.5:1.5b
ollama pull embeddinggemma
```

Start Ollama if it is not already running:

```bash
ollama serve
```

---

## 6. Backend setup

Open a terminal in the backend folder:

```bash
cd C:\Users\AKSHANSH KASHYAP\Documents\ai-ragapi
```

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Your `.env` file needs at least:

```env
DATABASE_URL=postgresql+asyncpg://YOUR_USER:YOUR_PASSWORD@localhost:5432/YOUR_DATABASE
OPENAI_API_KEY=not-used-for-current-ollama-setup
```

`OPENAI_API_KEY` is still required by the current settings file, even though the active embedding code uses Ollama. A placeholder value is enough until the project is cleaned up.

Apply database migrations:

```bash
alembic upgrade head
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

Open Swagger API testing page:

```text
http://127.0.0.1:8000/docs
```

---

## 7. Frontend setup

Open another terminal:

```bash
cd C:\Users\AKSHANSH KASHYAP\Documents\ai-rag-ui
npm run dev
```

Open the URL shown in the terminal, usually:

```text
http://localhost:5173
```

The frontend lets a user:

1. Register or log in
2. Upload a PDF
3. Wait for its status to become `ready`
4. Create/select a chat
5. Ask questions
6. See the answer and its source PDF

The backend allows browser requests from:

```text
http://localhost:5173
http://127.0.0.1:5173
```

This is configured using FastAPI CORS middleware in `app/main.py`.

---

## 8. How to test in Swagger

### Step 1: Register or login

Use:

```text
POST /auth/register
POST /auth/login
```

Example body:

```json
{
  "email": "aksh@example.com",
  "password": "your-password"
}
```

Copy `access_token` from the response.

Click **Authorize** in Swagger and enter:

```text
Bearer YOUR_ACCESS_TOKEN
```

### Step 2: Upload document

Use:

```text
POST /documents/upload
```

The response gives a `document_id` and says `processing`.

### Step 3: Wait until ready

Use:

```text
GET /documents/{document_id}
```

Wait until:

```json
{
  "processing_status": "ready"
}
```

### Step 4: Create a chat

Use:

```text
POST /chats
```

Example:

```json
{
  "title": "Work order questions"
}
```

Copy the returned chat ID.

### Step 5: Ask a question

Use:

```text
POST /ask
```

Example:

```json
{
  "question": "What are the payment terms?",
  "document_id": 13,
  "chat_id": 1
}
```

If `document_id` is not sent, the search looks across all ready documents owned by the logged-in user.

### Step 6: Read the chat

Use:

```text
GET /chats/1
```

It returns saved user questions, assistant answers, selected document ID, and sources.

---

## 9. Important API endpoints

| Endpoint | Use |
|---|---|
| `POST /auth/register` | Create account and receive token |
| `POST /auth/login` | Log in and receive token |
| `POST /documents/upload` | Upload a PDF |
| `GET /documents` | List current user's PDFs |
| `GET /documents/{id}` | Get one PDF's detail/status |
| `DELETE /documents/{id}` | Delete PDF, chunks, and stored file |
| `POST /chats` | Create chat |
| `GET /chats` | List chats |
| `GET /chats/{id}` | Read chat messages |
| `DELETE /chats/{id}` | Delete chat |
| `POST /ask` | Get normal full answer |
| `POST /ask/stream` | Get answer token-by-token |

---

## 10. Database tables in easy words

| Table | Stores |
|---|---|
| `users` | Email and hashed password |
| `documents` | PDF name, full extracted text, owner, physical stored filename, processing status |
| `document_chunks` | Small pieces of each PDF and their vector embedding |
| `chats` | A conversation belonging to one user |
| `chat_messages` | User questions, AI answers, and answer sources |

Relationships:

```text
One user
 ├── many documents
 │    └── many document chunks
 └── many chats
      └── many chat messages
```

Deleting a document deletes its chunks. Deleting a chat deletes its messages. Deleting a user deletes their documents and chats.

---

## 11. How RAG search works

When a user asks a question:

1. The question is converted into an embedding by `embeddinggemma`.
2. PostgreSQL compares that embedding with saved chunk embeddings using cosine distance.
3. Search only includes documents where `Document.user_id == current_user.id`.
4. If `document_id` is provided, search adds that filter too.
5. Top matching chunks go to `qwen2.5:1.5b`.
6. Qwen receives a strict instruction: answer only from the provided document context.
7. The API returns the answer plus source information.

This user ID filter is very important: it prevents one user from getting answers from another user's PDFs.

---

## 12. Typical response from `/ask`

```json
{
  "answer": "The document says payment is due within 30 days.",
  "sources": [
    {
      "chunk_id": 24,
      "document_id": 13,
      "filename": "work_order.pdf",
      "distance": 0.18
    }
  ]
}
```

Smaller `distance` usually means a more relevant source.

---

## 13. Common problems and simple fixes

### `No relevant information found`

Possible reasons:

- Document is still `processing`
- Embeddings are missing
- Wrong `document_id`
- Document belongs to another user
- PDF extraction gave empty/poor text

Fix: call `GET /documents/{id}` and make sure status is `ready` and `chunk_count` is more than 0.

### `ModuleNotFoundError: app.services.embedding_service`

The real file name must match the import exactly. Current project uses:

```text
app/services/embedding_services.py
```

So imports must use:

```python
from app.services.embedding_services import create_embedding
```

### `AttributeError: Document has no attribute processing_status`

Add `processing_status` inside the actual `Document` class in `app/models.py`, then create and apply an Alembic migration.

### `stored_filename is an invalid keyword argument`

Add `stored_filename` inside the actual `Document` class in `app/models.py`, then create and apply a migration.

### `401 Unauthorized`

Get a fresh token using login. Send it exactly like this:

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

### Browser says CORS error

Ensure backend has CORS middleware and is running on port 8000. Ensure frontend uses `http://127.0.0.1:8000` as its API base URL.

### Upload says `failed`

Check that Ollama is running and both models are downloaded:

```bash
ollama list
```

You should see `qwen2.5:1.5b` and `embeddinggemma`.

---

## 14. Security rules already used

- Passwords are hashed, not saved as plain text.
- JWT token protects private routes.
- Queries filter data by current user ID.
- Stored PDF filenames are unique.
- File deletion checks that the path stays inside the upload folder.
- Only PDFs are accepted.
- Upload size is limited to 10 MB.

For a public production app, also add rate limiting, stronger file-type checking, logging, backups, HTTPS, and a durable worker queue.

---

## 15. Hosting guide

### What can be free?

| Part | Free option |
|---|---|
| React frontend | Cloudflare Pages or Vercel Hobby |
| Local FastAPI + local Ollama | Run on your PC and expose with Cloudflare Tunnel |
| Database for testing | Render free PostgreSQL, with its free-tier limitations |

Important: Your local Ollama model cannot run on normal static hosting. If FastAPI + Ollama stay on your PC, the computer must stay on.

Good demo setup:

```text
Cloudflare Pages → React frontend
        ↓
Cloudflare Tunnel → your PC
        ↓
FastAPI + PostgreSQL + Ollama
```

For an always-online public app, use a paid server with enough RAM/CPU/GPU, or replace the local model with a cloud AI API.

---

## 16. Recommended next cleanup tasks

1. Remove old commented code from `main.py`, `documents.py`, `schema.py`, `rag_services.py`, and `search_service.py` after making a backup.
2. Keep only one database-session definition in `database.py`.
3. Rename files/imports consistently: use only `embedding_services.py` or only `embedding_service.py`.
4. Add a `requirements.txt` file for backend dependencies.
5. Add `.gitignore` entries for `.env`, `venv/`, `uploads/`, `node_modules/`, and `dist/`.
6. Add tests for login, document ownership, upload, and `/ask`.
7. Replace FastAPI background tasks with Celery/RQ/another queue before a real production launch.

---

## 17. One-line project summary

**AI RAG Project is a private multi-user PDF chat application that uses FastAPI, PostgreSQL/pgvector, Ollama, and React to answer questions only from a user's uploaded documents.**
