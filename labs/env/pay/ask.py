"""Send one request, and wait for the answer. None = no good answer before the limit: paid or not, nobody knows."""
import json, urllib.error, urllib.request


def ask(url, body, limit):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode()), timeout=limit) as a: return a.read().decode().strip()
    except urllib.error.HTTPError as e: return None if e.code >= 500 else f"refused: {e.read().decode().strip()}"      # 500 and more: the other side broke, and we do not know where
    except OSError: return None
