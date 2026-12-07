# social-quote-card-generator

Render dark-themed **quote / insight cards** (1200×630 PNG by default — the
standard social share size) from plain text, using Pillow. No browser, no
network, no API keys: text in, PNG out. Built for turning daily text posts,
notes, and short reports into shareable images on a schedule.

## Install

```bash
pip install Pillow
```

Python 3.9+. DejaVu or Liberation fonts are used when present (most Linux
systems ship them); otherwise Pillow's built-in default font is used.

## Usage

```bash
# Inline text; the first line becomes the title
python3 social_quote_card.py --text "Ship small, ship often" --out card.png

# From a file, with a stats row and a footer brand
python3 social_quote_card.py --file post.txt \
    --stat "Posts: 128" --stat "Streak: 14d" \
    --brand "MY NOTES" --out card.png

# Pipe via stdin
cat post.txt | python3 social_quote_card.py --title "Notes"

# Sample card
python3 social_quote_card.py --test
```

- `--title` — card title. If omitted, the first short non-list line of the
  text is used as the title and removed from the body.
- `--stat "Label: value"` — repeatable; renders the footer stats row. Stats
  are shown exactly as supplied — the tool never invents numbers.
- `--brand` — optional footer text (empty by default).
- `--out` / `--out-dir` — output path, or the directory for auto-named
  files (`$QUOTE_CARD_OUT_DIR` or `./cards`).
- `--width` / `--height` — card size (default 1200×630).

## How it works

`generate_card()` draws a bordered dark card: a header bar with the title,
paragraph-aware wrapped body text (bullets are indented), an optional stats
row, and a footer with the UTC timestamp. Body text that overflows the card
is clipped at the stats row rather than drawn over it.

## Limits

- One card style (dark theme) — colours live in the `THEME` dict at the top
  of the script if you want to fork the look.
- Text is clipped, not paginated: very long posts will be cut off. Keep
  cards to a short title plus a handful of lines.
- No emoji rendering guarantees — that depends on your system fonts.

## Tests

```bash
python3 test_social_quote_card.py
```

## License

MIT — see `LICENSE`.
