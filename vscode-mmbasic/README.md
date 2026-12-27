# MMBasic VS Code support

This extension adds PicoMite-style syntax colouring for MMBasic, using the same palette as the built-in editor in `Editor.c` (white text on black, cyan keywords, yellow comments, magenta strings, green numbers).

## What is included
- Language registration for `.bas`, `.mmb`, `.mmba` files.
- TextMate grammar generated from `AllCommands.h` command and token tables, including two-word commands (eg. `END FUNCTION`, `SELECT CASE`) and dual-purpose tokens such as `MID$(`.
- Colour theme `MMBasic Editor` that maps the Draw.h palette (WHITE, BLACK, CYAN, YELLOW, MAGENTA, GREEN) to VS Code scopes.
- Comment support for `'`, `REM`, and `/* ... */`, plus number detection for decimal/hex/bin/octal literals.

## How to use locally
Install a packaged VSIX using the [installation and upload guide](DISTRIBUTION_GUIDE.md),
or [build one](BUILD.md). To try the extension from a source checkout, install
the dependencies as in the build guide, then run this from the repository root.

```sh
code --extensionDevelopmentPath ./vscode-mmbasic
```

Open a BASIC file and select the `MMBasic Editor` colour theme.

## Regenerating the grammar and snippets

From the repository root, run the supplied Python 3 scripts after changing
`AllCommands.h`. Review the changes to the grammar and snippets before
packaging. The scripts scan only top-level C files for subcommands, so
check the subcommands implemented in the subsystem folders separately.

```sh
python3 vscode-mmbasic/scripts/gen_grammar.py
python3 vscode-mmbasic/scripts/gen_snippets.py
```

## Notes
- The token colours mirror `GUI_C_*` and `VT100_C_*` mappings in `Editor.c` and the colour constants in `Draw.h`.
- Keyword matching is case-insensitive and permits the same flexible spacing used by the editor (eg. `_side set`, `Else If`).
- Numbers match decimal, hex (`&H`), binary (`&B`), and octal (`&O`) formats used by MMBasic.
