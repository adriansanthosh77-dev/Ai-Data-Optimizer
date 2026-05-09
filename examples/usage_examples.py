#!/usr/bin/env python3
"""
Example usage of the AI Data Optimizer
Demonstrates various use cases and integration patterns
"""

import json
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from document_processor import DocumentProcessor, process_document_to_json


def example_basic_processing():
    """Basic document processing"""
    print("=" * 60)
    print("EXAMPLE 1: Basic Document Processing")
    print("=" * 60)
    
    text = """
    Cloud computing enables on-demand access to computing resources.
    Organizations can scale infrastructure without capital investment.
    This model reduces costs and increases flexibility.
    
    Three main service models exist: IaaS, PaaS, and SaaS.
    Infrastructure as a Service provides virtualized resources.
    Platform as a Service offers development environments.
    Software as a Service delivers complete applications.
    """
    
    result_json = process_document_to_json(text)
    result = json.loads(result_json)
    
    print(f"\nProcessed {len(result['chunks'])} chunks")
    print(f"Overall Quality: {result['document_analysis']['overall_quality']:.2f}")
    
    for chunk in result['chunks']:
        print(f"\n{chunk['chunk_id']}: {chunk['topic']}")
        print(f"  Coherence: {chunk['scores']['coherence']:.2f}")
        print(f"  Issues: {', '.join(chunk['issues'])}")
    
    print()


def example_custom_parameters():
    """Using custom chunking parameters"""
    print("=" * 60)
    print("EXAMPLE 2: Custom Chunking Parameters")
    print("=" * 60)
    
    text = """
    Machine learning algorithms learn patterns from data without explicit programming.
    Supervised learning uses labeled examples to train predictive models.
    Classification and regression are common supervised learning tasks.
    Unsupervised learning discovers hidden structures in unlabeled data.
    Clustering and dimensionality reduction are unsupervised techniques.
    Reinforcement learning trains agents through trial and error.
    The agent learns optimal actions by receiving rewards and penalties.
    """
    
    # Smaller chunks for granular retrieval
    processor = DocumentProcessor(
        min_chunk_words=30,
        max_chunk_words=80,
        target_chunk_words=50
    )
    
    result = processor.process_document(text)
    
    print(f"\nCreated {len(result['chunks'])} smaller chunks")
    for chunk in result['chunks']:
        word_count = len(chunk['text'].split())
        print(f"  {chunk['chunk_id']}: {word_count} words - {chunk['topic']}")
    
    print()


def example_quality_filtering():
    """Filter chunks by quality scores"""
    print("=" * 60)
    print("EXAMPLE 3: Quality-Based Filtering")
    print("=" * 60)
    
    text = """
    Natural language processing enables computers to understand human language.
    Tokenization breaks text into words or subwords.
    Named entity recognition identifies people, places, and organizations.
    
    It is useful. They are good. This works well.
    
    Sentiment analysis determines the emotional tone of text.
    Machine translation converts text between languages.
    Neural machine translation uses deep learning for better accuracy.
    """
    
    processor = DocumentProcessor()
    result = processor.process_document(text)
    
    # Filter for high-quality chunks
    high_quality = [
        chunk for chunk in result['chunks']
        if (chunk['scores']['coherence'] > 0.7 and
            chunk['scores']['context_completeness'] > 0.7)
    ]
    
    print(f"\nTotal chunks: {len(result['chunks'])}")
    print(f"High-quality chunks: {len(high_quality)}")
    
    print("\nHigh-Quality Chunks:")
    for chunk in high_quality:
        avg_score = sum(chunk['scores'].values()) / 4
        print(f"  {chunk['chunk_id']}: {avg_score:.2f} - {chunk['topic']}")
    
    print("\nLow-Quality Chunks (filtered out):")
    low_quality = [c for c in result['chunks'] if c not in high_quality]
    for chunk in low_quality:
        print(f"  {chunk['chunk_id']}: {chunk['issues']}")
    
    print()


def example_rag_preparation():
    """Prepare data for RAG system"""
    print("=" * 60)
    print("EXAMPLE 4: RAG System Data Preparation")
    print("=" * 60)
    
    text = """
    Retrieval-Augmented Generation combines retrieval and generation.
    The system first retrieves relevant documents from a knowledge base.
    These documents provide context for the language model.
    The model then generates responses based on retrieved information.
    
    Vector databases store document embeddings for efficient retrieval.
    Semantic search finds documents based on meaning, not just keywords.
    This improves the relevance of retrieved context.
    
    RAG systems reduce hallucinations by grounding responses in facts.
    They can access up-to-date information not in training data.
    This makes them ideal for knowledge-intensive applications.
    """
    
    processor = DocumentProcessor()
    result = processor.process_document(text)
    
    # Prepare chunks for RAG
    rag_chunks = []
    for chunk in result['chunks']:
        # Only include chunks with good retrieval characteristics
        if (chunk['scores']['retrieval_usefulness'] > 0.6 and
            chunk['scores']['context_completeness'] > 0.7):
            
            rag_chunks.append({
                'id': chunk['chunk_id'],
                'text': chunk['text'],
                'metadata': {
                    'topic': chunk['topic'],
                    'entities': chunk['entities'],
                    'quality_score': sum(chunk['scores'].values()) / 4
                }
            })
    
    print(f"\nPrepared {len(rag_chunks)} chunks for RAG indexing")
    print("\nChunks ready for vector database:")
    for item in rag_chunks:
        print(f"  {item['id']}: {item['metadata']['topic']}")
        print(f"    Quality: {item['metadata']['quality_score']:.2f}")
        print(f"    Entities: {', '.join(item['metadata']['entities'][:3])}")
    
    print()


def example_document_diagnostics():
    """Comprehensive document quality diagnostics"""
    print("=" * 60)
    print("EXAMPLE 5: Document Quality Diagnostics")
    print("=" * 60)
    
    # Load sample document
    sample_path = Path(__file__).parent / 'sample_document.txt'
    if sample_path.exists():
        text = sample_path.read_text()
    else:
        text = """
        Artificial intelligence encompasses multiple subfields.
        Machine learning enables systems to learn from data.
        Deep learning uses neural networks with many layers.
        Natural language processing helps computers understand text.
        Computer vision allows machines to interpret images.
        Robotics combines AI with physical systems.
        """
    
    processor = DocumentProcessor()
    result = processor.process_document(text)
    
    analysis = result['document_analysis']
    
    print(f"\n📊 DOCUMENT QUALITY REPORT")
    print(f"\nOverall Quality: {analysis['overall_quality']:.2f}")
    print(f"Total Chunks: {len(result['chunks'])}")
    
    print(f"\n⚠️  Structure Problems:")
    for problem in analysis['structure_problems']:
        print(f"  • {problem}")
    
    print(f"\n🎯 Retrieval Risks:")
    for risk in analysis['retrieval_risks']:
        print(f"  • {risk}")
    
    print(f"\n💡 Optimization Opportunities:")
    for opp in analysis['optimization_opportunities']:
        print(f"  • {opp}")
    
    # Score distribution
    coherence_scores = [c['scores']['coherence'] for c in result['chunks']]
    avg_coherence = sum(coherence_scores) / len(coherence_scores)
    
    print(f"\n📈 Score Distribution:")
    print(f"  Average Coherence: {avg_coherence:.2f}")
    print(f"  Chunks with Low Coherence: {sum(1 for s in coherence_scores if s < 0.5)}")
    print(f"  Chunks with High Coherence: {sum(1 for s in coherence_scores if s > 0.8)}")
    
    print()


def example_batch_processing():
    """Process multiple documents"""
    print("=" * 60)
    print("EXAMPLE 6: Batch Document Processing")
    print("=" * 60)
    
    documents = {
        'doc1': "AI transforms healthcare through predictive analytics and diagnostic tools.",
        'doc2': "Machine learning models require large datasets for training.",
        'doc3': "Cloud computing provides scalable infrastructure for AI workloads."
    }
    
    processor = DocumentProcessor()
    results = {}
    
    for doc_id, text in documents.items():
        result = processor.process_document(text)
        results[doc_id] = result
    
    print(f"\nProcessed {len(documents)} documents\n")
    
    for doc_id, result in results.items():
        quality = result['document_analysis']['overall_quality']
        chunks = len(result['chunks'])
        print(f"{doc_id}: {chunks} chunks, quality={quality:.2f}")
    
    print()


def main():
    """Run all examples"""
    examples = [
        example_basic_processing,
        example_custom_parameters,
        example_quality_filtering,
        example_rag_preparation,
        example_document_diagnostics,
        example_batch_processing
    ]
    
    for example in examples:
        try:
            example()
        except Exception as e:
            print(f"Error in {example.__name__}: {e}")
            import traceback
            traceback.print_exc()
    
    print("=" * 60)
    print("All examples completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
