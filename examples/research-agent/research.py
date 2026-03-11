"""
Research agent — takes a topic and produces a structured briefing
using Claude's server-side web search.

Built by /build-agent as an example of the "API with tool use" architecture.
"""

import json
import sys

import anthropic

SYSTEM_PROMPT = """You are a research analyst. Given a topic, search the web
thoroughly and produce a structured briefing. Focus on:
- Recent developments (last 3 months)
- Key players and their positions
- Contrarian or surprising takes
- Primary sources over summaries

Be specific. Cite everything."""

OUTPUT_SCHEMA = {
    "type": "json_schema",
    "schema": {
        "type": "object",
        "properties": {
            "topic": {"type": "string"},
            "summary": {
                "type": "string",
                "description": "2-3 sentence overview of the current state",
            },
            "key_findings": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "finding": {"type": "string"},
                        "source": {"type": "string"},
                        "surprise_level": {
                            "type": "string",
                            "enum": ["expected", "notable", "surprising"],
                        },
                    },
                    "required": ["finding", "source", "surprise_level"],
                    "additionalProperties": False,
                },
            },
            "open_questions": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Unresolved questions worth investigating further",
            },
        },
        "required": ["topic", "summary", "key_findings", "open_questions"],
        "additionalProperties": False,
    },
}


def research(topic: str) -> dict:
    client = anthropic.Anthropic()

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        thinking={"type": "adaptive"},
        tools=[
            {"type": "web_search_20260209", "name": "web_search"},
            {"type": "web_fetch_20260209", "name": "web_fetch"},
        ],
        output_config={"format": OUTPUT_SCHEMA},
        messages=[{"role": "user", "content": f"Research this topic: {topic}"}],
    ) as stream:
        response = stream.get_final_message()

    # Handle pause_turn — server-side tools may need continuation
    messages = [
        {"role": "user", "content": f"Research this topic: {topic}"},
        {"role": "assistant", "content": response.content},
    ]
    continuations = 0
    while response.stop_reason == "pause_turn" and continuations < 5:
        continuations += 1
        with client.messages.stream(
            model="claude-opus-4-6",
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            thinking={"type": "adaptive"},
            tools=[
                {"type": "web_search_20260209", "name": "web_search"},
                {"type": "web_fetch_20260209", "name": "web_fetch"},
            ],
            output_config={"format": OUTPUT_SCHEMA},
            messages=messages,
        ) as stream:
            response = stream.get_final_message()
        messages = [
            {"role": "user", "content": f"Research this topic: {topic}"},
            {"role": "assistant", "content": response.content},
        ]

    text = next((b for b in response.content if b.type == "text"), None)
    if text:
        return json.loads(text.text)
    return {"topic": topic, "summary": "", "key_findings": [], "open_questions": []}


def main():
    if len(sys.argv) < 2:
        print("Usage: uv run research.py 'your topic'")
        print("\nExample:")
        print("  uv run research.py 'AI agent frameworks compared'")
        sys.exit(1)

    topic = " ".join(sys.argv[1:])
    print(f"Researching: {topic}\n")

    result = research(topic)

    print(f"## {result['topic']}\n")
    print(f"{result['summary']}\n")
    print(f"### Findings\n")
    for i, f in enumerate(result["key_findings"], 1):
        icon = {"expected": "·", "notable": "→", "surprising": "⚡"}[f["surprise_level"]]
        print(f"  {icon} {f['finding']}")
        print(f"    Source: {f['source']}\n")
    if result["open_questions"]:
        print("### Open Questions\n")
        for q in result["open_questions"]:
            print(f"  ? {q}")


if __name__ == "__main__":
    main()
