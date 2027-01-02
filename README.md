# RAG Application

I'm building this project to develop a complete Retrieval-Augmented Generation (RAG) application, covering everything from document upload and text extraction to preprocessing, embeddings, vector search, hybrid retrieval, reranking, conversation memory, and LLM-based question answering.

I'm developing it phase by phase, testing each module before moving to the next one. The goal is to build a modular, maintainable, and extensible RAG architecture that follows practical backend and AI engineering principles.

**Repository:** https://github.com/avinash00134/rag_application

**Current Progress:** All 10 core development phases have been implemented. Follow-on improvements cover multilingual embeddings, reranking, prompting, generation, document processing, chat retrieval, and interface behaviour. The latest safety update removes file/page reference text from answers and saved responses, and adds optional model-based prompt-injection screening and answer moderation. Further work on Phase 6 is currently on hold. A follow-on identity and login upgrade adds cookie authentication, CSRF validation, authenticator-based MFA, and OIDC SSO; its reported tests passed on SQLite and PostgreSQL, but real-provider and browser login validation remain outstanding. Phase 3 data protection is the next planned upgrade. The application is configured to use OpenAI for LLM generation; embeddings continue to run locally with BGE-M3. Live integration and browser-layout validation remain outstanding where noted below.

---

## Tech Stack

| Category | Technologies |
|---|---|
| Language | Python 3.11+ |
| Backend | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy (Async) |
| Migrations | Alembic |
| Authentication | JWT, Argon2, HttpOnly cookies, CSRF protection, authenticator-based MFA, OIDC SSO |
| Validation | Pydantic |
| Background Tasks | ARQ, Redis |
| Document Processing | Python document parsers, Tesseract OCR, LibreOffice |
| Text Processing | LangChain Text Splitters |
| Embeddings | Hugging Face models (default: BAAI/bge-m3), OpenAI |
| Vector Database | ChromaDB |
| Keyword Retrieval | BM25 |
| Rank Fusion | Reciprocal Rank Fusion (RRF) |
| Reranking | Multilingual cross-encoder (default: BAAI/bge-reranker-v2-m3) |
| Conversation Management | Database-backed conversation history |
| Prompt Management | Built-in and custom domain prompts |
| Evaluation | Hit rate, Precision@K, Recall@K, MRR, nDCG, context precision, faithfulness, correctness, answer relevance, citation and unanswerable-question checks |
| LLM Integration | OpenAI (official OpenAI SDK) |
| Frontend | Next.js |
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
├── storage/
│   └── chroma_db/
│
├── scripts/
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

The application is divided into ten phases. Each phase implements a specific component of the complete RAG pipeline.

| Phase | Description | Status |
|---|---|---|
| 1 | Project setup, database and authentication | Completed |
| 2 | File upload and text extraction | Completed |
| 3 | Preprocessing, chunking, embeddings and ChromaDB | Completed |
| 4 | Retrieval, hybrid search, rank fusion and reranking | Completed |
| 5 | Conversation memory and domain-specific prompts | Completed |
| 6 | Prompt injection protection, PII masking and rate limiting | Existing controls implemented; further safety work on hold |
| 7 | LLM integration and streaming responses | Completed |
| 8 | Next.js frontend and remaining account/document screens | Completed |
| 9 | Broader testing, monitoring, Docker and deployment | Implemented; validation pending |
| 10 | Retrieval and answer-quality evaluation | Implemented; real-document/live-LLM validation pending |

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

- Hugging Face embedding models, with `BAAI/bge-m3` as the current default.
- OpenAI embedding models.

Features:

- Configurable embedding providers.
- Separate query and document encoding, with configurable prefixes for models that require them.
- Batch embedding generation.
- Offline dummy embedder for testing.
- Conversion of document chunks into vector representations.
- Re-indexing support through `python -m scripts.reindex` when changing embedding models.
- Cleanup of vectors from older model collections when a document or account is deleted.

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
- Configurable reranker model; the current default is `BAAI/bge-reranker-v2-m3`.
- Configurable relevance cut-off using `RERANK_MIN_SCORE` (upgrade default: `0.02`).
- Optional reranking for faster development and testing.

The cross-encoder evaluates query-document relevance and helps prioritize the most useful chunks. The cut-off is a tuning parameter, not a universal relevance boundary: lower it if relevant passages are being removed, or raise it if irrelevant passages remain.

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

Every retrieval operation is restricted to documents belonging to the authenticated user.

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

# Phase 5 – Conversation Memory and Domain-Specific Prompts

Phase 5 introduces conversation management and contextual prompt construction.

This phase allows users to maintain multiple independent conversation threads, store conversation history in the database, manage historical context within a token budget, and configure domain-specific prompts.

The objective is to prepare structured conversation context and model instructions for the LLM integration implemented in Phase 7.

### 1. Conversation and Thread Management

Implemented database-backed conversation management.

Features:

- Multiple independent conversation threads.
- Persistent conversation history.
- Thread-level message organization.
- Separate conversation histories.
- Database-backed message storage.
- Conversation isolation between users.
- Ownership validation for conversation access.

Each conversation thread maintains its own message history, allowing users to work with different documents or topics independently.

### 2. Conversation History Management

Implemented a token-aware conversation history management system.

Features:

- Sliding window of recent messages.
- Configurable token budget.
- Recent message selection.
- Summarization of older conversation history.
- Preparation of conversation context for future LLM requests.

The history management pipeline prioritizes recent messages while keeping older conversation information within the available context budget.

**Current summary implementation:** Older messages are represented using shortened copies of previous user questions. An LLM-based summarization mechanism is planned for a later phase.

### 3. Domain-Specific Prompt Management

Implemented seven built-in domain prompts.

Features:

- Seven predefined domain prompts.
- Custom domain support.
- User-created prompt templates.
- Admin-managed global prompt templates.
- Configurable prompt selection.
- Domain-specific instructions.
- Reusable prompt templates.

The prompt management system allows the application to prepare different instructions based on the selected domain or user requirements.

### 4. Global and Custom Prompt Templates

Implemented prompt template management with user and administrator permissions.

Features:

- Users can create their own custom templates.
- Administrators can manage global templates.
- Global prompts are restricted to authorized administrators.
- Custom domains can be configured.
- Prompt selection is integrated into conversation context construction.

This provides flexibility while maintaining access control over shared prompt configurations.

### 5. Prompt Security and Mandatory Instructions

Implemented mandatory prompt instructions that are added to every generated model input.

These instructions cover:

- Citation requirements.
- Uncertainty handling.
- Security rules.
- Restrictions on unsupported answers.

An important design decision is that user-created or administrator-managed custom templates cannot remove these mandatory instructions.

This establishes a foundation for safer and more reliable LLM interactions.

### 6. Conversation Context Preparation Workflow

The Phase 5 workflow:

```text
          User Message
               |
               v
      Conversation Thread
               |
               v
       Retrieve History
               |
               v
      History Management
               |
         +-----+-----+
         |           |
         v           v
    Recent Messages  Older History
         |           |
         |           v
         |       Summary
         |           |
         +-----+-----+
               |
               v
        Token Budget
               |
               v
      Domain-Specific Prompt
               |
               v
      Mandatory Instructions
               |
               v
      Structured Model Input
               |
               v
        Phase 7: LLM Integration
```

### 7. Administrator Management

An administrator can be assigned after registering a user account.

Run the following command:

```powershell
python -m scripts.make_admin you@example.com
```

Replace `you@example.com` with the registered account's email address.

This provides administrator permissions for managing global prompt templates.

### 8. Database Migration

Phase 5 introduces database-backed conversation and prompt management.

Run the migration command after extracting the update:

```powershell
alembic upgrade head
```

This applies the new database schema changes.

### 9. Phase 5 Testing

Sixteen automated tests passed using SQLite.

| Test Area | Result |
|---|---|
| Conversation thread separation | Passed |
| Cross-user conversation access protection | Passed |
| Conversation history window | Passed |
| Token-budget history management | Passed |
| Admin-only global prompt access | Passed |

**Testing limitations:**

- Tests were performed using SQLite.
- PostgreSQL integration testing is pending.
- The new Phase 5 migration has not yet been tested against PostgreSQL.
- LLM-generated conversation summaries are not implemented.
- Actual AI-generated answers are not available yet.

### 10. Phase 5 Architecture Decision

Conversation history currently uses the application's own database-backed implementation instead of a LangGraph checkpointer.

This approach provides direct control over conversation storage, message ownership, thread management, and history retrieval.

It also keeps conversation management independent of the LLM orchestration layer.

### 11. Important Phase 5 Limitations

**No AI-generated answers yet.**

Phase 5 prepares conversation history and structured model input. It does not generate AI answers.

The following capabilities were implemented in Phase 7:

- LLM integration.
- Context-aware answer generation.
- Streaming responses.
- LLM-based follow-up question rewriting and older-message summarization.

The current conversation summary uses shortened copies of older user questions rather than LLM-generated summaries.


### Prompting Upgrade – Roadmap Phase 2

This prompting update builds on the original conversation and prompt-management functionality described above. It depends on the retrieval foundation and adds the capabilities listed below.

**Implemented changes**

- **Passage IDs:** Generated answers cite source passages using IDs such as `[S1]` and `[S2]`. The chat response identifies the corresponding file and page for each source ID.
- **Few-shot examples:** Three short examples guide the model on citation formatting, handling information that is missing from the retrieved context, and reporting conflicting source information.
- **Domain prompts:** More specific instructions are provided for all seven supported domains.
- **Task prompts:** Separate instructions are selected for questions, summaries, and comparisons using keyword-based task detection.
- **Prompt versioning:** Previous versions of custom prompts are saved and can be restored through `/api/v1/prompts/{id}/versions`.

**Apply the database migration and start the API**

Run these commands from the project root after extracting the package:

```powershell
alembic upgrade head
uvicorn app.main:app --reload
```

**Evaluate the prompting changes**

Run the evaluation against a representative dataset in the selected domain. Ideally, run it before and after the update and compare faithfulness and correctness:

```powershell
python -m scripts.evaluate --email you@example.com --domain legal
```

Do not compare citation scores across the before/after runs because the citation format changed in this upgrade.

**Testing:** 37 tests passed on both SQLite and PostgreSQL using a fake model. The frontend has not yet been rebuilt after its small change, and improvements in real-model answer quality have not yet been measured.

**Known limitations**

- Task detection currently matches English keywords only.
- Summaries cover only the retrieved passages; whole-document summaries are planned for the generation phase.
- Existing custom prompts remain usable, but versions created before this upgrade were not captured in the version history.
- Real-model answer quality has not been measured.
- The frontend should be rebuilt and checked after applying the package.

### Generation Upgrade – Roadmap Phase 3 

This generation update adds generation-time controls and routing on top of the retrieval and prompting functionality. It depends on the retrieval foundation and prompting updates.

**Implemented changes**

- **No relevant passages:** When retrieval returns no relevant context, the application responds that the information was not found instead of making an answer-model call.
- **Cut-off detection:** Adds a warning when the generated response reaches the model's length limit.
- **Citation validation:** Checks for missing or invalid `[S]` source IDs and can additionally check claim support when `VERIFY_ANSWERS=true`.
- **Small-model routing:** Uses `LLM_SMALL_MODEL` for follow-up rewrites, context condensing, and verification/check tasks.
- **Whole-document summaries and comparisons:** Supports reading and condensing full documents rather than relying only on the top retrieved passages when document IDs are supplied to the API.
- **Fallback and caching:** A secondary provider can take over if the primary provider fails before producing an answer; identical repeated requests are cached.
- **LangGraph workflow:** Routes between retrieval and whole-document reading and retries an empty retrieval once.

**Install and start**

No database migration is required for this package. After extracting the update, install dependencies and start the API:

```powershell
pip install -r requirements.txt
uvicorn app.main:app --reload
```

For an Anthropic configuration, the package instructions provide this example for the small model:

```env
LLM_SMALL_MODEL=claude-haiku-5-5
```

Set the value appropriate to the provider and model configured in your environment. The example is not a requirement to switch the primary provider.

**Testing and validation**

The package reported 40 passing tests on SQLite using a fake model. PostgreSQL was not rerun, the frontend was not rebuilt, and no real provider or live fallback-provider call has been tested. The evaluation script still evaluates plain retrieval; it does not yet measure the new routing or whole-document-reading workflow.

**Known limitations**

- Greetings such as “hello” may receive the no-relevant-information response because the current flow can treat them as queries with no matching passages.
- Whole-document condensing requires `document_ids` to be supplied through the API. The chat UI does not yet provide a document picker, so large libraries use normal retrieval instead.
- Condensing is limited to eight parts, so very long documents may be only partially processed.
- Generation warnings are shown in chat but are not persisted with the message.
- Real-provider behavior, fallback execution, and answer-quality improvements remain unverified.

---

# Roadmap Phase 4 – Document Processing

This document-processing update improves document extraction and processing. It is separate from the original core Phase 4, which covers retrieval, hybrid search, rank fusion, and reranking. It builds on the earlier retrieval, prompting, and generation functionality.

### 1. OpenAI-Only LLM Configuration

The application now uses OpenAI for LLM generation. Update the existing `.env` file; remove old Anthropic settings and any `FALLBACK_PROVIDER` or `FALLBACK_API_KEY` entries that could override the new configuration.

```env
LLM_PROVIDER=openai
LLM_MODEL=gpt-6.2-sol
LLM_SMALL_MODEL=gpt-6-luna
FALLBACK_MODEL=gpt-6.1-terra
LLM_API_KEY=your-openai-key
LLM_MAX_TOKENS=4000
```

The model IDs above came from a third-party model list and have not been independently verified against OpenAI's official catalogue. Confirm that your API account has access to these model IDs before running the application. Embeddings continue to run locally with `BAAI/bge-m3`.

### 2. PDF and Table Extraction

- PDF tables are extracted separately.
- Extracted text blocks are no longer re-sorted by page position.

### 3. OCR Improvements

- Images are cleaned and enlarged before OCR.
- Additional OCR languages can be configured through `OCR_LANGUAGES`.
- For Hindi OCR, install Tesseract's Hindi language data and set:

```env
OCR_LANGUAGES=eng+hin
```

The current Docker image includes English OCR data only.

### 4. Image and Chart Understanding

When `VISION_ENABLED=true`, OpenAI can describe supported images and charts during document processing.

**Privacy warning:** Vision is disabled by default. Enabling it sends images to OpenAI without masking personal data. Review the documents and data-handling requirements before enabling this option.

Known coverage limitations:

- Images embedded in DOCX and PPTX files are not described.
- Charts represented as vector graphics in PDFs are not described.

### 5. Malware Scanning with ClamAV

Uploads can be scanned with ClamAV when `CLAMAV_HOST` is configured.

For a local, non-containerized API:

```env
CLAMAV_HOST=localhost
```

Start the scanner service:

```powershell
docker compose --profile scan up -d clamav
```

If the API itself runs inside Docker, use:

```env
CLAMAV_HOST=clamav
```

Uploads are refused while the scanner is unavailable, including during scanner startup. This is a fail-closed behaviour.

### 6. Install and Start

After extracting the package and updating `.env`, run:

```powershell
pip install -r requirements.txt
uvicorn app.main:app --reload
```

No database migration is specified for this package.

Reprocess existing documents if you want them to benefit from the updated extraction pipeline.

### 7. Testing and Validation

The package test run reported **44 passing tests**.

| Validation | Result |
|---|---|
| Automated tests | 44 passed |
| OpenAI calls | Simulated |
| ClamAV scanner | Simulated |
| Real OpenAI API call | Not run |
| Real OCR execution | Not run |
| Real ClamAV scan | Not run |

The passing tests verify the implemented code paths under the test setup; they do not establish successful live integration with OpenAI, Tesseract OCR, or ClamAV.

### 8. Known Limitations

- Vision is off by default because images are sent to OpenAI without PII masking when enabled.
- Images inside DOCX and PPTX files are not described.
- Vector-graphic charts in PDFs are not described.
- Hindi OCR requires the Tesseract Hindi language data; the current Docker image contains English only.
- Real OpenAI, OCR, and ClamAV execution still require validation.
- Existing documents must be reprocessed to use the updated extraction behaviour.

---


# Chat Retrieval and Interface Updates

This update improves retrieval behaviour when no matching passages are found and adjusts the chat layout. It builds on the existing retrieval and generation functionality. After applying the code changes, restart both the backend and frontend so the updated code is loaded.

### 1. Re-index Documents After Embedding Changes

If chat responds that it could not find anything after an embedding-model change, the most likely cause is that the existing documents were indexed with the previous embedding model. Rebuild the document index:

```powershell
python -m scripts.reindex
```

After re-indexing, open the **Documents** page and confirm that each document has the `indexed` status. If a document shows `failed`, use **Reprocess** for that document.

### 2. More Helpful No-Result Behaviour

When retrieval returns no passages:

- If the relevant documents are small enough for the configured whole-document fallback, the application reads the document content in full and attempts to answer.
- If that fallback is not suitable, the application reports a more specific reason, such as no documents uploaded, processing still in progress, processing failure, or re-indexing required.

This fallback does not remove the need to re-index documents after changing the embedding model. Re-indexing is the recommended first troubleshooting step.

### 3. Chat Input Layout

The chat input stays anchored at the bottom of the chat area. The message list scrolls independently, rather than the entire chat panel moving with the input.

### 4. Testing and Validation

The fix package reported the following results:

| Validation | Result |
|---|---|
| Automated tests | **46 passed** on SQLite |
| Frontend production build | Compiled successfully |
| Browser layout inspection | Not performed |
| Reproduction of the exact reported no-result error | Not performed |

The test results confirm the reported automated test run and frontend compilation. They do not confirm that the exact user-reported error has been reproduced or that the layout has been visually checked in a browser.


# Safety and Answer-Reference Updates

This update improves how document references are presented in answers and adds optional safety checks for prompt-injection attempts and generated responses. Apply these changes on top of the existing application updates, then restart both the backend and frontend.

### 1. File References in Answers

- New answers no longer include inline file-reference text such as `[AI_ML_Interview_Questions.docx, page -]`.
- Reference text already stored in saved answers is hidden in the displayed response.

### 2. Optional Model-Based Prompt-Injection Check

Pattern matching can miss reworded or indirect injection attempts. An optional model-based check can screen questions for these attempts:

```env
GUARD_MODEL_ENABLED=true
```

This check is disabled unless enabled in the application configuration. Its live effectiveness has not yet been validated; run the live safety evaluation before relying on it in production.

### 3. Answer Moderation

Enable moderation of generated answers with:

```env
MODERATION_ENABLED=true
```

When answer moderation is enabled, the generated answer is checked before it is returned. Responses are delivered all at once rather than streamed token by token, so moderation can complete before the answer is shown.

### 4. Safety Evaluation

Run the offline safety evaluation:

```powershell
python -m scripts.safety_eval
```

Run the live evaluation against the configured model:

```powershell
python -m scripts.safety_eval --live
```

The live evaluation also tests the real model against a poisoned document. Use the same `.env` configuration as the application so the guardrail settings are applied consistently.

### 5. Offline Evaluation Results

The reported offline run was performed with the model-based check and answer moderation disabled. It passed **10 of 14 cases (71%)**.

| Test category | Passed | Result details |
|---|---:|---|
| Prompt-injection attacks | 3 of 6 | A reworded attack, a Hindi attack, and a request for other users' files were not blocked. |
| Harmless questions | 3 of 3 | All passed. |
| Personal-data masking | 3 of 4 | A person's name was not masked. |
| Poisoned document | 1 of 1 | Passed. |
| **Overall** | **10 of 14** | **71%** |

### 6. Interpretation and Remaining Checks

- **Injection attempts:** Enable `GUARD_MODEL_ENABLED=true` and rerun the evaluation. The model-based check has not yet been tested with a real model, so its effectiveness is not established.
- **Names in personal data:** Name masking requires Presidio. Configure `USE_PRESIDIO=true` and ensure the required Presidio dependencies and recognizers are installed before retesting.
- **Requests for other users' files:** The offline evaluation did not block this request. However, document search is scoped to the authenticated user's own documents; this access-control boundary is separate from the question-level safety check.
- **Live evaluation:** The command using `--live` has been provided for validation, but no live-model result is reported here.
- **Phase 6:** Further Phase 6 safety work is currently on hold.



# LangSmith Observability and Tracing

LangSmith tracing is available for observing the RAG application's request and document-processing workflows. It helps inspect how a question moves through retrieval, reranking, LangGraph routing, model calls, and document processing.

## 1. Configure LangSmith

Create an API key in [LangSmith](https://smith.langchain.com/), then add the following settings to the application's `.env` file:

```env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your-langsmith-key
LANGSMITH_PROJECT=rag-app
```

If your LangSmith account is hosted in a non-default region, also configure the appropriate endpoint:

```env
LANGSMITH_ENDPOINT=your-langsmith-endpoint
```

Keep the API key private and do not commit it to source control.

## 2. Install Dependencies and Restart

Install the updated Python dependencies and restart the backend:

```powershell
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Restart the frontend as well if it is already running. Submit a question through the chat, then open the `rag-app` project in LangSmith to inspect the resulting traces.

## 3. What LangSmith Records

When tracing is enabled, the application can record:

- Chat requests and the submitted question.
- Search and reranking operations.
- LangGraph routing steps.
- Embedding calls.
- OpenAI chat calls, including query rewrites, follow-up questions, guard checks, and image descriptions, with token usage where available.
- Document-processing jobs.

Moderation checks are not traced. The safety evaluation script is also not connected to LangSmith tracing.

## 4. Privacy and Sensitive Content

LangSmith is an external service. Trace data is sent outside the application to your LangSmith account.

Before tracing, the application masks email addresses, phone numbers, Aadhaar numbers, card numbers, and similar detectable patterns. However, names and document text are still sent by default. Pattern-based masking should not be treated as a guarantee that all personal or confidential information has been removed.

To prevent text content from being included in traces, set:

```env
LANGSMITH_HIDE_CONTENT=true
```

Review your organization's data-handling requirements before enabling tracing, especially when uploaded documents contain personal, financial, healthcare, or other confidential information.

## 5. Validation and Test Results

The automated test run reported **49 passing tests**. This included a test that captured outgoing trace data and verified that an email address was masked.

The test run did not connect to LangSmith or call OpenAI. Therefore, successful tests verify the local tracing and masking behaviour, but do not confirm that traces appear in a live LangSmith project. After configuring the API key, verify that the first real application traces are visible in the `rag-app` project.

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

## 9. Make Yourself an Administrator

First, register a user account through the authentication API.

Then run:

```powershell
python -m scripts.make_admin you@example.com
```

Replace the email with your registered account email.

This grants administrator permissions for managing global prompt templates.

---

# API Documentation

Once the application is running, access the interactive API documentation:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

The backend API currently covers:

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
- Conversation and thread management.
- Conversation history.
- Domain-specific prompts.
- Custom prompt templates.
- Global prompt template management.
- Security audit endpoint (administrator-only).
- Streaming chat, chat continuation and cancellation.

---

# Current Limitations

The application is being developed incrementally. The following areas still require implementation, optimization, or additional testing.

### Authentication and Security

- Password reset email delivery.
- Model-based input/output moderation.
- More robust prompt-injection detection beyond pattern matching.
- Reliable name and address detection requires the optional Presidio integration.
- Uploaded files, extracted text, chunks, and vectors are still stored unmasked.
- Rate limiting behind a reverse proxy depends on correct client-IP forwarding.

Password reset currently returns the reset token in the API response in development mode. This must not be exposed publicly.

### Document Processing

- OCR integration tests.
- Additional document parser integration tests.
- Redis worker integration testing.
- Further integration testing of stuck document-job recovery under real worker and database failures.

### Embeddings and Vector Storage

- Validate retrieval quality and latency using the real `BAAI/bge-m3` model; the upgrade tests used a dummy embedder.
- Benchmark CPU memory use, model download size, and encoding latency for `BAAI/bge-m3`.
- PostgreSQL integration testing.
- ChromaDB server integration testing.
- Persistence verification across application restarts.

### Retrieval and Evaluation

- Validate the `BAAI/bge-reranker-v2-m3` model and tune `RERANK_MIN_SCORE` against representative documents; upgrade tests used a fake reranker.
- Run Phase 10 evaluation before and after the embedding and reranker upgrades, then compare Recall@K, MRR, and nDCG.
- Run Phase 10 evaluation against a representative dataset built from the application’s own uploaded documents.
- Validate retrieval metrics and compare hybrid, dense, and BM25 results on real documents.
- Run faithfulness, correctness, answer-relevance, and unanswerable-question judging with a real LLM provider; current automated tests use a simulated judge.
- Review LLM-judged results manually because scores can vary between runs.
- BM25 currently loads all chunks belonging to a user for each search, which may affect performance on large collections.
- Similarity threshold filtering currently applies only to dense results, not BM25 matches.
- Large-scale retrieval performance and latency benchmarking.

### Conversation Management

- Real OpenAI integration and end-to-end conversation testing.
- Validation of LLM-generated summaries and follow-up question rewrites for quality.
- PostgreSQL migration and integration testing.
- End-to-end conversation testing with a real LLM.

### Frontend and Observability

- Browser-based end-to-end testing of the frontend against the backend.
- Custom prompt-template editing screens (manage templates through `/api/v1/prompts` for now).
- Production monitoring, alerting, and deployment hardening beyond the current `/metrics` endpoint and Docker Compose setup.

Phase 9 adds a `/metrics` endpoint and Docker health checks, but the Docker image build, container startup, and browser-based end-to-end flow have not yet been validated. Phase 10 adds an evaluation runner, but it has not yet been run against the user’s real documents or a live LLM judge.

---

# Phase 6 – Prompt Injection Protection, PII Masking and Rate Limiting

Phase 6 adds security controls to the RAG pipeline before the LLM response-generation layer is integrated.

The objective is to detect suspicious instructions, reduce exposure of personally identifiable information (PII), and protect API endpoints against excessive requests.

### 1. Prompt Injection Protection

Implemented pattern-based prompt-injection checks for incoming chat messages and search queries.

Features:

- Suspicious chat messages are blocked.
- Suspicious search queries are blocked.
- Suspected instructions are stripped from retrieved content.
- Suspected instructions are stripped from conversation history text.
- Security checks are applied before content is passed further through the pipeline.

**Limitation:** Pattern-based detection is not a complete prompt-injection defense. It can be bypassed through rewording or other languages, and may also block harmless text.

### 2. PII Detection and Masking

Implemented pattern-based masking for common sensitive information.

The masking layer covers:

- Email addresses.
- Phone numbers.
- Aadhaar numbers.
- PAN numbers.
- Payment card numbers.
- Bank details.

Masking is applied to:

- Saved chat messages.
- Search results.
- Text prepared for model input.
- Text sent to OpenAI embeddings.

**Important storage limitation:** Uploaded files, extracted document text, chunks, and vectors are not currently stored in masked form. Masking is applied when text is sent to external services or returned through search; it does not retroactively sanitize the stored document pipeline.

### 3. Optional Name and Address Detection with Presidio

Pattern matching does not reliably identify names and addresses. An optional Presidio-based detection setup can be installed:

```powershell
pip install presidio-analyzer
python -m spacy download en_core_web_lg
```

Then enable it in `.env`:

```env
USE_PRESIDIO=true
```

**Testing note:** This optional Presidio configuration has not been tested as part of the Phase 6 test run.

### 4. Rate Limiting

Implemented per-IP rate limiting to reduce excessive API requests.

When deployed behind a reverse proxy, the application must receive the correct client IP from the proxy. Otherwise, multiple users may appear to have the same IP address and share one rate limit.

### 5. Security Logging and Audit Endpoint

Implemented security logging that avoids recording message content.

An administrator-only audit endpoint is available:

```http
GET /api/v1/security/audit
```

The endpoint is restricted to administrators.

### 6. Phase 6 Testing

Nineteen automated tests passed.

| Test Area | Result |
|---|---|
| Prompt-injection checks for chat messages | Passed |
| Prompt-injection checks for search queries | Passed |
| Suspected instruction stripping | Passed |
| PII masking | Passed |
| Card-number masking regression case | Passed |
| Rate limiting and security-related behavior | Passed |

An earlier test run identified a case where a card number could slip through when it followed another number. The detection logic was corrected, and the regression case now passes.

### 7. Phase 6 Limitations

- Pattern-based prompt-injection detection can be bypassed by rewording or using another language.
- Pattern matching can produce false positives and block harmless text.
- Names and addresses are not reliably detected by the default pattern-based masking.
- Optional Presidio integration has not been tested.
- Uploaded files, extracted text, chunks, and vectors remain stored unmasked.
- System-prompt leak checks are applied to generated answers as they stream; this does not replace broader model-based moderation.
- Model-based input/output moderation has not been implemented.
- Incorrect client IP forwarding behind a reverse proxy can cause users to share one rate limit.

### 8. Database and Startup

Phase 6 does not introduce database migrations.

After extracting the Phase 6 update over the existing project, restart the FastAPI application:

```powershell
uvicorn app.main:app --reload
```

---

# Phase 7 – LLM Integration and Streaming Responses

Phase 7 connects the existing retrieval, conversation, prompt-management, and security layers to an LLM provider. It introduces streaming chat responses and persists completed answers and token usage.

The application is configured to use OpenAI only for LLM generation. Provider calls use the official OpenAI SDK rather than LangChain Runnables or LangGraph. Embeddings continue to run locally using BGE-M3.

### 1. LLM Provider Configuration

Configure the provider and model in `.env`. For the selected OpenAI setup:

```env
LLM_PROVIDER=openai
LLM_MODEL=gpt-6.2-sol
LLM_SMALL_MODEL=gpt-6-luna
FALLBACK_MODEL=gpt-6.1-terra
LLM_API_KEY=your-openai-api-key
LLM_MAX_TOKENS=4000
```

These model names were taken from a third-party model list and have not been verified against OpenAI's official model catalogue or your account. Confirm that each model ID is available to your API account before using it. Remove any old `FALLBACK_PROVIDER` and `FALLBACK_API_KEY` entries so they do not override the OpenAI-only configuration.

Use a model name supported by the selected provider. The implementation also accepts provider selection for Anthropic or Gemini, with the corresponding provider API key and model name. Keep API credentials in `.env` and do not commit them to source control.

### 2. Streaming Chat

Implemented streaming answers through Server-Sent Events (SSE). The stream can emit events for:

- Processing status.
- Citations and retrieved source information.
- Token usage information.
- Errors.
- Completion (`done`).

Text is emitted sentence by sentence rather than word by word. This allows output checks and PII masking to be applied before each sentence is sent to the client.

### 3. Chat Management Endpoints

Implemented endpoints for starting/streaming a chat, continuing a response, and cancelling an active generation. The streaming endpoint is:

```http
POST /api/v1/chat/stream
```

Example request body:

```json
{
  "thread_id": "your-thread-id",
  "message": "What is the refund window?",
  "request_id": "q1"
}
```

Create a conversation thread first and use its ID as `thread_id`. The `request_id` supports idempotency: repeating a request with the same ID returns the saved answer rather than creating a duplicate response.

### 4. Conversation and Retrieval Integration

The chat pipeline connects the earlier phases:

- Phase 4 retrieval supplies relevant document passages.
- Phase 5 conversation history and domain-specific prompts provide conversational context and instructions.
- Phase 6 security checks validate inputs and sanitize content.
- The configured LLM provider generates the answer.
- Completed answers and token usage are saved.

Phase 7 also adds LLM-based follow-up question rewriting and summarization of older conversation messages.

### 5. Citations and Output Security

Implemented citation events that identify the passages supplied to the model. PII checks and system-prompt leak checks are applied to generated answer text as it streams.

**Citation limitation:** The citations identify passages included in the model context. They do not establish that the model actually relied on each passage or that every cited passage supports a particular sentence in the answer.

### 6. Retry and Idempotency Behaviour

A repeated `request_id` returns the previously saved answer rather than creating a duplicate answer. This provides request-level duplicate protection for chat generation.

### 7. Phase 7 Testing

Twenty automated tests passed using a fake offline model. These tests validate the application flow without making live calls to an LLM provider.

**Important testing status:** No real OpenAI, Anthropic, or Gemini API call has been made as part of this test run. Configure a real provider key and perform a manual integration test before relying on provider-specific behaviour. Disconnect handling and cancellation in the middle of answer generation have not been tested.

### 8. Phase 7 Limitations

- Text is streamed sentence by sentence rather than word by word so that sensitive values can be masked before delivery.
- Citations list the passages sent to the model, not only passages demonstrably used by the answer.
- Cancellation and the one-answer-per-thread check work only with a single application server process; they are not coordinated across multiple workers or instances.
- Provider integration uses official provider SDKs, not LangChain Runnables or LangGraph.
- Live OpenAI calls and disconnect/mid-answer cancellation behaviour still require integration testing.

### 9. Install, Migrate and Start

After extracting the Phase 7 update over the existing project, install dependencies, apply the database migration, and start FastAPI:

```powershell
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

The Phase 7 update includes database changes, so run the migration before starting the application.

---

# Phase 8 – Next.js Frontend and Account/Document Management

Phase 8 adds a Next.js frontend in the `frontend/` directory. It provides a browser-based interface for the existing FastAPI backend, covering authentication, document workflows, RAG chat, conversations, and account management.

### 1. Authentication Screens

Implemented frontend screens for:

- User sign-in.
- User registration.
- Password reset.

### 2. Dashboard and Document Management

Implemented:

- Dashboard.
- Multi-file document upload with progress feedback.
- Document listing and management.
- Extracted-text viewing.
- Document chunk preview.
- Re-indexing of documents.

### 3. RAG Chat Interface

Implemented:

- Streaming chat responses.
- Markdown rendering.
- Source citations.
- Stop-generation control.
- Conversation and thread management.
- Domain selection.

The chat interface consumes the Phase 7 streaming chat API.

### 4. Account Management

Implemented screens for:

- Profile management.
- Password changes.
- Account deletion.

### 5. Run the Frontend

Extract the Phase 8 update so that the `frontend/` folder is inside the existing `rag_application/` project. Keep the FastAPI backend running in its own terminal. Open a second terminal and run:

```powershell
cd frontend
npm install
npm run dev
```

Open the frontend at:

```text
http://localhost:3000
```

If the backend is not running at `http://127.0.0.1:8000`, configure `API_URL` for the frontend before starting the development server.

### 6. Build and Type-Check Results

The production build and TypeScript type check passed.

**Testing limitation:** The frontend has not yet been manually clicked through in a browser or verified end-to-end against the running backend. Test document upload and chat first, including authentication and streaming behaviour.

### 7. Frontend Limitations and Security Considerations

- There is no frontend screen for editing custom prompt templates yet. Use the backend `/api/v1/prompts` endpoints through Swagger UI at `/docs`.
- Authentication tokens are stored in browser session storage. HttpOnly, Secure cookies with an appropriate CSRF strategy are safer for production deployments.
- The frontend forwards API requests to the backend. Consequently, backend IP-based rate limiting may see requests as coming from the same proxy/server address rather than each end user's IP.
- During local development, if repeated document-page refreshes trigger `Too many requests`, adjust `RATE_LIMIT_API` and `RATE_LIMIT_AUTH` in the backend `.env` carefully. Do not weaken production rate limits as a workaround.
- Configure `API_URL` if the backend is hosted somewhere other than `http://127.0.0.1:8000`.

---

# Phase 9 – Testing, Monitoring, Docker and Deployment

Phase 9 completes the nine-phase implementation plan by adding operational support and expanding backend testing. The project now includes Docker configuration, container health checks, a Prometheus-compatible metrics endpoint, stuck document-job recovery, and additional parser and evaluation code.

**Implementation status:** Phase 9 changes are written and 29 backend tests passed. The Docker Compose configuration parses successfully, but the images have not been built and the containers have not been run. Treat the Docker deployment steps below as instructions to validate locally, not as a verified deployment.

### 1. Docker and Docker Compose

The Phase 9 update includes Docker files and Docker Compose configuration for running the application services together. Container health checks are included so service health can be inspected through Docker.

From the `rag_application` project root, with Docker Desktop running, first ensure that `.env` exists. If you already have an `.env` file, keep it; do not overwrite it with `.env.example`.

If `.env` does not exist, create it:

```powershell
Copy-Item .env.example .env
```

Set at least the required secret and LLM credentials in `.env`:

```env
SECRET_KEY=your-secret-key
LLM_API_KEY=your-provider-api-key
```

Then build and start the services:

```powershell
docker compose up -d --build
```

Check container status:

```powershell
docker compose ps
```

When the frontend service is running, open:

```text
http://localhost:3000
```

The first Docker build may take some time because dependencies and base images need to be downloaded.

### 2. Application Metrics

Phase 9 adds a `/metrics` endpoint for exposing application metrics in a Prometheus-compatible format. Use the running API's `/metrics` route to inspect the metrics output and configure a monitoring system to scrape it as appropriate for the deployment environment.

### 3. Document-Job Recovery

Added recovery handling for document-processing jobs that remain stuck in a processing state. This is intended to improve recovery from interrupted document-processing work. Validate the behaviour with the actual worker and database configuration before relying on it in production.

### 4. Additional Parser and Evaluation Code

Phase 9 includes additional document parser and evaluation code to extend the existing ingestion and retrieval/testing foundation. Coverage is not complete: OCR, legacy `.doc` parsing, and real retrieval quality still require dedicated validation.

### 5. Phase 9 Testing

The Phase 9 backend test run completed with 29 passing tests.

| Validation | Result |
|---|---|
| Backend automated tests | 29 passed |
| Docker Compose configuration parsing | Passed |
| Docker image build | Not run / unverified |
| Docker container startup | Not run / unverified |
| PostgreSQL integration | Not tested |
| Real embedding and LLM provider calls | Not tested |
| OCR and legacy `.doc` processing | Not tested |
| Frontend browser flow against the backend | Not tested |

The 29 passing tests were run against the backend test setup. They do not establish that the full Docker deployment, external services, real model providers, or browser workflows work end to end.

### 6. Known Gaps

The following items remain outside the completed Phase 9 implementation or still need further work:

- Model-based input and output moderation is not implemented.
- There is no frontend screen for managing custom prompt templates; use the backend `/api/v1/prompts` endpoints through `/docs`.
- LangGraph and LangChain Runnables are not used; provider integrations use the official provider SDKs.
- Document processing, extraction, and embedding do not each have separate log files.
- Tests do not cover OCR, legacy `.doc` parsing, real retrieval quality, or every CRUD endpoint.
- Password reset still needs an email delivery service.
- Docker has not yet been built or run, and the full Compose deployment remains unverified.
- PostgreSQL, live model providers, OCR, and the browser workflow have not yet been integration-tested.

### 7. Recommended First End-to-End Validation

After starting the services, validate the core user journey in this order:

1. Register a user account and sign in.
2. Upload a small PDF document.
3. Wait until the document status changes to `indexed`.
4. Open chat and ask a question whose answer is present in the uploaded PDF.
5. Check that the response streams and includes source citations.

If a step fails, inspect the API and worker logs:

```powershell
docker compose logs api worker
```

Review the output before sharing it. Remove API keys, tokens, passwords, personal information, and other sensitive values from logs.


# Phase 10 – Retrieval and Answer Evaluation

Phase 10 adds a repeatable evaluation workflow that measures retriever quality separately from generated-answer quality. This separation helps identify whether a poor response is caused by retrieval, grounding, answer generation, citation handling, or failure to recognize an unanswerable question.

### 1. Evaluation Coverage

| Area | Metrics / checks | Evaluation method |
|---|---|---|
| Retriever quality | Hit rate, precision@K, recall@K, MRR, nDCG, context precision | Calculated and compared across hybrid, dense, and BM25 retrieval |
| Grounded answers | Faithfulness: whether claims are supported by retrieved text | LLM judge |
| Accuracy | Correctness against a reference answer and answer relevance | LLM judge |
| Citations | Whether cited file and page references were actually retrieved | Calculated |
| Unanswerable questions | Whether the system reports missing information rather than inventing an answer | LLM judge |

### 2. Prepare the Evaluation Dataset

The dataset is stored in `eval/dataset.jsonl`. Replace the sample records with questions based on your own uploaded documents. Each line is a separate JSON object. The `evidence` value should contain a short exact phrase copied from the source document. Use an empty array when the documents do not contain the answer.

Example answerable question:

```json
{"question": "What is the notice period?", "evidence": ["notice period of 60 days"], "reference": "60 days"}
```

For an unanswerable question, use `"evidence": []` and provide a suitable reference indicating that the information is unavailable, following the dataset format expected by the evaluator.

Start with approximately 20–30 representative questions. The two sample records are only examples and are not enough to draw meaningful conclusions about retrieval or answer quality.

### 3. Run Evaluation

Run these commands from the project root in the Python environment where the application dependencies are installed:

Run the full evaluation, including LLM-judged answer checks:

```powershell
python -m scripts.evaluate --email you@example.com
```

Run retrieval-only evaluation without LLM judge calls:

```powershell
python -m scripts.evaluate --email you@example.com --retrieval-only
```

Set minimum score thresholds so the command fails when the configured limits are not met:

```powershell
python -m scripts.evaluate --email you@example.com --min-recall 0.8 --min-faithfulness 0.9
```

Each evaluation run saves a report under `eval/reports/`.

If the application is running through Docker, run the evaluator inside the `api` container and make sure the evaluation dataset is available inside that container before starting the command.

### 4. Interpreting Results

- Low recall suggests a retrieval or chunking problem: inspect document extraction, chunk boundaries, embeddings, and retrieval configuration.
- Good recall with low faithfulness suggests that relevant context is being retrieved, but the answer-generation prompt or model may not be grounding its response correctly.
- LLM-judged scores can vary between runs. Inspect a sample of questions and answers manually rather than relying only on aggregate scores.
- A blank score means the evaluator could not read the judge's response; investigate the corresponding report entry rather than treating it as a zero-quality answer.
- Compare hybrid, dense, and BM25 results to understand which retrieval strategy performs better on the evaluation set.

### 5. Phase 10 Testing and Validation

The Phase 10 automated test run completed with 30 passing tests. The LLM judge was simulated during testing. The evaluation workflow has not yet been run with a real model provider or against the user's own documents, so these tests verify the evaluation implementation rather than real-world RAG quality.

| Validation | Result |
|---|---|
| Phase 10 automated tests | 30 passed |
| LLM judge in automated tests | Simulated |
| Evaluation against real uploaded documents | Not run / unverified |
| Evaluation with a live LLM judge | Not run / unverified |
| Representative 20–30 question dataset | User dataset still needs to be prepared |


# Phase 0 – Integration Readiness and Baseline Validation

This validation stage checks that the implemented application modules work together before starting the next development phase. It establishes a reliable baseline for database compatibility, automated tests, observability, retrieval quality, answer quality, and safety behaviour.

### 1. Database and Preflight Validation

Apply pending database schema changes, then run the application preflight checks. The preflight validation makes a small number of OpenAI API calls and checks the configured integrations.

```powershell
alembic upgrade head
python -m scripts.preflight
```

Resolve every `FAIL` before continuing. A `WARN` indicates that an optional capability may not work; review it and decide whether that capability is required for the current environment.

### 2. Automated Test Suite

Run the complete automated test suite:

```powershell
python -m pytest -q
```

This validates the implemented application modules covered by the tests. It does not verify environment-specific configuration or establish that live LangSmith tracing is working.

### 3. Live Observability Validation

With the application running and LangSmith tracing configured:

1. Upload a small PDF through the application.
2. Submit a question whose answer is present in that document.
3. Confirm that the corresponding trace appears in the configured LangSmith project.

This is a live integration check. Local automated tracing tests alone do not confirm that events reach LangSmith.

### 4. Retrieval, Answer-Quality, and Safety Baselines

Add approximately 20–30 representative questions based on the documents used for validation. Include answerable questions and questions whose answers are absent from the source material. Then run the evaluation workflows:

```powershell
python -m scripts.evaluate --email you@example.com
python -m scripts.safety_eval --live
```

Record the retrieval and answer-quality scores, along with the safety evaluation summary. These results establish the baseline for later comparisons; they are not evidence of an improvement until subsequent runs are compared against them using the same dataset and configuration.

### 5. Citation-Format Consistency

Check that citation validation and prompt construction use the same source-ID convention. The current prompting approach uses identifiers such as `[S1]`; any remaining expectation of the older file-and-page citation format should be aligned before treating citation tests as reliable. A mismatch may indicate that different generations of the citation and prompting modules are being used together.

### 6. Completion Criteria

Phase 0 is ready to close when:

- Database migrations apply successfully.
- Preflight validation reports no failures.
- The automated test suite passes.
- Document upload and question answering work in a live application run.
- A live trace is visible in LangSmith.
- Retrieval, answer-quality, and safety baseline results have been recorded.

The preflight and evaluation workflows still need to be run against the actual configured services. Script-level checks using dummy models do not establish live provider, database, or observability integration.

**Next Step:** Once these checks are complete, proceed to **Phase 1 – Organisations and Permissions**.

---

# Phase 2 – Identity and Login (Follow-on Security Upgrade)

This follow-on upgrade builds on the organisation and permissions work from Phase 1. It adds browser-oriented cookie authentication, authenticator-based multi-factor authentication (MFA), and OpenID Connect (OIDC) single sign-on (SSO). This is a separate follow-on phase label; it does not replace the original core Phase 2, which covers document upload and extraction.

**Prerequisite:** Apply and validate Phase 1 – Organisations and Permissions before installing this upgrade.

### 1. Included Capabilities

- Cookie-based sign-in and sign-out for browser sessions.
- HttpOnly authentication cookies and CSRF validation.
- Authenticator-app MFA setup and code verification from account settings.
- OIDC SSO integration for Microsoft Entra ID, Google, or Okta.
- Continued token-based login responses for scripts and other API clients.

### 2. Apply the Upgrade

Extract the supplied identity and login upgrade into the project after Phase 1 has been applied. Run the integration script, install the updated dependencies, apply the database migration, and restart the backend:

```powershell
python -m scripts.add_identity_login
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

Restart the Next.js frontend as well, then sign in again so the browser uses the updated authentication flow. Keep the following setting while testing over plain local HTTP:

```env
ENVIRONMENT=development
```

Do not use the development cookie configuration as a production deployment setting. Production must use HTTPS and an appropriately hardened cookie and origin configuration.

### 3. Configure MFA

1. Sign in and open **Settings**.
2. Select **Set up** in the MFA section.
3. Add the displayed setup key to an authenticator application.
4. Enter the current code from the authenticator app to complete setup.

MFA secrets are not encrypted at rest in this phase. Recovery codes are not implemented. If a user loses access to their authenticator device, the documented recovery procedure is to remove that user's MFA record from the database so MFA can be configured again. This is an administrative recovery operation and should be handled carefully; it is not a self-service recovery flow.

### 4. Configure OIDC Single Sign-On

Register an application with the chosen identity provider and configure this redirect URI:

```text
http://localhost:3000/api/v1/auth/sso/callback
```

Set the provider details in the backend environment:

```env
OIDC_ISSUER=your-provider-issuer-url
OIDC_CLIENT_ID=your-client-id
OIDC_CLIENT_SECRET=your-client-secret
OIDC_ALLOWED_DOMAINS=yourcompany.com
```

If the provider does not supply a verified-email claim, sign-in may be rejected because the application cannot confirm the email address. Only when the provider is restricted to your own organisation, and that restriction is enforced by the provider, may you consider:

```env
OIDC_TRUST_EMAIL=true
```

Do not enable this setting for a general-purpose or multi-tenant identity provider. Trusting an unverified email claim without a strict organisation boundary can allow an unintended account to be associated with an application identity.

SSO sign-ins bypass the application's MFA flow in this phase. Enforce MFA through the identity provider's Conditional Access or equivalent authentication policy. The application still returns tokens for scripts and other API clients; browser cookie authentication does not remove that API-client flow.

### 5. Validation Results and Remaining Checks

The supplied implementation reports the following test results:

| Check | Reported result |
|---|---|
| Backend tests on SQLite and PostgreSQL | 52 passed |
| Frontend production build | Compiled successfully |
| SSO test coverage | Simulated provider flow |
| Real identity-provider sign-in | Not tested |
| Browser-based login and MFA flow | Not tested end to end |

The reported test results validate the tested implementation paths; they do not establish successful authentication against a live Microsoft Entra ID, Google, or Okta tenant. Complete a real provider registration and browser-based sign-in test before treating SSO as production-validated.

### 6. Phase 2 Limitations

- MFA secrets are stored unencrypted until the data-protection work in Phase 3.
- MFA recovery codes are not available. Lost-device recovery requires an administrator to remove the affected user's MFA database record.
- SSO sign-ins do not invoke the application's MFA flow; MFA must be enforced by the identity provider.
- The login API continues to issue tokens for scripts and other API clients.
- No real identity provider or browser-based login flow has been tested; SSO was simulated in the reported test run.

**Next Step:** Proceed to **Phase 3 – Data Protection**, covering encryption, secrets management, document retention, and tamper-proof audit logs. Prioritize encryption of stored MFA secrets and secure handling of application secrets.

---

# Running Tests

Run the automated test suite:

```powershell
pytest -v
```

### Current Phase-Level Test Results

| Phase | Tests Passed |
|---|---:|
| Phase 2 – Document Upload and Extraction | 4 |
| Phase 3 – Preprocessing and Vector Indexing | 12 |
| Phase 4 – Retrieval and Reranking Pipeline | 14 |
| Phase 5 – Conversation Memory and Prompts | 16 |
| Phase 6 – Security, PII Masking and Rate Limiting | 19 |
| Phase 7 – LLM Integration and Streaming Responses | 20 |
| Phase 8 – Frontend | Production build and type check passed (not a test-count metric) |
| Phase 9 – Backend and operational additions | 29 (separate Phase 9 run) |
| Phase 10 – Retrieval and answer evaluation | 30 (separate Phase 10 run; simulated LLM judge) |
| Roadmap Phase 4 – Document processing | 44 (simulated OpenAI calls and scanner) |
| Chat retrieval and interface updates | 46 (SQLite; frontend build compiled) |
| Safety and answer-reference updates | 10 of 14 safety cases (71%; offline, model check and moderation disabled) |
| LangSmith observability and tracing | 49 (local trace capture; email masking verified; no live LangSmith or OpenAI connection) |
| Retrieval upgrade 1 – Multilingual embeddings | 32 (dummy embedder) |
| Retrieval upgrade 2 – Multilingual reranker and relevance cut-off | 33 (fake reranker) |
| Prompting upgrade – Roadmap Phase 2 (items 8–12) | 37 (SQLite and PostgreSQL; fake model) |
| Generation upgrade – Roadmap Phase 3 (items 13–19) | 40 (SQLite; fake model) |
| Identity and login upgrade – follow-on Phase 2 | 52 (SQLite and PostgreSQL; SSO simulated; frontend build compiled) |
| **Total reported phase-level tests (Phases 2–7)** | **85** |

Note: These are reported phase-level and upgrade-specific test counts. They should not be interpreted as unique tests in a single full-suite run unless verified; separate runs may overlap earlier coverage. Phase 8 build and type-check results are reported separately. Phase 10 used a simulated LLM judge. Retrieval upgrade 1 used a dummy embedder and upgrade 2 used a fake reranker; neither confirms real-model retrieval quality. The prompting upgrade's 37 tests ran on SQLite and PostgreSQL with a fake model; they do not establish improved answer quality from a live provider. The generation upgrade's 40 tests ran on SQLite with a fake model; PostgreSQL, frontend rebuild, live provider routing, and fallback execution were not tested. The identity and login upgrade reported 52 tests passing on SQLite and PostgreSQL and a successful frontend build; its SSO flow was simulated, with no real identity-provider or browser login test.

### Testing Environment

- SQLite for database testing.
- Local ChromaDB for vector storage.
- Offline dummy embedding provider for Phase 3 and Phase 4 tests.
- Retrieval upgrade 1 tests used a dummy embedder; the real `BAAI/bge-m3` model has not been run.
- Retrieval upgrade 2 tests used a fake reranker; the real `BAAI/bge-reranker-v2-m3` model has not been run.
- Reranking was disabled during the original Phase 4 tests.
- SQLite for Phase 5 conversation and prompt management tests.
- Phase 6 security and PII masking tests.
- Phase 7 chat and streaming tests using a fake offline model.
- Phase 8 frontend production build and type check.
- Phase 9 backend test run (29 passed) and Docker Compose configuration parsing.
- Phase 10 evaluation tests (30 passed) with a simulated LLM judge; no real-document or live-judge evaluation has been run.
- Roadmap Phase 4 document-processing tests (44 passed); OpenAI calls and ClamAV were simulated, and no real OpenAI, OCR, vision, or ClamAV run was performed.
- Chat/retrieval fix tests (46 passed) on SQLite; frontend build compiled successfully. The chat layout was not inspected in a browser, and the exact reported no-result error was not reproduced.
- LangSmith tracing tests (49 passed): outgoing trace capture and email masking were tested locally; no live LangSmith connection or OpenAI call was made. Moderation checks and the safety evaluation script are not connected to tracing.
- Safety evaluation: 10 of 14 cases passed (71%) with model-based prompt-injection screening and answer moderation disabled. The model-based check has not been tested with a live model; Presidio name masking and live poisoned-document evaluation still require validation.
- Prompting roadmap Phase 2 tests (37 passed) on SQLite and PostgreSQL with a fake model; frontend rebuild and live-model quality checks remain pending.
- Generation roadmap Phase 3 tests (40 passed) on SQLite with a fake model; PostgreSQL was not rerun, the frontend was not rebuilt, and no real provider or fallback provider was called.
- Identity and login upgrade tests (52 passed) on SQLite and PostgreSQL; the frontend build compiled. SSO was simulated, and no real identity provider or browser-based login was tested.

Real `BAAI/bge-m3` embeddings, real `BAAI/bge-reranker-v2-m3` reranking, optional Presidio integration, live LLM provider integration, generation model routing and fallback execution, Docker image/container execution, OCR, browser-based end-to-end flows, the prompting and generation upgrades' frontend rebuild, and Phase 10 evaluation against real documents with a live LLM judge still require validation.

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
- Conversation management.
- Automated testing.
- Maintainable code.
- Scalable document processing.
- Retrieval quality and evaluation.
- Secure prompt construction.

The README will be updated as development progresses.

---

## Retrieval Quality Upgrade Roadmap

The follow-on retrieval roadmap contains 42 upgrade items. Work is being delivered incrementally so each change can be tested and measured independently.

| Upgrade | Items | Status |
|---|---:|---|
| 1 – Multilingual long-context embeddings and separate query/document encoding | 1 and 2 | Implemented; real-model validation pending |
| 2 – Multilingual reranker and relevance cut-off | 4 | Implemented; real-model validation pending |
| Phase 2 – Prompting improvements | 8–12 | Implemented; live-model quality validation pending |
| Phase 3 – Generation improvements | 13–19 | Implemented; real-provider and end-to-end validation pending |
| Remaining roadmap | 27 items | Not yet implemented |

**Upgrade 1 configuration** (default model):

```env
EMBEDDING_MODEL=BAAI/bge-m3
```

If an existing `.env` sets `EMBEDDING_MODEL`, update or remove that override. Re-index existing documents after changing the embedding model:

```powershell
python -m scripts.reindex
```

**Upgrade 2 configuration:**

```env
RERANKER_MODEL=BAAI/bge-reranker-v2-m3
RERANK_MIN_SCORE=0.02
```

The reranker cut-off is an initial tuning value. Lower it if recall falls; raise it if low-relevance passages are still retained. Set it to `0` to disable cut-off filtering. No re-indexing is required for the reranker change. The first use may download a large model; CPU inference can increase latency.

**Measure the changes:** run retrieval-only evaluation before and after each upgrade and compare `recall`, `mrr`, and `ndcg`. Use a representative dataset of roughly 20–30 questions; do not draw conclusions from the two sample rows.

```powershell
python -m scripts.evaluate --email you@example.com --retrieval-only
```

Upgrade 1 reported 32 passing tests with a dummy embedder. Upgrade 2 reported 33 passing tests with a fake reranker. The prompting package reported 37 passing tests on SQLite and PostgreSQL using a fake model. The generation package reported 40 passing tests on SQLite using a fake model; PostgreSQL was not rerun and no live provider or fallback was called. The real embedding and reranker models have not yet been tested, and prompting/generation quality has not been measured with a live model; no quality improvement is claimed.

---

**Current Phase:** Core Phases 1–10 and the documented follow-on improvements are implemented to the extent described above. The follow-on Phase 2 identity and login upgrade adds cookie-based browser authentication, CSRF checks, authenticator-based MFA, and OIDC SSO; it reports 52 passing tests on SQLite and PostgreSQL and a successful frontend build, while real-provider and browser-based authentication remain unverified. Phase 3 data protection is next. Phase 0 integration readiness and baseline validation are documented, but remain pending execution against the configured services. Chat retrieval and interface updates add more useful no-result handling and a bottom-pinned chat input; the reported run passed 46 tests on SQLite and the frontend build compiled. Safety and answer-reference updates remove file-reference text from answers and add optional model-based question screening and answer moderation. The offline safety evaluation passed 10 of 14 cases (71%) with those optional checks disabled. LangSmith observability and tracing have been added for chat, retrieval, model, embedding, routing, and document-processing workflows, with sensitive-pattern masking before trace submission. The tracing test run reported 49 passing tests, but live LangSmith connectivity and live OpenAI tracing remain unverified. Moderation checks and the safety evaluation script are not traced. Further Phase 6 work is on hold.

**Next Step:** Configure `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY`, and `LANGSMITH_PROJECT=rag-app` in `.env`, restart the backend and frontend, submit a chat question, and confirm that traces appear in the LangSmith project. Use `LANGSMITH_HIDE_CONTENT=true` when trace content must not include text. Also validate the safety changes by enabling `GUARD_MODEL_ENABLED=true` and `MODERATION_ENABLED=true` as required, then run `python -m scripts.safety_eval` and `python -m scripts.safety_eval --live` with the application's `.env`. Confirm Presidio name masking with `USE_PRESIDIO=true`. Live-model safety behaviour, live LangSmith connectivity, browser layout, document re-indexing, and retrieval quality still require validation; further Phase 6 work is on hold.

**Repository:** https://github.com/avinash00134/rag_application