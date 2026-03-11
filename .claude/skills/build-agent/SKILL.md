---
name: build-agent
description: "Build a working AI agent from idea to running code in one conversation. Walks through what you need, picks the right architecture, and generates a complete project. Use when someone says 'build me an agent', 'I want an AI that does X', or anything about creating a new AI-powered tool."
---

# /build-agent — Build an AI Agent

Interview the founder, figure out what they actually need, pick the right architecture, and generate a complete runnable project.

---

## Phase 1: Value Proposition

Understand the problem and who it's for. Ask ONE question at a time.

Start with:
> "What do you want this to do? Walk me through a specific example — what triggers it, what happens, what's the output?"

Early in this phase, offer:
> "If you have a YC application or pitch doc, you can paste it or point me to the file — helps me get context."

If they share a YC app or doc, read it and extract: problem, user, solution, traction, and open questions. Use it as context — don't re-ask things it already answers.

Then fill in what's missing:
- "Who is this for? Just you, your team, or end users?"
- "What do they do today without this? What's broken about that?"

**Narrow the scope.** YC apps describe a broad vision — the agent they want to build today might be one slice of that. Ask: "Is this the problem you'd like to work on now, or a separate part of it?" Get specific about the scope of THIS agent.

Move on when you understand: the user, the pain, the trigger, and the expected output.

---

## Phase 2: Integrations

Based on what you already know, PROPOSE what tools and integrations the agent likely needs. Then ask about gaps.

Start with:
> "Based on what you've described, I think this needs: [list tools and why]. Does that sound right? Anything I'm missing — other services, data sources, or APIs it should connect to?"

Tool mapping:
- Files → Read, Write, Edit, Glob, Grep
- Web → WebSearch, WebFetch
- Shell → Bash
- External services → custom tools (MCP servers)

Only ask follow-up questions about things you genuinely can't infer. Don't re-ask about what's obvious from Phase 1.

---

## Phase 3: Why Agent?

Now that you know WHAT it needs to do and WHAT it connects to, determine the right architecture. Push back if it's overengineered.

- No tools, predictable path → **single API call**
- Tools, but steps are fixed → **API with tool use** (workflow)
- Dynamic decisions, multiple tools, variable path → **Agent SDK**

Be honest. If a single call suffices, say so. Don't build an agent when a prompt will do.

Tell them what you'd recommend and why. Also ask about autonomy:
> "Should this run to completion on its own, or check with the user at key points?"

---

## Phase 4: Product Context

Nail down constraints, edge cases, and success criteria.

- "What does success look like? How will you know the output is good?"
- "What could go wrong? What should the agent absolutely NOT do?"
- "Any constraints? Rate limits, cost sensitivity, privacy requirements?"

---

## Phase 5: Build

**Before writing any code, invoke the `/claude-api` skill.** It provides current API patterns, correct model IDs, and schema requirements.

### Choose where to build

Ask:
> "Where should I create this project? I can put it in `projects/<name>/` here, or give me a path and I'll set up a fresh directory (e.g. `~/Projects/my-agent`)."

- If they give a path, create the directory and `git init` it after generating files.
- If they say "here" or don't care, use `projects/<name>/`.

### Confirm the spec

Present a short summary before building:

> "Here's what I'm going to build:
> - **Name:** `kebab-case-name`
> - **What it does:** [one sentence]
> - **Architecture:** [single call / API + tools / Agent SDK] — [why]
> - **Tools:** [list]
> - **Guardrails:** [list]
>
> Ready, or should we change anything?"

Wait for confirmation.

### Generate the project

Create a complete project:

```
<name>/
├── README.md
├── pyproject.toml
├── .env.example          ← ANTHROPIC_API_KEY=your-key-here
└── <entry_point>.py      ← named after what it does
```

**Architecture-specific patterns** — see `references/architecture.md` for full code templates.

### Code defaults

- Model: `claude-opus-4-6` (downgrade only if founder asks for speed/cost)
- Thinking: `{"type": "adaptive"}` — never use `budget_tokens` on Opus/Sonnet 4.6
- Stream long responses: `.stream()` with `.get_final_message()`
- Structured output: `output_config={"format": {...}}` — never `output_format`
- Never hardcode API keys

### Run it

Run the generated project. Fix every error. Show the founder the actual output — don't just say "it works."

```bash
uv run <entry_point>.py [test args]
```

---

## Phase 6: Hand Off

Present what you built:

```
## Done.

### What I built
[2-3 sentences. What it does, input, output.]

### How to run it
```bash
export ANTHROPIC_API_KEY=your-key
uv run <entry_point>.py [args]
```

### What to check
- [ ] [Does the output quality match expectations?]
- [ ] [Edge case to watch for]

### Files
| File | What it does |
|------|-------------|
| `<entry_point>.py` | [one line] |
| `pyproject.toml` | Dependencies |
```

---

## Tips

- **Impatient founder?** If they say "just build it", skip to Phase 5 with what you know. Note gaps.
- **Don't over-agent.** Most things are a single API call or a workflow. Agent SDK is for genuinely open-ended tasks.
- **Custom tools need TODO stubs.** Generate the structure, mark implementations as TODO, tell the founder what to fill in.
