# AI Tutor Chatbot — RAG-Based Academic Learning Assistant

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-green)
![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-purple)
![Groq](https://img.shields.io/badge/LLM-Groq%20Llama%203.3-orange)

An intelligent, production-grade virtual tutor built for MCA/Computer Science academic projects. The system allows students to upload their semester study materials (PDF, DOCX, TXT), process & index them into a local vector database using **Retrieval-Augmented Generation (RAG)**, and receive accurate, grounded explanations, interactive quizzes, summaries, and assignment hints with exact page citations.

---

## 📌 Overview

Traditional LLMs often hallucinate or provide overly generic answers when asked about specific course syllabi, university lecture notes, or textbook chapters. **AI Tutor Chatbot** solves this by enforcing a strict RAG pipeline:
1. Student uploads semester notes (PDF, DOCX, TXT).
2. The system cleans, splits, and embeds documents using **SentenceTransformers** into **ChromaDB**.
3. When a question is asked, the system retrieves only the top relevant context chunks.
4. **Groq API** (`llama-3.3-70b-versatile`) synthesizes a grounded answer, citing document filenames and page numbers, while refusing to invent information if materials are missing.

---

## ✨ Key Features

- **Document Management**: Upload, inspect, reprocess, and delete PDF, DOCX, and TXT files.
- **RAG Question Answering**: Grounded explanations with adjustable depth (Beginner, Intermediate, Advanced, Exam-focused) and page citations.
- **AI Quiz Generator**: Generates custom MCQs, True/False, or Short Answer quizzes directly from uploaded notes with automatic grading and explanation breakdowns.
- **Notes Summarizer Studio**: Executive summaries, definitions, and exam revision highlights with configurable lengths (Short, Medium, Detailed).
- **Socratic Assignment Helper**: Step-by-step problem-solving hints without giving direct copy-paste homework answers.
- **Conversational Memory**: Maintains session context for follow-up questions (e.g. *"Why is it needed?"*).
- **Interactive Student Dashboard**: Modern glassmorphism UI with dark/light mode toggle, live upload progress, and responsive design.

---

## 🏗️ Architecture

```
User / Student
     │
     ▼
Frontend Web Dashboard (Glassmorphism HTML/JS/CSS)
     │
     ▼ REST API
FastAPI Backend (/api)
 ├── Routes: /documents, /tutor, /quiz, /chat, /health
 ├── Service Layer: DocumentService, TutorService, QuizService, SummaryService
 ├── Ingestion Engine: PDF/DOCX/TXT Loaders → TextCleaner → RecursiveTextChunker
 ├── RAG Pipeline: SentenceTransformers → ChromaDB Vector Store → AcademicRetriever
 └── LLM Client: Groq API Client (Rate limits, retries, offline fallback)
     │
     ├── SQLite Database (Metadata, Chat Sessions, Quiz Attempts)
     ├── ChromaDB Local Vector Store (384-d Embeddings)
     └── Groq Cloud LLM (Llama 3.3 70B Versatile)
```

---

## 🛠️ Technology Stack

- **Backend**: Python 3.11+, FastAPI, Uvicorn, Pydantic v2, Pydantic-Settings
- **Vector Database**: ChromaDB (Local persistent vector database)
- **Embeddings**: SentenceTransformers (`all-MiniLM-L6-v2`)
- **LLM Provider**: Groq API (`llama-3.3-70b-versatile` / `mixtral-8x7b-32768`)
- **Relational DB**: SQLite with SQLAlchemy ORM
- **Document Extractors**: `pypdf`, `python-docx`
- **Frontend**: Vanilla HTML5, CSS3 Glassmorphism System, JavaScript (ES6+), FontAwesome, Marked.js
- **Testing**: `pytest`, `httpx`

---

## 📂 Project Structure

```
mini project/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI entrypoint & middleware
│   │   ├── api/routes/                # API Route Handlers
│   │   │   ├── documents.py
│   │   │   ├── tutor.py
│   │   │   ├── quiz.py
│   │   │   ├── chat.py
│   │   │   └── health.py
│   │   ├── core/                      # Configuration, Logging, Exceptions
│   │   │   ├── config.py
│   │   │   ├── logging.py
│   │   │   └── exceptions.py
│   │   ├── database/                  # SQLAlchemy ORM Models & DB Session
│   │   │   ├── database.py
│   │   │   └── models.py
│   │   ├── ingestion/                 # Document Ingestion Engine
│   │   │   ├── cleaner.py
│   │   │   ├── chunker.py
│   │   │   └── loaders/
│   │   │       ├── base_loader.py
│   │   │       ├── pdf_loader.py
│   │   │       ├── docx_loader.py
│   │   │       └── txt_loader.py
│   │   ├── rag/                       # Vector Store & Retriever
│   │   │   ├── embeddings.py
│   │   │   ├── vector_store.py
│   │   │   ├── retriever.py
│   │   │   └── pipeline.py
│   │   ├── llm/                       # Groq SDK Client Wrapper
│   │   │   └── groq_client.py
│   │   ├── prompts/                   # Structured Prompt Engineering
│   │   │   ├── tutor_prompt.py
│   │   │   ├── quiz_prompt.py
│   │   │   ├── summary_prompt.py
│   │   │   └── assignment_prompt.py
│   │   ├── schemas/                   # Pydantic Request/Response Models
│   │   │   ├── document.py
│   │   │   ├── tutor.py
│   │   │   ├── quiz.py
│   │   │   └── chat.py
│   │   └── services/                  # Business Logic Services
│   │       ├── document_service.py
│   │       ├── tutor_service.py
│   │       ├── quiz_service.py
│   │       ├── summary_service.py
│   │       └── chat_service.py
│   └── tests/                         # Pytest Automated Test Suite
│       ├── test_loaders.py
│       ├── test_cleaner_chunker.py
│       ├── test_rag.py
│       └── test_api.py
├── frontend/                          # Student Dashboard Web App
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── data/                              # Local SQLite DB & Sample Materials
│   └── sample_documents/
│       ├── DBMS_Notes.txt
│       ├── Operating_Systems_Notes.txt
│       └── Computer_Networks_Notes.txt
├── .env.example                       # Environment template
├── requirements.txt                   # Dependency manifest
└── README.md                          # Project documentation
```

---

## ⚡ Quick Start & Installation

### 1. Clone & Install Dependencies
```bash
cd "mini project"
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Edit `.env` and set your Groq API Key:
```env
GROQ_API_KEY=gsk_your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
TEMPERATURE=0.2
DATABASE_URL=sqlite:///./data/aitutor.db
CHROMA_PERSIST_DIRECTORY=./data/chroma_db
```

### 3. Run FastAPI Backend & Serve UI
```bash
uvicorn backend.app.main:app --reload --port 8000
```

Open your browser and navigate to:
- **Web Dashboard**: `http://localhost:8000`
- **Swagger Interactive API Docs**: `http://localhost:8000/docs`
- **ReDoc API Documentation**: `http://localhost:8000/redoc`

---

## 🧪 Running Automated Tests

Run the complete pytest test suite covering document loaders, text cleaner, chunker, vector store, RAG pipeline, and REST API endpoints:
```bash
pytest backend/tests/ -v
```

---

## 📜 Academic Review & Acceptance Criteria

- [x] Grounded RAG architecture preventing hallucinations.
- [x] Page-level source attribution tags.
- [x] Multi-format ingestion support (PDF, DOCX, TXT).
- [x] Custom AI quiz generation with Pydantic JSON validation.
- [x] Socratic assignment guidance without full direct copy-paste answer dumping.
- [x] Full automated test suite passing.
- [x] Clean modular architecture suitable for MCA final-year presentation.

---

## 📄 License
This project is open-source under the MIT License.
