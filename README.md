# Agent Builder

A Claude Code skill that builds you a working AI agent in one conversation. Describe what you want, and it walks through your spec, picks the right architecture, and generates a complete runnable project on top of the Claude API.

## Quick Start

```bash
git clone https://github.com/lamismukta/agent-builder.git
cd agent-builder
claude
```

Then run `/build-agent`.

## What happens

Claude walks you through a short interview:

1. **What does it do?** — You describe the problem. Paste your YC app if you have one.
2. **What does it connect to?** — Claude proposes the tools and integrations it needs.
3. **What architecture?** — Single API call, tool use workflow, or full agent. Claude picks the simplest thing that works.
4. **Guardrails** — What should the agent not do? Constraints, edge cases.
5. **Build** — Claude generates the project, runs it, shows you the output.

You walk away with a working agent you can run with `uv run <your-agent>.py`.

## What it builds on

- [Claude API](https://platform.claude.com/docs/en/home) — Messages API, server-side web search, code execution, structured outputs
- [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python) — for agents that need file, web, or terminal access
- Correct model IDs, adaptive thinking, tool runner patterns — the current best practices, not stale examples

## Example

`examples/research-agent/` is a complete agent built by this skill — a research agent that takes a topic, searches the web, and produces a structured briefing. ~80 lines of Python.

```bash
cd examples/research-agent
export ANTHROPIC_API_KEY=your-key
uv run research.py 'AI agent frameworks compared'
```

## Prerequisites

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) — `npm install -g @anthropic-ai/claude-code`
- `ANTHROPIC_API_KEY` — [get one here](https://console.anthropic.com)
- Python 3.11+
- [`uv`](https://docs.astral.sh/uv/) recommended — `curl -LsSf https://astral.sh/uv/install.sh | sh`

## Architecture Tiers

The skill picks the right tier based on what your agent needs:

| Tier | When | Example |
|------|------|---------|
| **Single API call** | No tools, predictable path | Classifier, summarizer, extractor |
| **API + tool use** | Tools needed, fixed steps | Research agent, data pipeline |
| **Agent SDK** | Dynamic decisions, open-ended | Code reviewer, multi-step automation |

Most agents are a single API call or a workflow. The skill won't over-engineer.
