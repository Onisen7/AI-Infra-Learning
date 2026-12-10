"""Send one bounded chat request to a local OpenAI-compatible service."""

import argparse
from dataclasses import dataclass
import json
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class Completion:
    text: str
    prompt_tokens: int
    output_tokens: int


def decode_reply(reply: dict) -> Completion:
    try:
        text = reply["choices"][0]["message"]["content"]
        prompt = reply["usage"]["prompt_tokens"]
        output = reply["usage"]["completion_tokens"]
    except (IndexError, KeyError, TypeError) as error:
        raise ValueError("reply is missing chat text or token usage") from error
    if not isinstance(text, str) or any(type(n) is not int or n < 0 for n in (prompt, output)):
        raise ValueError("reply has invalid text or token counts")
    return Completion(text, prompt, output)


def local_endpoint(base: str, path: str) -> str:
    parts = urlsplit(base)
    if (parts.scheme != "http" or parts.hostname not in ("127.0.0.1", "localhost")
            or parts.username is not None or parts.password is not None
            or parts.path not in ("", "/") or parts.query or parts.fragment):
        raise ValueError("use an HTTP loopback base URL, e.g. http://127.0.0.1:8000")
    return base.rstrip("/") + path


def completion_request(base: str, model: str, prompt: str, *, stream: bool = False) -> Request:
    payload = {"model": model, "messages": [{"role": "user", "content": prompt}],
               "temperature": 0, "max_tokens": 24, "stream": stream}
    if stream:
        payload["stream_options"] = {"include_usage": True}
    return Request(local_endpoint(base, "/v1/chat/completions"),
                   data=json.dumps(payload).encode("utf-8"),
                   headers={"Content-Type": "application/json"})


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base", default="http://127.0.0.1:8000")
    cli.add_argument("--model")
    cli.add_argument("--prompt", default="Explain paging in one short sentence.")
    args = cli.parse_args()
    if not args.model:
        cli.error("set --model to the model ID advertised by your local server")
    try:
        request = completion_request(args.base, args.model, args.prompt)
        with urlopen(request, timeout=30) as response:
            reply = decode_reply(json.load(response))
    except (OSError, ValueError) as error:
        cli.exit(1, f"{error}\n")
    print(reply.text)
    print(f"prompt_tokens={reply.prompt_tokens} output_tokens={reply.output_tokens}")


if __name__ == "__main__":
    main()
