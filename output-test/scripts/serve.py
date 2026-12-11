#!/usr/bin/env python3
"""Serve an output-test folder on localhost until killed.

Usage (launch with run_in_background, then read the URL from its output):
  serve.py [TEST_DIR] [--port 4190]

Takes the first free port from --port up. Binds 127.0.0.1 only. Sends no-store so a
reload always shows the newest round. Logs only failed requests (404s are missing
assets in a variant). Stop it with the task's stop, or:
  lsof -ti tcp:<port> | xargs kill
"""

from __future__ import annotations

import argparse
import functools
import sys
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = "127.0.0.1"
FIRST_PORT = 4190
PORT_TRIES = 50


class ReviewHandler(SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
        status = int(code) if str(code).isdigit() or isinstance(code, HTTPStatus) else 0
        if status >= HTTPStatus.BAD_REQUEST:
            print(f"{status} {self.path}", file=sys.stderr, flush=True)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002 (stdlib signature)
        return


class ExclusiveServer(ThreadingHTTPServer):
    # Reuse would let macOS bind a port another server already holds on 0.0.0.0.
    allow_reuse_address = False
    daemon_threads = True


def open_server(directory: Path, first_port: int) -> ExclusiveServer:
    handler = functools.partial(ReviewHandler, directory=str(directory))
    for port in range(first_port, first_port + PORT_TRIES):
        try:
            return ExclusiveServer((HOST, port), handler)
        except OSError:
            continue
    raise SystemExit(f"no free port in {first_port}-{first_port + PORT_TRIES - 1}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("directory", nargs="?", default=".", help="test folder to serve (default: .)")
    parser.add_argument("--port", type=int, default=FIRST_PORT, help=f"first port to try (default {FIRST_PORT})")
    args = parser.parse_args(argv)
    directory = Path(args.directory).expanduser().resolve()
    if not directory.is_dir():
        raise SystemExit(f"not a folder: {directory}")
    server = open_server(directory, args.port)
    print(f"Serving {directory} at http://{HOST}:{server.server_address[1]}/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
