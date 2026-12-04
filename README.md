# Inpherio integrations

Inpherio is an open marketplace for AI inference: open models served by independent hosts,
called through **one OpenAI-compatible API**, priced in pounds.

- Base URL: `https://inpherio.co.uk/v1`
- Get a key: https://inpherio.co.uk/register
- Models and prices: https://inpherio.co.uk/models
- Status: https://inpherio.co.uk/status

## Quick start

```bash
curl https://inpherio.co.uk/v1/chat/completions \
  -H "Authorization: Bearer $INPHERIO_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "qwen3:8b", "messages": [{"role": "user", "content": "Hello"}]}'
```

Any OpenAI client works. Set the base URL to `https://inpherio.co.uk/v1` and use your Inpherio key.

## What's here

| Folder | What |
|---|---|
| `integrations/` | Setup guides and packages for tools (Open WebUI, LibreChat, LiteLLM, OpenCode, Continue, Cline, Roo Code, LobeChat, Vercel AI SDK, LangChain, Haystack, Pydantic AI, Dify, Flowise) |
| `sdk/` | Small Python and TypeScript clients |
| `examples/` | Runnable examples: chat, streaming, embeddings, RAG, speech |
| `documentation/` | The integration guides, also published at inpherio.co.uk |
| `provider-metadata/` | Logos and a model catalogue snapshot for provider lists |

## What's NOT here

This repository contains only code that **calls** Inpherio's public API. The Inpherio connector
(the software hosts run), the router, and the platform itself are not open source and never go in
this repository. A CI check enforces that.

## Privacy

Prompts are processed on the machine of the independent host serving your request. Hosts are
bound by our terms not to log or keep them. See https://inpherio.co.uk/security.

## Licence

MIT. Applies to the code in this repository only.
