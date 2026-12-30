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

# RAG Application

I'm building this project to develop a complete Retrieval-Augmented Generation (RAG) application, covering everything from document upload and text extraction to preprocessing, embeddings, vector search, hybrid retrieval, reranking, and LLM-based question answering.

I'm developing it phase by phase, testing each module before moving to the next one. The goal is to build a modular, maintainable, and extensible RAG architecture that follows practical backend and AI engineering principles.

**Repository:** https://github.com/avinash00134/rag_application

**Current Progress:** Phase 4 of 9 completed.

---

## Tech Stack

| Category | Technologies |
|---|---|
| Language | Python 3.11+ |
| Backend | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy (Async) |
| Migrations | Alembic |
| Authentication | JWT, Argon2 |
| Validation | Pydantic |
| Background Tasks | ARQ, Redis |
| Document Processing | Python document parsers, Tesseract OCR, LibreOffice |
| Text Processing | LangChain Text Splitters |
| Embeddings | Hugging Face, OpenAI |
| Vector Database | ChromaDB |
| Keyword Retrieval | BM25 |
| Rank Fusion | Reciprocal Rank Fusion (RRF) |
| Reranking | Cross-Encoder |
| Evaluation | Recall@K, Precision@K, MRR |
| LLM Framework | LangChain (upcoming integration) |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |

---

## Project Architecture

The application follows a modular architecture, separating API routes, business logic, database operations, document processing, retrieval services, and background workers.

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
│   ├── workers/
│   │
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
│
├── .env.example
├── alembic.ini
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## Development Progress

The application is divided into nine phases. Each phase implements a specific component of the complete RAG pipeline.

| Phase | Description | Status |
|---|---|---|
| 1 | Project setup, database and authentication | Completed |
| 2 | File upload and text extraction | Completed |
| 3 | Preprocessing, chunking, embeddings and ChromaDB | Completed |
| 4 | Retrieval, hybrid search, rank fusion and reranking | Completed |
| 5 | Conversation memory and domain-specific prompts | Next |
| 6 | Prompt injection protection and PII masking | Pending |
| 7 | LLM integration and streaming responses | Pending |
| 8 | Frontend and remaining CRUD operations | Pending |
| 9 | Testing, monitoring, Docker and deployment | Pending |

---

# Phase 1 – Project Setup and Authentication

The first phase focused on establishing the backend foundation and implementing secure user authentication.

### Implemented Features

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
- Role-based authorization dependencies.
- Centralized exception handling.
- JSON logging with request IDs.
- Health check endpoints.

---

# Phase 2 – File Upload and Text Extraction

Phase 2 introduced the document ingestion pipeline, allowing authenticated users to upload documents, validate files, detect duplicates, and extract their content.

### Implemented Features

- Multi-file document upload.
- File type and size validation.
- Duplicate file detection.
- Document text extraction.
- JSON document extraction.
- Background document processing using ARQ and Redis.
- Inline processing mode for development.
- User-level document isolation.
- Document deletion.
- Document ownership validation.

### Supported Document Formats

The ingestion pipeline is designed to support:

- PDF
- DOCX
- DOC
- TXT
- JSON
- CSV
- Images
- Scanned PDFs through OCR.

Some formats require additional system dependencies.

### Background Processing

Document processing supports ARQ workers backed by Redis.

Start the worker:

```powershell
arq app.workers.document_worker.WorkerSettings
```

For local development without a separate worker:

```env
TASKS_INLINE=true
```

This enables inline document processing.

### External Dependencies

**Tesseract OCR**

Used for extracting text from images and scanned PDFs.

**LibreOffice**

Used for processing legacy `.doc` files.

Both `tesseract` and `soffice` executables must be available in the system PATH.

### Phase 2 Testing

Four automated tests passed using SQLite and inline processing.

| Test | Result |
|---|---|
| JSON document extraction | Passed |
| Duplicate and invalid file handling | Passed |
| User-level document isolation | Passed |
| Document deletion | Passed |

OCR, additional file parsers, and Redis worker integration require further testing.

---

# Phase 3 – Preprocessing, Chunking, Embeddings and ChromaDB

Phase 3 introduced the document preprocessing and vector indexing pipeline.

Extracted document content is cleaned, divided into manageable chunks, converted into embeddings, and stored in persistent ChromaDB storage.

### 1. Text Cleaning and Preprocessing

Implemented:

- Text cleaning and normalization.
- Removal of unnecessary whitespace and special characters.
- Repeated page header and footer removal.
- Preparation of extracted content for chunking.
- Preservation of document metadata.

### 2. Chunking Strategies

Implemented eight chunking strategies with automatic selection based on document type or per-document configuration.

The pipeline supports:

- Recursive character splitting.
- Character-based splitting.
- Token-based splitting.
- Sentence-based splitting.
- Paragraph-based splitting.
- Markdown-aware splitting.
- Document-structure-aware splitting.
- Semantic chunking.

Additional capabilities:

- Configurable chunk size.
- Configurable chunk overlap.
- Metadata preservation.
- Document-to-chunk relationship management.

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

### 6. API Endpoints

Available under `/api/v1/documents`:

| Method | Endpoint | Description |
|---|---|---|
| POST | `/{id}/chunks/preview` | Preview generated document chunks |
| POST | `/{id}/index` | Process and index a document |
| GET | `/{id}/chunks` | Retrieve document chunks |
| GET | `/stats` | Retrieve indexing statistics |

Documents uploaded during Phase 2 are not automatically indexed. Each document must be indexed using:

```http
POST /api/v1/documents/{id}/index
```

### 7. ChromaDB Configuration

For local development, configure:

```env
TASKS_INLINE=true
```

Inline processing keeps document indexing within the API process.

For separate ARQ worker processing, run a ChromaDB server:

```powershell
chroma run --path storage/chroma_db --port 8001
```

Configure the API and worker to use:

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

- Real Hugging Face embedding models are not yet fully tested.
- OpenAI embedding integration requires live configuration and testing.
- PostgreSQL integration testing is pending.
- ChromaDB server integration is pending.
- Persistence across application restarts is not yet verified.

The first indexing operation using a real Hugging Face model may take longer because the model needs to be downloaded locally.

---

# Phase 4 – Retrieval, Hybrid Search, Rank Fusion and Reranking

Phase 4 introduced the retrieval layer of the RAG application.

It enables users to search indexed documents using dense vector search, keyword-based retrieval, and hybrid search.

The objective is to retrieve relevant document chunks, improve ranking quality, reduce redundant context, and prepare information for downstream LLM processing.

### 1. Search Strategies

Implemented three retrieval modes.

**Dense Search**

Semantic similarity search using embeddings stored in ChromaDB.

**BM25 Search**

Keyword-based retrieval using the BM25 ranking algorithm.

**Hybrid Search**

Combines dense vector search and BM25 results to improve retrieval coverage.

### 2. Reciprocal Rank Fusion (RRF)

Implemented Reciprocal Rank Fusion to combine results from multiple retrieval strategies.

RRF merges dense and sparse search rankings into a unified ranking without requiring their raw scores to be directly comparable.

Retrieval workflow:

```text
          User Query
               |
               v
       Query Processing
               |
         +-----+-----+
         |           |
         v           v
    Dense Search  BM25 Search
         |           |
         +-----+-----+
               |
               v
    Reciprocal Rank Fusion
               |
               v
        Combined Results
```

### 3. Cross-Encoder Reranking

Implemented cross-encoder reranking to improve the relevance of retrieved document chunks.

Features:

- Reranking retrieved candidates.
- Cross-encoder relevance scoring.
- Configurable reranker model.
- Similarity threshold filtering.
- Optional reranking for faster development and testing.

The cross-encoder evaluates query-document relevance and helps prioritize the most useful chunks.

### 4. Advanced Retrieval Features

Implemented additional retrieval and context-selection capabilities.

**MMR – Maximal Marginal Relevance**

Reduces redundant results while maintaining relevance and diversity.

**Query Expansion**

Expands search queries to improve retrieval coverage.

**Query Rewriting**

Currently uses basic rule-based rewriting for follow-up questions.

**Context Compression**

Reduces unnecessary information in retrieved content.

**Context Selection**

Selects relevant document chunks for downstream LLM processing.

**Token Budget**

Controls the maximum context size returned by the retrieval pipeline.

**Parent-Child Retrieval**

Supports parent chunks for parent-child document structures.

### 5. User-Level Document Isolation

Security is enforced throughout the retrieval pipeline.

Implemented:

- Database-level document ownership validation.
- Retrieval restricted to the authenticated user's documents.
- User-specific chunk retrieval.
- Ownership checks before returning search results.

Every retrieval operation is restricted to documents belonging to the signed-in user.

A user cannot retrieve document content belonging to another user.

### 6. Retrieval Evaluation Metrics

Implemented retrieval evaluation functions.

| Metric | Purpose |
|---|---|
| Recall@K | Measures how many relevant documents appear in the top K results |
| Precision@K | Measures the proportion of relevant results in the top K |
| MRR | Measures how highly the first relevant result is ranked |

These metrics provide a foundation for evaluating retrieval performance as the application evolves.

### 7. Retrieval API Endpoint

The retrieval API is available under:

`POST /api/v1/retrieval/search`

Example request:

```json
{
  "query": "What is the refund window?",
  "mode": "hybrid",
  "top_k": 5
}
```

Available search modes:

- `dense`
- `bm25`
- `hybrid`

The endpoint uses the authenticated user's document collection to perform retrieval.

### 8. Phase 4 Testing

Fourteen automated tests passed.

| Test Area | Result |
|---|---|
| Dense retrieval | Passed |
| BM25 retrieval | Passed |
| Hybrid retrieval | Passed |
| Rank fusion | Passed |
| Context selection | Passed |
| User-level retrieval isolation | Passed |
| Retrieval evaluation functions | Passed |

**Testing limitations:**

- Tests used an offline dummy embedding provider.
- Cross-encoder reranking was disabled during testing.
- Real embedding-based retrieval quality has not yet been evaluated.
- Real cross-encoder reranking performance has not yet been verified.

### 9. Configuration

To disable reranking during local development, add:

```env
RERANKER_MODEL=none
```

When reranking is enabled, the first search may download the configured cross-encoder model, increasing initial search latency.

---

# Getting Started

## Requirements

- Python 3.11+
- PostgreSQL
- Redis
- Docker Desktop (optional)
- Tesseract OCR (optional, for images and scanned PDFs)
- LibreOffice (optional, for legacy DOC files)

## 1. Clone the Repository

```powershell
git clone https://github.com/avinash00134/rag_application.git

cd rag_application
```

## 2. Create a Virtual Environment

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

## 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

## 4. Configure Environment Variables

Create the environment file:

```powershell
Copy-Item .env.example .env
```

Configure the required environment variables:

```env
SECRET_KEY=your-secret-key

DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/rag

TASKS_INLINE=true

RERANKER_MODEL=none
```

Configure embedding provider credentials and ChromaDB settings according to your environment and the project's configuration.

Generate a secure secret key:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Use the generated value for `SECRET_KEY`.

## 5. Start Required Services

If using Docker Compose:

```powershell
docker compose up -d
```

Check running containers:

```powershell
docker compose ps
```

Make sure PostgreSQL and Redis are accessible before continuing.

For separate worker processing, configure and start ChromaDB as described in Phase 3.

## 6. Run Database Migrations

```powershell
alembic upgrade head
```

## 7. Start FastAPI

```powershell
uvicorn app.main:app --reload
```

## 8. Start Background Worker

If using ARQ instead of inline processing, open another terminal, activate the virtual environment, and run:

```powershell
arq app.workers.document_worker.WorkerSettings
```

For local development using `TASKS_INLINE=true`, a separate worker is not required.

---

# API Documentation

Once the application is running, access the interactive API documentation:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

The API currently covers:

- User authentication.
- User management.
- Document ingestion.
- Document processing.
- Text preprocessing.
- Chunk preview and retrieval.
- Vector indexing.
- Dense search.
- BM25 search.
- Hybrid retrieval.
- Context selection.

---

# Current Limitations

The application is being developed incrementally. The following areas still require implementation, optimization, or additional testing.

### Authentication and Security

- Password reset email delivery.
- Login rate limiting.
- Additional PII redaction.
- Prompt injection protection.

Password reset currently returns the reset token in the API response in development mode. This must not be exposed publicly.

### Document Processing

- OCR integration tests.
- Additional document parser integration tests.
- Redis worker integration testing.
- Recovery for documents left in `processing` after worker crashes.
- Upload progress tracking.

### Embeddings and Vector Storage

- Real embedding provider integration testing.
- PostgreSQL integration testing.
- ChromaDB server integration testing.
- Persistence verification across application restarts.

### Retrieval

- Real embedding-based retrieval quality evaluation.
- Real cross-encoder reranking evaluation.
- BM25 currently loads all chunks belonging to a user for each search, which may affect performance on large collections.
- Similarity threshold filtering currently applies only to dense results, not BM25 matches.
- Query rewriting currently uses simple rules rather than an LLM.
- Large-scale retrieval performance and latency benchmarking.

### Frontend and Observability

- Frontend implementation.
- Upload progress tracking.
- Prometheus metrics.
- Monitoring and deployment configuration.

Upload progress tracking is planned for Phase 8.

---

# Upcoming: Phase 5 – Conversation Memory and Domain-Specific Prompts

Phase 5 will introduce conversation management and contextual understanding across multiple interactions.

The objective is to make the RAG application capable of maintaining conversation context, handling follow-up questions, and using domain-specific instructions.

### Planned Features

- Thread-based conversation management.
- Persistent conversation history.
- Message-level storage and retrieval.
- Conversation context management.
- Follow-up question handling.
- Context-aware query rewriting.
- Domain-specific system prompts.
- Configurable prompt templates.
- Conversation isolation between users.
- Token-aware conversation history management.

### Expected Workflow

```text
       User Message
            |
            v
    Conversation Thread
            |
            v
    Retrieve Chat History
            |
            v
    Context Management
            |
            v
   Domain-Specific Prompts
            |
            v
    Contextualized Query
            |
            v
      Phase 4 Retrieval
            |
            v
    Relevant Document Context
```

---

# Running Tests

Run the automated test suite:

```powershell
pytest -v
```

### Current Test Results

| Phase | Tests Passed |
|---|---:|
| Phase 2 – Document Upload and Extraction | 4 |
| Phase 3 – Preprocessing and Vector Indexing | 12 |
| Phase 4 – Retrieval and Reranking Pipeline | 14 |
| **Total reported across phases** | **30** |

Note: These are phase-level test counts. They should not be interpreted as 30 unique tests in a single full-suite run unless verified.

The Phase 3 tests used SQLite, local ChromaDB, and an offline dummy embedding provider.

The Phase 4 tests used an offline dummy embedder with reranking disabled.

Real embedding models, cross-encoder reranking, PostgreSQL integration, and large-scale retrieval performance still require validation.

---

# Development Approach

I'm building this application incrementally rather than implementing the entire RAG architecture at once.

Each phase introduces a separate component of the complete RAG pipeline, with an emphasis on:

- Modular architecture.
- Separation of concerns.
- Reusable services.
- Database consistency.
- User-level data isolation.
- Secure document retrieval.
- Automated testing.
- Maintainable code.
- Scalable document processing.
- Retrieval quality and evaluation.

The README will be updated as development progresses.

---

**Current Phase:** 4 – Retrieval, Hybrid Search, Rank Fusion and Reranking

**Next Phase:** 5 – Conversation Memory and Domain-Specific Prompts

**Repository:** https://github.com/avinash00134/rag_application