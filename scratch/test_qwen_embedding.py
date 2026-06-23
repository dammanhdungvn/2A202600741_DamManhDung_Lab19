import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("QWEN_API_KEY"),
    base_url=os.getenv("QWEN_BASE_URL")
)

try:
    print("Testing chat completion...")
    completion = client.chat.completions.create(
        model=os.getenv("QWEN_MODEL_NAME"),
        messages=[{"role": "user", "content": "Hello!"}]
    )
    print("Chat response:", completion.choices[0].message.content)
    
    print("\nTesting embeddings with text-embedding-v3...")
    emb = client.embeddings.create(
        model="text-embedding-v3",
        input="Hello world"
    )
    print("Embedding vector length:", len(emb.data[0].embedding))
except Exception as e:
    print("Error:", e)
