"""Check Inpherio through LiteLLM: chat, streaming, tools and embeddings.

    INPHERIO_API_KEY=inf_live_... python check.py

Works with any LiteLLM version (uses the OpenAI-compatible route). Prints one line per check."""
import os
import sys

import litellm

KEY = os.environ.get("INPHERIO_API_KEY")
if not KEY:
    sys.exit("Set INPHERIO_API_KEY to your Inpherio key.")
BASE = os.environ.get("INPHERIO_API_BASE", "https://inpherio.co.uk/v1")
CHAT = os.environ.get("INPHERIO_CHAT_MODEL", "Llama-3.2-3B-Instruct-Q4_K_M")
EMBED = os.environ.get("INPHERIO_EMBED_MODEL", "Qwen3-Embedding-0.6B-Q8_0")
kw = {"api_base": BASE, "api_key": KEY}
ok = True


def report(name, passed, detail=""):
    global ok
    ok &= passed
    print(("PASS " if passed else "FAIL ") + name + (f"  ({detail})" if detail else ""))


r = litellm.completion(model="openai/" + CHAT, messages=[{"role": "user", "content": "Reply with the single word: pong"}],
                       max_tokens=10, **kw)
report("chat", "pong" in (r.choices[0].message.content or "").lower(), r.choices[0].message.content)

chunks = list(litellm.completion(model="openai/" + CHAT, messages=[{"role": "user", "content": "Count to three."}],
                                 max_tokens=20, stream=True, stream_options={"include_usage": True}, **kw))
report("streaming with usage", bool(chunks) and getattr(chunks[-1], "usage", None) is not None, f"{len(chunks)} chunks")

tools = [{"type": "function", "function": {"name": "get_weather", "description": "Get the weather for a city",
          "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}}]
r = litellm.completion(model="openai/" + CHAT, messages=[{"role": "user", "content": "What's the weather in Paris? Use the tool."}],
                       tools=tools, max_tokens=200, **kw)
tc = r.choices[0].message.tool_calls
report("tool calling", bool(tc) and tc[0].function.name == "get_weather", tc[0].function.arguments if tc else "no tool call")

e = litellm.embedding(model="openai/" + EMBED, input=["hello world"], **kw)
report("embeddings", len(e.data[0]["embedding"]) > 0, f"{len(e.data[0]['embedding'])} dimensions")

sys.exit(0 if ok else 1)
