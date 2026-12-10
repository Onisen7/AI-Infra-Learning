"""Read a classroom stream with a deterministic teaching clock."""

from stream_metrics import read_stream


def fixture():
    return [
        b'data: {"choices":[{"delta":{"role":"assistant"}}]}\n', b'\n',
        b'data: {"choices":[{"delta":{"content":"Hello"}}]}\n', b'\n',
        b'data: {"choices":[{"delta":{"content":" world"}}]}\n', b'\n',
        b'data: {"choices":[],"usage":{"prompt_tokens":5,"completion_tokens":2}}\n', b'\n',
        b'data: [DONE]\n', b'\n',
    ]


if __name__ == "__main__":
    clock = iter([0.2, 0.5])
    print("Teaching clock only:", read_stream(fixture(), 0.0, clock=lambda: next(clock)))
