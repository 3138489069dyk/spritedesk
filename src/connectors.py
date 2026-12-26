"""Sprites connector gateway client.

The whole point of connectors: the Sprite never holds a provider token.
Calls go to the gateway with NO Authorization header; Fly authenticates
the calling Sprite by identity, checks the deny-by-default policy, and
forwards with the stored credential attached.

Gateway bases:
  Sprites 2: http://sprite.internal/v1/gateway/<provider>/<connection_id>/<path>
  Sprites 1: https://api.sprites.dev/v1/gateway/<provider>/<connection_id>/<path>

Discover IDs inside the Sprite:  sprite-env connectors find <provider>
Local dev: if no connector ID is configured, mock mode returns canned
data so the agent loop is fully testable off-Sprite.
"""
import json
import os
import urllib.request

GATEWAY = os.environ.get("SPRITE_GATEWAY", "http://sprite.internal/v1/gateway")
OPENROUTER_ID = os.environ.get("OPENROUTER_CONNECTOR_ID", "")
GITHUB_ID = os.environ.get("GITHUB_CONNECTOR_ID", "")
FREE_MODEL = os.environ.get("FREE_MODEL", "openai/gpt-oss-120b:free")


def _call(provider, conn_id, path, payload=None, method=None):
    url = f"{GATEWAY}/{provider}/{conn_id}/{path.lstrip('/')}"
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url, data=data,
        method=method or ("POST" if data else "GET"),
        headers={"Content-Type": "application/json"},  # no Authorization!
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return url, json.loads(r.read() or b"{}")


def chat(messages):
    """Ask a free model via the OpenRouter connector. Returns (text, via)."""
    if not OPENROUTER_ID:
        last = messages[-1]["content"] if messages else ""
        return (f"[mock brain] I heard: {last[:120]}", "mock")
    url, js = _call("openrouter", OPENROUTER_ID, "chat/completions", {
        "model": FREE_MODEL, "messages": messages,
    })
    return js["choices"][0]["message"]["content"], url


def github_issues(repo):
    """List open issues via the GitHub connector. Returns (issues, via)."""
    if not GITHUB_ID:
        return ([{"number": 1, "title": "[mock] Ship the demo",
                  "html_url": f"https://github.com/{repo}/issues/1"}], "mock")
    url, js = _call("github", GITHUB_ID, f"repos/{repo}/issues?state=open")
    return js, url


def github_comment(repo, number, body):
    if not GITHUB_ID:
        return "mock"
    url, _ = _call("github", GITHUB_ID,
                   f"repos/{repo}/issues/{number}/comments", {"body": body})
    return url
