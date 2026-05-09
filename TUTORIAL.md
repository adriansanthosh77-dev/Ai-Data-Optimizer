# Complete Tutorial: AI Data Optimizer

## From Zero to Production in 30 Minutes

This tutorial walks you through everything from installation to production deployment.

---

## 📚 Table of Contents

1. [Installation (5 min)](#installation)
2. [First Steps (5 min)](#first-steps)
3. [Understanding Output (5 min)](#understanding-output)
4. [Python Integration (5 min)](#python-integration)
5. [API Usage (5 min)](#api-usage)
6. [Production Deployment (5 min)](#production-deployment)

---

## 1. Installation (5 minutes)

### Step 1.1: Extract the Project

```bash
# If you have the tar.gz file
tar -xzf ai-data-optimizer.tar.gz
cd ai-data-optimizer

# Or navigate to the extracted folder
cd ai-data-optimizer
```

### Step 1.2: Quick Start Script

```bash
# Run the automated setup
./start.sh

# This will:
# - Check Python version
# - Create virtual environment
# - Install dependencies
# - Download NLTK data
# - Verify installation
```

### Step 1.3: Manual Setup (Alternative)

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Download NLTK data
python3 -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"

# Verify installation
python3 setup_verify.py
```

**✅ Checkpoint:** You should see "All checks passed!" message.

---

## 2. First Steps (5 minutes)

### Step 2.1: Process Your First Document

```bash
# Process the sample document
python3 src/cli.py examples/sample_document.txt --summary
```

**What you'll see:**
```
==========================================
  DOCUMENT QUALITY REPORT
==========================================

📊 OVERALL QUALITY: 0.82
📦 TOTAL CHUNKS: 12

⚠️  STRUCTURE PROBLEMS:
  • none

🎯 RETRIEVAL RISKS:
  • none

💡 OPTIMIZATION OPPORTUNITIES:
  • document_well_optimized

📋 CHUNK DETAILS:

  ✓ c1: machine learning, healthcare
     Scores: C=0.85 B=0.90 R=0.75 Ctx=0.88
     Issues: none
```

### Step 2.2: Save JSON Output

```bash
# Save results to file
python3 src/cli.py examples/sample_document.txt -o output.json

# View the JSON
cat output.json | head -50
```

### Step 2.3: Process Your Own Document

```bash
# Create a test document
echo "Artificial intelligence is transforming industries.
Machine learning enables pattern recognition.
Deep learning uses neural networks.
These technologies have many applications." > test.txt

# Process it
python3 src/cli.py test.txt --summary
```

**✅ Checkpoint:** You can process documents and see quality scores.

---

## 3. Understanding Output (5 minutes)

### Step 3.1: Chunk Structure

Every chunk has:

```json
{
  "chunk_id": "c1",           // Unique identifier
  "text": "...",              // Actual content
  "summary": "...",           // Brief summary
  "topic": "...",             // Main keywords
  "entities": [...],          // Named entities
  "scores": {...},            // 4 quality scores
  "issues": [...],            // Problems detected
  "improvements": [...]       // Suggestions
}
```

### Step 3.2: Quality Scores Explained

**Coherence (0-1):**
- 0.8-1.0 = Excellent - Single focused topic
- 0.6-0.8 = Good - Minor drift
- 0.4-0.6 = Fair - Multiple related topics
- 0.0-0.4 = Poor - Unrelated topics mixed

**Boundary Quality (0-1):**
- High = Clean start/end, complete sentences
- Low = Abrupt transitions, incomplete

**Retrieval Usefulness (0-1):**
- High = Answers likely queries
- Low = Vague, dependent on context

**Context Completeness (0-1):**
- High = Self-contained
- Low = Needs external context

### Step 3.3: Document Analysis

```json
{
  "overall_quality": 0.82,
  "structure_problems": [
    "high_size_variance: Chunk sizes vary by 250 words"
  ],
  "retrieval_risks": [
    "context_dependency: 2/10 chunks require external context"
  ],
  "optimization_opportunities": [
    "merge_candidates: 3 undersized chunks could be merged"
  ]
}
```

**✅ Checkpoint:** You understand what the scores mean.

---

## 4. Python Integration (5 minutes)

### Step 4.1: Basic Usage

Create `my_processor.py`:

```python
from src.document_processor import DocumentProcessor

# Initialize processor
processor = DocumentProcessor()

# Process text
text = """
Your document text here.
Multiple paragraphs work fine.
The system will chunk it intelligently.
"""

result = processor.process_document(text)

# Access results
print(f"Created {len(result['chunks'])} chunks")
print(f"Quality: {result['document_analysis']['overall_quality']:.2f}")

# Iterate through chunks
for chunk in result['chunks']:
    print(f"\nChunk {chunk['chunk_id']}")
    print(f"Topic: {chunk['topic']}")
    print(f"Coherence: {chunk['scores']['coherence']:.2f}")
```

### Step 4.2: Quality Filtering

```python
# Filter high-quality chunks for RAG
high_quality = []

for chunk in result['chunks']:
    retrieval = chunk['scores']['retrieval_usefulness']
    context = chunk['scores']['context_completeness']
    
    if retrieval > 0.7 and context > 0.8:
        high_quality.append({
            'text': chunk['text'],
            'topic': chunk['topic'],
            'entities': chunk['entities']
        })

print(f"Found {len(high_quality)} high-quality chunks")
```

### Step 4.3: Custom Configuration

```python
# Customize chunk sizes
processor = DocumentProcessor(
    min_chunk_words=150,    # Larger minimum
    max_chunk_words=400,    # Larger maximum
    target_chunk_words=250  # Higher target
)

result = processor.process_document(text)
```

### Step 4.4: Batch Processing

```python
import os

# Process multiple files
results = {}

for filename in os.listdir('documents/'):
    if filename.endswith('.txt'):
        with open(f'documents/{filename}') as f:
            text = f.read()
        
        result = processor.process_document(text)
        results[filename] = result
        
        quality = result['document_analysis']['overall_quality']
        print(f"{filename}: {quality:.2f}")
```

**✅ Checkpoint:** You can integrate into Python code.

---

## 5. API Usage (5 minutes)

### Step 5.1: Start the API Server

```bash
# Terminal 1: Start server
python3 src/api_server.py

# Server runs at http://localhost:8000
# API docs at http://localhost:8000/docs
```

### Step 5.2: Test with cURL

```bash
# Terminal 2: Test health endpoint
curl http://localhost:8000/health

# Process text
curl -X POST http://localhost:8000/api/v1/process \
  -H "Content-Type: application/json" \
  -d '{
    "text": "AI is transforming industries. ML enables automation.",
    "min_chunk_words": 50,
    "max_chunk_words": 200
  }'

# Upload file
curl -X POST http://localhost:8000/api/v1/process/file \
  -F "file=@test.txt"
```

### Step 5.3: Python Requests

Create `api_client.py`:

```python
import requests

# Process text
response = requests.post(
    "http://localhost:8000/api/v1/process",
    json={
        "text": "Your document text...",
        "min_chunk_words": 100
    }
)

data = response.json()
print(f"Chunks: {len(data['chunks'])}")
print(f"Quality: {data['document_analysis']['overall_quality']}")

# Process file
with open("document.txt", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/v1/process/file",
        files={"file": f}
    )

data = response.json()
```

### Step 5.4: JavaScript/Browser

```javascript
// Fetch API example
async function processDocument(text) {
    const response = await fetch('http://localhost:8000/api/v1/process', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            text: text,
            min_chunk_words: 100
        })
    });
    
    const data = await response.json();
    console.log(`Processed ${data.chunks.length} chunks`);
    return data;
}

// File upload
async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch('http://localhost:8000/api/v1/process/file', {
        method: 'POST',
        body: formData
    });
    
    return await response.json();
}
```

**✅ Checkpoint:** You can use the API from any language.

---

## 6. Production Deployment (5 minutes)

### Step 6.1: Docker Deployment

```bash
# Build image
docker build -t ai-optimizer:latest .

# Run container
docker run -d \
  --name ai-optimizer \
  -p 8000:8000 \
  ai-optimizer:latest

# Check logs
docker logs -f ai-optimizer

# Test it
curl http://localhost:8000/health
```

### Step 6.2: Docker Compose

```bash
# Start all services
docker-compose up -d

# Scale if needed
docker-compose up -d --scale ai-optimizer-api=3

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Step 6.3: Production Configuration

Create `.env`:

```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Processing
DEFAULT_MIN_WORDS=100
DEFAULT_MAX_WORDS=300

# Logging
LOG_LEVEL=INFO
```

Update `docker-compose.yml`:

```yaml
services:
  ai-optimizer:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    restart: unless-stopped
```

### Step 6.4: Monitoring

Add health check endpoint testing:

```bash
# Create monitoring script
cat > monitor.sh << 'EOF'
#!/bin/bash
while true; do
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        echo "$(date): OK"
    else
        echo "$(date): FAILED"
        # Alert or restart
    fi
    sleep 30
done
EOF

chmod +x monitor.sh
./monitor.sh
```

**✅ Checkpoint:** You can deploy to production.

---

## 🎯 Next Steps

### Continue Learning

1. **Run the Demo:**
   ```bash
   python3 DEMO.py
   ```

2. **Try Examples:**
   ```bash
   python3 examples/usage_examples.py
   ```

3. **Read Documentation:**
   - `docs/USAGE.md` - Comprehensive usage
   - `docs/API.md` - API reference
   - `docs/ARCHITECTURE.md` - How it works

### Real-World Use Cases

**RAG System Integration:**
```python
# Filter and embed chunks
from document_processor import DocumentProcessor

processor = DocumentProcessor()
result = processor.process_document(document)

rag_chunks = [
    c for c in result['chunks']
    if c['scores']['retrieval_usefulness'] > 0.7
]

# Embed and store in vector DB
for chunk in rag_chunks:
    embedding = embed(chunk['text'])
    vector_db.upsert(
        id=chunk['chunk_id'],
        vector=embedding,
        metadata={
            'topic': chunk['topic'],
            'quality': sum(chunk['scores'].values()) / 4
        }
    )
```

**Document Quality Pipeline:**
```python
# Assess documents before indexing
def should_index(document):
    result = processor.process_document(document)
    quality = result['document_analysis']['overall_quality']
    
    return quality > 0.7

# Filter corpus
good_docs = [doc for doc in corpus if should_index(doc)]
```

---

## 🎓 Quiz: Test Your Knowledge

1. **What are the 4 quality dimensions?**
   - Coherence, Boundary Quality, Retrieval Usefulness, Context Completeness

2. **How do you filter high-quality chunks for RAG?**
   - Check retrieval_usefulness > 0.7 and context_completeness > 0.8

3. **What's the command to start the API?**
   - `python3 src/api_server.py`

4. **How do you process a file via CLI?**
   - `python3 src/cli.py document.txt --summary`

5. **What does a coherence score of 0.4 mean?**
   - Multiple related but distinct topics in the chunk

---

## 🏆 You're Ready!

You now know how to:
- ✅ Install and setup the system
- ✅ Process documents via CLI
- ✅ Integrate into Python code
- ✅ Use the REST API
- ✅ Deploy to production
- ✅ Filter chunks by quality
- ✅ Understand the output

**Go build something amazing!** 🚀

---

## 📞 Need Help?

- **Documentation:** See `docs/` folder
- **Examples:** See `examples/` folder
- **Tests:** See `tests/` folder
- **Issues:** Check `README.md` troubleshooting section

**Happy optimizing!**
