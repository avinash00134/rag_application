# RAG Application

I'm building this project to develop a complete Retrieval-Augmented Generation (RAG) application, covering everything from document upload and text extraction to preprocessing, embeddings, vector search, retrieval, and LLM-based question answering.

I'm developing it phase by phase, testing each module before moving to the next one. The goal is to keep the application modular, scalable, and maintainable while making it easier to extend with new features.

**Repository:** https://github.com/avinash00134/rag_application

**Current Progress:** Phase 3 of 9 completed.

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
- **Text Processing:** LangChain Text Splitters
- **Embedding Models:** Hugging Face, OpenAI
- **Vector Database:** ChromaDB
- **LLM Framework:** LangChain (upcoming integration)
- **Testing:** Pytest
- **Containerization:** Docker, Docker Compose

## Project Structure

The application follows a modular architecture, separating API routes, business logic, database operations, document processing, and background workers.

```text
rag_application/
│
├── app/
│   ├── api/
│   │   ├── routes/
│   │   └── dependencies/
│   │
│   ├── core/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── repositories/
│   ├── workers/
│   ├── database.py
│   └── main.py
│
├── migrations/
│   └── versions/
│
├── storage/
│   └── chroma_db/
│
├── tests/
├── .env.example
├── alembic.ini
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Development Progress

The application is divided into nine phases, with each phase implementing a specific part of the RAG pipeline.

| Phase | Description | Status |
|---|---|---|
| 1 | Project setup, database and authentication | Completed |
| 2 | File upload and text extraction | Completed |
| 3 | Preprocessing, chunking, embeddings and ChromaDB | Completed |
| 4 | Retrieval, hybrid search and reranking | Next |
| 5 | Conversation memory and domain-specific prompts | Pending |
| 6 | Prompt injection protection and PII masking | Pending |
| 7 | LLM integration and streaming responses | Pending |
| 8 | Frontend and remaining CRUD operations | Pending |
| 9 | Testing, monitoring, Docker and deployment | Pending |

---

## Phase 1 – Project Setup and Authentication

Implemented:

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
- Role-based authorization.
- Centralized exception handling.
- JSON logging with request IDs.
- Health check endpoints.

---

## Phase 2 – File Upload and Text Extraction

Implemented document ingestion functionality, allowing users to upload documents, validate files, detect duplicates, and extract document content.

### Implemented Features

- Multi-file document upload.
- File type and size validation.
- Duplicate file detection.
- Document text extraction.
- JSON document extraction.
- Background processing using ARQ and Redis.
- Inline processing mode for development.
- User-level document isolation.
- Document deletion.
- Document ownership validation.

### Supported Formats

- PDF
- DOCX
- DOC
- TXT
- JSON
- CSV
- Images and scanned PDFs through OCR.

### Background Processing

Document processing supports ARQ workers backed by Redis.

```powershell
arq app.workers.document_worker.WorkerSettings
```

For local development:

```env
TASKS_INLINE=true
```

External dependencies:

- **Tesseract OCR:** Image and scanned PDF text extraction.
- **LibreOffice:** Legacy DOC file processing.

### Phase 2 Testing

Four automated tests passed using SQLite and inline processing.

- JSON document extraction.
- Duplicate and invalid file handling.
- User-level document isolation.
- Document deletion.

OCR, additional document parsers, and Redis worker integration require further testing.

---

## Phase 3 – Preprocessing, Chunking, Embeddings and ChromaDB

<badge color="success">Completed</badge>

Phase 3 implements the document preprocessing and vector indexing pipeline. Extracted document content is cleaned, divided into manageable chunks, converted into embeddings, and stored in persistent ChromaDB storage.

### 1. Text Cleaning and Preprocessing

Implemented:

- Text cleaning and normalization.
- Removal of unnecessary whitespace and special characters.
- Repeated page header and footer removal.
- Preparation of extracted text for chunking.
- Preservation of document metadata.

### 2. Chunking Strategies

Implemented eight chunking strategies with automatic selection based on document type or per-document configuration.

The pipeline supports configurable chunk size and overlap.

The chunking strategies cover:

- Recursive character splitting.
- Character-based splitting.
- Token-based splitting.
- Sentence-based splitting.
- Paragraph-based splitting.
- Markdown-aware splitting.
- Document-structure-aware splitting.
- Semantic chunking.

### 3. Embedding Generation

Implemented embedding provider support for:

- Hugging Face embedding models.
- OpenAI embedding models.

Features:

- Configurable embedding providers.
- Batch embedding generation.
- Offline dummy embedder for testing.
- Conversion of document chunks into vector representations.

### 4. ChromaDB Integration

Implemented persistent vector storage using ChromaDB.

Features:

- Local persistent vector storage.
- Document-to-chunk relationship management.
- Metadata storage alongside embeddings.
- Vector indexing.
- User and document metadata association.

Default local storage:

```text
storage/chroma_db/
```

### 5. Document Indexing Workflow

The Phase 3 pipeline:

```text
Phase 2: Extracted Document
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
   Persistent Storage
```

### 6. New API Endpoints

The following endpoints are available under `/api/v1/documents`:

| Method | Endpoint | Description |
|---|---|---|
| POST | `/{id}/chunks/preview` | Preview generated document chunks |
| POST | `/{id}/index` | Process and index a document |
| GET | `/{id}/chunks` | Retrieve document chunks |
| GET | `/stats` | Retrieve indexing statistics |

Existing documents uploaded during Phase 2 are not automatically indexed. Each document must be indexed using:

```http
POST /api/v1/documents/{id}/index
```

### 7. ChromaDB Configuration

For local development, add the following to `.env`:

```env
TASKS_INLINE=true
```

Inline processing keeps document indexing within the API process, avoiding concurrent writes from a separate worker to the local ChromaDB storage.

For separate ARQ worker processing, run a ChromaDB server:

```powershell
chroma run --path storage/chroma_db --port 8001
```

Configure both the API and worker to use:

```env
CHROMA_HOST=localhost
```

### 8. Phase 3 Testing

Twelve automated tests passed.

| Test Environment | Result |
|---|---|
| SQLite | Passed |
| Local ChromaDB | Passed |
| Offline dummy embedding provider | Passed |
| Preprocessing and chunking | Passed |
| Indexing pipeline | Passed |

**Testing limitations:**

- Real Hugging Face embedding models are not yet tested.
- OpenAI embedding integration requires live configuration and testing.
- PostgreSQL integration testing is pending.
- ChromaDB server integration is pending.
- Persistence across application restarts is not yet verified.

**Note:** The first indexing operation using a real Hugging Face model may take longer because the model needs to be downloaded locally.

---

## Getting Started

### Requirements

- Python 3.11+
- PostgreSQL
- Redis
- Docker Desktop (optional)
- Tesseract OCR (optional, for images and scanned PDFs)
- LibreOffice (optional, for legacy DOC files)

### 1. Clone Repository

```powershell
git clone https://github.com/avinash00134/rag_application.git

cd rag_application
```

### 2. Create Virtual Environment

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```powershell
Copy-Item .env.example .env
```

Configure the required environment variables:

```env
SECRET_KEY=your-secret-key

DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/rag

TASKS_INLINE=true
```

Generate a secure secret key:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Configure embedding provider credentials and ChromaDB settings according to your environment and the project's configuration.

### 5. Start Services

If using Docker Compose:

```powershell
docker compose up -d
```

Verify running services:

```powershell
docker compose ps
```

Make sure PostgreSQL and Redis are accessible.

### 6. Run Database Migrations

```powershell
alembic upgrade head
```

### 7. Start FastAPI

```powershell
uvicorn app.main:app --reload
```

### 8. Start Background Worker

If using ARQ instead of inline processing, configure ChromaDB server access and start:

```powershell
arq app.workers.document_worker.WorkerSettings
```

---

## API Documentation

Once the application is running:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

The API currently covers authentication, user management, document ingestion, preprocessing, chunk preview, and vector indexing.

---

## Upcoming: Phase 4 – Retrieval, Hybrid Search and Reranking

Phase 4 focuses on building the retrieval layer that allows the application to find relevant document chunks based on user queries.

Planned implementation:

- Semantic vector search using ChromaDB.
- Keyword-based retrieval using BM25.
- Hybrid search combining dense and sparse retrieval.
- Reciprocal Rank Fusion (RRF).
- Cross-encoder reranking.
- Configurable top-K retrieval.
- Metadata-based filtering.
- Document-level and user-level retrieval isolation.
- Retrieval evaluation and relevance testing.

Expected workflow:

```text
          User Query
               |
               v
       Query Processing
               |
        +------+------+
        |             |
        v             v
   Vector Search   BM25 Search
        |             |
        +------+------+
               |
               v
      Reciprocal Rank Fusion
               |
               v
         Reranking
               |
               v
      Relevant Document Chunks
               |
               v
       Context Preparation
```

---

## Current Limitations

The following items still require implementation or additional testing:

- Password reset email delivery.
- Login rate limiting.
- Additional PII redaction.
- Prometheus metrics.
- OCR and all document parser integration tests.
- Redis worker integration testing.
- Recovery for documents left in `processing` after worker crashes.
- Upload progress tracking.
- PostgreSQL integration testing.
- Real embedding provider integration testing.
- ChromaDB persistence verification across restarts.
- ChromaDB server integration testing.

Password reset currently returns the reset token in the API response in development mode. This must not be exposed publicly.

Upload progress tracking is planned for Phase 8.

---

## Running Tests

Run the automated test suite:

```powershell
pytest -v
```

Current test results:

- Phase 2: 4 tests passed.
- Phase 3: 12 tests passed.

The Phase 3 tests use SQLite, local ChromaDB, and an offline dummy embedding provider.

---

## Development Approach

I'm building this application incrementally rather than implementing the entire RAG architecture at once.

Each phase introduces a separate set of features, with a focus on:

- Modular architecture.
- Separation of concerns.
- Reusable services.
- Database consistency.
- User-level data isolation.
- Automated testing.
- Maintainable code.
- Scalable document processing.

The README will be updated as development progresses.

**Current Phase:** 3 – Preprocessing, Chunking, Embeddings and ChromaDB

**Next Phase:** 4 – Retrieval, Hybrid Search and Reranking