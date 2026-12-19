"""Manual check that your API key and model work. Run: python -m scripts.smoke_llm"""
from app.llm import LLMClient

if __name__ == "__main__":
    client = LLMClient()
    reply = client.chat([{"role": "user", "content": "Reply with exactly: pong"}])
    print(f"Model: {reply.model}")
    print(f"Reply: {reply.text}")
    print(f"Tokens: {reply.prompt_tokens} in / {reply.completion_tokens} out")
    print(f"Latency: {reply.latency_s:.2f}s")