# RAG Application

I'm building this project to understand and implement a complete Retrieval-Augmented Generation (RAG) application, from document upload and processing to vector search and LLM-based question answering.

The project is being developed phase by phase. I'm keeping the code modular so that each part can be developed, tested, and improved independently.

**Current progress: Phase 1 – Project Setup and Authentication**

## Tech Stack

- **Language:** Python 3.11+
- **Backend:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy (Async)
- **Database Migrations:** Alembic
- **Authentication:** JWT and Argon2
- **Validation:** Pydantic
- **Vector Database:** ChromaDB
- **LLM Framework:** LangChain
- **Cache:** Redis
- **Containerization:** Docker and Docker Compose
- **Testing:** Pytest

Some technologies listed above are planned for upcoming phases and are not yet integrated.

## Project Structure

The application follows a modular structure to keep API routes, business logic, database operations, and configuration separate.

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

I'm implementing the application in separate phases rather than building everything at once.

| Phase | Description | Status |
|---|---|---|
| 1 | Project setup, configuration, database and authentication | Completed |
| 2 | File upload, validation and duplicate detection | Upcoming |
| 3 | Document extraction and OCR | Upcoming |
| 4 | Text cleaning, normalization and chunking | Upcoming |
| 5 | Embedding generation and ChromaDB storage | Upcoming |
| 6 | Semantic search, hybrid retrieval and reranking | Upcoming |
| 7 | LLM integration and RAG pipeline | Upcoming |
| 8 | Chat history and conversational memory | Upcoming |
| 9 | Dockerization and deployment | Upcoming |
| 10 | Evaluation, monitoring and optimization | Upcoming |

## Phase 1 – Project Setup and Authentication

The first phase focuses on getting the backend foundation ready before starting document processing.

### Implemented

- FastAPI project structure.
- Environment-based configuration using Pydantic Settings.
- Async SQLAlchemy database integration.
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

### Tests

The current test suite has three passing tests using SQLite.

- Logout and session handling.
- Refresh-token reuse protection.
- Single-use password reset and account deletion.

PostgreSQL and Docker Compose integration are still pending testing.

## Getting Started

### Requirements

- Python 3.11+
- PostgreSQL
- Docker Desktop (optional, for containerized infrastructure)

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd rag_application
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Update the `.env` file:

```env
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/rag
```

Generate a secure secret key:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

### 5. Start Docker services

```powershell
docker compose up -d
```

### 6. Run database migrations

```powershell
alembic upgrade head
```

### 7. Start the application

```powershell
uvicorn app.main:app --reload
```

The API will be available at:

- API: http://127.0.0.1:8000
- Swagger documentation: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Planned RAG Workflow

The main goal of this project is to build the following document-to-answer pipeline:

```text
Document Upload
      |
      v
File Validation
      |
      v
Duplicate Detection
      |
      v
Document Extraction / OCR
      |
      v
Text Cleaning
      |
      v
Chunking and Splitting
      |
      v
Embedding Generation
      |
      v
ChromaDB Storage
      |
      v
User Query
      |
      v
Query Processing
      |
      v
Hybrid Retrieval
      |
      v
Reranking
      |
      v
Context Preparation
      |
      v
LLM
      |
      v
Answer with Sources
```

## Things Still to Implement

There are a few things I haven't covered yet:

- Email delivery for password reset.
- Login rate limiting.
- Additional PII redaction.
- Prometheus metrics.
- PostgreSQL integration testing.
- Docker Compose integration testing.

Password reset currently returns the reset token in the API response in development mode. This must not be exposed publicly.

## Running Tests

```powershell
pytest -v
```

## Project Status

This is an ongoing project. I'm using it to build and test the complete RAG workflow, including the parts that are often treated separately, such as document extraction, chunking strategies, retrieval quality, and answer evaluation.

I'll update this README as each phase is completed.