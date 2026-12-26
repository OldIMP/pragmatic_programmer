# My solutions for the exercises from [The Pragmatic Programmer, 20th Anniversary Edition](https://pragprog.com/titles/tpp20/the-pragmatic-programmer-20th-anniversary-edition/)

[![MegaLinter](https://github.com/OldIMP/pragmatic_programmer/workflows/MegaLinter/badge.svg)](https://github.com/OldIMP/pragmatic_programmer/actions?query=workflow%3AMegaLinter)

## In Python

[![Python application](https://github.com/OldIMP/pragmatic_programmer/actions/workflows/python-app.yml/badge.svg)](https://github.com/OldIMP/pragmatic_programmer/actions/workflows/python-app.yml)

### [Exercise 4](./exercise_4): turtle

### [Exercise 11](./exercise_11): YAML to JSON

### [Exercise 12](./exercise_12): camelCase to snake_case

Run `python exercise_12\exercise_12_camel_to_snake.py PATH` to report lower
camelCase names with file and line numbers in Python, Java, Kotlin, JavaScript,
and TypeScript files. Add `-w`/`--write` to rewrite the matches in place. The scan
includes Javadoc `@param` names and backticked names in Python docstrings, but
skips ordinary quoted text. Files are parsed with tree-sitter, so only real
identifiers are renamed, but references are not resolved across files. The
grammars come from `tree-sitter-language-pack`, which downloads them on first
use, so the first run needs network access.

## [Exercise 6-8](./exercise_7_8): Peggy / Regular Expression

[![Node.js CI](https://github.com/OldIMP/pragmatic_programmer/actions/workflows/node.js.yml/badge.svg)](https://github.com/OldIMP/pragmatic_programmer/actions/workflows/node.js.yml)
