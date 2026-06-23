import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("QWEN_API_KEY"),
    base_url=os.getenv("QWEN_BASE_URL")
)

models = [
    "qwen-long",
    "qwen-max",
    "qwen-max-latest",
    "qwen-turbo-latest",
    "qwen-plus-latest",
    "qwen1.5-14b-chat",
    "qwen1.5-7b-chat",
    "qwen-vl-max",
    "qwen-vl-plus",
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
