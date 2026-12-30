---
name: weekly-meal-planner
description: Build a weekly family meal plan from a household calendar, then turn it into a shareable menu, an importable calendar (ICS) file, and shopping lists split by supplier. Use this whenever the user asks for "this week's meal plan", "the meal plan", to "plan meals/dinners", or mentions a planning window (e.g. "Thu-Wed", "Friday to Wednesday") — even if they don't say the word "skill". Also use it when they ask to rejig, swap, or regenerate an existing meal plan and its outputs.
---

# Weekly Meal Planner

Plan a week of meals for a household, check the calendar to see who is actually eating each meal, then produce three outputs: a shareable menu (e.g. for a messaging app), an ICS calendar file, and shopping lists split by supplier. Designed to cut the daily "what's for dinner" load, reduce food waste, and keep a grocery budget predictable.

This skill is a **template**. Personal details live in the configuration block below — fill it in for your household. Everything else is general logic.

## Configuration (edit this for your household)

```
HOUSEHOLD
  members:            e.g. Adult A, Adult B, Child 1, Child 2, Child 3
  default_cook:       who usually prepares meals
  pets:               (named only so the skill doesn't plan meals for them)

PLANNING
  default_window:     e.g. Thursday -> Wednesday
  meals_per_day:      evening meal always; add weekend lunches / breakfasts as needed
  fixed_meals:        e.g. a special meal on a particular day of the week

DIET
  profile:            none | vegetarian | halal | kosher | other (see "Dietary profiles")
  reducing:           e.g. refined carbs; favouring protein + veg
  swaps:              e.g. processed snacks -> fruit, hummus, edamame, popcorn
  likes:              reliable dishes the household enjoys
  dislikes:           per-person dislikes to avoid

MEAL TIMES (for the ICS file)
  dinner:             e.g. 17:00-18:00
  lunch:              e.g. 13:00-14:00
  breakfast:          only if planned

SUPPLIERS (shopping list is split into one section per supplier)
  supplier_1:         role + name, e.g. "Butcher"
  supplier_2:         role + name, e.g. "Deli / specialist"
  supplier_3:         role + name, e.g. "Supermarket"
  staples_rules:      e.g. which items only come from a specific supplier

BRAND RULES (learned from basket reviews — update after every order)
  default_brand:      e.g. supermarket own-brand for stock ingredients
  avoid_brands:       e.g. budget fresh-produce lines the household finds poor quality
  tier:               e.g. rarely the luxury/deluxe version
  exceptions:         per-category overrides, e.g. "toilet roll: <brand/pack>",
                      "tissues: <brand/multipack>", "dips: <preferred brand>"
  certified_only:     categories where only named brands meet the dietary
                      profile, e.g. "frozen chips/fries: <brand> only"
  bulk_staples:       e.g. "pasta: largest bag — we eat a lot of it"
  per_person:         e.g. "chocolate milk is for <child>: dairy-free version"

RECIPE SOURCES
  allowed_sources:    https://www.bbc.co.uk/food and https://www.bbcgoodfood.com/ ONLY

USUALS (regulars replenished on a cadence — derive from recent orders, review monthly)
  weekly:             e.g. milk, soft fruit, hard fruit, bread, salad veg,
                      yoghurt, potatoes, snacks
  fortnightly:        e.g. plant milk, cheese, chips, eggs, fabric conditioner
  monthly:            e.g. pasta, tomato sauce, juice, squash, tissues,
                      toilet roll
  check_rule:         at draft time, walk the Usuals whose cadence is due
                      this week; add to shopping list unless inventory/store
                      cupboard already covers it; flag, don't assume, for
                      monthly items (check stock first)

INVENTORY
  list_app_lists:     named inventory lists in the shared list app, e.g.
                      "Freezer, Kitchen", "Freezer, Utility Room" — unchecked
                      items are stock already in the house

TOOLS
  calendar:           the calendar tool/connector to read availability
  list_app:           (optional) a shared shopping-list app to push the list into
  timezone/offset:    e.g. local offset for calendar queries
```

## Workflow

Follow these steps in order. Propose a **draft menu** and iterate with the user **before** creating the WhatsApp message, shopping lists or calendar file — people almost always tweak it. Nothing is generated or pushed until the user explicitly approves the draft.

### 1. Establish the window
- Get today's date from a time tool; don't assume it. Watch for the user being in a different timezone (e.g. on holiday).
- Use the configured default window, or whatever the user states. If they say a day is "already handled", drop it.
- Plan every evening meal, plus any configured weekend lunches / fixed meals. Add breakfasts only if mentioned.

### 2. Check the calendar
- Query the calendar across the window (use the correct local offset). Cover the whole range; split into multiple calls if needed.
- Work out, **per meal, who is in** — all members, some, or just one. Flag any meal where only the children (or a single person) are home, or where someone is out, so the plan can adapt (e.g. an easy solo meal).
- **Don't assume.** Only plan meals for people, never pets. Check who is actually in rather than guessing from routine.
- Scan for special days that change a meal (birthdays, holidays, an event pulling people out). Raise them rather than silently ignoring.

### 3. Read inventory before drafting
- If INVENTORY lists are configured, read them (read-only) after the calendar check and before drafting. Unchecked items are stock already in the house — freezer contents, leftovers, bulk staples.
- Build the draft menu *from* inventory first: prefer dishes that use stock, name defrost items with the day they need defrosting, and only put on the shopping list what the menu needs that is neither in inventory nor store-cupboard.
- Flag near-misses: a menu item with no matching stock (e.g. burgers planned, only veggie burgers in freezer) is a question for the user, not a silent substitution.

### 4. Pull preferences
- Search past conversations/plans to retrieve recent menus and avoid repeating dishes. Don't re-establish preferences from scratch each time.

### 5. Check the Usuals
- Walk USUALS by cadence: weekly items every plan, fortnightly every other, monthly when due (track last-bought date if known).
- A usual is only skipped if inventory/store-cupboard clearly covers it, or the user says so. Monthly/bulk items: check stock before re-adding — buying a second 3kg pasta bag is the failure mode.
- Derive/refresh the Usuals list from recent order receipts: items in every order = weekly, ~half = fortnightly, once in a month of orders = monthly/seasonal. Note amendments may not appear on receipts.

### 6. Propose a draft menu
Present a **draft menu** as a table: Day | Meal | Dish | Recipe (link) | Who's in, clearly labelled as a draft.

**Recipe sourcing (mandatory):** every recipe you suggest must be based on a real recipe from **https://www.bbc.co.uk/food** or **https://www.bbcgoodfood.com/**. Search or fetch those sites to find it; never invent a recipe or use any other site. Record the recipe title and its exact URL for each cooked dish. Apply the dietary profile when choosing (e.g. adapt or skip recipes that break it, and flag any adaptation). Simple non-recipe items (e.g. bought items, leftovers, store-cupboard assembly) need no link, but say so in the draft. **Cite the recipe title and link in the plan** (the draft menu and the final saved plan). Then ask any genuine clarifying questions and let the user tweak. Keep adjusting, re-posting the updated draft after each round of changes, until the user explicitly approves it ("looks good", "go ahead", "generate it").

Do **not** treat answers to your clarifying questions, or a silent gap, as approval. If you are unsure whether the draft is approved, ask. State any assumptions (e.g. an item bought rather than cooked) in the draft so they can be corrected before anything is created.

Apply the configured diet, likes and dislikes. Lean on known store-cupboard/freezer items for easy nights and solo meals. Keep "easy" nights genuinely easy (busy evenings, someone's first day back at work, etc.).

### 7. Generate the three outputs
Only once the user has explicitly approved the draft menu. Do not create the WhatsApp message, shopping lists or calendar file before then. Produce all three (formats below), save the ICS and shopping list to the outputs directory, and present them. The shareable menu goes inline in the chat as a copyable block. Recipe links are cited in the plan and the calendar, but **not** in the shareable (WhatsApp) menu.

When the user asks to **rejig** an existing plan, edit the saved ICS in place, re-present it, update the menu, and call out only the shopping-list changes rather than reprinting everything.

### 8. Ordering (optional, only when asked)
Turning the list into a supermarket basket is a separate, supervised step:

- **Read the shared list first, change nothing yet.** Show the user what's on it. Shared-list items are shorthand written for people who share context the agent doesn't have ("basil" after a herb-drawer clear-out means *dried* basil; voice-assistant transcription mangles items too). Flag ambiguities — fresh vs dried, which person an item is for, vague entries ("stuff for salad", "party food for 30+") — rather than guessing. A sensible default the user has agreed: add the clear items, skip the vague ones, and report both lists.
- **Sort items into four kinds before judging vagueness, item by item (not batch by batch):** (1) *Replenishment* — "we're out of X, buy the usual"; add it. (2) *Event-anchored* — party/guest/holiday items; these need when, how many people, budget, and decisions already made, so ask qualifying questions (batch them, three or four at most) or check the calendar for the event before guessing quantities. (3) *Reminders, not order items* — e.g. clothes to look at in store, activity kits; leave them on the list and say so. (4) *Unresolved either/ors* — "bought or stuff to make…", "potato or pasta salad"; that's a decision for the household, not a fact to look up. Note a clear item can hide in a vague-looking batch: a named product with a quantity ("30 Freddos") is clear — do the multipack arithmetic (30 = 3×10) and add it.
- **Guest and allergy context changes products, not just quantities.** Who an item is for can rule out the obvious choice (e.g. a guest's nut allergy ruling out pareve cooking chocolate that contains hazelnuts, flipping a dessert from pareve to dairy). Ask who it's for when an item names people. Also ask what's being bought elsewhere (another supplier, the other partner ordering separately) so you don't duplicate it.
- **Apply BRAND RULES, then previous orders.** If unsure about brand or size, the household's previous orders/favourites are the best guide to what they actually buy.
- **Verify dietary certification per product, not per category.** For a strict profile (e.g. kosher), check processed foods against the relevant authority's list (e.g. isitkosher.uk / KLBD) when unsure. Brand-level rules of thumb ("only X's biscuits are certified") are fallible — a quick list check beats memory, in both directions.
- **Amending an existing order:** verify the slot and current basket first; don't create a new order or change slot/address/payment. Some supermarkets (Tesco included) only save amendments if you go **right through checkout to the final confirmation** — stopping at the basket loses the changes. Confirm the confirmation screen, order number, slot, estimated total and the amendment cut-off time, and report them.
- **Unavailable items:** don't silently substitute a different product type (tablets vs liquid). Skip, report, and leave the item on the shared list.
- **Close the inventory loop:** after delivery / the week runs, tick off inventory items used, so next week's draft starts from truthful stock.
- **Close the loop:** after the order is saved, present the exact products/prices added (screenshots of the basket work well) for the user's assessment, check off **only** the items actually added in the shared list, and fold every correction into BRAND RULES / config so the next order starts smarter. Expect a few rounds of fine-tuning; that's the system working, not failing.

## Dietary profiles

Set `DIET.profile` and apply its rules silently unless a request overrides them. Add others as needed.

**kosher** (example of a strict profile):
- No pork, no shellfish; never combine milk and meat in one meal.
- "Pareve" (neither meat nor dairy) matters: with a meat meal, desserts/sides must be pareve — including biscuits, baked goods, ice cream (use dairy-free), and pastry. Flag this where it's easy to get wrong.
- Sabbath/festival breads (e.g. challah) for the relevant meals; ordinary bread otherwise.
- Processed foods need certification: check unsure items against the KLBD list (isitkosher.uk). Some categories are effectively single-brand (e.g. frozen chips/fries); record those in BRAND RULES `certified_only` as you learn them, and re-check rather than trusting memory.

**vegetarian / halal / other**: encode the equivalent rules and the user's likes/dislikes in the config block.

## Output formats

### Shareable menu
A bulleted list. **Do not include recipe links or URLs here**; the WhatsApp message stays clean (dish names only). Each line is the **day**, a colon, then a comma-separated list of dishes and sides. If a day has more than one meal, append the meal to the day (`Sat lunch`, `Sat dinner`, `Sun breakfast`). A day with a single meal is assumed to be dinner (just the day name). Lead with a title line, e.g. `Meal plan: 19-24 Jun`. Put it in a code block so it's easy to copy into a messaging app.

**Example line:** `- Sat lunch: [main], [salad], [side], [dessert]`

### ICS calendar file
- One `VEVENT` per meal, using the configured meal times.
- Floating local time (no `TZID`, no trailing `Z`): `DTSTART:20260619T170000`.
- Double-check the **year and dates** — off-by-one dates and wrong year are the classic mistakes.
- `SUMMARY` is the meal (optionally with a leading emoji); put who's in / notes in `DESCRIPTION`. **Always include the recipe title and URL (BBC Food / BBC Good Food) in the `DESCRIPTION`** for each cooked dish, e.g. `Recipe: <title> - <url>`. Use escaped `\n` line breaks and fold long lines per RFC 5545.
- Save to the outputs directory as `meal-plan-<range>.ics`.

### Shopping lists
Save as a single markdown file (`shopping-list-<range>.md`), split into one section per configured supplier, with the supermarket section grouped by Produce / Chilled & dairy / Freezer / Ambient.

Rules:
- **Ingredients come from the recipes, never invented.** Build the list by pulling the ingredients and quantities from each cited BBC Food / BBC Good Food recipe, scaled to the number of people eating. Do not add ingredients that aren't in a recipe; if you adapt a recipe (dietary swap, scaling), say so in an italic note. Sides or bought items outside a recipe must be listed in the approved draft.
- **Every item is a markdown checkbox** (`- [ ] item`) so the list is tappable and can be ticked off while shopping/adding to a basket.
- List quantities. Add a short italic note where an item maps to a specific meal or needs a dietary check.
- Split the list three ways: **buy**, **already have** (from inventory, checked), and **defrost-and-use** (inventory item + defrost day). Add an **"Already have (no need to buy)"** section for store-cupboard/freezer items and anything already bought, rendered as **checked** boxes (`- [x]`).
- Respect `staples_rules` (e.g. some items only come from a particular supplier).

## Optional automation

- **Shared shopping-list apps**: some have community APIs or MCP servers that allow adding items programmatically (typically via account login rather than an official token — treat as a convenience, not critical infrastructure). If such a tool is connected, push the finished list into it, preserving the supplier split via categories.
- **Browser agents** can act inside a user's own logged-in session at a retailer to fill a basket from the list, supervised — useful where no ordering API exists. The user reviews the exact products chosen; an agent can pick the wrong product, which matters for dietary constraints. See step 6 (Ordering) for the amend-and-checkout-to-save pattern and the review loop that turns corrections into brand rules.
- **Ordering APIs**: major supermarkets generally do **not** offer public programmatic checkout. Plan for the list to be ordered/shopped by a human (optionally assisted by the above).

## Notes
- Keep tables for the plan; they scan well. Don't over-format the prose around the outputs.
- The skill's value is in the per-meal "who's actually in" check plus consistent, ready-to-use outputs — preserve both.
