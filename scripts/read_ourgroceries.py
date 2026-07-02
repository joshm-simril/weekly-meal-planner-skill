#!/usr/bin/env python3
"""
read_ourgroceries.py

Read (never modify) your OurGroceries lists.

Companion to push_to_ourgroceries.py. Same unofficial `ourgroceries` package,
same EMAIL + PASSWORD login via environment variables — there is no API key.
This script only reads, so it's the safe one to try first (e.g. to find the
list ID you need, or to check what's already on a list before pushing).

SETUP
-----
    pip install ourgroceries
    export OG_EMAIL="you@example.com"
    export OG_PASSWORD="your-password"
    # Windows PowerShell:  $env:OG_EMAIL="..."   $env:OG_PASSWORD="..."

USAGE
-----
    python read_ourgroceries.py                     # list all your lists + IDs
    python read_ourgroceries.py --list "Shopping"   # show items on a named list
    python read_ourgroceries.py --id <LIST_ID>      # show items by list ID
    python read_ourgroceries.py --list "Shopping" --json   # raw JSON for scripting

Be gentle: the app's developers have asked integrations not to hammer their
servers, so read on demand rather than on a loop.
"""

import argparse
import asyncio
import json
import os
import sys

try:
    from ourgroceries import OurGroceries
except ImportError:
    sys.exit("Missing dependency. Run:  pip install ourgroceries")


def _shopping_lists(my_lists):
    if isinstance(my_lists, dict):
        return my_lists.get("shoppingLists", [])
    return []


async def show_all_lists(og):
    my_lists = await og.get_my_lists()
    lists = _shopping_lists(my_lists)
    if not lists:
        print("No shopping lists found on this account.")
        return
    print(f"{len(lists)} list(s):\n")
    for l in lists:
        active = l.get("activeCount")
        count = f"  ({active} active items)" if active is not None else ""
        print(f"  {l.get('name')}{count}")
        print(f"      id: {l.get('id')}")


async def show_list_items(og, list_name, list_id, as_json):
    if list_id is None:
        my_lists = await og.get_my_lists()
        lists = _shopping_lists(my_lists)
        match = next((l for l in lists if l.get("name") == list_name), None)
        if match is None:
            sys.exit(
                f'No list called "{list_name}". '
                f"Existing: {[l.get('name') for l in lists]}"
            )
        list_id = match["id"]

    data = await og.get_list_items(list_id=list_id)

    if as_json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return

    # Defensive parsing — structure can vary slightly by package version.
    container = data.get("list", data) if isinstance(data, dict) else {}
    items = container.get("items", []) if isinstance(container, dict) else []
    if not items:
        print("List is empty (or items are in an unexpected shape — try --json).")
        return

    to_buy = [i for i in items if not i.get("crossedOff")]
    done = [i for i in items if i.get("crossedOff")]

    def line(i):
        note = i.get("note")
        return f"  - {i.get('value')}" + (f"  ({note})" if note else "")

    print(f"To buy ({len(to_buy)}):")
    for i in to_buy:
        print(line(i))
    if done:
        print(f"\nCrossed off ({len(done)}):")
        for i in done:
            print(line(i))


async def run(args):
    email = os.environ.get("OG_EMAIL")
    password = os.environ.get("OG_PASSWORD")
    if not email or not password:
        sys.exit("Set OG_EMAIL and OG_PASSWORD environment variables first.")

    og = OurGroceries(email, password)
    await og.login()

    if args.list or args.id:
        await show_list_items(og, args.list, args.id, args.json)
    else:
        await show_all_lists(og)


def main():
    ap = argparse.ArgumentParser(description="Read your OurGroceries lists (read-only).")
    ap.add_argument("--list", help="Show items on the list with this name")
    ap.add_argument("--id", help="Show items on the list with this ID")
    ap.add_argument("--json", action="store_true", help="Print raw JSON")
    asyncio.run(run(ap.parse_args()))


if __name__ == "__main__":
    main()
