"""One-off DeepSeek smoke test (not part of the product)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config
from openai import OpenAI

client = OpenAI(api_key=config.LLM_API_KEY, base_url=config.LLM_BASE_URL)
r = client.chat.completions.create(
    model=config.LLM_MODEL,
    messages=[{"role": "user", "content": "Reply with exactly: ReportLens LLM OK"}],
    max_tokens=20,
)
print("model:", r.model)
print("reply:", r.choices[0].message.content)
