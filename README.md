# AI-Powered Document Assistant

An AI-powered document assistant that allows users to upload PDF documents and ask questions about their content. The application uses **Retrieval-Augmented Generation (RAG)** to retrieve relevant information from uploaded documents and generate context-aware answers.

## Project Overview

The AI-Powered Document Assistant aims to make document understanding easier by allowing users to interact with PDF documents through natural language questions.

Instead of manually searching through lengthy documents, users will be able to upload a PDF and ask questions to obtain relevant answers with source references.

## Objectives

- Simplify information retrieval from PDF documents.
- Extract and process text from uploaded PDF files.
- Divide extracted content into smaller chunks.
- Generate embeddings for semantic understanding.
- Store and retrieve document embeddings using a vector database.
- Generate contextual answers using a Large Language Model (LLM).
- Provide relevant document page references with answers.

## Technology Stack

### Backend
- Python 3.12
- FastAPI
- Uvicorn
- PyMuPDF

### AI and RAG
- Google Gemini API
- Embeddings
- Retrieval-Augmented Generation (RAG)

### Vector Database
- ChromaDB

### Frontend
- React.js
- JavaScript
- HTML5
- CSS3

### Development Tools
- Visual Studio Code
- Git
- GitHub
- Swagger UI

## Current Features

- PDF document upload through REST API.
- PDF file validation.
- File size validation (maximum 10 MB).
- Text extraction using PyMuPDF.
- Page-wise text extraction with page numbers.
- Text chunking with configurable chunk size and overlap.
- REST API documentation using Swagger UI.

## Planned Features

- Generate text embeddings using Gemini.
- Store document chunks and embeddings in ChromaDB.
- Perform semantic similarity search.
- Retrieve relevant document chunks.
- Generate answers using Gemini.
- Display source page references.
- Develop an interactive React frontend.
- Provide a user-friendly document question-answering interface.

## Project Architecture

```text
AI-Document-Assistant/
│
├── backend/
│   ├── app/
│   │   ├── config/
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   └── document_routes.py
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── pdf_service.py
│   │   │   └── chunking_service.py
│   │   │
│   │   ├── __init__.py
│   │   └── main.py
│   │
│   ├── chroma_db/
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/PrajaktaPandhare23/AI-Powered-Document-Assistant.git
```

### 2. Navigate to the Backend

```bash
cd AI-Powered-Document-Assistant/backend
```

### 3. Create a Virtual Environment

```bash
py -3.12 -m venv .venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Backend Server

```bash
uvicorn app.main:app --reload
```

The backend server will run at:

```text
http://127.0.0.1:8000
```

### 7. Access API Documentation

Open the following URL in your browser:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check backend welcome message |
| GET | `/health` | Check backend health |
| POST | `/api/documents/upload` | Upload and process a PDF |

## How RAG Will Work

The planned document question-answering workflow:

1. **Document Upload:** User uploads a PDF document.
2. **Text Extraction:** Extract text from each PDF page.
3. **Text Chunking:** Divide extracted text into smaller chunks.
4. **Embedding Generation:** Convert text chunks into numerical vector representations.
5. **Vector Storage:** Store embeddings and metadata in ChromaDB.
6. **Semantic Search:** Retrieve relevant chunks based on the user's question.
7. **Answer Generation:** Send retrieved context to Gemini to generate an answer.
8. **Source References:** Display relevant document page numbers with the answer.

## Security Considerations

- API keys and sensitive configuration are stored in environment variables.
- The `.env` file is excluded from Git tracking.
- Virtual environments and local database files are excluded from version control.
- PDF file type and file size are validated before processing.

## Project Status

**Currently in development.**

The backend PDF upload, text extraction, and chunking functionality have been implemented and tested. Gemini integration, vector storage, semantic retrieval, and the React frontend are planned next.

## Author

**Prajakta Pandhare**

GitHub: [PrajaktaPandhare23](https://github.com/PrajaktaPandhare23)