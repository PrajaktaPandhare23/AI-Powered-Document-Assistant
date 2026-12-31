# AI-Powered Document Assistant

An AI-powered document question-answering system that allows users to upload documents, extract their content, and ask questions using Retrieval-Augmented Generation (RAG).

The application processes PDF, PowerPoint, Excel, and Word documents, extracts text, tables, and images, and uses semantic search to retrieve relevant information before generating answers with Google Gemini.

## Features

- **Multi-format document support:** PDF, PPTX, XLSX, and DOCX.
- **Text extraction:** Extracts content from supported document formats.
- **OCR integration:** Extracts text from images using Tesseract OCR.
- **Table extraction:** Supports native tables and image-based PDF tables.
- **Document chunking:** Paragraph-aware chunking with configurable overlap.
- **AI embeddings:** Generates document and query embeddings using Google Gemini.
- **Vector database:** Stores document embeddings in persistent ChromaDB.
- **Semantic search:** Retrieves relevant document sections based on user questions.
- **AI-powered answers:** Uses Gemini to generate answers grounded in retrieved document content.
- **Source references:** Returns the source document and page number.
- **Input validation:** Handles unsupported, empty, oversized, and corrupted documents.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python 3.12, FastAPI |
| API Server | Uvicorn |
| PDF Processing | PyMuPDF |
| PowerPoint | python-pptx |
| Excel | openpyxl |
| Word | python-docx |
| Image Processing | Pillow |
| OCR | Tesseract, pytesseract |
| Embeddings | Google Gemini |
| Generative AI | Google Gemini |
| Vector Database | ChromaDB |
| Configuration | python-dotenv |

## Project Structure

```text
AI-Document-Assistant/
│
├── .gitignore
├── README.md
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config/
│   │   ├── routes/
│   │   │   └── document_routes.py
│   │   └── services/
│   │       ├── answer_service.py
│   │       ├── chunking_service.py
│   │       ├── document_extraction_service.py
│   │       ├── document_image_service.py
│   │       ├── document_table_service.py
│   │       ├── embedding_service.py
│   │       ├── image_service.py
│   │       ├── pdf_service.py
│   │       └── vector_db_service.py
│   │
│   ├── requirements.txt
│   └── test_*.py
│
└── frontend/
```

## How It Works

1. The user uploads a supported document.
2. The backend validates the uploaded file.
3. Text, tables, and embedded images are extracted.
4. OCR extracts text from supported images.
5. Extracted content is divided into smaller overlapping chunks.
6. Gemini generates vector embeddings for the chunks.
7. ChromaDB stores the embeddings and document metadata.
8. The user submits a question.
9. Gemini generates an embedding for the question.
10. ChromaDB retrieves semantically relevant chunks.
11. Gemini generates an answer using the retrieved document context.
12. The API returns the answer and its source references.

## Installation and Setup

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd AI-Document-Assistant
```

### 2. Create a Python virtual environment

```powershell
cd backend

py -3.12 -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Install Tesseract OCR

Install Tesseract OCR for Windows and ensure the executable is accessible.

The current implementation uses:

```text
D:\Tesseract-OCR\tesseract.exe
```

If installed elsewhere, update the Tesseract paths in the OCR-related service files.

### 5. Configure Gemini API key

Create a `.env` file inside the backend directory.

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_GENERATION_MODEL=gemini-3.5-flash-lite
```

Never commit your `.env` file or expose your API key publicly.

### 6. Run the backend

From the backend directory:

```powershell
uvicorn app.main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

### Upload Document

**Endpoint:** `POST /api/documents/upload`

Uploads and processes a document.

Supported formats:

- PDF
- PPTX
- XLSX
- DOCX

Maximum upload size: 10 MB.

### Search Documents

**Endpoint:** `GET /api/documents/search`

Performs semantic search across stored document chunks.

Parameters:

- `query`: Search query.
- `top_k`: Number of results (1–10).
- `filename`: Optional document filter.

### Ask a Question

**Endpoint:** `POST /api/documents/ask`

Generates an answer using retrieved document content.

Example request:

```json
{
  "question": "What is the difference between an algorithm and a program?",
  "top_k": 5,
  "filename": "Chapter 1 Point 1.pdf"
}
```

The response includes:

- Question
- Generated answer
- Source document and page references
- Number of retrieved chunks
- Retrieval and generation processing times

## Testing

The backend has been tested with:

- PDF, PPTX, XLSX, and DOCX extraction.
- OCR-based text extraction.
- Native and image-based table extraction.
- Chunking and overlap validation.
- Embedding generation.
- Persistent vector storage.
- Semantic retrieval.
- RAG answer generation.
- Invalid and corrupted file handling.
- Empty and oversized uploads.
- Repeated document uploads.

## Current Implementation Status

The FastAPI backend supports the core document-processing and RAG workflow.

The frontend directory is reserved for the planned React application.

## Future Enhancements

- React-based document upload and chat interface.
- Advanced chart and graph understanding.
- Improved diagram understanding using vision models.
- More detailed document metadata and source highlighting.
- Enhanced retrieval and answer evaluation.

## License

This project is available for educational and portfolio purposes.