"""
Test suite for AI Data Optimizer
"""

import pytest
import json
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from document_processor import (
    DocumentProcessor, 
    Chunk, 
    ChunkScore,
    DocumentAnalysis,
    process_document_to_json
)


class TestDocumentProcessor:
    """Test DocumentProcessor class"""
    
    @pytest.fixture
    def processor(self):
        """Create a processor instance"""
        return DocumentProcessor()
    
    @pytest.fixture
    def sample_text(self):
        """Sample document for testing"""
        return """
        Artificial intelligence is transforming technology.
        Machine learning enables computers to learn from data.
        Deep learning uses neural networks with many layers.
        
        Natural language processing helps computers understand text.
        Transformers revolutionized NLP in recent years.
        They use attention mechanisms for better context understanding.
        
        AI ethics is becoming increasingly important.
        Bias in algorithms can lead to unfair outcomes.
        Transparency and accountability are essential principles.
        """
    
    def test_initialization(self):
        """Test processor initialization"""
        processor = DocumentProcessor(
            min_chunk_words=50,
            max_chunk_words=200,
            target_chunk_words=100
        )
        assert processor.min_chunk_words == 50
        assert processor.max_chunk_words == 200
        assert processor.target_chunk_words == 100
    
    def test_preprocess_text(self, processor):
        """Test text preprocessing"""
        text = "  Multiple   spaces\n\nand newlines  "
        result = processor._preprocess_text(text)
        assert result == "Multiple spaces and newlines"
    
    def test_process_document_structure(self, processor, sample_text):
        """Test that process_document returns correct structure"""
        result = processor.process_document(sample_text)
        
        assert "chunks" in result
        assert "document_analysis" in result
        assert isinstance(result["chunks"], list)
        assert len(result["chunks"]) > 0
    
    def test_chunk_structure(self, processor, sample_text):
        """Test chunk object structure"""
        result = processor.process_document(sample_text)
        chunk = result["chunks"][0]
        
        # Required fields
        assert "chunk_id" in chunk
        assert "text" in chunk
        assert "summary" in chunk
        assert "topic" in chunk
        assert "entities" in chunk
        assert "scores" in chunk
        assert "issues" in chunk
        assert "improvements" in chunk
        
        # Score fields
        scores = chunk["scores"]
        assert "coherence" in scores
        assert "boundary_quality" in scores
        assert "retrieval_usefulness" in scores
        assert "context_completeness" in scores
        
        # Score ranges
        for score in scores.values():
            assert 0.0 <= score <= 1.0
    
    def test_document_analysis_structure(self, processor, sample_text):
        """Test document analysis structure"""
        result = processor.process_document(sample_text)
        analysis = result["document_analysis"]
        
        assert "overall_quality" in analysis
        assert "structure_problems" in analysis
        assert "retrieval_risks" in analysis
        assert "optimization_opportunities" in analysis
        
        assert 0.0 <= analysis["overall_quality"] <= 1.0
        assert isinstance(analysis["structure_problems"], list)
        assert isinstance(analysis["retrieval_risks"], list)
        assert isinstance(analysis["optimization_opportunities"], list)
    
    def test_coherence_scoring(self, processor):
        """Test coherence scoring"""
        # High coherence: single topic
        high_coherence = "AI is transforming healthcare. Machine learning diagnoses diseases. Neural networks analyze medical images."
        # Low coherence: mixed topics
        low_coherence = "AI is useful. I like pizza. The weather is nice today."
        
        result_high = processor.process_document(high_coherence)
        result_low = processor.process_document(low_coherence)
        
        score_high = result_high["chunks"][0]["scores"]["coherence"]
        score_low = result_low["chunks"][0]["scores"]["coherence"]
        
        assert score_high > score_low
    
    def test_boundary_quality_scoring(self, processor):
        """Test boundary quality scoring"""
        # Good boundary
        good = "Artificial intelligence is advancing. It has many applications."
        # Poor boundary (starts with pronoun)
        poor = "It is advancing. This has many applications."
        
        result_good = processor.process_document(good)
        result_poor = processor.process_document(poor)
        
        score_good = result_good["chunks"][0]["scores"]["boundary_quality"]
        score_poor = result_poor["chunks"][0]["scores"]["boundary_quality"]
        
        assert score_good >= score_poor
    
    def test_entity_extraction(self, processor):
        """Test entity extraction"""
        text = "Python and TensorFlow are popular tools. Google developed TensorFlow."
        result = processor.process_document(text)
        
        entities = result["chunks"][0]["entities"]
        assert len(entities) > 0
    
    def test_issue_detection(self, processor):
        """Test issue detection"""
        # Create a very short chunk (should trigger undersized issue)
        short_text = "This is short."
        result = processor.process_document(short_text)
        
        issues = result["chunks"][0]["issues"]
        assert any("undersized" in issue for issue in issues)
    
    def test_json_output(self, sample_text):
        """Test JSON serialization"""
        json_str = process_document_to_json(sample_text)
        
        # Should be valid JSON
        data = json.loads(json_str)
        assert "chunks" in data
        assert "document_analysis" in data
    
    def test_empty_document(self, processor):
        """Test handling of empty document"""
        result = processor.process_document("")
        # Should handle gracefully, not crash
        assert isinstance(result, dict)
    
    def test_single_sentence(self, processor):
        """Test handling of single sentence"""
        text = "This is a single sentence document."
        result = processor.process_document(text)
        
        assert len(result["chunks"]) == 1
        assert result["chunks"][0]["text"].strip() == text.strip()
    
    def test_chunk_size_enforcement(self):
        """Test that chunks respect size constraints"""
        processor = DocumentProcessor(
            min_chunk_words=50,
            max_chunk_words=100
        )
        
        # Long document
        text = " ".join(["This is a test sentence."] * 100)
        result = processor.process_document(text)
        
        for chunk in result["chunks"]:
            word_count = len(chunk["text"].split())
            # Allow some flexibility but should be near constraints
            assert word_count <= processor.max_chunk_words * 1.2  # 20% tolerance
    
    def test_topic_extraction(self, processor):
        """Test topic extraction"""
        text = "Machine learning algorithms process data efficiently. Neural networks are powerful machine learning models."
        result = processor.process_document(text)
        
        topic = result["chunks"][0]["topic"]
        assert topic != "general"  # Should extract something specific


class TestChunkScore:
    """Test ChunkScore dataclass"""
    
    def test_to_dict(self):
        """Test conversion to dictionary"""
        score = ChunkScore(
            coherence=0.8,
            boundary_quality=0.9,
            retrieval_usefulness=0.7,
            context_completeness=0.85
        )
        
        d = score.to_dict()
        assert d["coherence"] == 0.8
        assert d["boundary_quality"] == 0.9
    
    def test_average(self):
        """Test average score calculation"""
        score = ChunkScore(
            coherence=0.8,
            boundary_quality=0.6,
            retrieval_usefulness=0.9,
            context_completeness=0.7
        )
        
        avg = score.average()
        assert avg == (0.8 + 0.6 + 0.9 + 0.7) / 4


class TestIntegration:
    """Integration tests"""
    
    def test_end_to_end_processing(self):
        """Test complete processing pipeline"""
        document = """
        The history of artificial intelligence began in the 1950s.
        Alan Turing proposed the Turing Test as a measure of machine intelligence.
        Early AI research focused on symbolic reasoning and logic.
        
        The AI winter occurred when progress slowed and funding decreased.
        This happened multiple times in the 1970s and 1980s.
        Researchers had overestimated how quickly AI would advance.
        
        Modern AI is driven by machine learning and neural networks.
        Deep learning has achieved remarkable success in recent years.
        Applications include computer vision, speech recognition, and natural language processing.
        """
        
        processor = DocumentProcessor()
        result = processor.process_document(document)
        
        # Verify structure
        assert len(result["chunks"]) >= 2  # Should create multiple chunks
        
        # Verify all chunks have required fields
        for chunk in result["chunks"]:
            assert chunk["chunk_id"]
            assert chunk["text"]
            assert len(chunk["scores"]) == 4
        
        # Verify document analysis
        assert result["document_analysis"]["overall_quality"] > 0
    
    def test_real_world_document(self):
        """Test with a more realistic document"""
        document = """
        Cloud computing has revolutionized how businesses operate in the digital age.
        Organizations can now access computing resources on-demand without maintaining physical infrastructure.
        This shift has enabled startups to compete with established enterprises by reducing initial capital requirements.
        
        The major cloud providers offer various service models.
        Infrastructure as a Service (IaaS) provides virtualized computing resources over the internet.
        Platform as a Service (PaaS) delivers a platform for developers to build applications.
        Software as a Service (SaaS) offers complete applications accessible via web browsers.
        
        Security remains a critical concern in cloud adoption.
        Data breaches and unauthorized access pose significant risks to organizations.
        Encryption, access controls, and regular audits are essential security measures.
        Compliance with regulations like GDPR adds complexity to cloud deployments.
        
        The future of cloud computing points toward edge computing and serverless architectures.
        Edge computing processes data closer to its source, reducing latency.
        Serverless computing abstracts infrastructure management, allowing developers to focus on code.
        """
        
        processor = DocumentProcessor()
        result = processor.process_document(document)
        
        # Should create multiple well-structured chunks
        assert len(result["chunks"]) >= 3
        
        # Check quality metrics
        avg_quality = result["document_analysis"]["overall_quality"]
        assert avg_quality > 0.5  # Should be reasonably high quality
        
        # Check that entities are extracted
        all_entities = []
        for chunk in result["chunks"]:
            all_entities.extend(chunk["entities"])
        assert len(all_entities) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
