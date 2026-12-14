#!/usr/bin/env python3
import json, os, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "qiangwei-test-2026")
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "events.jsonl")
PRIVACY = "<!doctype html><html><head><meta charset=utf-8><title>Privacy Policy - QIANGWEI</title></head><body><h1>Privacy Policy</h1><p>QIANGWEI Coatings (Guilin, Guangxi, China) operates this Messenger integration to reply to customer inquiries sent to our Facebook Pages. We receive the messages you send us and your public profile name, and use them only to respond to your inquiry and follow up on potential business cooperation. We do not sell your data. To request deletion of your data, contact us via WhatsApp +86 19377322714 or through our Facebook Page.</p></body></html>"
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        if u.path == "/webhook":
            if q.get("hub.mode", [""])[0] == "subscribe" and q.get("hub.verify_token", [""])[0] == VERIFY_TOKEN:
                body = q.get("hub.challenge", [""])[0].encode()
                self.send_response(200); self.send_header("Content-Type", "text/plain")
                self.end_headers(); self.wfile.write(body); return
            self.send_response(403); self.end_headers(); self.wfile.write(b"forbidden"); return
        if u.path == "/privacy":
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers(); self.wfile.write(PRIVACY.encode()); return
        self.send_response(200); self.send_header("Content-Type", "text/plain")
        self.end_headers(); self.wfile.write(b"QIANGWEI Messenger webhook OK")
    def do_POST(self):
        u = urlparse(self.path)
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b""
        if u.path == "/webhook":
            rec = {"ts": datetime.datetime.now().isoformat(), "body": raw.decode("utf-8", "replace")}
            with open(LOG, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            self.send_response(200); self.end_headers(); self.wfile.write(b"EVENT_RECEIVED"); return
        self.send_response(404); self.end_headers()
    def log_message(self, *a):
        pass
if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8765))), H).serve_forever()
