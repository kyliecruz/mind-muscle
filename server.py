#!/usr/bin/env python3
"""
Mind Muscle launcher.

Run this file, and it will:
  1. serve the Mind Muscle web page at http://localhost:8000
  2. pass the page's AI requests through to LM Studio (http://localhost:1234)

Because the page and the AI requests come from the same address, the browser
never blocks them (no CORS settings needed). Uses only Python's standard
library, so there is nothing to install.

Windows:  py server.py        Mac:  python3 server.py
Stop it with Ctrl + C.
"""
import http.server
import json
import os
import socket
import sys
import threading
import urllib.error
import urllib.request
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
LMSTUDIO = os.environ.get("LMSTUDIO_URL", "http://localhost:1234").rstrip("/")
FIRST_PORT = int(os.environ.get("MM_PORT", "8000"))

# Never send localhost traffic through a system proxy.
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=HERE, **kwargs)

    def log_message(self, fmt, *args):
        if self.path.startswith("/lmstudio/v1/chat"):
            sys.stdout.write("  AI request: %s\n" % (fmt % args))

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        if self.path == "/mm-health":
            return self._json(200, {"mindmuscle": True, "lmstudio": LMSTUDIO})
        if self.path.startswith("/lmstudio/"):
            return self._proxy()
        if self.path in ("/", ""):
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        if self.path.startswith("/lmstudio/"):
            return self._proxy()
        self.send_error(404)

    def _json(self, status, obj):
        data = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _proxy(self):
        url = LMSTUDIO + self.path[len("/lmstudio"):]
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None
        req = urllib.request.Request(
            url, data=body, method=self.command,
            headers={"Content-Type": self.headers.get("Content-Type", "application/json"),
                     "Accept": self.headers.get("Accept", "*/*")})
        try:
            resp = OPENER.open(req, timeout=600)
        except urllib.error.HTTPError as e:
            data = e.read()
            self.send_response(e.code)
            self.send_header("Content-Type", e.headers.get("Content-Type", "application/json"))
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        except Exception as e:  # LM Studio not running, wrong port, etc.
            reason = getattr(e, "reason", e)
            return self._json(502, {"error": {"message":
                "Can't reach LM Studio at %s. Is its server running? (%s)" % (LMSTUDIO, reason)}})

        # Stream the reply back piece by piece so the page can show progress.
        self.send_response(resp.status)
        self.send_header("Content-Type", resp.headers.get("Content-Type", "application/json"))
        self.end_headers()
        try:
            while True:
                chunk = resp.read1(8192)
                if not chunk:
                    break
                self.wfile.write(chunk)
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass  # the page cancelled the request
        finally:
            resp.close()


def lmstudio_status():
    try:
        with OPENER.open(LMSTUDIO + "/v1/models", timeout=3) as r:
            models = [m.get("id") for m in json.load(r).get("data", [])]
        return True, models
    except Exception:
        return False, []


def main():
    server = None
    for port in range(FIRST_PORT, FIRST_PORT + 20):
        try:
            server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    if server is None:
        sys.exit("Could not find a free port between %d and %d." % (FIRST_PORT, FIRST_PORT + 19))

    app_url = "http://localhost:%d" % server.server_address[1]
    ok, models = lmstudio_status()
    print("\n  Mind Muscle is running at:  %s" % app_url)
    if ok:
        print("  LM Studio: connected (%d model(s) available)" % len(models))
    else:
        print("  LM Studio: NOT reachable at %s" % LMSTUDIO)
        print("     -> Open LM Studio, go to the Developer tab, and turn the server ON.")
    print("\n  Keep this window open while you use the app. Press Ctrl + C to stop.\n")

    if not os.environ.get("MM_NO_BROWSER"):
        threading.Timer(0.8, lambda: webbrowser.open(app_url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Stopped. Bye!")


if __name__ == "__main__":
    main()
