"""
AI Data Observability and Optimization Engine
"""

__version__ = "1.0.0"
__author__ = "AI Data Optimization Team"
__description__ = "Transform raw documents into high-quality, structured data for AI systems"

from .document_processor import (
    DocumentProcessor,
    Chunk,
    ChunkScore,
    DocumentAnalysis,
    process_document_to_json
)

__all__ = [
    'DocumentProcessor',
    'Chunk',
    'ChunkScore',
    'DocumentAnalysis',
    'process_document_to_json',
]
