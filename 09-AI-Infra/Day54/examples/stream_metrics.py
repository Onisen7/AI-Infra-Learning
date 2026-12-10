"""Measure the first nonempty streamed text fragment and completion time."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import sys
from time import perf_counter
from urllib.request import urlopen

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day51" / "examples"))
from chat_probe import completion_request


@dataclass(frozen=True)
class StreamResult:
    first_ms: float
    total_ms: float
    prompt_tokens: int
    output_tokens: int
    text: str


def event_data(lines):
    parts = []
    for raw in lines:
        line = raw.decode("utf-8").rstrip("\r\n")
        if not line:
            if parts:
                yield "\n".join(parts)
                parts.clear()
        elif line.startswith("data:"):
            parts.append(line[5:].removeprefix(" "))
    if parts:
        yield "\n".join(parts)


def read_stream(lines, started: float, clock=perf_counter) -> StreamResult:
    first = None
    usage = None
    pieces = []
    for data in event_data(lines):
        if data == "[DONE]":
            if first is None or usage is None:
                raise ValueError("stream ended without visible text or usage")
            prompt, output = usage.get("prompt_tokens"), usage.get("completion_tokens")
            if any(type(n) is not int or n < 0 for n in (prompt, output)):
                raise ValueError("stream usage is missing token counts")
            return StreamResult((first - started) * 1000, (clock() - started) * 1000,
                                prompt, output, "".join(pieces))
        chunk = json.loads(data)
        if chunk.get("error"):
            raise ValueError("server reported a streaming error")
        if chunk.get("usage") is not None:
            usage = chunk["usage"]
        choices = chunk.get("choices", [])
        content = choices[0].get("delta", {}).get("content") if choices else None
        if isinstance(content, str) and content:
            if first is None:
                first = clock()
            pieces.append(content)
    raise ValueError("stream ended before [DONE]")


def measure_request(base: str, model: str, prompt: str) -> StreamResult:
    request = completion_request(base, model, prompt, stream=True)
    started = perf_counter()
    with urlopen(request, timeout=30) as response:
        return read_stream(response, started)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base", default="http://127.0.0.1:8000")
    cli.add_argument("--model", required=True)
    cli.add_argument("--prompt", default="Explain paging in one short sentence.")
    args = cli.parse_args()
    try:
        print(measure_request(args.base, args.model, args.prompt))
    except (OSError, ValueError) as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
