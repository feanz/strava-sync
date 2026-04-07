import time
import webbrowser
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, urlencode
import requests

import env_utils

AUTHORIZE_URL = "https://www.strava.com/oauth/authorize"
TOKEN_URL = "https://www.strava.com/oauth/token"
SCOPE = "activity:read_all"


def _run_first_auth(client_id: str, client_secret: str, port: int) -> dict:
    redirect_uri = f"http://localhost:{port}/callback"
    auth_url = f"{AUTHORIZE_URL}?" + urlencode({
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": SCOPE,
        "approval_prompt": "auto",
    })

    result = {}
    ready = threading.Event()

    class _CallbackHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            params = parse_qs(urlparse(self.path).query)
            if "code" in params:
                result["code"] = params["code"][0]
                body = b"<html><body><h2>Authorised! You can close this tab.</h2></body></html>"
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self.send_response(400)
                self.end_headers()
            ready.set()
            threading.Thread(target=self.server.shutdown, daemon=True).start()

        def log_message(self, format, *args):
            pass

    server = HTTPServer(("localhost", port), _CallbackHandler)
    server.allow_reuse_address = True

    print("Opening browser for Strava authorisation...")
    webbrowser.open(auth_url)

    threading.Thread(target=server.serve_forever, daemon=True).start()
    ready.wait(timeout=120)

    if "code" not in result:
        raise RuntimeError(
            "Strava authorisation timed out. Please re-run and complete the browser flow within 2 minutes."
        )

    return _exchange_code(client_id, client_secret, result["code"], port)


def _exchange_code(client_id: str, client_secret: str, code: str, port: int) -> dict:
    resp = requests.post(TOKEN_URL, data={
        "client_id": client_id,
        "client_secret": client_secret,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": f"http://localhost:{port}/callback",
    })
    resp.raise_for_status()
    return resp.json()


def _refresh_token(client_id: str, client_secret: str, refresh_token: str) -> dict:
    resp = requests.post(TOKEN_URL, data={
        "client_id": client_id,
        "client_secret": client_secret,
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    })
    resp.raise_for_status()
    return resp.json()


def _save_tokens(token_data: dict):
    env_utils.save("STRAVA_ACCESS_TOKEN", token_data["access_token"])
    env_utils.save("STRAVA_REFRESH_TOKEN", token_data["refresh_token"])
    env_utils.save("STRAVA_TOKEN_EXPIRES_AT", str(token_data["expires_at"]))


def get_valid_token() -> str:
    client_id = env_utils.require("STRAVA_CLIENT_ID")
    client_secret = env_utils.require("STRAVA_CLIENT_SECRET")
    port = int(env_utils.get("STRAVA_REDIRECT_PORT") or "8765")

    access_token = env_utils.get("STRAVA_ACCESS_TOKEN")
    refresh_token = env_utils.get("STRAVA_REFRESH_TOKEN")
    expires_at = env_utils.get("STRAVA_TOKEN_EXPIRES_AT")

    if not access_token or not refresh_token or not expires_at:
        print("No Strava tokens found — starting first-time authorisation.")
        token_data = _run_first_auth(client_id, client_secret, port)
        _save_tokens(token_data)
        print("Strava authorisation complete.")
        return token_data["access_token"]

    if time.time() >= float(expires_at) - 300:
        print("Strava access token expired — refreshing...")
        token_data = _refresh_token(client_id, client_secret, refresh_token)
        _save_tokens(token_data)
        print("Token refreshed.")
        return token_data["access_token"]

    return access_token
