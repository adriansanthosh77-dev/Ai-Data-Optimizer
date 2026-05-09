# AI Data Observability and Optimization Engine

A production-ready system for transforming raw documents into high-quality, structured, evaluation-ready data for AI systems such as Retrieval-Augmented Generation (RAG), semantic search, and fine-tuning.

## 🎯 Purpose

This engine **does NOT summarize blindly** or optimize for readability alone. It optimizes for **machine understanding and retrieval performance**.

## ✨ Features

- **Semantic Chunking**: Segments documents into coherent, meaningful chunks
- **Quality Scoring**: 4-dimensional scoring system (coherence, boundary quality, retrieval usefulness, context completeness)
- **Issue Detection**: Identifies topic mixing, context fragmentation, redundancy, and more
- **Optimization Suggestions**: Actionable recommendations for improving data quality
- **Multiple Interfaces**: CLI, REST API, and Python library
- **Strict JSON Output**: Machine-readable evaluation data

## 📊 Scoring Dimensions

Each chunk is evaluated on:

1. **Coherence Score (0-1)**: Measures topic consistency within the chunk
2. **Boundary Quality (0-1)**: Evaluates clean conceptual boundaries
3. **Retrieval Usefulness (0-1)**: Assesses how well the chunk answers likely queries
4. **Context Completeness (0-1)**: Determines if the chunk is self-contained

## 🚀 Quick Start

### Installation

```bash
# Clone or copy the repository
cd ai-data-optimizer

# Install dependencies
pip install -r requirements.txt

# Download NLTK data (automatic on first run)
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

### Basic Usage (Python)

```python
from src.document_processor import process_document_to_json

text = """
Your document text here...
"""

result = process_document_to_json(text)
print(result)
```

### CLI Usage

```bash
# Process a document
python src/cli.py examples/sample_document.txt --summary

# Save JSON output
python src/cli.py examples/sample_document.txt -o output.json

# Custom chunk sizes
python src/cli.py document.txt --min-words 150 --max-words 400

# Process from stdin
cat document.txt | python src/cli.py --stdin
```

### REST API

```bash
# Start the server
python src/api_server.py

# Or with custom settings
uvicorn src.api_server:app --host 0.0.0.0 --port 8000
```

**API Endpoints:**

- `POST /api/v1/process` - Process text directly
- `POST /api/v1/process/file` - Upload and process a file
- `GET /api/v1/config` - Get configuration parameters
- `GET /health` - Health check

**Example Request:**

```bash
curl -X POST "http://localhost:8000/api/v1/process" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Your document text here...",
    "min_chunk_words": 100,
    "max_chunk_words": 300
  }'
```

## 📝 Output Format

```json
{
  "chunks": [
    {
      "chunk_id": "c1",
      "text": "string",
      "summary": "short precise summary",
      "topic": "main topic",
      "entities": ["Entity1", "Entity2"],
      "scores": {
        "coherence": 0.85,
        "boundary_quality": 0.90,
        "retrieval_usefulness": 0.75,
        "context_completeness": 0.88
      },
      "issues": ["topic_mixing: Multiple unrelated topics detected"],
      "improvements": ["Split into separate chunks by topic"]
    }
  ],
  "document_analysis": {
    "overall_quality": 0.82,
    "structure_problems": ["high_size_variance: Chunk sizes vary by 250 words"],
    "retrieval_risks": ["none"],
    "optimization_opportunities": ["merge_candidates: 3 undersized chunks could be merged"]
  }
}
```

## 🔧 Configuration

### Chunking Parameters

- `min_chunk_words` (default: 100) - Minimum chunk size in words
- `max_chunk_words` (default: 300) - Maximum chunk size in words
- `target_chunk_words` (default: 200) - Target chunk size for optimal boundaries

### Customization

```python
from src.document_processor import DocumentProcessor

processor = DocumentProcessor(
    min_chunk_words=150,
    max_chunk_words=400,
    target_chunk_words=250
)

result = processor.process_document(text)
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test
pytest tests/test_processor.py::TestDocumentProcessor::test_coherence_scoring -v
```

## 📁 Project Structure

```
ai-data-optimizer/
├── src/
│   ├── document_processor.py  # Core processing engine
│   ├── cli.py                 # Command-line interface
│   └── api_server.py          # REST API server
├── tests/
│   └── test_processor.py      # Comprehensive test suite
├── examples/
│   └── sample_document.txt    # Example document
├── docs/
│   └── (documentation files)
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

## 🎓 Use Cases

### 1. RAG System Optimization

```python
# Process documents for RAG
processor = DocumentProcessor(target_chunk_words=200)
result = processor.process_document(document)

# Filter high-quality chunks
quality_chunks = [
    chunk for chunk in result['chunks']
    if chunk['scores']['retrieval_usefulness'] > 0.7
]
```

### 2. Semantic Search Indexing

```python
# Extract chunks with good context completeness
standalone_chunks = [
    chunk for chunk in result['chunks']
    if chunk['scores']['context_completeness'] > 0.8
]
```

### 3. Fine-tuning Data Preparation

```python
# Get coherent, well-bounded chunks for training
training_data = [
    chunk for chunk in result['chunks']
    if chunk['scores']['coherence'] > 0.7 and
       chunk['scores']['boundary_quality'] > 0.8
]
```

## 🔍 Issue Types Detected

- **topic_mixing**: Multiple unrelated topics in one chunk
- **topic_drift**: Minor topic shift within chunk
- **poor_boundary**: Abrupt start or incomplete ending
- **context_fragmentation**: Chunk lacks standalone context
- **low_retrieval_value**: Chunk unlikely to match user queries
- **undersized**: Below minimum word count
- **oversized**: Exceeds maximum word count
- **redundancy**: Duplicate or highly similar sentences

## 🎯 Optimization Principles

1. **Semantic Boundaries**: Never split mid-sentence; prefer topic shifts
2. **Topic Coherence**: Each chunk represents ONE primary idea
3. **Self-Containment**: Minimize dependencies on other chunks
4. **Retrieval Focus**: Optimize for query matching, not human reading
5. **Strict Scoring**: Critical evaluation without score inflation

## 🛠️ Advanced Features

### Custom Scoring

You can extend the `DocumentProcessor` class to implement custom scoring logic:

```python
class CustomProcessor(DocumentProcessor):
    def _score_custom_metric(self, text, sentences):
        # Your custom scoring logic
        return score
```

### Batch Processing

```python
documents = ["doc1.txt", "doc2.txt", "doc3.txt"]

for doc_path in documents:
    with open(doc_path) as f:
        text = f.read()
    result = processor.process_document(text)
    # Process result...
```

### Integration with Vector Databases

```python
# Example: Prepare for Pinecone/Weaviate
for chunk in result['chunks']:
    if chunk['scores']['retrieval_usefulness'] > 0.7:
        vector_db.upsert(
            id=chunk['chunk_id'],
            text=chunk['text'],
            metadata={
                'topic': chunk['topic'],
                'entities': chunk['entities'],
                'quality_score': sum(chunk['scores'].values()) / 4
            }
        )
```

## 🚨 Important Notes

- **Not a summarizer**: This tool segments and evaluates, not summarizes
- **Machine-first**: Optimizes for AI systems, not human readability
- **Critical scoring**: Scores reflect actual quality, not inflated metrics
- **JSON-only output**: Structured data for programmatic consumption
- **Semantic chunking**: Size constraints are flexible to maintain coherence

## 📚 API Reference

### DocumentProcessor

**Methods:**

- `process_document(text: str) -> Dict[str, Any]`: Main processing pipeline
- `_create_semantic_chunks(sentences: List[str]) -> List[str]`: Create chunks
- `_analyze_chunk(...) -> Chunk`: Analyze individual chunk
- `_analyze_document(chunks: List[Chunk]) -> DocumentAnalysis`: Document-level analysis

### Command-Line Arguments

```
python src/cli.py --help
```

- `input_file`: Input document file
- `--stdin`: Read from stdin
- `-o, --output`: Output file path
- `--summary`: Display human-readable summary
- `--min-words`: Minimum chunk size (default: 100)
- `--max-words`: Maximum chunk size (default: 300)
- `--target-words`: Target chunk size (default: 200)

## 🤝 Contributing

This is a production-ready reference implementation. To extend:

1. Fork and create feature branch
2. Add tests for new functionality
3. Ensure all tests pass: `pytest tests/ -v`
4. Follow existing code style
5. Update documentation

## 📄 License

MIT License - feel free to use in commercial and personal projects.

## 🔗 Related Projects

- LangChain Text Splitters
- LlamaIndex Document Parsers
- Haystack Document Stores
- Unstructured.io

## 📮 Support

For issues, questions, or feature requests, please create an issue in the repository.

---

**Built for precision. Optimized for machines. Critical by design.**
