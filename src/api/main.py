from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes import documents, query

app = FastAPI(
    title = "RAG System API",
    description = "RAG system for personal documents",
    version = "1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(documents.router, prefix="/documents", tags=["documents"])
# app.include_router(query.router, prefix="/query", tags=["query"])

@app.get("/")
async def root():
    return {"message": "RAG System API is running!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "rag-system"}