#!/usr/bin/env python3
"""
push_to_ourgroceries.py

Push a meal-planner shopping list (the markdown the skill produces) into an
OurGroceries list.

IMPORTANT
---------
OurGroceries has NO official API and NO API keys. This uses the UNOFFICIAL
`ourgroceries` package, which logs in with your account EMAIL + PASSWORD.
Because these are real account credentials:

  * This script reads them from environment variables — never hard-code them,
    and never paste them into a chat.
  * Run it on your own machine only.
  * It's an unofficial interface: it can break if OurGroceries changes things,
    and the app's developers have asked integrations to be gentle on their
    servers — so run this on demand (once per plan), not on a loop.

SETUP
-----
    pip install ourgroceries
    export OG_EMAIL="you@example.com"       # your OurGroceries login email
    export OG_PASSWORD="your-password"       # your OurGroceries password
    # (on Windows PowerShell: $env:OG_EMAIL="..."   $env:OG_PASSWORD="...")

USAGE
-----
    python push_to_ourgroceries.py shopping-list-19-24-jun.md
    python push_to_ourgroceries.py shopping-list-19-24-jun.md --list "Shopping"

By default it adds every UN-ticked item ("- [ ]") and skips ticked ones
("- [x]", i.e. the "already have" section). The top-level "## Supplier"
heading each item sits under becomes its OurGroceries category.
"""

import argparse
import asyncio
import os
import re
import sys

try:
    from ourgroceries import OurGroceries
except ImportError:
    sys.exit("Missing dependency. Run:  pip install ourgroceries")


def clean_heading(text: str) -> str:
    """Turn '## 🛒 Supermarket (everything else)' into 'Supermarket'."""
    text = text.lstrip("#").strip()
    # drop a leading emoji / non-word characters
    text = re.sub(r"^[^\w]+", "", text)
    # drop a trailing "(...)" qualifier
    text = re.sub(r"\s*\(.*\)\s*$", "", text)
    return text.strip()


def parse_list(md_path: str):
    """
    Parse the shopping-list markdown into [(item, category, note), ...].

    - '## Heading'      -> current category (supplier)
    - '- [ ] item — note' -> item to add
    - '- [x] item'      -> skipped (already have)
    Returns only the un-ticked items.
    """
    items = []
    category = None
    skipping_section = False

    with open(md_path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")

            heading = re.match(r"^##\s+(.*)", line)
            if heading and not line.startswith("###"):
                name = clean_heading(line)
                # a section literally about things you already own -> skip it
                skipping_section = bool(
                    re.search(r"already|no need to buy|have", name, re.I)
                )
                category = None if skipping_section else name
                continue

            m = re.match(r"^\s*-\s*\[( |x|X)\]\s*(.+)$", line)
            if not m:
                continue
            checked = m.group(1).lower() == "x"
            if checked or skipping_section:
                continue  # already have it

            body = m.group(2).strip()
            # split "Item — quantity/note" (em dash or ' - ') into value + note
            parts = re.split(r"\s+—\s+|\s+-\s+", body, maxsplit=1)
            value = parts[0].strip()
            note = parts[1].strip() if len(parts) > 1 else None
            # strip markdown emphasis from the note
            if note:
                note = note.replace("*", "").strip()
            items.append((value, category, note))

    return items


async def run(md_path: str, list_name: str, dry_run: bool):
    email = os.environ.get("OG_EMAIL")
    password = os.environ.get("OG_PASSWORD")
    if not email or not password:
        sys.exit("Set OG_EMAIL and OG_PASSWORD environment variables first.")

    items = parse_list(md_path)
    if not items:
        sys.exit("No un-ticked items found in that file.")

    print(f"Found {len(items)} item(s) to add:")
    for value, category, note in items:
        tail = f"  ({note})" if note else ""
        print(f"  • [{category or 'no category'}] {value}{tail}")

    if dry_run:
        print("\nDry run — nothing sent. Re-run without --dry-run to push.")
        return

    og = OurGroceries(email, password)
    await og.login()

    my_lists = await og.get_my_lists()
    shopping = my_lists.get("shoppingLists", []) if isinstance(my_lists, dict) else []
    target = next((l for l in shopping if l.get("name") == list_name), None)
    if target is None:
        sys.exit(
            f'No OurGroceries list called "{list_name}". '
            f'Existing: {[l.get("name") for l in shopping]}. '
            f"Create it in the app or pass --list with an existing name."
        )
    list_id = target["id"]

    added = 0
    for value, category, note in items:
        try:
            # Method signatures vary slightly by package version; if this errors,
            # check `help(OurGroceries.add_item_to_list)` for your installed version.
            await og.add_item_to_list(list_id, value, category, note=note)
            added += 1
        except TypeError:
            # older/newer signature without `note`
            await og.add_item_to_list(list_id, value, category)
            added += 1
        except Exception as exc:  # noqa: BLE001
            print(f"  ! failed to add {value!r}: {exc}")

    print(f"\nDone — added {added}/{len(items)} item(s) to '{list_name}'.")


def main():
    ap = argparse.ArgumentParser(description="Push a shopping-list markdown file into OurGroceries.")
    ap.add_argument("file", help="Path to the shopping-list .md file")
    ap.add_argument("--list", default="Shopping", help='OurGroceries list name (default: "Shopping")')
    ap.add_argument("--dry-run", action="store_true", help="Show what would be added without sending")
    args = ap.parse_args()
    asyncio.run(run(args.file, args.list, args.dry_run))


if __name__ == "__main__":
    main()
