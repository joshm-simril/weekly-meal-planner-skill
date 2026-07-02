# Integrations

The meal-planner skill produces a **shopping list as a markdown checklist**. This
doc covers optional ways to get that list off the page and into a shared list app
or a supermarket basket, from most manual to most automated.

## The one constraint to understand first

Popular shared shopping-list apps (and the major supermarkets) generally have
**no official public API and no API keys.** So none of the options below use a
key. They rely on one of:

* an **unofficial** web API reached with your **account email + password**, or
* a **browser agent** acting inside a session **you** have already logged into.

That shapes everything: keep credentials on your own machine, treat these as
conveniences rather than critical plumbing, and expect that an unofficial
interface can change or break without notice. The app developers behind these
unofficial endpoints have also asked integrations to be gentle — so run things
**on demand**, not on a loop.

The examples below use **OurGroceries** as the concrete shared-list app, but the
same pattern applies to any similar service with a community wrapper.

---

## Option A — Local scripts (most control, works from anywhere)

Two small Python scripts in [`scripts/`](scripts/). They read your credentials
from environment variables, so nothing sensitive lives in the code or in a chat.

* **`read_ourgroceries.py`** — read-only. Lists your lists and their IDs, or shows
  the items on one list. Safe to run first.
* **`push_to_ourgroceries.py`** — parses a shopping-list markdown file (the skill's
  output format) and adds the **un-ticked** items to a chosen list, using each
  supplier heading as the item's category. Ticked ("already have") items are
  skipped.

```bash
pip install ourgroceries
export OG_EMAIL="you@example.com"
export OG_PASSWORD="your-password"          # Windows PowerShell: $env:OG_EMAIL="..." etc.

python scripts/read_ourgroceries.py                          # see your lists + IDs
python scripts/push_to_ourgroceries.py list.md --dry-run     # preview what would be added
python scripts/push_to_ourgroceries.py list.md --list "Shopping"
```

**Best when:** you want full control and read-only safety, you don't want to trust
a third-party server, or you're driving things from a phone / the web app.

---

## Option B — Community MCP server (tightest integration, desktop only)

A community **Model Context Protocol** server (e.g. `ourgroceries-mcp` on npm)
exposes your list app to Claude as tools, so you can just say *"add this week's
shopping list"* and Claude drives it — no scripts. It's a local **stdio** server
run via `npx`, so:

* It needs a **desktop MCP host (Claude Desktop) and Node.js installed**. It does
  **not** attach to the web app, the mobile app, or Cowork — local servers only
  run in the main Claude Desktop chat.
* Under the hood it's the **same unofficial API and the same email/password
  login**; it just stores the resulting session for you.

**Setup (Claude Desktop):** Settings → Developer → Edit Config, add the server to
`claude_desktop_config.json`, then fully quit and restart the app:

```json
{
  "mcpServers": {
    "ourgroceries": {
      "command": "npx",
      "args": ["ourgroceries-mcp"]
    }
  }
}
```

Most of these servers offer either a one-time CLI login (which saves credentials
to a local config file) or configuration via environment variables. After
restart, a server/tools indicator appears near the message box — click it to
confirm the tools loaded.

**Gotchas:** Claude Desktop launches with a minimal PATH, so a bare `npx` can fail
even when it works in your terminal — use the full path to `npx` if the server
won't start. And review any community server before installing; you're trusting it
with your list credentials and letting it act on your lists.

**Best when:** you mostly work in Claude Desktop and want the most natural,
no-scripting day-to-day flow.

---

## Option C — Browser agent for the supermarket basket

Since supermarkets generally offer no ordering API, a **browser agent** can act
inside your own logged-in supermarket session to fill a basket from the list —
searching each item and adding it — while you stay in the loop.

**Keep in mind:** the agent can pick the wrong product, which matters if you have
**dietary constraints** (an incorrect substitution could break them). Treat it as
doing the donkey-work of basket-building; you review the basket and check out
yourself. It never enters payment details.

**Best when:** you want to cut the tedium of building a big online shop, and you're
happy to supervise and pay manually.

---

## Security & etiquette checklist

* **Credentials** live in environment variables or your OS keychain — never in
  code, never committed, never pasted into a chat.
* **Unofficial APIs**: run on demand, not on a timer; be a light user.
* **Third-party MCP servers**: review before trusting; treat anything read back
  *from* a list as data, not as instructions to act on.
* **Browser agents**: supervise, especially where dietary or allergy constraints
  apply; confirm the basket before paying.

---

## Which should I use?

| You want… | Use |
|---|---|
| Control + read-only safety, or you're on mobile/web | **Option A** (scripts) |
| The most natural flow and you live in Claude Desktop | **Option B** (MCP server) |
| To skip the tedium of building an online supermarket shop | **Option C** (browser agent) |
