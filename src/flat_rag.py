import os
import glob
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv
import json

load_dotenv()

# We load environment variables from the root folder
QWEN_API_KEY = os.getenv("QWEN_API_KEY")
QWEN_BASE_URL = os.getenv("QWEN_BASE_URL")
# Use the same model as our GraphRAG completion model
QWEN_MODEL_NAME = "qwen-vl-plus"

client = OpenAI(
    api_key=QWEN_API_KEY,
    base_url=QWEN_BASE_URL
)

class FlatRAG:
    def __init__(self, input_dir="./graphrag_workspace/input", cache_path="./graphrag_workspace/cache/flat_rag_cache.json"):
        self.input_dir = input_dir
        self.cache_path = cache_path
        self.chunks = []
        self.embeddings = []
        self._load_or_build_index()

    def _chunk_text(self, text, size=800, overlap=100):
        words = text.split()
        chunks = []
        i = 0
        while i < len(words):
            chunk_words = words[i:i + size]
            chunks.append(" ".join(chunk_words))
            i += size - overlap
            if i >= len(words) - overlap:
                break
        return chunks

    def _get_embedding(self, text):
        resp = client.embeddings.create(
            model="text-embedding-v3",
            input=text
        )
        return resp.data[0].embedding

    def _load_or_build_index(self):
        os.makedirs(os.path.dirname(self.cache_path), exist_ok=True)
        
        if os.path.exists(self.cache_path):
            print("Loading Flat RAG index from cache...")
            with open(self.cache_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.chunks = data["chunks"]
                self.embeddings = [np.array(e) for e in data["embeddings"]]
            return
            
        print("Building Flat RAG index from source documents...")
        files = glob.glob(os.path.join(self.input_dir, "*.txt"))
        
        raw_chunks = []
        for file_path in files:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
            doc_chunks = self._chunk_text(text)
            raw_chunks.extend(doc_chunks)
            
        # Get embeddings in batches to prevent API rate limits
        print(f"Generating embeddings for {len(raw_chunks)} chunks...")
        embeddings = []
        for chunk in raw_chunks:
            emb = self._get_embedding(chunk)
            embeddings.append(emb)
            
        self.chunks = raw_chunks
        self.embeddings = [np.array(e) for e in embeddings]
        
        # Save cache
        with open(self.cache_path, "w", encoding="utf-8") as f:
            json.dump({
                "chunks": self.chunks,
                "embeddings": [e.tolist() for e in self.embeddings]
            }, f)
        print("Flat RAG index successfully cached.")

    def search(self, query, k=3):
        if not self.embeddings:
            return []
            
        query_emb = np.array(self._get_embedding(query))
        
        # Calculate cosine similarity
        similarities = []
        for emb in self.embeddings:
            sim = np.dot(query_emb, emb) / (np.linalg.norm(query_emb) * np.linalg.norm(emb))
            similarities.append(sim)
            
        top_indices = np.argsort(similarities)[::-1][:k]
        return [self.chunks[idx] for idx in top_indices]

    def query(self, query_text):
        retrieved_chunks = self.search(query_text)
        context = "\n---\n".join(retrieved_chunks)
        
        prompt = f"""You are a helpful assistant. Answer the user's question based strictly on the provided context chunks.

Context chunks:
{context}

Question: {query_text}
Answer:"""

        completion = client.chat.completions.create(
            model=QWEN_MODEL_NAME,
            messages=[{"role": "user", "content": prompt}]
        )
        return completion.choices[0].message.content

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run Flat RAG baseline search and generation")
    parser.add_argument("--query", required=True, help="Query text")
    
    args = parser.parse_args()
    rag = FlatRAG()
    res = rag.query(args.query)
    print("\n--- Answer ---")
    print(res)
