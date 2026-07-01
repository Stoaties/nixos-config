#!/usr/bin/env python3
"""One-time Google OAuth (loopback flow) for the calendar widget.

Opens your browser, you sign in + approve, the local server catches the
redirect, and the refresh token is saved to ~/.config/eww/gcal_token.json.
Run again any time to re-authorize.
"""
import http.server, json, os, socketserver, sys, urllib.parse, urllib.request, webbrowser

CONF = os.path.expanduser("~/.config/eww")
TOKEN = os.path.join(CONF, "gcal_token.json")
SCOPE = "https://www.googleapis.com/auth/calendar.events"

env = {}
for line in open(os.path.join(CONF, "gcal.env")):
    if "=" in line and not line.lstrip().startswith("#"):
        k, v = line.strip().split("=", 1)
        env[k] = v
CID, CSEC = env["GCAL_CLIENT_ID"], env["GCAL_CLIENT_SECRET"]

holder = {}


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        p = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        if "code" in p:
            holder["code"] = p["code"][0]
            self.wfile.write(b"<body style='background:#1d2021;color:#fe8019;"
                             b"font-family:monospace;font-size:20px'>"
                             b"<p>&#10003; Authorized. Close this tab and go back to the terminal.</p></body>")
        else:
            self.wfile.write(b"<body>Error: no code. Check the terminal.</body>")

    def log_message(self, *a):
        pass


httpd = socketserver.TCPServer(("127.0.0.1", 0), H)
port = httpd.server_address[1]
redirect = f"http://127.0.0.1:{port}/"
auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
    "client_id": CID, "redirect_uri": redirect, "response_type": "code",
    "scope": SCOPE, "access_type": "offline", "prompt": "consent"})

print("\n  Opening your browser to authorize Google Calendar access...")
print("  If it doesn't open, paste this URL into a browser:\n")
print("  " + auth_url + "\n")
try:
    webbrowser.open(auth_url)
except Exception:
    pass

httpd.handle_request()   # serve the single redirect
code = holder.get("code")
if not code:
    print("  No authorization code received. Try again.")
    sys.exit(1)

data = urllib.parse.urlencode({
    "code": code, "client_id": CID, "client_secret": CSEC,
    "redirect_uri": redirect, "grant_type": "authorization_code"}).encode()
try:
    tok = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data=data))
except Exception as e:
    print("  Token exchange failed:", e)
    sys.exit(1)

json.dump(tok, open(TOKEN, "w"))
os.chmod(TOKEN, 0o600)
print("  Saved token to", TOKEN)
print("  refresh_token present:", "refresh_token" in tok)
print("\n  Done! The calendar panel will populate shortly.\n")
