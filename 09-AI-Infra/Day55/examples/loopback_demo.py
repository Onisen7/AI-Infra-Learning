"""Exercise the client against a local synthetic SSE service, not an LLM."""

from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from service_batch import evaluate, measure_request, summarize
from fixed_stream import fixture


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        self.wfile.write(b"".join(fixture()))

    def log_message(self, format, *args):
        pass


@contextmanager
def server_address():
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    with server_address() as address:
        samples, wall = evaluate(4, 2, lambda: measure_request(address, "fixture", "demo"))
    print("Synthetic loopback service (not model performance):", summarize(samples, wall))
