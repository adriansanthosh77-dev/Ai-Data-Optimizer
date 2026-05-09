#!/usr/bin/env python3
"""
Command-line interface for AI Data Optimizer
"""

import sys
import argparse
import json
from pathlib import Path
from typing import Optional

from document_processor import DocumentProcessor, process_document_to_json


def load_document(file_path: str) -> str:
    """Load document from file"""
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Handle different file types
    if path.suffix.lower() in ['.txt', '.md']:
        return path.read_text(encoding='utf-8')
    else:
        raise ValueError(f"Unsupported file type: {path.suffix}")


def save_output(data: dict, output_path: Optional[str] = None, pretty: bool = True):
    """Save output to file or print to stdout"""
    json_str = json.dumps(data, indent=2 if pretty else None)
    
    if output_path:
        Path(output_path).write_text(json_str, encoding='utf-8')
        print(f"✓ Output saved to: {output_path}")
    else:
        print(json_str)


def display_summary(data: dict):
    """Display human-readable summary of analysis"""
    doc_analysis = data['document_analysis']
    chunks = data['chunks']
    
    print("\n" + "="*60)
    print("AI DATA OPTIMIZATION REPORT")
    print("="*60)
    
    print(f"\n📊 OVERALL QUALITY: {doc_analysis['overall_quality']:.2f}")
    print(f"📦 TOTAL CHUNKS: {len(chunks)}")
    
    print(f"\n⚠️  STRUCTURE PROBLEMS:")
    for problem in doc_analysis['structure_problems']:
        print(f"  • {problem}")
    
    print(f"\n🎯 RETRIEVAL RISKS:")
    for risk in doc_analysis['retrieval_risks']:
        print(f"  • {risk}")
    
    print(f"\n💡 OPTIMIZATION OPPORTUNITIES:")
    for opp in doc_analysis['optimization_opportunities']:
        print(f"  • {opp}")
    
    print(f"\n📋 CHUNK DETAILS:")
    for chunk in chunks:
        scores = chunk['scores']
        avg_score = sum(scores.values()) / len(scores)
        
        status = "✓" if avg_score >= 0.7 else "⚠" if avg_score >= 0.5 else "✗"
        print(f"\n  {status} {chunk['chunk_id']}: {chunk['topic']}")
        print(f"     Scores: C={scores['coherence']:.2f} B={scores['boundary_quality']:.2f} "
              f"R={scores['retrieval_usefulness']:.2f} Ctx={scores['context_completeness']:.2f}")
        
        if chunk['issues'] != ['none']:
            print(f"     Issues: {', '.join(chunk['issues'])}")
    
    print("\n" + "="*60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='AI Data Observability and Optimization Engine',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process a document and display summary
  python cli.py document.txt --summary
  
  # Process and save JSON output
  python cli.py document.txt -o output.json
  
  # Process with custom chunk parameters
  python cli.py document.txt --min-words 150 --max-words 400
  
  # Process from stdin
  cat document.txt | python cli.py --stdin
        """
    )
    
    parser.add_argument(
        'input_file',
        nargs='?',
        help='Input document file (.txt or .md)'
    )
    
    parser.add_argument(
        '--stdin',
        action='store_true',
        help='Read input from stdin instead of file'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Output file path (default: stdout)'
    )
    
    parser.add_argument(
        '--summary',
        action='store_true',
        help='Display human-readable summary instead of raw JSON'
    )
    
    parser.add_argument(
        '--min-words',
        type=int,
        default=100,
        help='Minimum chunk size in words (default: 100)'
    )
    
    parser.add_argument(
        '--max-words',
        type=int,
        default=300,
        help='Maximum chunk size in words (default: 300)'
    )
    
    parser.add_argument(
        '--target-words',
        type=int,
        default=200,
        help='Target chunk size in words (default: 200)'
    )
    
    parser.add_argument(
        '--pretty',
        action='store_true',
        default=True,
        help='Pretty-print JSON output (default: enabled)'
    )
    
    args = parser.parse_args()
    
    # Validate input
    if not args.stdin and not args.input_file:
        parser.error("Either provide an input file or use --stdin")
    
    try:
        # Load document
        if args.stdin:
            text = sys.stdin.read()
        else:
            text = load_document(args.input_file)
        
        if not text.strip():
            print("ERROR: Empty document", file=sys.stderr)
            sys.exit(1)
        
        # Process document
        processor = DocumentProcessor(
            min_chunk_words=args.min_words,
            max_chunk_words=args.max_words,
            target_chunk_words=args.target_words
        )
        
        result = processor.process_document(text)
        
        # Output results
        if args.summary:
            display_summary(result)
            if args.output:
                save_output(result, args.output, args.pretty)
        else:
            save_output(result, args.output, args.pretty)
        
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"UNEXPECTED ERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
