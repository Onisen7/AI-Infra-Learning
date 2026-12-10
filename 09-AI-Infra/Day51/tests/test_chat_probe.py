import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from chat_probe import Completion, completion_request, decode_reply, local_endpoint


class ProbeTests(unittest.TestCase):
    def test_token_counts_are_from_service_usage(self):
        reply = {"choices": [{"message": {"content": "示例"}}],
                 "usage": {"prompt_tokens": 9, "completion_tokens": 4}}
        self.assertEqual(decode_reply(reply), Completion("示例",9,4))

    def test_missing_or_bad_usage_is_rejected(self):
        for payload in ({"choices": []},
                        {"choices":[{"message":{"content":"x"}}],
                         "usage":{"prompt_tokens": True,"completion_tokens":1}}):
            with self.assertRaises(ValueError):
                decode_reply(payload)

    def test_request_uses_loopback_chat_route(self):
        request = completion_request("http://127.0.0.1:8000", "test", "hello")
        self.assertEqual(request.full_url, "http://127.0.0.1:8000/v1/chat/completions")
        self.assertEqual(json.loads(request.data)["messages"][0]["content"], "hello")
        with self.assertRaises(ValueError):
            local_endpoint("https://example.com", "/v1/models")


if __name__ == "__main__":
    unittest.main()
