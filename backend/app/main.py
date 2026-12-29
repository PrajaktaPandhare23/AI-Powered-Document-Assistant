
from fastapi import FastAPI
from app.routes.document_routes import router as document_router

app = FastAPI(
    title="AI-Powered Document Assistant",
    description="An AI application for PDF document question answering using RAG.",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI-Powered Document Assistant!",
        "status": "Backend is running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Register document APIs
app.include_router(document_router)
