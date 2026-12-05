# Inpherio with LiteLLM

[LiteLLM](https://github.com/BerriAI/litellm) calls 100+ LLM APIs with one interface. Inpherio
works with it two ways.

## 1. Today, with any LiteLLM version (OpenAI-compatible)

```python
import litellm

r = litellm.completion(
    model="openai/Llama-3.2-3B-Instruct-Q4_K_M",
    api_base="https://inpherio.co.uk/v1",
    api_key="inf_live_...",           # your Inpherio key
    messages=[{"role": "user", "content": "Hello"}],
)
```

## 2. With the built-in `inpherio/` provider (once the LiteLLM PR is merged)

```bash
export INPHERIO_API_KEY=inf_live_...
```

```python
import litellm

r = litellm.completion(model="inpherio/Llama-3.2-3B-Instruct-Q4_K_M",
                       messages=[{"role": "user", "content": "Hello"}])
e = litellm.embedding(model="inpherio/Qwen3-Embedding-0.6B-Q8_0", input=["hello"])
```

Any model on the marketplace works by name: `inpherio/<model id>`. See every live model at
https://inpherio.co.uk/models, or list the ones your key can reach:

```bash
curl https://inpherio.co.uk/v1/models -H "Authorization: Bearer $INPHERIO_API_KEY"
```

### LiteLLM proxy (`config.yaml`)

```yaml
model_list:
  - model_name: llama-3b
    litellm_params:
      model: inpherio/Llama-3.2-3B-Instruct-Q4_K_M
      api_key: os.environ/INPHERIO_API_KEY
  - model_name: embeddings
    litellm_params:
      model: inpherio/Qwen3-Embedding-0.6B-Q8_0
      api_key: os.environ/INPHERIO_API_KEY
```

## What works

| | |
|---|---|
| Chat completions, streaming (with usage) | yes |
| Tool / function calling | on models tagged `tools` at /models |
| Embeddings | yes |
| `/v1/responses`, `/v1/messages` (via LiteLLM's bridge) | yes |
| Cost tracking | LiteLLM's price list has the most-served models; prices on Inpherio are set by each host, so the list holds the highest current price |

## Good to know

- Inpherio is a marketplace: open models served by independent hosts. Prompts are processed on
  the serving host's machine, and hosts are bound not to log them. See https://inpherio.co.uk/security.
- A model that is cold on its host can take several seconds to answer the first time.
- Prices are in pounds; LiteLLM's price list shows them converted to US dollars.

## Check your setup

```bash
pip install litellm
INPHERIO_API_KEY=inf_live_... python check.py
```
