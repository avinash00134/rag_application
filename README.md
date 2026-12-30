# RAG Application

I'm building this project to develop a complete Retrieval-Augmented Generation (RAG) application, covering everything from document upload and text extraction to preprocessing, embeddings, vector search, hybrid retrieval, reranking, conversation memory, and LLM-based question answering.

I'm developing it phase by phase, testing each module before moving to the next one. The goal is to build a modular, maintainable, secure, and extensible RAG architecture following practical backend and AI engineering principles.

**Repository:** https://github.com/avinash00134/rag_application

**Current Progress:** Phase 5 of 9 completed.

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
| Conversation Memory | Database-backed conversation history |
| Prompt Management | Built-in and custom domain prompts |
| Evaluation | Recall@K, Precision@K, MRR |
| LLM Framework | LangChain (upcoming integration) |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |

---

## Project Architecture

The application follows a modular architecture, separating API routes, business logic, database operations, document processing, retrieval services, conversation management, and background workers.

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
├── scripts/
│   └── make_admin.py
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

The application is divided into nine phases, with each phase implementing a specific component of the complete RAG pipeline.

| Phase | Description | Status |
|---|---|---|
| 1 | Project setup, database and authentication | Completed |
| 2 | File upload and text extraction | Completed |
| 3 | Preprocessing, chunking, embeddings and ChromaDB | Completed |
| 4 | Retrieval, hybrid search, rank fusion and reranking | Completed |
| 5 | Conversation memory and domain-specific prompts | Completed |
| 6 | Prompt injection protection, PII masking and rate limiting | Next |
| 7 | LLM integration and streaming responses | Pending |
| 8 | Frontend and remaining CRUD operations | Pending |
| 9 | Testing, monitoring, Docker and deployment | Pending |

---

# Phase 1 – Project Setup and Authentication

The first phase established the backend foundation and implemented secure user authentication.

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

### External Dependencies

- **Tesseract OCR:** Extracts text from images and scanned PDFs.
- **LibreOffice:** Processes legacy DOC files.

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

Supported strategies:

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

For local development:

```env
TASKS_INLINE=true
```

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

- Real Hugging Face embedding models require further testing.
- OpenAI embedding integration requires live configuration and testing.
- PostgreSQL integration testing is pending.
- ChromaDB server integration is pending.
- Persistence across application restarts is not yet verified.

The first indexing operation using a real Hugging Face model may take longer because the model needs to be downloaded locally.

---

# Phase 4 – Retrieval, Hybrid Search, Rank Fusion and Reranking

Phase 4 introduced the retrieval layer of the RAG application.

It allows users to search indexed documents using dense vector search, keyword-based retrieval, and hybrid search.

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

### 4. Advanced Retrieval Features

- **MMR:** Reduces redundant results while maintaining relevance and diversity.
- **Query Expansion:** Expands search queries to improve retrieval coverage.
- **Query Rewriting:** Basic rule-based rewriting for follow-up questions.
- **Context Compression:** Reduces unnecessary information in retrieved content.
- **Context Selection:** Selects relevant document chunks for downstream LLM processing.
- **Token Budget:** Controls the maximum context size returned.
- **Parent-Child Retrieval:** Supports parent chunks for parent-child document structures.

### 5. User-Level Document Isolation

Security is enforced throughout the retrieval pipeline.

Implemented:

- Database-level document ownership validation.
- Retrieval restricted to the authenticated user's documents.
- User-specific chunk retrieval.
- Ownership checks before returning search results.

Every retrieval operation is restricted to documents belonging to the signed-in user.

### 6. Retrieval Evaluation Metrics

Implemented retrieval evaluation functions.

| Metric | Purpose |
|---|---|
| Recall@K | Measures how many relevant documents appear in the top K results |
| Precision@K | Measures the proportion of relevant results in the top K |
| MRR | Measures how highly the first relevant result is ranked |

### 7. Retrieval API

Endpoint:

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
- Real embedding-based retrieval quality is not yet evaluated.
- Real cross-encoder reranking performance is not yet verified.

### 9. Configuration

To disable reranking during local development:

```env
RERANKER_MODEL=none
```

When enabled, the first search may download the configured reranker model, increasing initial search latency.

---

# Phase 5 – Conversation Memory and Domain-Specific Prompts

Phase 5 introduces conversation management and contextual understanding across multiple interactions.

This phase adds persistent conversation threads, message history management, token-aware context selection, conversation summarization, and configurable domain-specific prompts.

The objective is to prepare the application to maintain conversational context and construct structured model inputs for future LLM integration.

### 1. Conversation and Thread Management

Implemented:

- Multiple independent conversation threads.
- Persistent conversation history.
- Database-backed message storage.
- Thread-level conversation management.
- Separation of conversation histories.
- User-level conversation isolation.

Each conversation thread maintains its own independent message history.

This allows users to maintain multiple conversations without mixing their contexts.

### 2. Conversation History Management

Implemented a token-aware conversation history management system.

Features:

- Sliding window of recent messages.
- Configurable token budget.
- Recent message selection.
- Summarization of older conversation history.
- Context preparation for downstream LLM processing.

The history manager keeps recent messages within the configured token budget while preserving a shortened representation of older conversation history.

**Current summarization behavior:** Older messages are currently represented using shortened copies of user questions. LLM-based summarization is planned for a later phase.

### 3. Domain-Specific Prompt Management

Implemented seven built-in domain prompts.

Additional capabilities:

- Built-in domain templates.
- Custom domain creation.
- User-defined prompt templates.
- Admin-managed global templates.
- Configurable prompt selection.
- Domain-specific instruction management.

Users can work with different prompt configurations depending on their application domain.

### 4. Prompt Security Rules

Implemented mandatory prompt rules that are added to every generated prompt.

These include:

- Citation requirements.
- Uncertainty handling.
- Security instructions.
- Consistent system-level rules.

Custom templates cannot remove these mandatory rules.

This establishes a baseline prompt governance layer before implementing the dedicated prompt injection protection in Phase 6.

### 5. Admin Management

Implemented admin-related functionality for managing global prompt templates.

To promote a registered user to admin:

```powershell
python -m scripts.make_admin you@example.com
```

Replace `you@example.com` with the email address of the registered account.

Admin privileges allow authorized users to manage global prompt templates.

### 6. Conversation Context Workflow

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
      History Management
               |
         +-----+-----+
         |           |
         v           v
    Recent Messages  Older Messages
         |           |
         |           v
         |       Summarized History
         |           |
         +-----+-----+
               |
               v
       Token Budget Check
               |
               v
      Domain-Specific Prompt
               |
               v
      Mandatory Security Rules
               |
               v
       Prepared Model Input
               |
               v
        Future LLM Integration
```

### 7. Phase 5 Testing

Sixteen automated tests passed using SQLite.

| Test Area | Result |
|---|---|
| Independent conversation threads | Passed |
| Conversation separation | Passed |
| Cross-user access protection | Passed |
| Conversation history window | Passed |
| Token budget handling | Passed |
| Admin-only global prompts | Passed |

**Testing limitations:**

- PostgreSQL integration testing is pending.
- The new database migration has not yet been verified against PostgreSQL.
- Real LLM-based conversation summarization is not implemented.
- LLM-generated answers are not available yet.

### 8. Important Phase 5 Scope

Phase 5 implements conversation persistence and model-input preparation. It does not yet generate AI answers.

The following functionality is planned for Phase 7:

- LLM integration.
- Context-aware answer generation.
- Streaming responses.
- Final answer generation with document citations.

The conversation history currently uses its own database-backed implementation rather than a LangGraph checkpointer.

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

Configure embedding provider credentials and ChromaDB settings according to your environment and project configuration.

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

Verify running containers:

```powershell
docker compose ps
```

Make sure PostgreSQL and Redis are accessible.

For separate worker processing, configure and start ChromaDB as described in Phase 3.

## 6. Run Database Migrations

Apply all database migrations, including the Phase 5 conversation and prompt-management migration:

```powershell
alembic upgrade head
```

## 7. Start FastAPI

```powershell
uvicorn app.main:app --reload
```

## 8. Create an Admin User

First, register a normal user through the application.

Then promote that account to admin:

```powershell
python -m scripts.make_admin you@example.com
```

Replace the email with the registered user's email address.

## 9. Start Background Worker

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

### Authentication and User Management

- User registration.
- Login and token management.
- User profile management.
- Password management.
- Account operations.

### Document Management

- Document upload.
- Document processing.
- Text extraction.
- Chunk preview and retrieval.
- Vector indexing.
- Document statistics.

### Retrieval

- Dense vector search.
- BM25 keyword search.
- Hybrid retrieval.
- Rank fusion.
- Reranking.
- Context selection.

### Conversation and Prompt Management

- Independent conversation threads.
- Persistent conversation history.
- Conversation context management.
- Domain-specific prompts.
- Custom prompt templates.
- Admin-managed global templates.

Refer to Swagger UI for the exact request schemas and available operations.

---

# Current Limitations

The application is being developed incrementally. The following areas still require implementation, optimization, or additional testing.

### Authentication and Security

- Password reset email delivery.
- Login rate limiting.
- Additional PII redaction.
- Dedicated prompt injection protection.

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

### Conversation and Prompt Management

- LLM-based summarization of older conversation history.
- LLM-based follow-up question rewriting.
- Integration of conversation memory with actual LLM answer generation.
- PostgreSQL testing of the new Phase 5 migration.

### Frontend and Observability

- Frontend implementation.
- Upload progress tracking.
- Prometheus metrics.
- Monitoring and deployment configuration.

---

# Upcoming: Phase 6 – Prompt Injection Protection, PII Masking and Rate Limiting

Phase 6 focuses on strengthening application security and protecting sensitive information throughout the RAG pipeline.

### Planned Features

- Prompt injection detection.
- Malicious instruction identification.
- Document-level prompt injection protection.
- User query validation.
- PII detection and masking.
- Sensitive information redaction.
- Configurable PII masking policies.
- Rate limiting.
- Request throttling.
- Security validation before LLM processing.
- Protection against unauthorized information disclosure.

### Expected Workflow

```text
           User Query
                |
                v
        Input Validation
                |
                v
      Prompt Injection Detection
                |
                v
         PII Detection
                |
                v
          PII Masking
                |
                v
       Security Validation
                |
                v
       Conversation Context
                |
                v
        Retrieval Pipeline
                |
                v
       Validated Model Input
```

---

# Running Tests

Run the automated test suite:

```powershell
pytest -v
```

### Phase-Level Test Results

| Phase | Description | Tests Passed |
|---|---|---:|
| Phase 2 | Document Upload and Extraction | 4 |
| Phase 3 | Preprocessing and Vector Indexing | 12 |
| Phase 4 | Retrieval and Reranking Pipeline | 14 |
| Phase 5 | Conversation Memory and Prompts | 16 |
| **Total reported across phases** | | **46** |

Note: These are phase-level test counts. They are not necessarily 46 unique tests in a single full-suite run.

### Testing Environment

- SQLite for phase-level database testing.
- Local ChromaDB for vector storage testing.
- Offline dummy embeddings for testing.
- Cross-encoder reranking disabled during Phase 4 tests.
- SQLite for Phase 5 conversation and prompt-management tests.

PostgreSQL integration, real embedding models, real reranking, and end-to-end LLM answer generation require further validation.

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
- Conversation context management.
- Prompt governance.
- Automated testing.
- Maintainable code.
- Scalable document processing.
- Retrieval quality and evaluation.

The README will be updated as development progresses.

---

## Project Status

**Current Phase:** 5 – Conversation Memory and Domain-Specific Prompts

**Next Phase:** 6 – Prompt Injection Protection, PII Masking and Rate Limiting

**Completed Phases:** 1, 2, 3, 4 and 5

**Total Phases:** 9

**Repository:** https://github.com/avinash00134/rag_application