"""Exercise 12 - report lower camelCase names.
Exercise 13 - optionally rewrite them.
"""

import argparse
import re
from collections.abc import Iterator
from functools import cache
from pathlib import Path
from typing import Final, NamedTuple

from tree_sitter import Node, Parser
from tree_sitter_language_pack import get_language

ENCODING: Final = "utf-8"


class Occurrence(NamedTuple):
    """A matching name and its location in the original file."""

    path: Path
    line: int
    name: str


_LANGUAGES: Final = frozendict(
    {
        ".java": "java",
        ".js": "javascript",
        ".kt": "kotlin",
        ".py": "python",
        ".ts": "typescript",
    }
)
_NAME_NODES: Final = frozenset(
    {
        "identifier",
        # kotlin-specific nodes
        "simple_identifier",
        "interpolated_identifier",
        # javascript/typescript-specific nodes
        "property_identifier",
        "private_property_identifier",
        "shorthand_property_identifier",
        "shorthand_property_identifier_pattern",
    }
)

_CAMEL_CASE: Final = re.compile(r"_*[a-z][a-z0-9]*[A-Z][A-Za-z0-9]*_*")
_PARAM_TAG: Final = re.compile(rb"@param\s+(?P<name>[\w$]+)")
_BACKTICKED: Final = re.compile(rb"`(?P<name>[\w$]+)`")

# Match only positions where "_" is inserted, not characters.
_SNAKE_POSITION: Final = re.compile(
    # parse|HTTPResponse
    r"(?<=[a-z0-9])(?=[A-Z])"
    # parseHTTP|Response
    r"|(?<=[A-Z])(?=[A-Z][a-z])"
)


@cache
def _parser(language: str) -> Parser:
    # The language pack downloads grammars on first use, so load them lazily.
    return Parser(get_language(language))


def _name_spans(root: Node, source: bytes) -> Iterator[tuple[int, int]]:
    """Yield byte spans (start, end) of names in document order.
    .. seealso:: :meth:`re.Match.span`
    """

    def matches(pattern: re.Pattern[bytes], node: Node) -> Iterator[tuple[int, int]]:
        for match in pattern.finditer(source, node.start_byte, node.end_byte):
            yield match.span("name")

    stack = [root]
    while stack:
        node = stack.pop()
        if node.type in _NAME_NODES:
            yield node.start_byte, node.end_byte
        elif node.type.endswith("comment"):
            if source.startswith(b"/**", node.start_byte):
                yield from matches(_PARAM_TAG, node)
        elif node.type == "docstring":
            yield from matches(_BACKTICKED, node)
        else:
            stack.extend(reversed(node.children))


def camel_to_snake(root: Path, *, write: bool = False) -> list[Occurrence]:
    """Report each matching name under root, rewriting files only if requested."""
    if not root.is_dir():
        raise NotADirectoryError(root)

    occurrences = []
    for path in sorted(root.rglob("*")):
        language = _LANGUAGES.get(path.suffix)
        if language is None or path.is_symlink() or not path.is_file():
            continue

        source = path.read_bytes()
        tree = _parser(language).parse(source)
        rewritten: list[bytes] = []
        previous_stop = 0
        line = 1
        for start, stop in _name_spans(tree.root_node, source):
            name = source[start:stop].decode(ENCODING)
            if not _CAMEL_CASE.fullmatch(name):
                continue

            line += source.count(b"\n", previous_stop, start)
            occurrences.append(Occurrence(path, line, name))

            if write:
                snake = _SNAKE_POSITION.sub("_", name).lower().encode(ENCODING)
                rewritten.extend((source[previous_stop:start], snake))

            previous_stop = stop

        if write and rewritten:
            backup_path = root / "backup" / path.relative_to(root)
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            path.move(backup_path)

            rewritten.append(source[previous_stop:])
            path.write_bytes(b"".join(rewritten))

    return occurrences


def main() -> None:
    """Run the recursive scan from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="directory containing the source files")
    parser.add_argument(
        "-w", "--write", action="store_true", help="rewrite matching names in place"
    )
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error(f"not a directory: {args.root}")

    for path, line, name in camel_to_snake(args.root, write=args.write):
        print(f"{path}:{line}: {name}")


if __name__ == "__main__":
    main()
