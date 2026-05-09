# API Documentation

## AI Data Optimizer REST API

Base URL: `http://localhost:8000`

---

## Endpoints

### 1. Health Check

**GET** `/health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy"
}
```

---

### 2. Process Document (JSON)

**POST** `/api/v1/process`

Process raw text and return structured chunks with quality metrics.

**Request Body:**
```json
{
  "text": "Your document text here...",
  "min_chunk_words": 100,
  "max_chunk_words": 300,
  "target_chunk_words": 200
}
```

**Parameters:**
- `text` (string, required): Raw document text
- `min_chunk_words` (integer, optional): Minimum chunk size (default: 100)
- `max_chunk_words` (integer, optional): Maximum chunk size (default: 300)
- `target_chunk_words` (integer, optional): Target chunk size (default: 200)

**Response:**
```json
{
  "chunks": [
    {
      "chunk_id": "c1",
      "text": "Chunk text content...",
      "summary": "Brief summary",
      "topic": "main topic",
      "entities": ["Entity1", "Entity2"],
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

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/process" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Machine learning enables systems to learn from data. Neural networks are powerful ML models.",
    "min_chunk_words": 50,
    "max_chunk_words": 200
  }'
```

---

### 3. Process Document (File Upload)

**POST** `/api/v1/process/file`

Upload and process a document file.

**Request:**
- Content-Type: `multipart/form-data`
- Form fields:
  - `file` (file, required): Document file (.txt or .md)
  - `min_chunk_words` (integer, optional): Minimum chunk size
  - `max_chunk_words` (integer, optional): Maximum chunk size
  - `target_chunk_words` (integer, optional): Target chunk size

**Response:** Same as `/api/v1/process`

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/process/file" \
  -F "file=@document.txt" \
  -F "min_chunk_words=100" \
  -F "max_chunk_words=300"
```

---

### 4. Get Configuration

**GET** `/api/v1/config`

Get default configuration parameters.

**Response:**
```json
{
  "default_min_chunk_words": 100,
  "default_max_chunk_words": 300,
  "default_target_chunk_words": 200,
  "supported_file_types": [".txt", ".md"]
}
```

---

## Response Schema

### Chunk Object

```typescript
{
  chunk_id: string;        // Unique identifier (e.g., "c1", "c2")
  text: string;           // Actual chunk content
  summary: string;        // Brief summary of chunk
  topic: string;          // Main topic/keywords
  entities: string[];     // Named entities found
  scores: {
    coherence: number;              // 0-1: Topic consistency
    boundary_quality: number;       // 0-1: Boundary cleanliness
    retrieval_usefulness: number;   // 0-1: Query matching potential
    context_completeness: number;   // 0-1: Self-containment
  };
  issues: string[];       // Detected problems
  improvements: string[]; // Suggested fixes
}
```

### Document Analysis Object

```typescript
{
  overall_quality: number;              // 0-1: Average quality score
  structure_problems: string[];         // Document-level issues
  retrieval_risks: string[];           // Potential retrieval problems
  optimization_opportunities: string[]; // Improvement suggestions
}
```

---

## Score Interpretation

### Coherence Score
- **0.8-1.0**: Excellent topic focus, single coherent idea
- **0.6-0.8**: Good coherence, minor topic drift
- **0.4-0.6**: Moderate coherence, multiple related topics
- **0.0-0.4**: Poor coherence, unrelated topics mixed

### Boundary Quality Score
- **0.8-1.0**: Clean start/end, complete sentences
- **0.6-0.8**: Good boundaries, minor issues
- **0.4-0.6**: Acceptable boundaries, some abruptness
- **0.0-0.4**: Poor boundaries, incomplete sentences

### Retrieval Usefulness Score
- **0.8-1.0**: Highly useful for queries, specific content
- **0.6-0.8**: Good retrieval potential
- **0.4-0.6**: Moderate usefulness
- **0.0-0.4**: Low retrieval value, vague content

### Context Completeness Score
- **0.8-1.0**: Fully self-contained
- **0.6-0.8**: Mostly complete, minimal dependencies
- **0.4-0.6**: Some context needed
- **0.0-0.4**: Heavily dependent on external context

---

## Common Issues

### Issue Types

1. **topic_mixing**: Multiple unrelated topics in one chunk
2. **topic_drift**: Minor topic shift within chunk
3. **poor_boundary**: Abrupt start or incomplete ending
4. **context_fragmentation**: Chunk lacks standalone context
5. **low_retrieval_value**: Unlikely to match user queries
6. **undersized**: Below minimum word count
7. **oversized**: Exceeds maximum word count
8. **redundancy**: Duplicate or similar sentences

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Only .txt and .md files are supported"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Processing error: [error message]"
}
```

---

## Usage Examples

### Python (requests)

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

# Process file
with open("document.txt", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/v1/process/file",
        files={"file": f},
        data={"min_chunk_words": 100}
    )
data = response.json()
```

### JavaScript (fetch)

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
formData.append('min_chunk_words', 100);

const response = await fetch('http://localhost:8000/api/v1/process/file', {
  method: 'POST',
  body: formData
});
const data = await response.json();
```

### cURL

```bash
# Health check
curl http://localhost:8000/health

# Process text
curl -X POST http://localhost:8000/api/v1/process \
  -H "Content-Type: application/json" \
  -d '{"text": "Your text here"}'

# Process file
curl -X POST http://localhost:8000/api/v1/process/file \
  -F "file=@document.txt" \
  -F "min_chunk_words=150"
```

---

## Rate Limiting

Currently, no rate limiting is implemented. For production deployment, consider:
- Adding rate limiting middleware
- Implementing request queuing
- Using caching for repeated requests

---

## CORS

CORS is enabled for all origins in development. For production:
1. Update `allow_origins` in `api_server.py`
2. Specify allowed domains
3. Configure appropriate headers

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```
