# weekly-meal-planner-skill

A [Claude skill](https://www.anthropic.com/news/skills) that plans a household's meals for the week, checks the calendar to see who's actually eating each meal, and produces ready-to-use outputs: a shareable menu, an importable calendar file, and shopping lists split by supplier.

My partner and I built it to take the daily "what's for dinner?" decision off our plates — to keep everyone fed with less friction, cut food waste, and keep the grocery budget predictable. It's shared here as a configurable template, with our own personal details removed so anyone can adapt it to their household.

## What it does

Given a week (default Thursday -> Wednesday, configurable), the skill:

1. **Reads the household calendar** to work out, for each meal, who is actually home — everyone, some, or just one person — so the plan adapts (e.g. an easy solo meal when only one child is in, or a low-effort dinner on a hectic evening).
2. **Proposes a plan** as a simple table, applying your dietary profile, likes and dislikes, and leaning on what's already in the freezer/cupboard. You tweak it conversationally until it's right.
3. **Generates three outputs:**
   - **A shareable menu** — a tidy, copy-paste block for a messaging app.
   - **An ICS calendar file** — one event per meal, ready to import.
   - **Shopping lists** — split into a section per supplier, as a tickable markdown checklist so you can check items off as you shop or build a basket.

## Repo contents

```
weekly-meal-planner/
└── SKILL.md          # the skill itself (workflow + configurable template)
README.md             # this file
```

## Configuration

The skill is a template. Open `weekly-meal-planner/SKILL.md` and fill in the configuration block near the top with your own details:

- **Household** — who's in it (so the plan knows who to feed, and not to plan meals for pets).
- **Planning** — default window, which meals to plan, any fixed weekly meals.
- **Diet** — a dietary profile (none / vegetarian / halal / kosher / other), plus what you're cutting down on, reliable dishes you like, and per-person dislikes.
- **Meal times** — used to place events in the calendar file.
- **Suppliers** — the shops your shopping list should be split across (e.g. butcher, specialist/deli, supermarket), and any rules about which items come from where.
- **Tools** — your calendar, an optional shared shopping-list app, and your local timezone.

A worked **kosher** profile is included as an example of how to encode a strict dietary framework (meat/dairy separation, pareve sides and desserts, special breads for certain meals). Swap in whatever applies to you.

## Installing the skill in Claude

1. Download `weekly-meal-planner/SKILL.md` (or zip the `weekly-meal-planner/` folder into a `.skill` file).
2. In the Claude app, add it under **Settings -> Capabilities -> Skills**.
3. Ask for "this week's meal plan" and the skill should trigger.

> Note: custom skill uploads aren't available on every plan tier. If you don't see the option, that's why.

## Automation notes

These came out of figuring out how far the workflow can be pushed toward hands-off. Full setup steps for all of them live in [`INTEGRATIONS.md`](INTEGRATIONS.md).

- **Shared shopping-list apps** (the kind where a couple share a live list across phones): some have unofficial/community APIs or MCP servers that let items be added programmatically. They usually work via account login rather than an official token, so treat them as a convenience rather than critical plumbing. With one connected, the skill can push the finished list straight into your shared list, keeping the supplier split as categories.
- **Browser agents** can act inside your *own* logged-in session at a supermarket to fill a basket from the list, supervised. Handy where there's no ordering API — but you stay in the loop, because an agent can pick the wrong product, which matters when you have dietary constraints.
- **Supermarket ordering APIs**: the major chains generally don't offer public programmatic checkout, so plan for a human to place the final order (optionally assisted by the above).

## Status

Built and refined through real weekly use. It's deliberately simple — a single `SKILL.md` — so it's easy to read, fork, and adapt. Suggestions and improvements welcome.

## License

Licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) — you're free to share and adapt it, including commercially, as long as you give appropriate credit. See the `LICENSE` file for the full terms.

Suggested attribution: *"Based on weekly-meal-planner-skill by joshm-simril, licensed under CC BY 4.0."*
