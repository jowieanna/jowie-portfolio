#!/usr/bin/env python3
"""Local preview server that mirrors vercel.json: clean URLs, the redirects and a real 404.
Usage: python3 src/tools/serve.py [port]"""
import http.server, json, os, sys, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PUB = os.environ.get('JOWIE_PUB', os.path.join(ROOT, 'public'))
CFG = json.load(open(os.path.join(ROOT, 'vercel.json')))
REDIRECTS = {r['source']: (r['destination'], 308 if r['permanent'] else 307) for r in CFG['redirects']}

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=PUB, **k)
    def log_message(self, *a):
        pass
    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        if path in REDIRECTS:
            dest, code = REDIRECTS[path]
            self.send_response(code); self.send_header('Location', dest); self.end_headers(); return
        if path.endswith('.html') and path != '/404.html':
            self.send_response(308); self.send_header('Location', path[:-5] or '/'); self.end_headers(); return
        fs = os.path.join(PUB, path.lstrip('/'))
        if path != '/' and not os.path.isfile(fs):
            if os.path.isfile(fs + '.html'):
                self.path = path + '.html'
            else:
                body = open(os.path.join(PUB, '404.html'), 'rb').read()
                self.send_response(404); self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body); return
        rng = self.headers.get('Range', '')
        if rng.startswith('bytes=') and os.path.isfile(fs):
            # Byte ranges, as Vercel serves them, so the video can seek in the local preview.
            size = os.path.getsize(fs)
            a, _, b = rng[6:].split(',')[0].partition('-')
            start = int(a) if a else max(0, size - int(b))
            end = min(int(b), size - 1) if a and b else size - 1
            with open(fs, 'rb') as f:
                f.seek(start); body = f.read(end - start + 1)
            self.send_response(206); self.send_header('Content-Type', self.guess_type(fs))
            self.send_header('Content-Range', 'bytes %d-%d/%d' % (start, end, size))
            self.send_header('Accept-Ranges', 'bytes'); self.send_header('Content-Length', str(len(body)))
            self.end_headers(); self.wfile.write(body); return
        return super().do_GET()
    def guess_type(self, p):
        if p.endswith('.webmanifest'): return 'application/manifest+json'
        if p.endswith('.avif'): return 'image/avif'
        if p.endswith('.woff'): return 'font/woff'
        return super().guess_type(p)

port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
http.server.ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
