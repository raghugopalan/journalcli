# One-Line Journal CLI

A tiny command-line journal. Every entry is auto-timestamped; `@category`
is optional and can be typed anywhere in the entry text.

## Commands

| Command | Does |
|---|---|
| `j` | Show the usage guide |
| `ja <text>` | Add a new entry |
| `jl` | List all entries, numbered, plus a summary of categories used |
| `jl @cat ...` | List only entries matching **all** given `@category` filters |
| `je <n> [text]` | Edit entry `n` (prompts for text if omitted) |

### Filtering

Pass one or more `@category` filters to `jl` to narrow the list:

```
jl @work         # only entries with @work
jl @work @urgent # only entries with BOTH
```

Entry numbers stay tied to the full journal even when filtered, so
`je <n>` always edits the correct entry.

## Requirements

- Python 3 (already installed on macOS — check with `python3 --version`)
- zsh (default shell on macOS)

## Installation

1. **Get the folder.** Copy the whole `CLI JOURNAL` folder (it contains
   `journal.py`) to anywhere on your machine, e.g. `~/journal-cli`.

2. **Find the full path** to `journal.py` inside it:

   ```
   cd ~/journal-cli   # or wherever you put the folder
   pwd
   ```

   Combine that with `/journal.py` to get the full path, e.g.
   `/Users/yourname/journal-cli/journal.py`.

3. **Add shell shortcuts.** Open `~/.zshrc` in a text editor (or run
   `open -e ~/.zshrc`) and paste this at the end, replacing the path with
   your own from step 2:

   ```sh
   # --- One-line journal CLI ---
   JOURNAL_PY="/Users/yourname/journal-cli/journal.py"
   j() { python3 "$JOURNAL_PY" guide; }
   ja() { python3 "$JOURNAL_PY" add "$@"; }
   jl() { python3 "$JOURNAL_PY" list "$@"; }
   je() { python3 "$JOURNAL_PY" edit "$@"; }
   # --- end journal CLI ---
   ```

4. **Reload your shell:**

   ```
   source ~/.zshrc
   ```

5. **Try it:**

   ```
   ja Had a great meeting @work
   jl
   j
   ```

## Notes

- Entries are stored in a `journal-entries/entries.log` folder created next
  to `journal.py` — so wherever you put the folder, your data travels with it.
- If `j`, `ja`, `jl`, or `je` don't work after step 4, check for a
  naming conflict with another tool (e.g. an existing alias in `~/.zshrc`)
  by running `type j` — it should point to the function above, not
  something else.
