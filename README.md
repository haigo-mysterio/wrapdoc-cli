# wrapdoc-cli

Small CLI for reflowing markdown notes to a fixed column width. It walks a file
paragraph by paragraph, joins the soft-wrapped lines, and wraps them again at
`--width`. Fenced blocks, indented code, and headings are copied through
unchanged, so examples in notes stay byte-for-byte the same.

## Why

Long lines in `notes.md` are painful to review in a terminal, but running a
plain wrapper over a file that contains code samples mangles them. This tool
knows the difference between prose and code.

## Behaviour

- paragraphs are joined first, then wrapped, so hard line breaks inside a
  paragraph are not preserved
- fenced blocks opened with ``` or ~~~ are copied verbatim until the closing fence
- lines indented by four spaces or a tab are treated as code and left alone
- headings stay on one line even when they are wider than the target width
- runs of blank lines collapse into a single separator
- widths below 10 are rejected

## Usage

    wrapdoc notes.md --width 88
    wrapdoc notes.md -i --width 72

Widths can be stored in a small SQLite file so they survive between runs:

    wrapdoc --save-preset notes -w 72
    wrapdoc notes.md --preset notes
    wrapdoc --list-presets

The database defaults to `~/.wrapdoc/presets.db`; point `--db` elsewhere if you
would rather keep it next to the repo.

## Caveats

Only fenced and indented code are detected. A list that was hard-wrapped by
hand is treated as ordinary prose, and very long URLs are left unbroken.

## Tests

    python -m unittest discover -s tests
