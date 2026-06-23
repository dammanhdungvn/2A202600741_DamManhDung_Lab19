import os
import argparse
import sys

# Add src/ to system path so we can import modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

from cleaner import clean_dataset
from visualizer import generate_visualization
from evaluator import run_benchmark
from flat_rag import FlatRAG

def main():
    parser = argparse.ArgumentParser(description="GraphRAG & Flat RAG Pipeline Controller CLI")
    subparsers = parser.add_subparsers(dest="command", required=True, help="Sub-commands")
    
    # 1. Clean command
    clean_parser = subparsers.add_parser("clean", help="Clean dataset and extract 15 clean files")
    clean_parser.add_argument("--dataset", default="./dataset", help="Dataset folder path")
    clean_parser.add_argument("--output", default="./graphrag_workspace/input", help="Cleaned output folder")
    
    # 2. Visualize command
    viz_parser = subparsers.add_parser("visualize", help="Visualize output Parquet graph index using NetworkX")
    viz_parser.add_argument("--workspace", default="./graphrag_workspace", help="GraphRAG workspace path")
    viz_parser.add_argument("--output", default="./specs/001-graphrag-pipeline/graph_visualization.png", help="Output image file path")
    
    # 3. Query command
    query_parser = subparsers.add_parser("query", help="Query the RAG systems")
    query_parser.add_argument("--engine", choices=["flat", "local", "global"], required=True, help="Search engine engine")
    query_parser.add_argument("query_text", help="The question/query string")
    
    # 4. Evaluate command
    eval_parser = subparsers.add_parser("evaluate", help="Run benchmark evaluation over 20 questions")
    eval_parser.add_argument("--questions", default="./specs/001-graphrag-pipeline/questions.json", help="Path to questions file")
    eval_parser.add_argument("--output", default="./specs/001-graphrag-pipeline/benchmark_report.md", help="Output path for report")
    
    args = parser.parse_args()
    
    if args.command == "clean":
        clean_dataset(args.dataset, args.output)
    elif args.command == "visualize":
        generate_visualization(args.workspace, args.output)
    elif args.command == "query":
        if args.engine == "flat":
            rag = FlatRAG()
            res = rag.query(args.query_text)
            print("\n--- Flat RAG Answer ---")
            print(res)
        else:
            # Run GraphRAG query command
            from evaluator import run_graphrag_query
            ans, latency = run_graphrag_query(args.query_text, method=args.engine)
            print(f"\n--- GraphRAG {args.engine.capitalize()} Answer ({latency:.2f}s) ---")
            print(ans)
    elif args.command == "evaluate":
        run_benchmark(args.questions, args.output)

if __name__ == "__main__":
    main()
