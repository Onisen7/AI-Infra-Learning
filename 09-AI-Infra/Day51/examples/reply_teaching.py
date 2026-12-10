"""Show which fields are read from a synthetic reply."""

from chat_probe import decode_reply


if __name__ == "__main__":
    fixture = {"choices": [{"message": {"content": "Example."}}],
               "usage": {"prompt_tokens": 12, "completion_tokens": 2}}
    print("Teaching fixture only:", decode_reply(fixture))
