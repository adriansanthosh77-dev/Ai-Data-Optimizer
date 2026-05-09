# Architecture Documentation

## System Overview

The AI Data Optimizer is a document processing pipeline designed to transform unstructured text into high-quality, machine-optimized chunks suitable for AI systems.

```
┌─────────────┐
│   Input     │
│  Document   │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│   Preprocessing Layer           │
│  - Text normalization           │
│  - Sentence tokenization        │
└──────────┬──────────────────────┘
           │
           ▼
┌─────────────────────────────────┐
│   Semantic Chunking Engine      │
│  - Topic shift detection        │
│  - Boundary optimization        │
│  - Size enforcement             │
└──────────┬──────────────────────┘
           │
           ▼
┌─────────────────────────────────┐
│   Quality Scoring System        │
│  - Coherence analysis           │
│  - Boundary evaluation          │
│  - Retrieval assessment         │
│  - Context completeness         │
└──────────┬──────────────────────┘
           │
           ▼
┌─────────────────────────────────┐
│   Issue Detection Engine        │
│  - Pattern analysis             │
│  - Problem classification       │
│  - Improvement suggestions      │
└──────────┬──────────────────────┘
           │
           ▼
┌─────────────────────────────────┐
│   Document-Level Analysis       │
│  - Aggregate metrics            │
│  - Structure evaluation         │
│  - Optimization opportunities   │
└──────────┬──────────────────────┘
           │
           ▼
┌─────────────┐
│   Structured│
│   Output    │
│   (JSON)    │
└─────────────┘
```

---

## Core Components

### 1. DocumentProcessor

**Purpose**: Main orchestrator for the entire pipeline

**Responsibilities**:
- Text preprocessing
- Semantic chunking
- Chunk analysis
- Document-level aggregation

**Key Methods**:
```python
process_document(text: str) -> Dict[str, Any]
_preprocess_text(text: str) -> str
_create_semantic_chunks(sentences: List[str]) -> List[str]
_analyze_chunk(...) -> Chunk
_analyze_document(chunks: List[Chunk]) -> DocumentAnalysis
```

**Configuration**:
- `min_chunk_words`: Minimum acceptable chunk size
- `max_chunk_words`: Maximum acceptable chunk size
- `target_chunk_words`: Optimal target for boundary detection

---

### 2. Semantic Chunking Engine

**Algorithm**:
```
1. Tokenize document into sentences
2. Initialize sliding window
3. For each sentence:
   a. Add to current chunk
   b. Check size constraints
   c. If approaching target size:
      - Look ahead for topic shift
      - If shift detected, finalize chunk
      - Otherwise, continue
4. Finalize remaining sentences
```

**Topic Shift Detection**:
- Extract keywords from adjacent chunks
- Calculate keyword overlap
- Threshold: <30% overlap = topic shift

**Boundary Optimization**:
- Never split mid-sentence
- Prefer natural paragraph breaks
- Maintain semantic coherence

---

### 3. Scoring System

#### Coherence Score
**Measures**: Topic consistency within chunk

**Algorithm**:
```python
1. Extract keywords from each sentence
2. Calculate pairwise overlap between consecutive sentences
3. Average overlap scores
4. Map to 0-1 scale:
   - High overlap (>0.4) = strong coherence
   - Medium overlap (0.2-0.4) = moderate coherence
   - Low overlap (<0.2) = weak coherence
```

#### Boundary Quality Score
**Measures**: Cleanliness of chunk boundaries

**Checks**:
- Starts with pronoun without context → penalty
- Starts with lowercase → penalty
- Doesn't end with punctuation → penalty

#### Retrieval Usefulness Score
**Measures**: Likelihood of matching user queries

**Factors**:
- Presence of question words (explanatory content)
- Ratio of content words to total words
- Presence of numerical data (factual content)

#### Context Completeness Score
**Measures**: Self-containment of chunk

**Penalties**:
- Starts with unresolved reference
- Too short to be meaningful
- Incomplete sentence at end

---

### 4. Issue Detection System

**Categories**:

1. **Coherence Issues**
   - `topic_mixing`: Coherence < 0.4
   - `topic_drift`: Coherence 0.4-0.7

2. **Boundary Issues**
   - `poor_boundary`: Boundary quality < 0.6

3. **Context Issues**
   - `context_fragmentation`: Completeness < 0.5

4. **Retrieval Issues**
   - `low_retrieval_value`: Usefulness < 0.5

5. **Size Issues**
   - `undersized`: Word count < min_chunk_words
   - `oversized`: Word count > max_chunk_words

6. **Quality Issues**
   - `redundancy`: Duplicate sentences detected

---

### 5. Document-Level Analysis

**Metrics**:

1. **Overall Quality**
   - Average of all chunk average scores
   - Range: 0-1

2. **Structure Problems**
   - High size variance
   - Widespread incoherence
   - Boundary issues

3. **Retrieval Risks**
   - Low retrieval coverage
   - Context dependency

4. **Optimization Opportunities**
   - Merge candidates (undersized chunks)
   - Split candidates (oversized chunks)
   - Quality improvement potential

---

## Data Flow

### Input Processing
```
Raw Text
  ↓
Normalization (whitespace, special chars)
  ↓
Sentence Tokenization (NLTK)
  ↓
Sentence List
```

### Chunking Process
```
Sentence List
  ↓
Sliding Window (size-aware)
  ↓
Topic Shift Detection (keyword overlap)
  ↓
Chunk List
```

### Analysis Pipeline
```
Each Chunk
  ↓
Feature Extraction (sentences, words, entities)
  ↓
Score Calculation (4 dimensions)
  ↓
Issue Detection (pattern matching)
  ↓
Improvement Suggestions
  ↓
Chunk Object
```

### Aggregation
```
All Chunks
  ↓
Quality Averaging
  ↓
Structure Analysis
  ↓
Retrieval Risk Assessment
  ↓
Optimization Identification
  ↓
Document Analysis Object
```

---

## API Architecture

### Layers

```
┌─────────────────────────────┐
│     FastAPI Application     │
│  (Routing, Validation)      │
└────────────┬────────────────┘
             │
             ▼
┌─────────────────────────────┐
│   Request Processing        │
│  (Pydantic Models)          │
└────────────┬────────────────┘
             │
             ▼
┌─────────────────────────────┐
│   DocumentProcessor         │
│  (Core Engine)              │
└────────────┬────────────────┘
             │
             ▼
┌─────────────────────────────┐
│   Response Formation        │
│  (JSON Serialization)       │
└────────────┬────────────────┘
             │
             ▼
┌─────────────────────────────┐
│   HTTP Response             │
└─────────────────────────────┘
```

### Endpoints

1. **POST /api/v1/process**
   - Input: JSON with text + params
   - Processing: DocumentProcessor
   - Output: Structured chunks + analysis

2. **POST /api/v1/process/file**
   - Input: Multipart file upload
   - Processing: File read → DocumentProcessor
   - Output: Same as above

3. **GET /health**
   - Quick health check
   - No processing

---

## Design Decisions

### Why NLTK?
- Lightweight and reliable
- Good sentence tokenization
- Built-in stopwords
- No GPU required

### Why Not Transformers?
- Overhead for simple chunking
- Not needed for rule-based scoring
- Can be added as enhancement

### Why Keyword Overlap?
- Fast and effective
- No model training required
- Interpretable results
- Good proxy for topic similarity

### Why Fixed Thresholds?
- Empirically validated
- Predictable behavior
- Easy to tune
- Clear semantics

---

## Performance Characteristics

### Time Complexity
- Preprocessing: O(n) where n = document length
- Chunking: O(s) where s = number of sentences
- Scoring per chunk: O(c) where c = chunk length
- Overall: O(n + s + k*c) ≈ O(n) linear

### Space Complexity
- Input storage: O(n)
- Sentence list: O(s)
- Chunk list: O(k)
- Output: O(k)
- Overall: O(n) linear

### Scalability
- Single document: <1 second for 10KB text
- Batch processing: Linear scaling
- API concurrent: Limited by FastAPI/Uvicorn workers
- Memory: ~10MB baseline + proportional to document size

---

## Extension Points

### Custom Scoring
```python
class CustomProcessor(DocumentProcessor):
    def _score_custom_metric(self, text, sentences):
        # Your custom scoring logic
        return score
```

### Advanced NLP
```python
# Add transformer-based embeddings
from sentence_transformers import SentenceTransformer

def _detect_topic_shift_advanced(self, chunk1, chunk2):
    model = SentenceTransformer('all-MiniLM-L6-v2')
    emb1 = model.encode(chunk1)
    emb2 = model.encode(chunk2)
    similarity = cosine_similarity(emb1, emb2)
    return similarity < threshold
```

### Caching Layer
```python
# Add Redis caching
@cache.memoize(timeout=3600)
def process_document(self, text: str):
    # Processing logic
    pass
```

### Database Integration
```python
# Store results
def save_results(result: Dict):
    db.chunks.insert_many(result['chunks'])
    db.analyses.insert_one(result['document_analysis'])
```

---

## Deployment Architecture

### Docker Deployment
```
┌─────────────────┐
│  Load Balancer  │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼───┐ ┌──▼────┐
│ API 1 │ │ API 2 │  (Docker containers)
└───┬───┘ └──┬────┘
    │         │
    └────┬────┘
         │
    ┌────▼────┐
    │  Cache  │  (Optional: Redis)
    └─────────┘
```

### Kubernetes Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-optimizer
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ai-optimizer
  template:
    spec:
      containers:
      - name: api
        image: ai-optimizer:latest
        ports:
        - containerPort: 8000
```

---

## Security Considerations

1. **Input Validation**
   - File size limits
   - Content type verification
   - Text encoding validation

2. **Rate Limiting** (recommended)
   - Per-IP limits
   - Token bucket algorithm
   - DDoS protection

3. **Authentication** (if needed)
   - API keys
   - OAuth2/JWT
   - Role-based access

4. **Data Privacy**
   - No persistent storage by default
   - Optional encryption at rest
   - Audit logging

---

## Monitoring

### Key Metrics

1. **Performance**
   - Processing time per document
   - Requests per second
   - Error rate

2. **Quality**
   - Average quality scores
   - Issue frequency
   - Chunk size distribution

3. **System**
   - Memory usage
   - CPU utilization
   - API response times

### Logging

```python
import logging

logger.info(f"Processed document: {doc_id}")
logger.warning(f"Low quality detected: {quality_score}")
logger.error(f"Processing failed: {error}")
```
