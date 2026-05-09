# Usage Guide

## Table of Contents
1. [Installation](#installation)
2. [Quick Start](#quick-start)
3. [Python Library Usage](#python-library-usage)
4. [Command-Line Interface](#command-line-interface)
5. [REST API Usage](#rest-api-usage)
6. [Advanced Use Cases](#advanced-use-cases)
7. [Configuration](#configuration)
8. [Troubleshooting](#troubleshooting)

---

## Installation

### Basic Installation

```bash
# Clone repository
git clone <repository-url>
cd ai-data-optimizer

# Install dependencies
pip install -r requirements.txt

# Download NLTK data (happens automatically on first run)
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

### Development Installation

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Or using make
make install-dev
```

### Docker Installation

```bash
# Build image
docker build -t ai-optimizer .

# Or using docker-compose
docker-compose up -d
```

---

## Quick Start

### Process Your First Document

```python
from src.document_processor import process_document_to_json

text = """
Artificial intelligence is transforming industries worldwide.
Machine learning algorithms can now recognize patterns in vast datasets.
These technologies are being applied in healthcare, finance, and transportation.
"""

result = process_document_to_json(text)
print(result)
```

### Using the CLI

```bash
# Process a file
python src/cli.py examples/sample_document.txt --summary

# Save output
python src/cli.py document.txt -o output.json
```

### Start the API Server

```bash
# Start server
python src/api_server.py

# Test it
curl http://localhost:8000/health
```

---

## Python Library Usage

### Basic Processing

```python
from src.document_processor import DocumentProcessor

processor = DocumentProcessor()
result = processor.process_document(your_text)

# Access chunks
for chunk in result['chunks']:
    print(f"Chunk {chunk['chunk_id']}")
    print(f"Topic: {chunk['topic']}")
    print(f"Coherence: {chunk['scores']['coherence']}")
    print(f"Text: {chunk['text'][:100]}...")
    print()

# Access document analysis
analysis = result['document_analysis']
print(f"Overall Quality: {analysis['overall_quality']}")
print(f"Issues: {analysis['structure_problems']}")
```

### Custom Configuration

```python
# Configure chunk sizes
processor = DocumentProcessor(
    min_chunk_words=150,    # Larger minimum
    max_chunk_words=400,    # Larger maximum
    target_chunk_words=250  # Higher target
)

result = processor.process_document(text)
```

### Filtering by Quality

```python
# Get only high-quality chunks
high_quality_chunks = [
    chunk for chunk in result['chunks']
    if chunk['scores']['coherence'] > 0.7 and
       chunk['scores']['retrieval_usefulness'] > 0.6
]

print(f"High quality chunks: {len(high_quality_chunks)}/{len(result['chunks'])}")
```

### Working with Scores

```python
# Calculate average scores
coherence_scores = [c['scores']['coherence'] for c in result['chunks']]
avg_coherence = sum(coherence_scores) / len(coherence_scores)

# Find problematic chunks
low_coherence = [
    c for c in result['chunks'] 
    if c['scores']['coherence'] < 0.5
]

for chunk in low_coherence:
    print(f"{chunk['chunk_id']}: {chunk['issues']}")
```

### Batch Processing

```python
import os
from pathlib import Path

processor = DocumentProcessor()
results = {}

# Process all files in a directory
doc_dir = Path("documents")
for file_path in doc_dir.glob("*.txt"):
    with open(file_path) as f:
        text = f.read()
    
    result = processor.process_document(text)
    results[file_path.name] = result
    
    print(f"Processed {file_path.name}: "
          f"{len(result['chunks'])} chunks, "
          f"quality={result['document_analysis']['overall_quality']:.2f}")
```

---

## Command-Line Interface

### Basic Commands

```bash
# Process a file and show summary
python src/cli.py document.txt --summary

# Save JSON output
python src/cli.py document.txt -o output.json

# Process from stdin
cat document.txt | python src/cli.py --stdin

# Both summary and save
python src/cli.py document.txt --summary -o output.json
```

### Custom Parameters

```bash
# Smaller chunks for granular retrieval
python src/cli.py document.txt \
  --min-words 50 \
  --max-words 150 \
  --target-words 100

# Larger chunks for context-heavy use cases
python src/cli.py document.txt \
  --min-words 200 \
  --max-words 500 \
  --target-words 350
```

### Using Makefile Shortcuts

```bash
# Install dependencies
make install

# Run tests
make test

# Process sample document
make run-cli

# Run all examples
make run-examples

# Start API server
make run-api
```

---

## REST API Usage

### Start the Server

```bash
# Development mode (auto-reload)
python src/api_server.py

# Production mode
uvicorn src.api_server:app --host 0.0.0.0 --port 8000 --workers 4

# Using docker-compose
docker-compose up -d
```

### API Requests

#### Process Text (cURL)

```bash
curl -X POST http://localhost:8000/api/v1/process \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Your document text here...",
    "min_chunk_words": 100,
    "max_chunk_words": 300
  }'
```

#### Process File (cURL)

```bash
curl -X POST http://localhost:8000/api/v1/process/file \
  -F "file=@document.txt" \
  -F "min_chunk_words=100"
```

#### Python Requests

```python
import requests

# Process text
response = requests.post(
    "http://localhost:8000/api/v1/process",
    json={
        "text": "Your text here...",
        "min_chunk_words": 100
    }
)

result = response.json()

# Process file
with open("document.txt", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/v1/process/file",
        files={"file": f},
        data={"min_chunk_words": 100}
    )

result = response.json()
```

#### JavaScript/Node.js

```javascript
// Process text
const response = await fetch('http://localhost:8000/api/v1/process', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    text: 'Your document text...',
    min_chunk_words: 100
  })
});

const data = await response.json();

// Process file
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const response = await fetch('http://localhost:8000/api/v1/process/file', {
  method: 'POST',
  body: formData
});
```

---

## Advanced Use Cases

### 1. RAG System Optimization

```python
from src.document_processor import DocumentProcessor

# Process document for RAG
processor = DocumentProcessor(target_chunk_words=200)
result = processor.process_document(document_text)

# Prepare for vector database
rag_chunks = []
for chunk in result['chunks']:
    # Filter by quality
    if (chunk['scores']['retrieval_usefulness'] > 0.7 and
        chunk['scores']['context_completeness'] > 0.8):
        
        rag_chunks.append({
            'id': chunk['chunk_id'],
            'text': chunk['text'],
            'metadata': {
                'topic': chunk['topic'],
                'entities': chunk['entities'],
                'quality': sum(chunk['scores'].values()) / 4
            }
        })

# Insert into vector DB (example with Pinecone)
# index.upsert(vectors=[(c['id'], embed(c['text']), c['metadata']) 
#                       for c in rag_chunks])
```

### 2. Quality Assessment Pipeline

```python
def assess_document_quality(text: str) -> dict:
    """Comprehensive document quality assessment"""
    processor = DocumentProcessor()
    result = processor.process_document(text)
    
    analysis = result['document_analysis']
    chunks = result['chunks']
    
    # Calculate metrics
    avg_coherence = sum(c['scores']['coherence'] for c in chunks) / len(chunks)
    avg_retrieval = sum(c['scores']['retrieval_usefulness'] for c in chunks) / len(chunks)
    
    issues_count = sum(len(c['issues']) for c in chunks if c['issues'] != ['none'])
    
    return {
        'overall_quality': analysis['overall_quality'],
        'avg_coherence': avg_coherence,
        'avg_retrieval': avg_retrieval,
        'total_issues': issues_count,
        'recommendation': 'good' if analysis['overall_quality'] > 0.7 else 'needs_improvement'
    }
```

### 3. Document Preprocessing for Fine-tuning

```python
def prepare_training_data(documents: list) -> list:
    """Prepare high-quality chunks for model fine-tuning"""
    processor = DocumentProcessor()
    training_samples = []
    
    for doc in documents:
        result = processor.process_document(doc)
        
        # Only include high-quality chunks
        for chunk in result['chunks']:
            if (chunk['scores']['coherence'] > 0.8 and
                chunk['scores']['boundary_quality'] > 0.8 and
                len(chunk['text'].split()) >= 150):
                
                training_samples.append({
                    'text': chunk['text'],
                    'topic': chunk['topic'],
                    'quality_score': sum(chunk['scores'].values()) / 4
                })
    
    return training_samples
```

### 4. Multi-Document Analysis

```python
def analyze_corpus(documents: dict) -> dict:
    """Analyze multiple documents and aggregate metrics"""
    processor = DocumentProcessor()
    corpus_stats = {
        'total_documents': len(documents),
        'total_chunks': 0,
        'quality_distribution': {'high': 0, 'medium': 0, 'low': 0},
        'common_issues': {}
    }
    
    for doc_id, text in documents.items():
        result = processor.process_document(text)
        corpus_stats['total_chunks'] += len(result['chunks'])
        
        # Categorize by quality
        quality = result['document_analysis']['overall_quality']
        if quality > 0.7:
            corpus_stats['quality_distribution']['high'] += 1
        elif quality > 0.5:
            corpus_stats['quality_distribution']['medium'] += 1
        else:
            corpus_stats['quality_distribution']['low'] += 1
        
        # Track common issues
        for chunk in result['chunks']:
            for issue in chunk['issues']:
                if issue != 'none':
                    corpus_stats['common_issues'][issue] = \
                        corpus_stats['common_issues'].get(issue, 0) + 1
    
    return corpus_stats
```

---

## Configuration

### Environment Variables

Create a `.env` file:

```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Processing Configuration
DEFAULT_MIN_WORDS=100
DEFAULT_MAX_WORDS=300
DEFAULT_TARGET_WORDS=200

# Logging
LOG_LEVEL=INFO
```

### Programmatic Configuration

```python
# Create custom processor class
class CustomProcessor(DocumentProcessor):
    def __init__(self):
        super().__init__(
            min_chunk_words=150,
            max_chunk_words=400,
            target_chunk_words=250
        )
    
    def _score_coherence(self, text, sentences):
        # Override with custom logic
        score = super()._score_coherence(text, sentences)
        # Add custom adjustments
        return score * 1.1  # Boost coherence scores
```

---

## Troubleshooting

### Common Issues

#### 1. NLTK Data Not Found

```bash
# Download required data
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

#### 2. Import Errors

```bash
# Ensure you're in the project directory
cd ai-data-optimizer

# Add src to Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"

# Or install as package
pip install -e .
```

#### 3. API Server Won't Start

```bash
# Check if port is in use
lsof -i :8000

# Use different port
uvicorn src.api_server:app --port 8001

# Check dependencies
pip install fastapi uvicorn python-multipart
```

#### 4. Memory Issues with Large Documents

```python
# Process in smaller batches
def process_large_document(text: str, chunk_size=10000):
    # Split document into manageable pieces
    parts = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
    
    results = []
    for part in parts:
        result = processor.process_document(part)
        results.append(result)
    
    return results
```

### Debug Mode

```python
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

# Run processor
processor = DocumentProcessor()
result = processor.process_document(text)
```

### Performance Optimization

```python
# Use multiprocessing for batch jobs
from multiprocessing import Pool

def process_doc(text):
    processor = DocumentProcessor()
    return processor.process_document(text)

with Pool(processes=4) as pool:
    results = pool.map(process_doc, document_list)
```

---

## Best Practices

### 1. Chunk Size Selection

- **RAG/Search**: 150-300 words (balance between context and precision)
- **Fine-tuning**: 200-500 words (more context for training)
- **Summaries**: 100-200 words (focused content)

### 2. Quality Thresholds

```python
# Recommended thresholds
EXCELLENT_QUALITY = 0.8
GOOD_QUALITY = 0.7
ACCEPTABLE_QUALITY = 0.5

# Filter accordingly
excellent_chunks = [c for c in chunks if avg_score(c) >= EXCELLENT_QUALITY]
```

### 3. Error Handling

```python
try:
    result = processor.process_document(text)
except Exception as e:
    logging.error(f"Processing failed: {e}")
    # Fallback logic
```

---

## Additional Resources

- [API Documentation](API.md)
- [Architecture Overview](ARCHITECTURE.md)
- [Example Scripts](../examples/)
- [Test Suite](../tests/)

---

For more help, see the README.md or create an issue on GitHub.
