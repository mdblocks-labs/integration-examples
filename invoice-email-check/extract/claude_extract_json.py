"""claude_extract_json.py — extract JSON that matches a schema from a document, with Claude."""
import json

import anthropic


def run(document, schema, instructions, model, effort, base_url):
    text = document if isinstance(document, str) else json.dumps(document, indent=2, ensure_ascii=False)
    client = anthropic.Anthropic(base_url=base_url)  # reads ANTHROPIC_API_KEY
    response = client.beta.messages.create(
        model=model,
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}},
        messages=[{"role": "user", "content": f"{instructions}\n\n<document>\n{text}\n</document>"}],
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("Claude declined to read this document")
    if response.stop_reason == "max_tokens":
        raise RuntimeError("Claude's answer was cut off at max_tokens")
    answer = next(block.text for block in response.content if block.type == "text")
    return {"data": json.loads(answer)}
