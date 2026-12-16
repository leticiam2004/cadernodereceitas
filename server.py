#!/usr/bin/env python3
"""Dev server: serve static files + POST /save-photo writes ImgBB URL to receitas.json."""
import http.server, json, os, sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
ROOT = os.path.dirname(os.path.abspath(__file__))
JSON_FILE = os.path.join(ROOT, "receitas.json")

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def do_POST(self):
        if self.path == "/save-photo":
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length))
                recipe_id = body.get("id", "").strip()
                url = body.get("url", "").strip()
                if not recipe_id or not url:
                    return self._respond(400, {"error": "id e url obrigatorios"})
                with open(JSON_FILE, "r", encoding="utf-8") as f:
                    recipes = json.load(f)
                updated = False
                for r in recipes:
                    if r.get("id") == recipe_id:
                        r["imagem"] = url
                        updated = True
                        break
                if not updated:
                    return self._respond(404, {"error": f"receita {recipe_id!r} nao encontrada"})
                with open(JSON_FILE, "w", encoding="utf-8") as f:
                    json.dump(recipes, f, ensure_ascii=False, indent=2)
                print(f"[save-photo] {recipe_id} → {url}")
                self._respond(200, {"ok": True})
            except Exception as e:
                self._respond(500, {"error": str(e)})
        else:
            self._respond(405, {"error": "method not allowed"})

    def _respond(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(data))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        if args and str(args[1]) != "200":
            print(f"{args[0]} {args[1]}")

print(f"Servidor em http://localhost:{PORT}")
http.server.HTTPServer(("", PORT), Handler).serve_forever()
