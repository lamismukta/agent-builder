# Research Agent

A research agent that takes a topic, searches the web, and produces a structured briefing with sourced findings ranked by surprise value.

**Architecture:** API with tool use — server-side web search + structured output.

This is an example of what `/build-agent` produces. ~80 lines of Python, one dependency.

## Run it

```bash
export ANTHROPIC_API_KEY=your-key
uv run research.py 'AI agent frameworks compared'
```

## What it shows

- **Server-side web search** — `web_search_20260209` and `web_fetch_20260209` run on Anthropic's infrastructure, no client-side execution
- **Structured output** — `output_config` constrains the response to a JSON schema
- **Adaptive thinking** — `thinking: {"type": "adaptive"}` lets Claude decide when to reason deeply
- **Streaming** — `.stream()` with `.get_final_message()` prevents timeouts on long research
- **Continuation handling** — `pause_turn` stop reason handled for multi-round server-side tool use
