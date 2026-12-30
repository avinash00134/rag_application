# RAG Application

I'm building this project to develop a complete Retrieval-Augmented Generation (RAG) application, covering everything from document upload and text extraction to embeddings, vector search, retrieval, and LLM-based question answering.

I'm developing it phase by phase, testing each module before moving to the next one. The goal is to keep the application modular and make it easier to maintain and extend as new features are added.

**Repository:** https://github.com/avinash00134/rag_application

**Current Progress:** Phase 2 of 9 completed.

## Tech Stack

- **Language:** Python 3.11+
- **Backend:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy (Async)
- **Migrations:** Alembic
- **Authentication:** JWT, Argon2
- **Validation:** Pydantic
- **Background Tasks:** ARQ, Redis
- **Document Processing:** Python document parsers, Tesseract OCR, LibreOffice
- **Vector Database:** ChromaDB (upcoming)
- **LLM Framework:** LangChain (upcoming)
- **Testing:** Pytest
- **Containerization:** Docker, Docker Compose

## Project Structure

The application follows a modular structure, keeping API routes, business logic, database operations, and background processing separate.

```text
rag_application/
│
├── app/
│   ├── api/
│   │   ├── routes/
│   │   └── dependencies/
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── logging.py
│   │
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── repositories/
│   │
│   ├── workers/
│   ├── database.py
│   └── main.py
│
├── migrations/
│   └── versions/
│
├── tests/
├── .env.example
├── alembic.ini
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Development Progress

The project is divided into nine phases. Each phase focuses on a specific part of the RAG pipeline.

| Phase | Description | Status |
|---|---|---|
| 1 | Project setup, database and authentication | Completed |
| 2 | File upload and text extraction | Completed |
| 3 | Preprocessing, chunking, embeddings and ChromaDB | Next |
| 4 | Retrieval, hybrid search and reranking | Pending |
| 5 | Conversation memory and domain-specific prompts | Pending |
| 6 | Prompt injection protection and PII masking | Pending |
| 7 | LLM integration and streaming responses | Pending |
| 8 | Frontend and remaining CRUD operations | Pending |
| 9 | Testing, monitoring, Docker and deployment | Pending |

---

## Phase 1 – Project Setup and Authentication

The first phase focused on setting up the backend foundation and implementing user authentication.

### Implemented

- FastAPI project structure.
- Environment-based configuration using Pydantic Settings.
- Async SQLAlchemy integration.
- Alembic database migrations.
- User registration and login.
- JWT access and refresh tokens.
- Argon2 password hashing.
- Refresh-token rotation and reuse protection.
- Logout and session revocation.
- User profile management.
- Password change and reset.
- Account deletion.
- Role-based authorization dependency.
- Centralized exception handling.
- JSON logging with request IDs.
- Health check endpoints.

---

## Phase 2 – File Upload and Text Extraction

This phase adds the document ingestion functionality. Users can upload documents, validate files, detect duplicates, and extract their content.

### Implemented

- Multi-file document upload.
- File validation.
- Duplicate file detection.
- Document extraction.
- JSON document extraction.
- Background document processing using ARQ and Redis.
- Inline processing mode for development.
- User-level document isolation.
- Document deletion.
- Document ownership checks.

### Supported Document Formats

The ingestion pipeline is being developed to support different document formats, including:

- PDF
- DOCX
- DOC
- TXT
- JSON
- CSV
- Images and scanned documents through OCR

Some formats require additional system dependencies and have not yet been fully tested.

### Background Processing

Document processing can run through an ARQ worker backed by Redis.

Start the worker:

```powershell
arq app.workers.document_worker.WorkerSettings
```

For local development without a background worker, add this to `.env`:

```env
TASKS_INLINE=true
```

This enables inline document processing.

### External Dependencies

Install the following tools for additional document formats:

- **Tesseract OCR:** For extracting text from images and scanned PDFs.
- **LibreOffice:** For handling legacy `.doc` files.

Both `tesseract` and `soffice` executables must be available in your system PATH.

### Phase 2 Testing

Four automated tests currently pass using SQLite with inline processing.

| Test | Result |
|---|---|
| JSON document extraction | Passed |
| Duplicate and invalid file handling | Passed |
| User-level document isolation | Passed |
| Document deletion | Passed |

OCR, other file parsers, and Redis background worker execution are still pending testing.

---

## Getting Started

### Requirements

- Python 3.11+
- PostgreSQL
- Redis
- Docker Desktop (optional)
- Tesseract OCR (for image and scanned PDF processing)
- LibreOffice (for legacy DOC files)

### 1. Clone the Repository

```powershell
git clone https://github.com/avinash00134/rag_application.git

cd rag_application
```

### 2. Create a Virtual Environment

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create your environment file:

```powershell
Copy-Item .env.example .env
```

Update `.env`:

```env
SECRET_KEY=your-secret-key

DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/rag

TASKS_INLINE=false
```

Generate a secure secret key:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Use the generated value for `SECRET_KEY`.

### 5. Start Redis and Other Services

If using Docker Compose:

```powershell
docker compose up -d
```

Check running containers:

```powershell
docker compose ps
```

Make sure PostgreSQL and Redis are accessible before continuing.

### 6. Run Database Migrations

```powershell
alembic upgrade head
```

### 7. Start the FastAPI Application

```powershell
uvicorn app.main:app --reload
```

### 8. Start the Background Worker

Open another PowerShell terminal, activate the virtual environment, and run:

```powershell
arq app.workers.document_worker.WorkerSettings
```

If using inline processing, this worker is not required.

---

## API Documentation

Once the application is running, the API documentation is available at:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

The API currently covers authentication, user management, and document ingestion operations.

---

## Upcoming: Phase 3 – Preprocessing and Vector Storage

The next phase focuses on preparing extracted documents for semantic search.

The planned workflow:

```text
Extracted Document
       |
       v
Text Cleaning
       |
       v
Normalization
       |
       v
Document Splitting
       |
       v
Chunking Strategy
       |
       v
Metadata Preparation
       |
       v
Embedding Generation
       |
       v
ChromaDB
       |
       v
Persistent Vector Storage
```

This phase will cover:

- Text cleaning and normalization.
- Recursive character text splitting.
- Token-based chunking.
- Configurable chunk size and overlap.
- Metadata preservation.
- Embedding model integration.
- Batch embedding generation.
- Persistent ChromaDB storage.
- Document-to-chunk relationship management.

---

## Current Limitations

A few things are still pending:

- Password reset email delivery.
- Login rate limiting.
- Additional PII redaction.
- Prometheus metrics.
- OCR and all document parser integration tests.
- Redis worker integration testing.
- Recovery for documents left in `processing` if a worker crashes.
- Upload progress tracking.
- Chunk previews and indexing statistics.

Upload progress tracking will be added with the frontend in Phase 8. Chunk previews and indexing statistics are planned for Phase 3.

Password reset currently returns the reset token in the API response in development mode. This must not be exposed publicly.

---

## Running Tests

Run the test suite:

```powershell
pytest -v
```

The current Phase 2 test suite has four passing tests using SQLite and inline processing.

PostgreSQL and Docker Compose integration testing is still ongoing.

---

## Development Notes

I'm keeping development incremental rather than implementing the entire application in one step.

Each phase adds a separate part of the application, with an emphasis on testing the functionality before moving forward.

I'll continue updating the README as new modules are implemented.

**Current Phase:** 2 – File Upload and Text Extraction  
**Next Phase:** 3 – Preprocessing, Chunking, Embeddings and ChromaDB

