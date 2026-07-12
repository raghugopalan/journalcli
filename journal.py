#!/usr/bin/env python3
"""One-line journal CLI: add, list, and edit timestamped entries. @category and #tags are optional."""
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
TAG_RE = re.compile(r"(?<!\S)#(\w+)")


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


def cmd_list(args):
    entries = read_entries()
    if not entries:
        print("No entries yet.")
        return
    for i, line in enumerate(entries, start=1):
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

  j              show this guide
  ja <text>      add an entry
  jl             list all entries, numbered
  je <n> [text]  edit entry n (prompts for text if omitted)

Format:
  <n>. YYYY-MM-DD HH:MM | entry text @category #tag

  @category and #tag are optional — just part of the text if you use them.

Examples:
  ja journal entry @general #misc
  ja just a plain entry, no category or tags
  jl
  je 3 updated entry text @work #followup

Entries are stored in: {journal_file}\
"""


def cmd_guide(args):
    print(GUIDE.format(journal_file=JOURNAL_FILE))

    categories = Counter()
    tags = Counter()
    for line in read_entries():
        _, text = line.split("\t", 1)
        categories.update(set(CATEGORY_RE.findall(text)))
        tags.update(set(TAG_RE.findall(text)))

    def fmt(sigil, name, count):
        noun = "entry" if count == 1 else "entries"
        return f"{sigil}{name} ({count} {noun})"

    cat_lines = [fmt("@", name, count) for name, count in sorted(categories.items())]
    tag_lines = [fmt("#", name, count) for name, count in sorted(tags.items())]

    if cat_lines and tag_lines:
        col_width = max(len(l) for l in cat_lines + ["Categories"]) + 4
        print()
        print(f"  {'Categories':<{col_width}}Tags")
        for cat, tag in zip_longest(cat_lines, tag_lines, fillvalue=""):
            print(f"  {cat:<{col_width}}{tag}")
    elif cat_lines:
        print("\nCategories:")
        for line in cat_lines:
            print(f"  {line}")
    elif tag_lines:
        print("\nTags:")
        for line in tag_lines:
            print(f"  {line}")


def main():
    parser = argparse.ArgumentParser(prog="journal", description="One-line journal CLI")
    sub = parser.add_subparsers(dest="command")

    p_guide = sub.add_parser("guide", help="Show the usage guide")
    p_guide.set_defaults(func=cmd_guide)

    p_add = sub.add_parser("add", help="Add a journal entry")
    p_add.add_argument("text", nargs="+", help="Entry text; @category and #tag(s) are optional")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List all journal entries")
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
