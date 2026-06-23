import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("QWEN_API_KEY"),
    base_url=os.getenv("QWEN_BASE_URL")
)

models = [
    "qwen-plus",
    "qwen-turbo",
    "qwen2.5-7b-instruct",
    "qwen2.5-72b-instruct",
    "qwen2.5-3b-instruct",
]

for model in models:
    try:
        print(f"Testing model: {model}")
        completion = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Hello!"}],
            max_tokens=10
        )
        print(f"-> SUCCESS: {completion.choices[0].message.content}\n")
    except Exception as e:
        print(f"-> FAILED: {e}\n")
