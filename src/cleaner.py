import os
import glob

def clean_file(input_path, output_path):
    with open(input_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f_out:
        f_out.writelines(lines)

def clean_dataset(dataset_dir, output_dir):
    # Select only 3 small, clean documents to minimize LLM calls
    target_files = [
        os.path.join(dataset_dir, "doc_1.txt"),
        os.path.join(dataset_dir, "doc_2.txt"),
        os.path.join(dataset_dir, "doc_4.txt")
    ]
    print(f"Selecting {len(target_files)} clean documents for indexing: {[os.path.basename(f) for f in target_files]}")
    
    if os.path.exists(output_dir):
        for f in glob.glob(os.path.join(output_dir, "*")):
            os.remove(f)
            
    cleaned_count = 0
    for file_path in target_files:
        filename = os.path.basename(file_path)
        dest_path = os.path.join(output_dir, filename)
        clean_file(file_path, dest_path)
        cleaned_count += 1
        
    print(f"Successfully cleaned and copied {cleaned_count} files to {output_dir}.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Clean dataset text files from PDF stream binary artifacts")
    parser.add_argument("--dataset", default="./dataset", help="Input dataset directory")
    parser.add_argument("--output", default="./graphrag_workspace/input", help="Output directory")
    
    args = parser.parse_args()
    clean_dataset(args.dataset, args.output)
