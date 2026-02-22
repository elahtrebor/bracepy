#!/usr/bin/env python3
"""
bracepy: tiny brace-to-indent preprocessor for Python.

Allows writing blocks like:

    for i in range(5):{
        print(i)
    }

    if True:{
        print("yes")
    } else:{
        print("no")
    }

Only lines using `:{` and lines that are pure `}` are treated specially.
Everything else is passed through unchanged.
"""

import re
import sys
import subprocess
from pathlib import Path


def preparse(src, indent_str="    "):
    """
    Translate a Python-ish source string that uses `:{` / `}` into
    normal, indentation-based Python.

    Rules:
      - A line like `for i in range(5):{` starts a brace block:
            for i in range(5):
                ...
      - Closing lines are just `}` (plus optional spaces / comment)
      - `} else:{` is handled as an "else:" block
      - Everything else is passed through unchanged, except that lines
        *inside* a brace block are re-indented based on the brace depth.

    This keeps regular Python code valid and untouched.
    """

    # Normalize newlines
    lines = src.replace("\r\n", "\n").replace("\r", "\n").split("\n")

    out = []
    indent = 0

    for raw in lines:
        line = raw.rstrip("\n")
        stripped = line.lstrip()

        # Preserve exact empty lines
        if stripped == "":
            out.append(line)
            continue

        # Pure closing brace line, like "}" or "  }   # end"
        if re.match(r'^\}\s*(#.*)?$', stripped):
            indent = max(0, indent - 1)
            # We do NOT emit the '}' itself; it just closes a block
            continue

        # Handle "} else:{" pattern (optionally with trailing comment)
        m_else = re.match(r'^\}\s*(else\s*:)\s*\{\s*(#.*)?$', stripped)
        if m_else:
            # Close previous block
            indent = max(0, indent - 1)
            header = m_else.group(1).rstrip()  # "else:"
            comment = m_else.group(2) or ""    # trailing comment if any
            line_out = indent_str * indent + header
            if comment:
                line_out += " " + comment
            out.append(line_out)
            # Start new block
            indent += 1
            continue

        # Header with `:{` — e.g. "for i in range(5):{" or "if x:{"
        # IMPORTANT: you must include the colon in your source.
        m = re.match(r'^(.*:\s*)\{\s*(#.*)?$', stripped)
        if m:
            header = m.group(1).rstrip()     # keep the colon
            comment = m.group(2) or ""
            line_out = indent_str * indent + header
            if comment:
                line_out += " " + comment
            out.append(line_out)
            indent += 1
            continue

        # Normal line
        if indent > 0:
            # Inside a brace block: reindent based on brace depth,
            # ignore the user's original leading whitespace.
            out.append(indent_str * indent + stripped)
        else:
            # Outside any brace block: keep line as-is
            out.append(line)

    if indent != 0:
        raise SyntaxError("Unmatched '{' (missing closing '}')")

    return "\n".join(out).rstrip() + "\n"


def translate_file(in_path, out_path=None, indent_str="    "):
    """
    Read in_path, run preparse, optionally write to out_path,
    and return the translated Python source as a string.
    """
    in_path = str(in_path)
    src = Path(in_path).read_text(encoding="utf-8")
    py = preparse(src, indent_str=indent_str)

    if out_path is not None:
        Path(out_path).write_text(py, encoding="utf-8")

    return py


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]

    if not argv or argv[0] in ("-h", "--help"):
        print(
            "bracepy - tiny brace preprocessor for Python\n"
            "\n"
            "Usage:\n"
            "  bracepy.py input.bpy [-o output.py]\n"
            "  bracepy.py -c input.bpy        (compile to output.py)\n"
            "  bracepy.py -p input.bpy        (print translated python)\n"
            "  bracepy.py input.bpy           (transpile then run with python)\n"
        )
        return 0

    mode = None
    out_path = None
    args = list(argv)

    # Mode flags: -c (compile) or -p (print)
    if args[0] in ("-c", "--compile", "-p", "--print"):
        flag = args.pop(0)
        if flag in ("-c", "--compile"):
            mode = "compile"
        elif flag in ("-p", "--print"):
            mode = "print"

    if not args:
        print("error: missing input file", file=sys.stderr)
        return 1

    in_path = args.pop(0)

    # Optional -o output.py
    if args[:1] == ["-o"]:
        args.pop(0)
        if not args:
            print("error: -o requires a filename", file=sys.stderr)
            return 1
        out_path = args.pop(0)

    # Default output name when compiling or running
    if out_path is None:
        p = Path(in_path)
        # By default, turn foo.bpy -> foo.py
        out_path = str(p.with_suffix(".py"))

    # Compile-only mode: just write out the .py
    if mode == "compile":
        translate_file(in_path, out_path=out_path)
        print(out_path)
        return 0

    # Print-only mode: show translated code on stdout
    if mode == "print":
        py = translate_file(in_path, out_path=None)
        print(py)
        return 0

    # Default: transpile then run with real Python
    translate_file(in_path, out_path=out_path)

    # Call the real Python interpreter on the generated file
    try:
        result = subprocess.run([sys.executable, out_path])
        return result.returncode
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
