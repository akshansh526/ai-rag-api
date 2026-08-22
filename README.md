AI RAG PROJECT — COMPLETE GUIDE

1. PROJECT OVERVIEW

AI RAG is a private multi-user PDF question-answering application.

Basic flow:

User uploads PDF
    ->
Text is extracted from the PDF
    ->
Text is split into smaller chunks
    ->
Each chunk is converted into an embedding
    ->
Embeddings are stored in PostgreSQL + pgvector
    ->
User asks a question
    ->
Relevant chunks are retrieved using semantic search
    ->
Ollama/Qwen generates an answer using only the retrieved context

The project also includes authentication, user-specific document security, document management, chat history, source information, and a React frontend.

2. TECHNOLOGY STACK

FastAPI
    Backend REST API

React + Vite
    Browser frontend

PostgreSQL
    Main relational database

pgvector
    Vector storage and semantic similarity search

Ollama
    Local AI model runtime

Qwen 2.5 1.5B
    Answer generation

EmbeddingGemma
    Embedding generation

SQLAlchemy
    Database ORM

Alembic
    Database migrations

JWT
    Authentication

3. PROJECT STRUCTURE

Backend:

ai-ragapi/
    app/
        api/
            documents.py
            chats.py

        routers/
            auth.py

        services/
            embedding_services.py
            search_service.py
            rag_services.py
            other service files

        models.py
        schema.py
        database.py
        config.py
        main.py

    alembic/
    uploads/
    .env
    .gitignore
    README.md
    requirements.txt

Frontend:

ai-rag-ui/
    src/
        App.jsx
        App.css
        other frontend files

    public/
    package.json
    vite.config.js
    README.md

Important:
Never upload .env, venv, uploads, node_modules, or other private/generated files to GitHub.

4. FEATURES

AUTHENTICATION

- User registration
- User login
- JWT token authentication
- Password hashing
- Protected API endpoints
- User-specific data access
- Authorization using Bearer tokens

DOCUMENT MANAGEMENT

- PDF upload
- Maximum upload size of 10 MB
- Unique stored filenames
- Document processing status
- List current user's documents
- Read document details
- Delete documents
- Delete document chunks
- Delete stored PDF files
- One user cannot access another user's documents

RAG ANSWERS

- PDF text extraction
- Text chunking
- Embedding generation
- PostgreSQL + pgvector storage
- Semantic search
- User-specific search
- Optional document-specific search
- Answers based only on uploaded PDF content
- Source information returned with answers
- Chunk ID, filename, document ID, and similarity distance returned

CHAT

- Create chats
- List chats
- Read chat history
- Delete chats
- Questions and answers saved automatically
- Recent chat messages can be used for follow-up questions
- Source information is preserved with answers

PERFORMANCE AND STREAMING

- Top relevant chunks are selected
- Context size is limited
- Answer length is limited
- Qwen model can remain loaded for a period of time
- /ask/stream sends answer tokens gradually

UPLOAD PROCESSING STATUS

New uploads start as:

processing

After successful embedding generation:

ready

If processing fails:

failed

Embedding generation currently runs as a FastAPI background task.

5. REQUIREMENTS

Install these before running the project:

1. Python 3.11 or 3.12
2. PostgreSQL
3. PostgreSQL pgvector extension
4. Ollama
5. Node.js

6. OLLAMA SETUP

Pull the required models:

ollama pull qwen2.5:1.5b
ollama pull embeddinggemma

Start Ollama:

ollama serve

Check installed models:

ollama list

The expected models are:

qwen2.5:1.5b
embeddinggemma

7. BACKEND SETUP

Open a terminal in the backend directory:

cd C:\Users\AKSHANSH KASHYAP\Documents\ai-ragapi

Activate the virtual environment:

.
env\Scripts\Activate.ps1

Install dependencies:

pip install -r requirements.txt

8. ENVIRONMENT VARIABLES

Create a .env file in the backend project.

Example:

DATABASE_URL=postgresql+asyncpg://YOUR_USER:YOUR_PASSWORD@localhost:5432/YOUR_DATABASE

SECRET_KEY=your-long-random-secret

OPENAI_API_KEY=not-used-for-current-ollama-setup

Never commit the real .env file to GitHub.

If the current settings class requires OPENAI_API_KEY, a placeholder value can be used while the project is using Ollama instead of OpenAI.

9. DATABASE MIGRATIONS

Run:

alembic upgrade head

This applies all existing Alembic database migrations.

10. START THE BACKEND

Run:

uvicorn app.main:app --reload

Backend address:

http://127.0.0.1:8000

Swagger documentation:

http://127.0.0.1:8000/docs

11. FRONTEND SETUP

Open another terminal:

cd C:\Users\AKSHANSH KASHYAP\Documents\ai-rag-ui

Install frontend dependencies:

npm install

Start the development server:

npm run dev

The frontend normally runs at:

http://localhost:5173

12. FRONTEND FEATURES

The React frontend allows the user to:

1. Register
2. Login
3. Upload a PDF
4. Wait until the document becomes ready
5. Create or select a chat
6. Ask questions
7. See AI answers
8. See source information for answers
9. Manage documents
10. Manage conversations

FastAPI CORS should allow the frontend origin, such as:

http://localhost:5173
http://127.0.0.1:5173

13. AUTHENTICATION FLOW

Register:

POST /auth/register

Login:

POST /auth/login

Example request:

{
    "email": "aksh@example.com",
    "password": "your-password"
}

The login response contains an access token.

For protected requests use:

Authorization: Bearer YOUR_ACCESS_TOKEN

In Swagger, click Authorize and provide the token in the expected Bearer format.

14. DOCUMENT UPLOAD FLOW

Upload:

POST /documents/upload

The response provides a document ID and initially indicates that processing is taking place.

Check the document:

GET /documents/{document_id}

Wait until:

processing_status = ready

The document should also have a positive chunk count.

15. CHAT FLOW

Create a chat:

POST /chats

Example:

{
    "title": "Work order questions"
}

The response returns a chat ID.

Ask a question:

POST /ask

Example:

{
    "question": "What are the payment terms?",
    "document_id": 13,
    "chat_id": 1
}

If document_id is omitted, the search can be performed across all ready documents owned by the logged-in user.

Read the chat:

GET /chats/1

Delete the chat:

DELETE /chats/1

16. API ENDPOINTS

POST /auth/register
Create an account and receive an authentication token.

POST /auth/login
Log in and receive an authentication token.

POST /documents/upload
Upload a PDF.

GET /documents
List the current user's documents.

GET /documents/{id}
Get document details and processing status.

DELETE /documents/{id}
Delete a document, its chunks, and stored file.

POST /chats
Create a chat.

GET /chats
List chats.

GET /chats/{id}
Read chat messages.

DELETE /chats/{id}
Delete a chat.

POST /ask
Return a complete AI answer.

POST /ask/stream
Return the answer progressively as tokens are generated.

17. HOW THE RAG PIPELINE WORKS

When the user asks a question:

Step 1:
The question is converted into an embedding using EmbeddingGemma.

Step 2:
PostgreSQL + pgvector compares the question vector with stored document chunk vectors.

Step 3:
Only documents belonging to the authenticated user are searched.

Step 4:
If document_id is supplied, the search is additionally restricted to that document.

Step 5:
The top relevant chunks are selected.

Step 6:
The selected chunks are provided to Qwen 2.5 1.5B.

Step 7:
Qwen generates an answer using the supplied document context.

Step 8:
The API returns the answer and source information.

The user ID filter is critical because it prevents one user from retrieving another user's documents.

18. SEMANTIC SEARCH

Each PDF is divided into smaller chunks.

Every chunk is converted into a vector embedding.

The embedding is stored in PostgreSQL using pgvector.

When a question is asked, the question is also converted into an embedding.

pgvector calculates similarity/distance between the question and stored chunks.

The most relevant chunks are returned to the RAG system.

Smaller distance generally means a more relevant match when using the configured distance metric.

19. EXAMPLE /ask RESPONSE

Example:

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

20. DATABASE DESIGN

Main tables:

users
    Stores email and hashed password.

documents
    Stores PDF information, extracted text, owner, stored filename, and processing status.

document_chunks
    Stores document chunks and vector embeddings.

chats
    Stores conversations belonging to users.

chat_messages
    Stores questions, answers, selected document information, and sources.

Relationships:

One user
    |
    +-- many documents
    |       |
    |       +-- many document chunks
    |
    +-- many chats
            |
            +-- many chat messages

Deleting a document also deletes its chunks.

Deleting a chat also deletes its messages.

Deleting a user should delete the user's documents and chats according to the configured database relationships.

21. SECURITY

Security features currently used:

- Passwords are hashed
- Passwords are not stored as plain text
- JWT protects private routes
- API requests require authentication where appropriate
- Database queries filter by current user ID
- Stored PDF filenames are unique
- PDF upload type is restricted
- Upload size is limited to 10 MB
- File deletion validates the upload path
- Secrets are stored through environment variables

For a public production application, also add:

- Rate limiting
- HTTPS
- Stronger file type validation
- Malware scanning if appropriate
- Structured logging
- Database backups
- Monitoring
- Durable background workers
- Secret management

22. PERFORMANCE

Current performance optimizations include:

- Top 2 relevant chunks instead of excessive context
- Limited context size
- Limited answer length
- Reuse of the loaded Qwen model
- Streaming responses
- Background document processing

For production workloads, replace FastAPI BackgroundTasks with a durable worker system such as Celery, RQ, or another queue.

23. COMMON PROBLEMS

Problem:
No relevant information found.

Possible reasons:

- Document is still processing
- Embeddings were not generated
- Wrong document ID
- Document belongs to another user
- PDF extraction returned empty or poor text

Fix:

Call:

GET /documents/{id}

Check that:

processing_status = ready

and:

chunk_count > 0

Problem:
ModuleNotFoundError: app.services.embedding_service

Cause:
The import name does not match the actual filename.

If the current file is:

app/services/embedding_services.py

the import must match:

from app.services.embedding_services import create_embedding

Problem:
AttributeError: Document has no attribute processing_status

Fix:
Add processing_status to the actual Document model and create/apply the required Alembic migration.

Problem:
stored_filename is an invalid keyword argument

Fix:
Add stored_filename to the actual Document model and create/apply the required Alembic migration.

Problem:
401 Unauthorized

Fix:
Get a fresh token from the login endpoint and send:

Authorization: Bearer YOUR_ACCESS_TOKEN

Problem:
CORS error in browser

Fix:
Ensure the FastAPI CORS middleware allows the frontend origin and that the backend is running on port 8000.

Problem:
Document upload becomes failed

Fix:
Make sure Ollama is running and both models are installed.

Run:

ollama list

Expected:

qwen2.5:1.5b
embeddinggemma

24. FRONTEND REPOSITORY

Frontend repository:

https://github.com/akshansh526/ai-rag-ui

Backend repository:

https://github.com/akshansh526/ai-rag-api

25. SCREENSHOTS TO ADD

For a professional GitHub repository, add screenshots showing:

1. Login/Register page
2. Dashboard
3. PDF upload
4. Document processing status
5. Ready document
6. Chat interface
7. AI response
8. Source information
9. Swagger API documentation

Recommended README screenshot section:

Login screen
Dashboard
PDF upload
Chat interface
AI answer and sources
Swagger API documentation

26. DEPLOYMENT

Possible demonstration architecture:

React frontend
    ->
Cloudflare Pages or Vercel
    ->
FastAPI backend
    ->
PostgreSQL + pgvector
    ->
Ollama

Important:
Local Ollama cannot run on normal static hosting.

If FastAPI and Ollama stay on a personal computer, that computer must remain online.

For a public always-online application, deploy the backend and AI infrastructure to a server with enough CPU/RAM/GPU resources.

Another option is to replace local Ollama with a cloud LLM provider.

27. RECOMMENDED PROJECT CLEANUP

Recommended future cleanup:

1. Remove old commented-out code after creating a backup.
2. Keep only one database session definition.
3. Use consistent filenames and imports.
4. Add requirements.txt.
5. Ensure .gitignore excludes:
   .env
   venv/
   uploads/
   node_modules/
   dist/
6. Add automated tests.
7. Add tests for:
   authentication
   document ownership
   PDF upload
   document deletion
   RAG search
   /ask
8. Replace FastAPI BackgroundTasks with Celery/RQ before production.
9. Add CI/CD.
10. Add monitoring and structured logging.

28. GITHUB SECURITY CHECKLIST

Before pushing to GitHub, verify:

.env is NOT tracked.

venv is NOT tracked.

uploads are NOT tracked.

node_modules is NOT tracked.

dist can be excluded if it is generated during build.

No database passwords are present in source code.

No JWT secret is present in source code.

No API keys are present in source code.

No private PDFs are committed.

If a secret was accidentally committed, rotate the secret immediately.

29. PROJECT SUMMARY

AI RAG is a private multi-user PDF chat application built with FastAPI, PostgreSQL, pgvector, Ollama, Qwen and React.

It allows authenticated users to upload PDF documents, process them into vector embeddings, search their documents semantically, and ask AI questions grounded only in their own uploaded content.

The application includes:

- Authentication
- JWT authorization
- PDF document management
- Vector search
- RAG
- Local LLM inference
- Chat history
- Source tracking
- User-level data isolation
- Streaming AI responses
- React frontend

30. ONE-LINE PROJECT DESCRIPTION

AI RAG is a secure multi-user PDF question-answering application using FastAPI, PostgreSQL/pgvector, Ollama and React to generate answers grounded in users' uploaded documents.

31. AUTHOR

Akshansh Kashyap

Python Backend Developer
FastAPI | Django | AI/RAG | PostgreSQL | Python

GitHub:
https://github.com/akshansh526
