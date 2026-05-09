# AI Data Observability and Optimization Engine - Project Overview

## 🎯 What This System Does

This is a **production-ready document processing engine** that transforms unstructured text into high-quality, machine-optimized chunks for AI systems like RAG, semantic search, and model fine-tuning.

**Key Difference**: This does NOT summarize or optimize for readability. It optimizes for **machine understanding and retrieval performance**.

## 📦 Complete Codebase Includes

### Core Engine (`src/`)
- **document_processor.py** - Main processing engine with semantic chunking
- **cli.py** - Command-line interface
- **api_server.py** - FastAPI REST API server

### Testing (`tests/`)
- **test_processor.py** - Comprehensive test suite with 15+ test cases

### Examples (`examples/`)
- **sample_document.txt** - Example document about ML in healthcare
- **usage_examples.py** - 6 detailed usage examples

### Documentation (`docs/`)
- **API.md** - Complete API documentation
- **ARCHITECTURE.md** - System architecture and design decisions
- **USAGE.md** - Comprehensive usage guide

### Configuration
- **requirements.txt** - Python dependencies
- **Dockerfile** - Container configuration
- **docker-compose.yml** - Multi-container setup
- **Makefile** - Common commands
- **setup.py** - Package installation
- **.gitignore** - Git ignore rules

## 🚀 Quick Start (3 Steps)

### 1. Setup

```bash
# Navigate to project
cd ai-data-optimizer

# Run setup verification
python setup_verify.py

# This will:
# - Check Python version
# - Install dependencies
# - Download NLTK data
# - Run basic tests
```

### 2. Try It Out

```bash
# Process a document via CLI
python src/cli.py examples/sample_document.txt --summary

# Run all usage examples
python examples/usage_examples.py

# Start API server
python src/api_server.py
```

### 3. Integrate Into Your Project

```python
from src.document_processor import DocumentProcessor

processor = DocumentProcessor()
result = processor.process_document(your_text)

# Access high-quality chunks
for chunk in result['chunks']:
    if chunk['scores']['retrieval_usefulness'] > 0.7:
        # Use chunk for RAG, indexing, etc.
        print(chunk['text'])
```

## 🎨 Key Features

### 1. Semantic Chunking
- Breaks documents at topic boundaries, not arbitrary word counts
- Never splits mid-sentence
- Detects topic shifts using keyword overlap

### 2. Multi-Dimensional Quality Scoring
Each chunk gets 4 scores (0-1 scale):
- **Coherence**: Topic consistency
- **Boundary Quality**: Clean start/end
- **Retrieval Usefulness**: Query matching potential
- **Context Completeness**: Self-containment

### 3. Issue Detection
Automatically identifies:
- Topic mixing
- Context fragmentation
- Poor boundaries
- Redundancy
- Size violations

### 4. Document-Level Analysis
- Overall quality score
- Structure problems
- Retrieval risks
- Optimization opportunities

## 📊 Output Format

```json
{
  "chunks": [
    {
      "chunk_id": "c1",
      "text": "Machine learning enables...",
      "summary": "Brief summary",
      "topic": "machine learning, neural networks",
      "entities": ["Python", "TensorFlow"],
      "scores": {
        "coherence": 0.85,
        "boundary_quality": 0.90,
        "retrieval_usefulness": 0.75,
        "context_completeness": 0.88
      },
      "issues": ["none"],
      "improvements": ["none"]
    }
  ],
  "document_analysis": {
    "overall_quality": 0.82,
    "structure_problems": ["none"],
    "retrieval_risks": ["none"],
    "optimization_opportunities": ["document_well_optimized"]
  }
}
```

## 💡 Common Use Cases

### RAG System Optimization
```python
# Filter high-quality chunks for vector database
rag_chunks = [
    chunk for chunk in result['chunks']
    if chunk['scores']['retrieval_usefulness'] > 0.7
    and chunk['scores']['context_completeness'] > 0.8
]
```

### Semantic Search Indexing
```python
# Get standalone chunks for search
search_chunks = [
    chunk for chunk in result['chunks']
    if chunk['scores']['context_completeness'] > 0.8
]
```

### Fine-tuning Data Prep
```python
# Get coherent, well-bounded chunks
training_data = [
    chunk for chunk in result['chunks']
    if chunk['scores']['coherence'] > 0.7
    and chunk['scores']['boundary_quality'] > 0.8
]
```

## 🛠️ Available Interfaces

### 1. Python Library
```python
from src.document_processor import DocumentProcessor
processor = DocumentProcessor()
result = processor.process_document(text)
```

### 2. Command-Line
```bash
python src/cli.py document.txt --summary
python src/cli.py document.txt -o output.json
```

### 3. REST API
```bash
# Start server
python src/api_server.py

# Use API
curl -X POST http://localhost:8000/api/v1/process \
  -H "Content-Type: application/json" \
  -d '{"text": "Your text..."}'
```

### 4. Docker
```bash
docker-compose up -d
```

## 📚 Documentation Structure

```
docs/
├── API.md           # REST API reference
├── ARCHITECTURE.md  # System design and internals
└── USAGE.md         # Comprehensive usage guide

examples/
├── sample_document.txt    # Example input
└── usage_examples.py      # 6 detailed examples

tests/
└── test_processor.py      # 15+ test cases

src/
├── document_processor.py  # Core engine
├── cli.py                # CLI interface
└── api_server.py         # REST API
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Quick test
python setup_verify.py
```

## ⚙️ Configuration

### Default Parameters
- `min_chunk_words`: 100
- `max_chunk_words`: 300
- `target_chunk_words`: 200

### Customize
```python
processor = DocumentProcessor(
    min_chunk_words=150,
    max_chunk_words=400,
    target_chunk_words=250
)
```

## 🚨 Important Design Principles

1. **Not a Summarizer** - Segments and evaluates, doesn't summarize
2. **Machine-First** - Optimizes for AI systems, not human reading
3. **Critical Scoring** - Real quality metrics, not inflated scores
4. **JSON-Only Output** - Structured data for programmatic use
5. **Semantic Boundaries** - Maintains coherence over rigid size limits

## 🔧 Make Commands

```bash
make install      # Install dependencies
make test         # Run tests
make test-cov     # Tests with coverage
make run-api      # Start API server
make run-cli      # Run CLI example
make run-examples # Run all examples
make clean        # Clean generated files
make docker-build # Build Docker image
make docker-run   # Run container
```

## 📈 Performance

- **Speed**: ~1 second for 10KB document
- **Memory**: ~10MB baseline + proportional to document
- **Scalability**: Linear with document size
- **Concurrency**: Supported via FastAPI workers

## 🔐 Security Notes

- No persistent storage by default
- Input validation on file uploads
- CORS configured (update for production)
- Consider adding rate limiting for production

## 🤝 Next Steps

1. **Run Setup**: `python setup_verify.py`
2. **Try Examples**: `python examples/usage_examples.py`
3. **Read Docs**: Check `docs/USAGE.md` for detailed guide
4. **Test API**: Start server and try endpoints
5. **Integrate**: Use in your RAG/search pipeline

## 📝 License

MIT License - Free for commercial and personal use

## 🎓 Learn More

- **API Reference**: `docs/API.md`
- **Architecture**: `docs/ARCHITECTURE.md`
- **Usage Guide**: `docs/USAGE.md`
- **Examples**: `examples/usage_examples.py`
- **Tests**: `tests/test_processor.py`

---

**Built for precision. Optimized for machines. Critical by design.**

Ready to transform your documents into AI-ready data.
