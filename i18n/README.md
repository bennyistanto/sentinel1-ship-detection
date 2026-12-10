# Translation files

The Bahasa Indonesia edition of every chapter as plain text, for review. One file per chapter:

- `id/chNN.yml`: the translation. **Edit this one.**
- `en/chNN.yml`: the English it translates, generated, never edited. Entry `n` here is entry `n` there, so the two
  files can be opened side by side and read block by block.

A block is a markdown or raw cell of the notebook (`n` is the cell's position). `comments` lists the code comments,
docstrings and figure descriptions: English on the left, Indonesian on the right. Code and cell outputs are never
translated, so every number in an output is the measured one.

## Reviewing

1. Open `en/chNN.yml` and `id/chNN.yml` next to each other.
2. Change the Indonesian under `id:` (or the right-hand side of a comment). Keep the indentation of the block.
3. Keep `ledger Lnn` as it is (the site turns it into a link), and keep code in backticks, file names, equations,
   links and table values.
4. Keep the bold openings **Tujuan pembelajaran.**, **Lihat dulu sebelum lanjut.**, **Sel lambat** and
   **Sebelum menjalankan**: the site turns them into boxes (`assets/callouts.lua`).
5. In a comment, keep `noqa: E402` and the start `#| fig-alt:` as they are.
6. Rebuild the chapter, then look at the site:

```
python tools/i18n.py build NN
python tools/site.py render
```

Numbers in the text use a decimal comma (0,78); numbers in cell outputs and code stay as printed (0.78). Agreed terms
and conventions: [glossary.md](glossary.md).

## A new chapter

`python tools/i18n.py start NN` writes `en/chNN.yml` and an `id/chNN.yml` that still holds the English text, for a
translator to replace entry by entry. `build` refuses an entry whose text is still the English one.

## When the English changes

Each entry stores `en`, a short hash of the English block it translates. `python tools/i18n.py build NN` stops and
names the entries whose English has changed: compare them in `en/chNN.yml` (refreshed by
`python tools/i18n.py en NN`), translate again, and copy the new hash from `en/chNN.yml` into `id/chNN.yml`. A comment
that no longer exists in the English code also stops the build. New outputs alone need only a new build.

`python tools/i18n.py check` builds every chapter in memory and reports whether it matches the files in `id/`.
