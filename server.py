#!/usr/bin/env python3
import json, os, datetime, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "qiangwei-test-2026")
PAGE_TOKEN = os.environ.get("PAGE_ACCESS_TOKEN", "")
EVENTS = []
PRIVACY = "<!doctype html><html><head><meta charset=utf-8><title>Privacy Policy - QIANGWEI</title></head><body><h1>Privacy Policy</h1><p>QIANGWEI Coatings (Guilin, Guangxi, China) operates this Messenger integration to reply to customer inquiries sent to our Facebook Pages. We receive the messages you send us and your public profile name, and use them only to respond to your inquiry and follow up on potential business cooperation. We do not sell your data. To request deletion of your data, contact us via WhatsApp +86 19377322714 or through our Facebook Page.</p></body></html>"
def send_reply(psid, text):
    if not PAGE_TOKEN:
        return "no PAGE_ACCESS_TOKEN"
    data = json.dumps({"recipient": {"id": psid}, "messaging_type": "RESPONSE", "message": {"text": text}}).encode()
    req = urllib.request.Request("https://graph.facebook.com/v21.0/me/messages?access_token=" + PAGE_TOKEN, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.read().decode()[:200]
    except Exception as e:
        return "send error: " + str(e)[:200]
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        if u.path == "/webhook":
            if q.get("hub.mode", [""])[0] == "subscribe" and q.get("hub.verify_token", [""])[0] == VERIFY_TOKEN:
                self.send_response(200); self.end_headers(); self.wfile.write(q.get("hub.challenge", [""])[0].encode()); return
            self.send_response(403); self.end_headers(); return
        if u.path == "/privacy":
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(PRIVACY.encode()); return
        if u.path == "/events":
            if q.get("key", [""])[0] != VERIFY_TOKEN:
                self.send_response(403); self.end_headers(); return
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(json.dumps(EVENTS[-20:], ensure_ascii=False).encode()); return
        self.send_response(200); self.end_headers(); self.wfile.write(b"QIANGWEI Messenger webhook OK")
    def do_POST(self):
        u = urlparse(self.path)
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b""
        if u.path == "/webhook":
            body = raw.decode("utf-8", "replace")
            EVENTS.append({"ts": datetime.datetime.now().isoformat(), "body": body})
            try:
                data = json.loads(body)
                for entry in data.get("entry", []):
                    for ev in entry.get("messaging", []):
                        psid = ev.get("sender", {}).get("id")
                        msg = ev.get("message", {})
                        if psid and msg.get("text") and not msg.get("is_echo"):
                            result = send_reply(psid, "Hello, thank you for contacting QIANGWEI, a coatings manufacturer from China. This is a test reply from our official Messenger system. Please tell us your country and city, and whether you buy for wholesale resale or for a construction project.")
                            EVENTS.append({"ts": datetime.datetime.now().isoformat(), "send_result": result})
            except Exception as e:
                EVENTS.append({"ts": datetime.datetime.now().isoformat(), "error": str(e)[:200]})
            self.send_response(200); self.end_headers(); self.wfile.write(b"EVENT_RECEIVED"); return
        self.send_response(404); self.end_headers()
    def log_message(self, *a):
        pass
if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8765))), H).serve_forever()
