# SpriteDesk — a personal agent that lives on its own computer

Built for **Fly.io Hack-mas 2026** (Dec 26, 2026 – Jan 1, 2027).
Submission deadline: before midnight PST Jan 1, 2027 (2027-01-02 16:00 Beijing).

## Idea

Most "personal agents" are a chat box renting someone else's server.
SpriteDesk is an agent that **lives on its own Sprite** — a hardware-isolated,
persistent Linux computer on Fly.io. It sleeps when idle, wakes on request,
keeps its memory and files on its own disk, and can be checkpointed before
anything risky.

It talks to the outside world only through **Sprites connectors**, so no
API key ever enters the Sprite:

- **OpenRouter connector** — the brain. Calls free models
  (`:free` variants) through the gateway; the key stays in the org.
- **GitHub connector** — the hands. Reads issues/PRs and posts summaries
  via OAuth held by Fly, scoped by a deny-by-default access policy.

## What it does (demo flow)

1. You open the Sprite's HTTPS URL and chat with your agent.
2. "What's on my plate?" — it reads its persistent task/memory store
   (SQLite on the Sprite disk) and answers with deadlines.
3. "Triage my repo" — it calls the GitHub connector, fetches open
   issues/PRs, asks a free OpenRouter model to summarize and rank them,
   and posts the digest back as an issue comment.
4. "Remember: renew X on Jan 19" — persisted across sleep/wake and
   checkpoints. Kill the Sprite, wake it, it still knows.
5. Every connector call is logged in the UI with the gateway URL used,
   proving the key never touched the Sprite.

## Architecture

```
Browser ──HTTPS──> Sprite (Firecracker microVM, persistent disk)
                     ├─ src/server.py     stdlib HTTP server + chat UI
                     ├─ src/agent.py      agent loop / tool routing
                     ├─ src/memory.py     SQLite tasks + notes + log
                     ├─ src/connectors.py gateway client (no keys!)
                     └─ static/           single-page UI
                              │
                              ├─ sprite.internal/v1/gateway/openrouter/…
                              └─ sprite.internal/v1/gateway/github/…
```

Local dev mode: if `SPRITE_GATEWAY` is unset, connectors run in mock mode
with canned data, so the whole UI/agent loop is testable off-Sprite.
On the Sprite, set `OPENROUTER_CONNECTOR_ID` / `GITHUB_CONNECTOR_ID`
(or discover via `sprite-env connectors find <provider>`).

## Run locally (mock mode)

```bash
python3 src/server.py            # http://127.0.0.1:8080
```

## Deploy on a Sprite (Dec 26, account already registered Dec 21)

```bash
fly sprites create --skip-console spritedesk
fly sprites use spritedesk
# copy this repo in, then inside the Sprite:
sprite-env connectors find openrouter
sprite-env connectors find github
python3 src/server.py --port 8080   # register as an HTTP service
fly sprites config update -s spritedesk --url-auth public
```

Free-plan guardrails: no card. Account was registered early on Dec 21
(org `yinke`), so the one-time $1 credit expires **2026-12-28**, only two
days after Hack-mas starts — deploy and test on Dec 26-27, do not wait.
Sprite sleeps when idle to conserve credit; free OpenRouter models only —
zero model spend. Never bind a card; if a step asks for one, stop.

## Status

Local skeleton prepared 2026-12-21; mock-mode end-to-end retested
2026-12-23 (health, remember, recall, triage, log all pass locally).
Per Hack-mas rules the agent itself is built during Dec 26 – Jan 1.
Fly.io account already registered Dec 21 (org `yinke`, no card);
$1 credit expires 2026-12-28, so day-one deployment is required.
