"""SpriteDesk agent loop: tiny intent router + connector tools.

Deliberately small — the demo is about where the agent lives and how it
reaches services without keys, not about a giant framework.
"""
import connectors
import memory

SYSTEM = ("You are SpriteDesk, a personal agent living on your own Fly.io "
          "Sprite. Be concise and concrete. You reach GitHub and models "
          "only through Sprites connectors; you hold no API keys.")


def handle(text):
    t = text.strip()
    low = t.lower()

    if low.startswith("remember:"):
        note = t.split(":", 1)[1].strip()
        memory.remember(note)
        memory.log("memory", f"remembered: {note}")
        return {"reply": f"Saved to my disk: {note}", "via": "local"}

    if "plate" in low or "remember" in low and "what" in low:
        notes = memory.recall()
        body = "\n".join(f"- {n}" for n in notes) or "(nothing saved yet)"
        return {"reply": f"On your plate:\n{body}", "via": "local"}

    if low.startswith("triage"):
        repo = t.split()[-1] if len(t.split()) > 1 else "3138489069dyk/dark-factory-2026"
        issues, via = connectors.github_issues(repo)
        titles = "\n".join(f"#{i['number']} {i['title']}" for i in issues[:10])
        summary, via2 = connectors.chat([
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content":
             f"Rank these open issues by urgency, one line each:\n{titles}"}])
        memory.log("connector", f"github issues via {via}")
        memory.log("connector", f"openrouter summary via {via2}")
        return {"reply": f"Open issues in {repo}:\n{titles}\n\n{summary}",
                "via": f"{via} + {via2}"}

    notes = memory.recall(5)
    reply, via = connectors.chat([
        {"role": "system", "content": SYSTEM +
         ("\nKnown notes:\n" + "\n".join(notes) if notes else "")},
        {"role": "user", "content": t}])
    memory.log("connector", f"openrouter chat via {via}")
    return {"reply": reply, "via": via}
