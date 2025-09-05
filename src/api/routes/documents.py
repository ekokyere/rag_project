from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
import os
from datetime import datetime

router = APIRouter()

# Store uploaded documents info (in production, this would be a database)
uploaded_documents = []


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a document for RAG system"""
    
    # Validate file type
    if not file.filename.endswith(('.pdf', '.txt', '.md', '.docx')):
        raise HTTPException(
            status_code=400, 
            detail="Unsupported file type. Use PDF, TXT, MD, or DOCX"
        )
    
    # Create unique filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_filename = f"{timestamp}_{file.filename}"
    
    # Save file to data directory
    file_path = f"data/{safe_filename}"
    
    try:
        # Read file content
        content = await file.read()
        
        # Save to disk
        os.makedirs("data", exist_ok=True)
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Store document info
        doc_info = {
            "id": len(uploaded_documents) + 1,
            "filename": file.filename,
            "safe_filename": safe_filename,
            "file_path": file_path,
            "upload_time": datetime.now().isoformat(),
            "file_size": len(content),
            "status": "uploaded"
        }
        
        uploaded_documents.append(doc_info)
        
        return {
            "message": "Document uploaded successfully",
            "document": doc_info
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.get("/")
async def list_documents():
    """Get list of all uploaded documents"""
    
    if not uploaded_documents:
        return {
            "message": "No documents uploaded yet",
            "documents": [],
            "count": 0
        }
    
    return {
        "message": f"Found {len(uploaded_documents)} documents",
        "documents": uploaded_documents,
        "count": len(uploaded_documents)
    }

@router.delete("/{document_id}")
async def delete_document(document_id: int):
    """Delete a document by ID"""
    
    # Find document in our list
    document = None
    for doc in uploaded_documents:
        if doc["id"] == document_id:
            document = doc
            break
    
    if not document:
        raise HTTPException(
            status_code=404, 
            detail=f"Document with ID {document_id} not found"
        )
    
    try:
        # Delete file from disk
        if os.path.exists(document["file_path"]):
            os.remove(document["file_path"])
        
        # Remove from our catalog
        uploaded_documents.remove(document)
        
        return {
            "message": f"Document '{document['filename']}' deleted successfully",
            "deleted_document": document
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to delete document: {str(e)}"
        )