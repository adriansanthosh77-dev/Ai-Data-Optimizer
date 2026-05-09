"""
AI Data Observability and Optimization Engine
Core document processing and chunking module
"""

import re
import json
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass, asdict
from collections import Counter
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)


@dataclass
class ChunkScore:
    """Scoring metrics for a chunk"""
    coherence: float
    boundary_quality: float
    retrieval_usefulness: float
    context_completeness: float
    
    def to_dict(self) -> Dict[str, float]:
        return asdict(self)
    
    def average(self) -> float:
        return (self.coherence + self.boundary_quality + 
                self.retrieval_usefulness + self.context_completeness) / 4


@dataclass
class Chunk:
    """Represents a semantically segmented chunk"""
    chunk_id: str
    text: str
    summary: str
    topic: str
    entities: List[str]
    scores: ChunkScore
    issues: List[str]
    improvements: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        result = asdict(self)
        result['scores'] = self.scores.to_dict()
        return result


@dataclass
class DocumentAnalysis:
    """Overall document quality analysis"""
    overall_quality: float
    structure_problems: List[str]
    retrieval_risks: List[str]
    optimization_opportunities: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class DocumentProcessor:
    """Core engine for document chunking and optimization"""
    
    def __init__(self, 
                 min_chunk_words: int = 100,
                 max_chunk_words: int = 300,
                 target_chunk_words: int = 200):
        self.min_chunk_words = min_chunk_words
        self.max_chunk_words = max_chunk_words
        self.target_chunk_words = target_chunk_words
        self.stop_words = set(stopwords.words('english'))
        
    def process_document(self, text: str) -> Dict[str, Any]:
        """
        Main processing pipeline
        
        Args:
            text: Raw document text
            
        Returns:
            Complete analysis with chunks and document-level insights
        """
        # Preprocess
        text = self._preprocess_text(text)
        
        # Segment into sentences
        sentences = sent_tokenize(text)
        
        # Create initial chunks
        chunks = self._create_semantic_chunks(sentences)
        
        # Score each chunk
        scored_chunks = []
        for i, chunk_text in enumerate(chunks):
            chunk_obj = self._analyze_chunk(
                chunk_id=f"c{i+1}",
                text=chunk_text,
                prev_chunk=chunks[i-1] if i > 0 else None,
                next_chunk=chunks[i+1] if i < len(chunks)-1 else None
            )
            scored_chunks.append(chunk_obj)
        
        # Document-level analysis
        doc_analysis = self._analyze_document(scored_chunks)
        
        return {
            "chunks": [chunk.to_dict() for chunk in scored_chunks],
            "document_analysis": doc_analysis.to_dict()
        }
    
    def _preprocess_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\"\']', ' ', text)
        # Normalize spaces
        text = ' '.join(text.split())
        return text.strip()
    
    def _create_semantic_chunks(self, sentences: List[str]) -> List[str]:
        """
        Create chunks based on semantic boundaries
        Uses sliding window with topic shift detection
        """
        chunks = []
        current_chunk = []
        current_word_count = 0
        
        for i, sentence in enumerate(sentences):
            sentence_words = len(word_tokenize(sentence))
            
            # Check if adding this sentence would exceed max
            if current_word_count + sentence_words > self.max_chunk_words and current_chunk:
                # Finalize current chunk
                chunks.append(' '.join(current_chunk))
                current_chunk = [sentence]
                current_word_count = sentence_words
            else:
                current_chunk.append(sentence)
                current_word_count += sentence_words
                
                # Check if we've reached a good boundary
                if current_word_count >= self.target_chunk_words:
                    # Look ahead for topic shift
                    if i + 1 < len(sentences):
                        if self._detect_topic_shift(current_chunk, [sentences[i+1]]):
                            chunks.append(' '.join(current_chunk))
                            current_chunk = []
                            current_word_count = 0
        
        # Add remaining sentences
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def _detect_topic_shift(self, chunk1: List[str], chunk2: List[str]) -> bool:
        """
        Detect if there's a significant topic shift between chunks
        Uses keyword overlap as a simple heuristic
        """
        def get_keywords(sentences: List[str]) -> set:
            words = []
            for sent in sentences:
                words.extend([w.lower() for w in word_tokenize(sent) 
                            if w.isalnum() and w.lower() not in self.stop_words])
            return set(words)
        
        keywords1 = get_keywords(chunk1)
        keywords2 = get_keywords(chunk2)
        
        if not keywords1 or not keywords2:
            return False
        
        overlap = len(keywords1 & keywords2) / min(len(keywords1), len(keywords2))
        return overlap < 0.3  # Less than 30% overlap suggests topic shift
    
    def _analyze_chunk(self, chunk_id: str, text: str, 
                      prev_chunk: str = None, next_chunk: str = None) -> Chunk:
        """Comprehensive chunk analysis"""
        
        # Extract features
        sentences = sent_tokenize(text)
        words = word_tokenize(text)
        word_count = len(words)
        
        # Calculate scores
        coherence = self._score_coherence(text, sentences)
        boundary_quality = self._score_boundary_quality(text, prev_chunk, next_chunk)
        retrieval_usefulness = self._score_retrieval_usefulness(text, words)
        context_completeness = self._score_context_completeness(text, sentences)
        
        scores = ChunkScore(
            coherence=coherence,
            boundary_quality=boundary_quality,
            retrieval_usefulness=retrieval_usefulness,
            context_completeness=context_completeness
        )
        
        # Generate summary and topic
        summary = self._generate_summary(text, sentences)
        topic = self._extract_topic(text, words)
        
        # Extract entities
        entities = self._extract_entities(text)
        
        # Detect issues
        issues = self._detect_issues(text, sentences, word_count, scores)
        
        # Generate improvements
        improvements = self._generate_improvements(text, issues, scores)
        
        return Chunk(
            chunk_id=chunk_id,
            text=text,
            summary=summary,
            topic=topic,
            entities=entities,
            scores=scores,
            issues=issues,
            improvements=improvements
        )
    
    def _score_coherence(self, text: str, sentences: List[str]) -> float:
        """
        Score topic coherence (0-1)
        High = single topic, no drift
        """
        if len(sentences) <= 1:
            return 1.0
        
        # Extract keywords from each sentence
        sentence_keywords = []
        for sent in sentences:
            words = [w.lower() for w in word_tokenize(sent) 
                    if w.isalnum() and w.lower() not in self.stop_words]
            sentence_keywords.append(set(words))
        
        # Calculate pairwise overlap
        overlaps = []
        for i in range(len(sentence_keywords) - 1):
            kw1, kw2 = sentence_keywords[i], sentence_keywords[i+1]
            if kw1 and kw2:
                overlap = len(kw1 & kw2) / min(len(kw1), len(kw2))
                overlaps.append(overlap)
        
        if not overlaps:
            return 0.5
        
        avg_overlap = sum(overlaps) / len(overlaps)
        
        # Convert to coherence score
        if avg_overlap >= 0.4:
            return min(1.0, 0.7 + avg_overlap * 0.75)
        elif avg_overlap >= 0.2:
            return 0.4 + avg_overlap
        else:
            return avg_overlap * 2
    
    def _score_boundary_quality(self, text: str, 
                                prev_chunk: str = None, 
                                next_chunk: str = None) -> float:
        """
        Score boundary quality (0-1)
        Checks for abrupt starts/ends
        """
        score = 1.0
        
        # Check start boundary
        if text:
            first_word = text.split()[0].lower()
            # Penalize if starts with pronoun without context
            if prev_chunk is None and first_word in ['it', 'they', 'this', 'these', 'that', 'those', 'he', 'she']:
                score -= 0.3
            # Penalize if starts mid-sentence indicators
            if text[0].islower():
                score -= 0.2
        
        # Check end boundary
        if text and not text.rstrip()[-1] in '.!?':
            score -= 0.2
        
        return max(0.0, score)
    
    def _score_retrieval_usefulness(self, text: str, words: List[str]) -> float:
        """
        Score retrieval usefulness (0-1)
        High = directly answers likely queries
        """
        score = 0.5  # baseline
        
        # Check for question words (suggests explanatory content)
        question_words = {'what', 'why', 'how', 'when', 'where', 'who'}
        if any(w.lower() in question_words for w in words[:10]):
            score += 0.2
        
        # Check for concrete nouns/entities
        content_words = [w.lower() for w in words 
                        if w.isalnum() and w.lower() not in self.stop_words]
        if len(content_words) > len(words) * 0.3:  # >30% content words
            score += 0.2
        
        # Check for numbers/data (useful for factual queries)
        if re.search(r'\d+', text):
            score += 0.1
        
        return min(1.0, score)
    
    def _score_context_completeness(self, text: str, sentences: List[str]) -> float:
        """
        Score context completeness (0-1)
        High = self-contained
        """
        score = 1.0
        
        # Check for unresolved references
        pronouns = ['it', 'they', 'them', 'this', 'these', 'that', 'those']
        first_sentence = sentences[0] if sentences else ""
        first_words = word_tokenize(first_sentence.lower())[:5]
        
        if any(p in first_words for p in pronouns):
            score -= 0.3
        
        # Check if chunk is too short to be complete
        word_count = len(word_tokenize(text))
        if word_count < 50:
            score -= 0.2
        
        # Check for incomplete thoughts (ends mid-sentence)
        if text and not text.rstrip()[-1] in '.!?':
            score -= 0.3
        
        return max(0.0, score)
    
    def _generate_summary(self, text: str, sentences: List[str]) -> str:
        """Generate concise chunk summary"""
        if len(sentences) == 1:
            return sentences[0][:100] + ('...' if len(sentences[0]) > 100 else '')
        
        # Take first sentence and key phrase from last
        first = sentences[0][:80]
        return first + ('...' if len(first) == 80 else '')
    
    def _extract_topic(self, text: str, words: List[str]) -> str:
        """Extract main topic using keyword frequency"""
        # Get content words
        content_words = [w.lower() for w in words 
                        if w.isalnum() and w.lower() not in self.stop_words 
                        and len(w) > 3]
        
        if not content_words:
            return "general"
        
        # Get most common words
        word_freq = Counter(content_words)
        top_words = [w for w, _ in word_freq.most_common(3)]
        
        return ', '.join(top_words) if top_words else "general"
    
    def _extract_entities(self, text: str) -> List[str]:
        """Extract named entities (simple capitalized word detection)"""
        words = word_tokenize(text)
        entities = []
        
        for i, word in enumerate(words):
            # Skip first word of sentence
            if i > 0 and word[0].isupper() and word.isalpha() and len(word) > 1:
                if word.lower() not in self.stop_words:
                    entities.append(word)
        
        # Return unique entities
        return list(set(entities))[:10]  # Limit to 10
    
    def _detect_issues(self, text: str, sentences: List[str], 
                      word_count: int, scores: ChunkScore) -> List[str]:
        """Detect specific issues in the chunk"""
        issues = []
        
        # Coherence issues
        if scores.coherence < 0.4:
            issues.append("topic_mixing: Multiple unrelated topics detected")
        elif scores.coherence < 0.7:
            issues.append("topic_drift: Minor topic drift detected")
        
        # Boundary issues
        if scores.boundary_quality < 0.6:
            issues.append("poor_boundary: Abrupt start or incomplete ending")
        
        # Context issues
        if scores.context_completeness < 0.5:
            issues.append("context_fragmentation: Chunk lacks standalone context")
        
        # Retrieval issues
        if scores.retrieval_usefulness < 0.5:
            issues.append("low_retrieval_value: Chunk may not match user queries effectively")
        
        # Length issues
        if word_count < self.min_chunk_words:
            issues.append(f"undersized: Only {word_count} words (minimum {self.min_chunk_words})")
        elif word_count > self.max_chunk_words:
            issues.append(f"oversized: {word_count} words (maximum {self.max_chunk_words})")
        
        # Redundancy detection (simple)
        sentences_lower = [s.lower() for s in sentences]
        if len(sentences) != len(set(sentences_lower)):
            issues.append("redundancy: Duplicate or highly similar sentences")
        
        return issues if issues else ["none"]
    
    def _generate_improvements(self, text: str, issues: List[str], 
                              scores: ChunkScore) -> List[str]:
        """Generate actionable improvement suggestions"""
        improvements = []
        
        for issue in issues:
            if issue.startswith("topic_mixing"):
                improvements.append("Split into separate chunks by topic")
            elif issue.startswith("topic_drift"):
                improvements.append("Refine chunk boundaries to maintain topic focus")
            elif issue.startswith("poor_boundary"):
                improvements.append("Adjust boundaries to start/end at complete thoughts")
            elif issue.startswith("context_fragmentation"):
                improvements.append("Add contextual introduction or merge with adjacent chunk")
            elif issue.startswith("low_retrieval_value"):
                improvements.append("Enhance with specific keywords or factual statements")
            elif issue.startswith("undersized"):
                improvements.append("Merge with adjacent chunk to increase information density")
            elif issue.startswith("oversized"):
                improvements.append("Split at semantic boundary to reduce chunk size")
            elif issue.startswith("redundancy"):
                improvements.append("Remove duplicate sentences or consolidate repetitive information")
        
        return improvements if improvements else ["none"]
    
    def _analyze_document(self, chunks: List[Chunk]) -> DocumentAnalysis:
        """Perform document-level analysis"""
        
        # Calculate overall quality
        avg_scores = [chunk.scores.average() for chunk in chunks]
        overall_quality = sum(avg_scores) / len(avg_scores) if avg_scores else 0.0
        
        # Detect structure problems
        structure_problems = []
        
        # Check chunk size variance
        word_counts = [len(word_tokenize(chunk.text)) for chunk in chunks]
        if word_counts:
            variance = max(word_counts) - min(word_counts)
            if variance > 200:
                structure_problems.append(
                    f"high_size_variance: Chunk sizes vary by {variance} words"
                )
        
        # Check coherence distribution
        low_coherence_count = sum(1 for c in chunks if c.scores.coherence < 0.5)
        if low_coherence_count > len(chunks) * 0.3:
            structure_problems.append(
                f"widespread_incoherence: {low_coherence_count}/{len(chunks)} chunks have low coherence"
            )
        
        # Check boundary quality
        poor_boundaries = sum(1 for c in chunks if c.scores.boundary_quality < 0.6)
        if poor_boundaries > len(chunks) * 0.2:
            structure_problems.append(
                f"boundary_issues: {poor_boundaries}/{len(chunks)} chunks have poor boundaries"
            )
        
        if not structure_problems:
            structure_problems.append("none")
        
        # Identify retrieval risks
        retrieval_risks = []
        
        low_retrieval_chunks = [c for c in chunks if c.scores.retrieval_usefulness < 0.5]
        if len(low_retrieval_chunks) > len(chunks) * 0.3:
            retrieval_risks.append(
                f"low_retrieval_coverage: {len(low_retrieval_chunks)}/{len(chunks)} chunks have low retrieval value"
            )
        
        incomplete_chunks = [c for c in chunks if c.scores.context_completeness < 0.5]
        if len(incomplete_chunks) > len(chunks) * 0.2:
            retrieval_risks.append(
                f"context_dependency: {len(incomplete_chunks)}/{len(chunks)} chunks require external context"
            )
        
        if not retrieval_risks:
            retrieval_risks.append("none")
        
        # Optimization opportunities
        optimization_opportunities = []
        
        if overall_quality < 0.7:
            optimization_opportunities.append(
                "overall_quality_improvement: Document-wide optimization needed"
            )
        
        # Check for mergeable chunks
        small_chunks = [c for c in chunks if len(word_tokenize(c.text)) < self.min_chunk_words]
        if len(small_chunks) > 2:
            optimization_opportunities.append(
                f"merge_candidates: {len(small_chunks)} undersized chunks could be merged"
            )
        
        # Check for splittable chunks
        large_chunks = [c for c in chunks if len(word_tokenize(c.text)) > self.max_chunk_words]
        if large_chunks:
            optimization_opportunities.append(
                f"split_candidates: {len(large_chunks)} oversized chunks should be split"
            )
        
        if not optimization_opportunities:
            optimization_opportunities.append("document_well_optimized")
        
        return DocumentAnalysis(
            overall_quality=round(overall_quality, 3),
            structure_problems=structure_problems,
            retrieval_risks=retrieval_risks,
            optimization_opportunities=optimization_opportunities
        )


def process_document_to_json(text: str, **kwargs) -> str:
    """
    Convenience function to process document and return JSON string
    
    Args:
        text: Raw document text
        **kwargs: Additional parameters for DocumentProcessor
        
    Returns:
        JSON string with complete analysis
    """
    processor = DocumentProcessor(**kwargs)
    result = processor.process_document(text)
    return json.dumps(result, indent=2)


if __name__ == "__main__":
    # Example usage
    sample_text = """
    Artificial intelligence is transforming how we process information. 
    Machine learning models can now understand context and meaning.
    These systems are being used in healthcare, finance, and education.
    
    Natural language processing has made significant advances.
    Transformers revolutionized the field in 2017.
    They use attention mechanisms to understand relationships between words.
    
    However, challenges remain in AI safety and ethics.
    Bias in training data can lead to unfair outcomes.
    We must ensure AI systems are transparent and accountable.
    """
    
    result = process_document_to_json(sample_text)
    print(result)
