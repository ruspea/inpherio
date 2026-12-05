# Inpherio with Haystack

[Haystack](https://haystack.deepset.ai) builds LLM pipelines and agents. Inpherio's API is
OpenAI-compatible, so Haystack's own OpenAI components work with it: point them at
`https://inpherio.co.uk/v1` and use your Inpherio key. No extra package.

```bash
pip install haystack-ai
export INPHERIO_API_KEY=inf_live_...
```

```python
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.components.embedders import OpenAITextEmbedder
from haystack.dataclasses import ChatMessage
from haystack.utils import Secret

key = Secret.from_env_var("INPHERIO_API_KEY")
base = "https://inpherio.co.uk/v1"

chat = OpenAIChatGenerator(api_key=key, api_base_url=base, model="Llama-3.2-3B-Instruct-Q4_K_M")
print(chat.run([ChatMessage.from_user("What is Haystack?")])["replies"][0].text)

embedder = OpenAITextEmbedder(api_key=key, api_base_url=base, model="Qwen3-Embedding-0.6B-Q8_0")
print(len(embedder.run("hello")["embedding"]))
```

Streaming (`streaming_callback`), tool calling (`tools=[...]`) and `OpenAIDocumentEmbedder` work the
same way. [`example.py`](example.py) checks all of them and runs a small RAG pipeline:

```bash
INPHERIO_API_KEY=inf_live_... python example.py
```

Any model on the marketplace works by name. See them at https://inpherio.co.uk/models, or
`GET https://inpherio.co.uk/v1/models` with your key. Tool calling works on models tagged `tools`.

Prompts are processed on the serving host's machine; hosts are bound not to log them
(https://inpherio.co.uk/security). A model that is cold on its host can take a few seconds the first time.
