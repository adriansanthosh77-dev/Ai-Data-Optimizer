#!/usr/bin/env python3
"""
AI Data Optimizer - Comprehensive Demo
Showcases all major features and capabilities
"""

import json
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from document_processor import DocumentProcessor


def print_section(title):
    """Print section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def demo_1_basic_processing():
    """Demo 1: Basic document processing"""
    print_section("DEMO 1: Basic Document Processing")
    
    text = """
    Natural language processing enables computers to understand human text.
    Machine learning models can now process and analyze language at scale.
    These systems are used in chatbots, translation, and content moderation.
    
    Deep learning has revolutionized NLP in recent years.
    Transformer models like BERT and GPT have achieved remarkable results.
    They use attention mechanisms to understand context and relationships.
    """
    
    processor = DocumentProcessor()
    result = processor.process_document(text)
    
    print(f"✓ Processed document into {len(result['chunks'])} chunks")
    print(f"✓ Overall quality: {result['document_analysis']['overall_quality']:.2f}")
    
    for chunk in result['chunks']:
        avg_score = sum(chunk['scores'].values()) / 4
        print(f"\n{chunk['chunk_id']}: {chunk['topic']}")
        print(f"  Average score: {avg_score:.2f}")
        print(f"  Issues: {', '.join(chunk['issues'])}")


def demo_2_quality_scoring():
    """Demo 2: Quality scoring and filtering"""
    print_section("DEMO 2: Quality Scoring & Filtering")
    
    # Document with varying quality
    text = """
    Artificial intelligence transforms healthcare through diagnostic tools.
    Machine learning models analyze medical images with high accuracy.
    These systems assist doctors in identifying diseases early.
    
    It works well. They are good. This is nice.
    
    Clinical decision support systems integrate AI into workflows.
    They provide evidence-based recommendations to clinicians.
    This improves patient outcomes and reduces medical errors.
    """
    
    processor = DocumentProcessor()
    result = processor.process_document(text)
    
    print("Score Breakdown by Chunk:\n")
    
    for chunk in result['chunks']:
        print(f"{chunk['chunk_id']}: {chunk['topic'][:40]}...")
        print(f"  Coherence:           {chunk['scores']['coherence']:.2f}")
        print(f"  Boundary Quality:    {chunk['scores']['boundary_quality']:.2f}")
        print(f"  Retrieval Value:     {chunk['scores']['retrieval_usefulness']:.2f}")
        print(f"  Context Complete:    {chunk['scores']['context_completeness']:.2f}")
        
        avg = sum(chunk['scores'].values()) / 4
        rating = "EXCELLENT" if avg >= 0.8 else "GOOD" if avg >= 0.6 else "NEEDS WORK"
        print(f"  → Rating: {rating} ({avg:.2f})")
        print()
    
    # Filter high quality
    high_quality = [c for c in result['chunks'] if sum(c['scores'].values())/4 > 0.7]
    print(f"✓ {len(high_quality)}/{len(result['chunks'])} chunks meet high quality threshold")


def demo_3_issue_detection():
    """Demo 3: Issue detection and diagnostics"""
    print_section("DEMO 3: Issue Detection & Diagnostics")
    
    # Problematic document
    text = """
    This is about AI. The weather is nice today. I like pizza very much.
    
    Neural networks learn patterns. They use backpropagation for training.
    """
    
    processor = DocumentProcessor()
    result = processor.process_document(text)
    
    print("Detected Issues:\n")
    
    for chunk in result['chunks']:
        if chunk['issues'] != ['none']:
            print(f"{chunk['chunk_id']}:")
            for issue in chunk['issues']:
                print(f"  ⚠ {issue}")
            print(f"  Improvements:")
            for imp in chunk['improvements']:
                print(f"    → {imp}")
            print()
    
    analysis = result['document_analysis']
    print("Document-Level Analysis:")
    print(f"  Overall Quality: {analysis['overall_quality']:.2f}")
    print(f"  Structure Problems:")
    for problem in analysis['structure_problems']:
        print(f"    • {problem}")
    print(f"  Retrieval Risks:")
    for risk in analysis['retrieval_risks']:
        print(f"    • {risk}")


def demo_4_rag_preparation():
    """Demo 4: Preparing chunks for RAG system"""
    print_section("DEMO 4: RAG System Preparation")
    
    text = """
    Retrieval-augmented generation combines search and generation.
    The system retrieves relevant documents from a knowledge base.
    Retrieved context is provided to the language model.
    The model generates responses grounded in factual information.
    
    Vector databases store document embeddings for efficient search.
    Semantic similarity enables finding contextually relevant passages.
    This improves the accuracy of generated responses significantly.
    """
    
    processor = DocumentProcessor(target_chunk_words=150)
    result = processor.process_document(text)
    
    print("RAG Chunk Preparation:\n")
    
    rag_ready = []
    for chunk in result['chunks']:
        retrieval_score = chunk['scores']['retrieval_usefulness']
        context_score = chunk['scores']['context_completeness']
        
        # RAG quality criteria
        if retrieval_score > 0.6 and context_score > 0.7:
            rag_ready.append(chunk)
            print(f"✓ {chunk['chunk_id']} - READY FOR RAG")
            print(f"  Retrieval: {retrieval_score:.2f} | Context: {context_score:.2f}")
            print(f"  Topic: {chunk['topic']}")
            print(f"  Entities: {', '.join(chunk['entities'][:5])}")
        else:
            print(f"✗ {chunk['chunk_id']} - NEEDS IMPROVEMENT")
            print(f"  Retrieval: {retrieval_score:.2f} | Context: {context_score:.2f}")
        print()
    
    print(f"Result: {len(rag_ready)}/{len(result['chunks'])} chunks ready for RAG indexing")


def demo_5_custom_configuration():
    """Demo 5: Custom chunk size configuration"""
    print_section("DEMO 5: Custom Configuration")
    
    text = " ".join([
        "Machine learning enables pattern recognition.",
        "Neural networks consist of interconnected nodes.",
        "Deep learning uses multiple hidden layers.",
        "Training requires large datasets and computing power.",
        "Backpropagation adjusts weights to minimize error.",
        "Optimization algorithms like Adam improve convergence.",
        "Regularization techniques prevent overfitting problems.",
        "Cross-validation assesses model generalization ability."
    ])
    
    print("Testing different chunk size configurations:\n")
    
    configs = [
        {"name": "Small chunks (granular)", "min": 30, "max": 80, "target": 50},
        {"name": "Medium chunks (balanced)", "min": 100, "max": 300, "target": 200},
        {"name": "Large chunks (context-rich)", "min": 200, "max": 500, "target": 350}
    ]
    
    for config in configs:
        processor = DocumentProcessor(
            min_chunk_words=config['min'],
            max_chunk_words=config['max'],
            target_chunk_words=config['target']
        )
        result = processor.process_document(text)
        
        chunk_sizes = [len(c['text'].split()) for c in result['chunks']]
        avg_size = sum(chunk_sizes) / len(chunk_sizes)
        
        print(f"{config['name']}:")
        print(f"  Target: {config['target']} words")
        print(f"  Result: {len(result['chunks'])} chunks")
        print(f"  Average size: {avg_size:.0f} words")
        print(f"  Size range: {min(chunk_sizes)}-{max(chunk_sizes)} words")
        print()


def demo_6_batch_processing():
    """Demo 6: Batch document processing"""
    print_section("DEMO 6: Batch Processing")
    
    documents = {
        "AI_Overview": """
            Artificial intelligence encompasses machine learning and deep learning.
            These technologies enable computers to perform intelligent tasks.
            Applications include computer vision, speech recognition, and robotics.
        """,
        "ML_Basics": """
            Machine learning algorithms learn from data without explicit programming.
            Supervised learning uses labeled examples for training models.
            Unsupervised learning discovers patterns in unlabeled data.
        """,
        "Healthcare_AI": """
            AI transforms healthcare through diagnostic assistance and drug discovery.
            Machine learning models analyze medical images and patient records.
            These systems improve accuracy and efficiency of medical care.
        """
    }
    
    processor = DocumentProcessor()
    results = {}
    stats = {
        'total_chunks': 0,
        'high_quality': 0,
        'avg_quality': []
    }
    
    print("Processing documents:\n")
    
    for doc_name, text in documents.items():
        result = processor.process_document(text)
        results[doc_name] = result
        
        quality = result['document_analysis']['overall_quality']
        chunks = len(result['chunks'])
        
        stats['total_chunks'] += chunks
        stats['avg_quality'].append(quality)
        if quality > 0.7:
            stats['high_quality'] += 1
        
        print(f"✓ {doc_name}")
        print(f"  Chunks: {chunks}")
        print(f"  Quality: {quality:.2f}")
        print()
    
    overall_quality = sum(stats['avg_quality']) / len(stats['avg_quality'])
    print("Batch Statistics:")
    print(f"  Total documents: {len(documents)}")
    print(f"  Total chunks: {stats['total_chunks']}")
    print(f"  High quality docs: {stats['high_quality']}/{len(documents)}")
    print(f"  Average quality: {overall_quality:.2f}")


def demo_7_json_output():
    """Demo 7: JSON output format"""
    print_section("DEMO 7: JSON Output Format")
    
    text = """
    Cloud computing provides on-demand access to computing resources.
    Organizations can scale infrastructure without capital investment.
    This model reduces costs and increases operational flexibility.
    """
    
    processor = DocumentProcessor()
    result = processor.process_document(text)
    
    print("Complete JSON output structure:\n")
    
    # Pretty print JSON
    json_output = json.dumps(result, indent=2)
    
    # Print first 1500 chars
    print(json_output[:1500])
    if len(json_output) > 1500:
        print("...")
        print(f"\n[Truncated - full output is {len(json_output)} characters]")
    
    print("\n✓ Output is valid JSON and machine-readable")
    print("✓ Can be parsed by any JSON-compatible system")


def demo_8_real_world_example():
    """Demo 8: Real-world document processing"""
    print_section("DEMO 8: Real-World Example")
    
    # Check if sample document exists
    sample_path = Path(__file__).parent / 'sample_document.txt'
    
    if sample_path.exists():
        print("Processing sample_document.txt (Healthcare ML article)\n")
        text = sample_path.read_text()
        
        processor = DocumentProcessor()
        result = processor.process_document(text)
        
        analysis = result['document_analysis']
        chunks = result['chunks']
        
        print(f"Document Statistics:")
        print(f"  Total chunks: {len(chunks)}")
        print(f"  Overall quality: {analysis['overall_quality']:.2f}")
        print(f"  Word count: ~{sum(len(c['text'].split()) for c in chunks)} words")
        
        # Score distribution
        coherence_scores = [c['scores']['coherence'] for c in chunks]
        retrieval_scores = [c['scores']['retrieval_usefulness'] for c in chunks]
        
        print(f"\nScore Distribution:")
        print(f"  Avg coherence: {sum(coherence_scores)/len(coherence_scores):.2f}")
        print(f"  Avg retrieval: {sum(retrieval_scores)/len(retrieval_scores):.2f}")
        print(f"  High coherence chunks: {sum(1 for s in coherence_scores if s > 0.8)}")
        print(f"  High retrieval chunks: {sum(1 for s in retrieval_scores if s > 0.7)}")
        
        print(f"\nDocument Analysis:")
        print(f"  Structure problems: {', '.join(analysis['structure_problems'])}")
        print(f"  Retrieval risks: {', '.join(analysis['retrieval_risks'])}")
        print(f"  Opportunities: {', '.join(analysis['optimization_opportunities'])}")
        
        # Sample chunks
        print(f"\nSample High-Quality Chunks:")
        high_quality = sorted(chunks, key=lambda c: sum(c['scores'].values()), reverse=True)[:3]
        for i, chunk in enumerate(high_quality, 1):
            avg_score = sum(chunk['scores'].values()) / 4
            print(f"\n  {i}. {chunk['chunk_id']} (score: {avg_score:.2f})")
            print(f"     Topic: {chunk['topic']}")
            print(f"     Preview: {chunk['text'][:100]}...")
    else:
        print("Sample document not found. Using built-in example instead.\n")
        demo_1_basic_processing()


def main():
    """Run all demos"""
    print("""
    ╔═══════════════════════════════════════════════════════════════════╗
    ║                                                                   ║
    ║        AI Data Observability and Optimization Engine              ║
    ║                  Comprehensive Demo Suite                         ║
    ║                                                                   ║
    ╚═══════════════════════════════════════════════════════════════════╝
    """)
    
    demos = [
        demo_1_basic_processing,
        demo_2_quality_scoring,
        demo_3_issue_detection,
        demo_4_rag_preparation,
        demo_5_custom_configuration,
        demo_6_batch_processing,
        demo_7_json_output,
        demo_8_real_world_example
    ]
    
    for demo in demos:
        try:
            demo()
            input("\n[Press Enter to continue to next demo...]\n")
        except KeyboardInterrupt:
            print("\n\nDemo interrupted by user.")
            break
        except Exception as e:
            print(f"\nError in demo: {e}")
            import traceback
            traceback.print_exc()
    
    print_section("Demo Complete!")
    print("""
    Thank you for exploring the AI Data Optimizer!
    
    Next steps:
    • Read the documentation in docs/
    • Try the CLI: python src/cli.py examples/sample_document.txt
    • Start the API: python src/api_server.py
    • Run tests: pytest tests/
    • Integrate into your project
    
    For more information, see README.md and QUICKSTART.md
    """)


if __name__ == "__main__":
    main()
