"""Inpherio with Haystack: chat, streaming, tool calling, embeddings and a small RAG pipeline.

    pip install haystack-ai
    INPHERIO_API_KEY=inf_live_... python example.py

Uses Haystack's own OpenAI components pointed at Inpherio's OpenAI-compatible API: no extra package."""
import os
import sys

from haystack import Document, Pipeline
from haystack.components.builders import ChatPromptBuilder
from haystack.components.embedders import OpenAIDocumentEmbedder, OpenAITextEmbedder
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.components.retrievers.in_memory import InMemoryEmbeddingRetriever
from haystack.dataclasses import ChatMessage
from haystack.document_stores.in_memory import InMemoryDocumentStore
from haystack.tools import Tool
from haystack.utils import Secret

if not os.environ.get("INPHERIO_API_KEY"):
    sys.exit("Set INPHERIO_API_KEY to your Inpherio key.")

BASE = os.environ.get("INPHERIO_API_BASE", "https://inpherio.co.uk/v1")
KEY = Secret.from_env_var("INPHERIO_API_KEY")
CHAT = os.environ.get("INPHERIO_CHAT_MODEL", "Llama-3.2-3B-Instruct-Q4_K_M")
EMBED = os.environ.get("INPHERIO_EMBED_MODEL", "Qwen3-Embedding-0.6B-Q8_0")
ok = True


def report(name, passed, detail=""):
    global ok
    ok &= bool(passed)
    print(("PASS " if passed else "FAIL ") + name + (f"  ({detail})" if detail else ""))


# 1. Chat
chat = OpenAIChatGenerator(api_key=KEY, api_base_url=BASE, model=CHAT, generation_kwargs={"max_tokens": 20})
reply = chat.run([ChatMessage.from_user("Reply with the single word: pong")])["replies"][0]
report("chat", "pong" in (reply.text or "").lower(), reply.text)

# 2. Streaming
pieces = []
streamer = OpenAIChatGenerator(api_key=KEY, api_base_url=BASE, model=CHAT, generation_kwargs={"max_tokens": 30},
                               streaming_callback=lambda chunk: pieces.append(chunk.content))
streamer.run([ChatMessage.from_user("Count to three.")])
report("streaming", len(pieces) > 1, f"{len(pieces)} chunks")

# 3. Tool calling
weather = Tool(name="get_weather", description="Get the weather for a city",
               parameters={"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]},
               function=lambda city: f"Sunny in {city}")
tool_reply = OpenAIChatGenerator(api_key=KEY, api_base_url=BASE, model=CHAT, tools=[weather],
                                 generation_kwargs={"max_tokens": 200}).run(
    [ChatMessage.from_user("What's the weather in Paris? Use the tool.")])["replies"][0]
calls = tool_reply.tool_calls
report("tool calling", calls and calls[0].tool_name == "get_weather", calls[0].arguments if calls else "no tool call")

# 4. Embeddings + a small RAG pipeline
store = InMemoryDocumentStore()
docs = [Document(content="Inpherio is a UK marketplace where people sell AI inference from their own GPUs and Macs."),
        Document(content="Haystack is an open-source framework for building LLM applications."),
        Document(content="The Eiffel Tower is in Paris.")]
embedded = OpenAIDocumentEmbedder(api_key=KEY, api_base_url=BASE, model=EMBED).run(docs)["documents"]
store.write_documents(embedded)
report("embeddings", all(d.embedding for d in embedded), f"{len(embedded[0].embedding)} dimensions")

template = [ChatMessage.from_user("Answer from the context only.\nContext:\n{% for d in documents %}- {{ d.content }}\n{% endfor %}\n"
                                  "Question: {{ question }}")]
rag = Pipeline()
rag.add_component("embedder", OpenAITextEmbedder(api_key=KEY, api_base_url=BASE, model=EMBED))
rag.add_component("retriever", InMemoryEmbeddingRetriever(document_store=store, top_k=1))
rag.add_component("prompt", ChatPromptBuilder(template=template, required_variables=["question", "documents"]))
rag.add_component("llm", OpenAIChatGenerator(api_key=KEY, api_base_url=BASE, model=CHAT, generation_kwargs={"max_tokens": 60}))
rag.connect("embedder.embedding", "retriever.query_embedding")
rag.connect("retriever.documents", "prompt.documents")
rag.connect("prompt.prompt", "llm.messages")
q = "What does Inpherio let people sell?"
out = rag.run({"embedder": {"text": q}, "prompt": {"question": q}}, include_outputs_from={"retriever"})
top = out["retriever"]["documents"][0].content
answer = out["llm"]["replies"][0].text
report("RAG pipeline", "Inpherio" in top and answer, f"retrieved: {top[:40]}… · answer: {answer.strip()[:60]}")

sys.exit(0 if ok else 1)
