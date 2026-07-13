#!/usr/bin/env python3
"""One-line journal CLI: add, list, and edit timestamped entries. @category is optional."""
import argparse
import re
import sys
from collections import Counter
from datetime import datetime
from itertools import zip_longest
from pathlib import Path

JOURNAL_DIR = Path(__file__).resolve().parent / "journal-entries"
JOURNAL_FILE = JOURNAL_DIR / "entries.log"

CATEGORY_RE = re.compile(r"(?<!\S)@(\w+)")


def read_entries():
    if not JOURNAL_FILE.exists():
        return []
    return [line for line in JOURNAL_FILE.read_text().splitlines() if line.strip()]


def write_entries(lines):
    JOURNAL_DIR.mkdir(parents=True, exist_ok=True)
    JOURNAL_FILE.write_text("\n".join(lines) + ("\n" if lines else ""))


def cmd_add(args):
    text = " ".join(args.text).strip()
    if not text:
        sys.exit("Error: entry text is required.")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    line = f"{timestamp}\t{text}"
    JOURNAL_DIR.mkdir(parents=True, exist_ok=True)
    with JOURNAL_FILE.open("a") as f:
        f.write(line + "\n")
    print(f"Added entry #{len(read_entries())}")


def collect_categories(entries):
    categories = Counter()
    for line in entries:
        _, text = line.split("\t", 1)
        categories.update(set(CATEGORY_RE.findall(text)))
    return categories


def build_summary_box(categories):
    if not categories:
        return None

    def fmt(name, count):
        noun = "entry" if count == 1 else "entries"
        return f"@{name} ({count} {noun})"

    cat_lines = [fmt(name, count) for name, count in sorted(categories.items())]
    half = (len(cat_lines) + 1) // 2
    left_col, right_col = cat_lines[:half], cat_lines[half:]

    left_width = max([len(l) for l in left_col] + [len("Categories")])
    right_width = max([len(l) for l in right_col], default=0)

    def row(left, right):
        if right_col:
            return f"│ {left:<{left_width}} │ {right:<{right_width}} │"
        return f"│ {left:<{left_width}} │"

    if right_col:
        top = f"┌{'─' * (left_width + 2)}┬{'─' * (right_width + 2)}┐"
        mid = f"├{'─' * (left_width + 2)}┼{'─' * (right_width + 2)}┤"
        bottom = f"└{'─' * (left_width + 2)}┴{'─' * (right_width + 2)}┘"
    else:
        top = f"┌{'─' * (left_width + 2)}┐"
        mid = f"├{'─' * (left_width + 2)}┤"
        bottom = f"└{'─' * (left_width + 2)}┘"

    header = row("Categories", "")
    body = [row(l, r) for l, r in zip_longest(left_col, right_col, fillvalue="")]

    return "\n".join([top, header, mid, *body, bottom])


def matches_filters(line, filters):
    _, text = line.split("\t", 1)
    cats = set(CATEGORY_RE.findall(text))
    for f in filters:
        name = f[1:] if f.startswith("@") else f
        if name not in cats:
            return False
    return True


def cmd_list(args):
    entries = read_entries()
    categories = collect_categories(entries)
    summary_box = build_summary_box(categories)
    if summary_box:
        print(summary_box)
        print()

    filters = args.filters
    numbered = list(enumerate(entries, start=1))
    if filters:
        numbered = [(i, line) for i, line in numbered if matches_filters(line, filters)]

    if not numbered:
        if filters:
            print(f"No entries match filter: {' '.join(filters)}")
        else:
            print("No entries yet.")
        return

    for i, line in numbered:
        timestamp, text = line.split("\t", 1)
        print(f"{i:>3}. {timestamp} | {text}")


def cmd_edit(args):
    entries = read_entries()
    try:
        index = int(args.number)
    except ValueError:
        sys.exit("Error: entry number must be an integer.")
    if index < 1 or index > len(entries):
        sys.exit(f"Error: no entry #{index} (have {len(entries)} entries).")

    old_timestamp, old_text = entries[index - 1].split("\t", 1)

    if args.text:
        new_text = " ".join(args.text).strip()
    else:
        print(f"Editing #{index}: {old_text}")
        new_text = input("New text: ").strip()
        if not new_text:
            sys.exit("Aborted: no text entered.")

    entries[index - 1] = f"{old_timestamp}\t{new_text}"
    write_entries(entries)
    print(f"Updated entry #{index}")


GUIDE = """\
One-line journal — quick guide

  j                 show this guide
  ja <text>         add an entry
  jl                list all entries, numbered
  jl @cat ...       list only entries matching ALL given @category filters
  je <n> [text]     edit entry n (prompts for text if omitted)

Format:
  <n>. YYYY-MM-DD HH:MM | entry text @category

  @category is optional — just part of the text if you use it.
  Entry numbers in a filtered list match the full journal, so `je <n>`
  still edits the right entry.\
"""


def cmd_guide(args):
    print(GUIDE)
    print()
    print(f"Entries are stored in: {JOURNAL_FILE}")


def main():
    parser = argparse.ArgumentParser(prog="journal", description="One-line journal CLI")
    sub = parser.add_subparsers(dest="command")

    p_guide = sub.add_parser("guide", help="Show the usage guide")
    p_guide.set_defaults(func=cmd_guide)

    p_add = sub.add_parser("add", help="Add a journal entry")
    p_add.add_argument("text", nargs="+", help="Entry text; @category is optional")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List all journal entries")
    p_list.add_argument(
        "filters", nargs="*",
        help="Optional @category filters (e.g. jl @work)"
    )
    p_list.set_defaults(func=cmd_list)

    p_edit = sub.add_parser("edit", help="Edit an entry by number")
    p_edit.add_argument("number", help="Entry number to edit")
    p_edit.add_argument("text", nargs="*", help="New entry text (optional; prompts if omitted)")
    p_edit.set_defaults(func=cmd_edit)

    args = parser.parse_args()
    if args.command is None:
        cmd_guide(args)
        return
    args.func(args)


if __name__ == "__main__":
    main()
