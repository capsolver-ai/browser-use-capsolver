import uuid
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Event, Thread
from urllib.parse import parse_qs
from label_flow import matches_label

@contextmanager
def local_form(sample):
    accepted = Event()
    prefix = uuid.uuid4().hex[:8]

    class Handler(BaseHTTPRequestHandler):
        def send_page(self, status, html):
            body = html.encode()
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path != "/":
                return self.send_error(404)
            self.send_page(
                200,
                '<form method="post" action="/submit">'
                '<label>Test response <input name="response" required></label>'
                '<button type="submit">Submit</button></form>',
            )

        def do_POST(self):
            if self.path != "/submit":
                return self.send_error(404)
            body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            values = parse_qs(body.decode()).get("response", [])
            valid = (len(values) == 1 and values[0].startswith(prefix + "-")
                     and matches_label(values[0][len(prefix) + 1:], sample))
            self.send_page(200 if valid else 400, "Test passed" if valid else "Rejected")
            if valid:
                accepted.set()
            print(f"POST /submit -> {200 if valid else 400}", flush=True)

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as http:
        thread = Thread(target=http.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{http.server_port}", prefix, accepted
        finally:
            http.shutdown()
            thread.join()
