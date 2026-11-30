# Roy syntax highlighting for VS Code

TextMate grammar for Roy (`.roy` files), version 0.38. This is the
prerequisite for a future GitHub Linguist entry for Roy; the grammar
alone does not put Roy on the GitHub language bar.

## What it highlights

- `#` comments to the end of the line
- Text strings: `"..."` with `{value}` interpolation, `'...'` with
  braces kept literal, `'''...'''` blocks, `f"..."` strings, and
  `` `...${value}` `` template literals
- Numbers (integers, floats, hex, octal, binary)
- `true` / `false`
- Keywords: `if`, `elif`, `else`, `otherwise`, `while`, `for`, `def`,
  `return`, `give back`, `import`, `match`, `case`, `break`, `continue`,
  `stop`, `skip`, `and`, `or`, `not`, `in`, plus the plain English
  words (`set`, `let`, `say`, `repeat`, `for each`, `from`, `to`, `by`)
- Types: `int`, `float`, `bool`, `str`, `list`, `dict`, `val`, `set`,
  `tuple`, `struct`, `link`
- Builtins: `print`, `say`, `len`, `push`, `ask`, `range`, and the rest
  of the builtin index in `SPEC.md`
- Reserved words: `text`, `back`

## Install

Manual install, no build step needed:

1. Copy this whole `syntaxes` folder to your VS Code extensions folder
   as `roy`, for example `~/.vscode/extensions/roy/` on Linux and
   macOS, or `%USERPROFILE%\.vscode\extensions\roy\` on Windows.
2. Restart VS Code, or run the `Developer: Reload Window` command.
3. Open any `.roy` file. The language mode in the status bar should
   read `Roy`.

## Files

- `roy.tmLanguage.json` — the grammar, scope `source.roy`
- `package.json` — declares the `roy` language, extension `.roy`
- `language-configuration.json` — `#` comments, brackets, indentation
- `README.md` — this file

## Check

Both JSON files must parse:

```bash
python3 -m json.tool syntaxes/roy.tmLanguage.json > /dev/null
python3 -m json.tool syntaxes/package.json > /dev/null
```
