from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import generate_stories


class StoryHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE), **kwargs)

    def do_GET(self):
        generate_stories.generate()
        super().do_GET()


if __name__ == "__main__":
    port = 8080
    server = ThreadingHTTPServer(("127.0.0.1", port), StoryHandler)
    print(f"Story library: http://127.0.0.1:{port}/index.html")
    server.serve_forever()
