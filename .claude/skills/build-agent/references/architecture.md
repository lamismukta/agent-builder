# Architecture Patterns

Three tiers. Start simple, only add complexity when genuinely required.

---

## Single API Call

One prompt in, one response out. Solves more than you'd expect.

```python
import sys
import anthropic

client = anthropic.Anthropic()

SYSTEM_PROMPT = """Your system prompt here."""

def run(user_input: str) -> str:
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_input}],
    )
    return next((b.text for b in response.content if b.type == "text"), "")

if __name__ == "__main__":
    print(run(" ".join(sys.argv[1:])))
```

Dependencies: `anthropic>=0.40.0`

**When to use:** Classification, summarization, extraction, Q&A, generation — anything with a predictable path and no tool needs.

---

## API with Tool Use (Workflow)

Claude calls tools you define. The Tool Runner handles the loop automatically.

```python
from anthropic import Anthropic, beta_tool

client = Anthropic()

@beta_tool
def my_tool(param: str) -> str:
    """Tool description."""
    return result

response = client.beta.messages.tool_runner(
    model="claude-opus-4-6",
    max_tokens=4096,
    tools=[my_tool],
    messages=[{"role": "user", "content": prompt}],
)
```

Dependencies: `anthropic>=0.40.0`

**Server-side tools** (web search, code execution) — no client-side execution needed:

```python
tools = [
    {"type": "web_search_20260209", "name": "web_search"},
    {"type": "web_fetch_20260209", "name": "web_fetch"},
    {"type": "code_execution_20260120", "name": "code_execution"},
]
```

**Structured output** — constrain the response to a JSON schema:

```python
response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=4096,
    messages=[{"role": "user", "content": prompt}],
    output_config={"format": {"type": "json_schema", "schema": your_schema}},
    # Schema must have "additionalProperties": false on every object type
)
```

**When to use:** The model needs to take actions (search, compute, fetch data) but the steps are predictable.

---

## Agent SDK

Full agent with built-in tools for file, web, and terminal access.

```python
import anyio
from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage

async def main():
    async for message in query(
        prompt=task,
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Glob", "Grep"],
            system_prompt=SYSTEM_PROMPT,
            permission_mode="default",
            max_turns=10,
        )
    ):
        if isinstance(message, ResultMessage):
            print(message.result)

anyio.run(main)
```

Dependencies: `claude-agent-sdk`

**Custom tools** via MCP:

```python
from claude_agent_sdk import tool, create_sdk_mcp_server, ClaudeSDKClient, ClaudeAgentOptions

@tool("tool_name", "Description", {"param": str})
async def my_tool(args):
    return {"content": [{"type": "text", "text": "result"}]}

server = create_sdk_mcp_server("custom-tools", tools=[my_tool])
```

**When to use:** Dynamic decisions, multiple tools, variable paths. The model decides its own trajectory. Don't use this when a workflow suffices.

---

## Decision Tree

```
What does your agent need?

1. No tools, predictable path
   └── Single API call

2. Tools, but steps are fixed
   └── API with tool use (workflow)

3. Dynamic decisions, model chooses its path
   └── Agent SDK
```

## Defaults

- Model: `claude-opus-4-6` — downgrade only if asked
- Thinking: `{"type": "adaptive"}` — never `budget_tokens` on Opus/Sonnet 4.6
- Stream long responses: `.stream()` with `.get_final_message()`
- Structured output: `output_config={"format": {...}}` — never `output_format`
- Never hardcode API keys
