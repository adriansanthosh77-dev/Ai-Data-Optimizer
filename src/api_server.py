"""
REST API for AI Data Optimizer
FastAPI-based server for document processing
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
import uvicorn

from document_processor import DocumentProcessor


# API Models
class ProcessRequest(BaseModel):
    """Request model for document processing"""
    text: str = Field(..., description="Raw document text to process")
    min_chunk_words: Optional[int] = Field(100, description="Minimum chunk size")
    max_chunk_words: Optional[int] = Field(300, description="Maximum chunk size")
    target_chunk_words: Optional[int] = Field(200, description="Target chunk size")


class ChunkScores(BaseModel):
    coherence: float
    boundary_quality: float
    retrieval_usefulness: float
    context_completeness: float


class ChunkResponse(BaseModel):
    chunk_id: str
    text: str
    summary: str
    topic: str
    entities: List[str]
    scores: ChunkScores
    issues: List[str]
    improvements: List[str]


class DocumentAnalysisResponse(BaseModel):
    overall_quality: float
    structure_problems: List[str]
    retrieval_risks: List[str]
    optimization_opportunities: List[str]


class ProcessResponse(BaseModel):
    """Response model for processed document"""
    chunks: List[ChunkResponse]
    document_analysis: DocumentAnalysisResponse


# Initialize FastAPI app
app = FastAPI(
    title="AI Data Optimization Engine",
    description="Transform raw documents into structured, evaluation-ready data for AI systems",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "name": "AI Data Optimization Engine",
        "version": "1.0.0",
        "endpoints": {
            "process": "/api/v1/process",
            "process_file": "/api/v1/process/file",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post("/api/v1/process", response_model=ProcessResponse)
async def process_document(request: ProcessRequest):
    """
    Process a document and return structured chunks with quality scores
    
    Args:
        request: ProcessRequest with text and optional parameters
        
    Returns:
        ProcessResponse with chunks and document analysis
    """
    try:
        processor = DocumentProcessor(
            min_chunk_words=request.min_chunk_words,
            max_chunk_words=request.max_chunk_words,
            target_chunk_words=request.target_chunk_words
        )
        
        result = processor.process_document(request.text)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


@app.post("/api/v1/process/file")
async def process_file(
    file: UploadFile = File(...),
    min_chunk_words: Optional[int] = 100,
    max_chunk_words: Optional[int] = 300,
    target_chunk_words: Optional[int] = 200
):
    """
    Process an uploaded document file
    
    Args:
        file: Uploaded text file (.txt, .md)
        min_chunk_words: Minimum chunk size
        max_chunk_words: Maximum chunk size
        target_chunk_words: Target chunk size
        
    Returns:
        ProcessResponse with chunks and document analysis
    """
    # Validate file type
    if not file.filename.endswith(('.txt', '.md')):
        raise HTTPException(
            status_code=400, 
            detail="Only .txt and .md files are supported"
        )
    
    try:
        # Read file content
        content = await file.read()
        text = content.decode('utf-8')
        
        # Process document
        processor = DocumentProcessor(
            min_chunk_words=min_chunk_words,
            max_chunk_words=max_chunk_words,
            target_chunk_words=target_chunk_words
        )
        
        result = processor.process_document(text)
        return result
        
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be UTF-8 encoded text")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


@app.get("/api/v1/config")
async def get_config():
    """Get default configuration parameters"""
    return {
        "default_min_chunk_words": 100,
        "default_max_chunk_words": 300,
        "default_target_chunk_words": 200,
        "supported_file_types": [".txt", ".md"]
    }


def start_server(host: str = "0.0.0.0", port: int = 8000, reload: bool = False):
    """Start the API server"""
    uvicorn.run("api_server:app", host=host, port=port, reload=reload)


if __name__ == "__main__":
    start_server(reload=True)
