#!/usr/bin/env python3
"""
license-header-injector: Automatically add, update, and validate license headers in source files.

Zero dependencies. Python 3.6+. Supports 20+ comment styles and SPDX identifiers.
"""

import argparse
import datetime
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

__version__ = "1.0.0"

# ─── Comment Style Definitions ───────────────────────────────────────────────

COMMENT_STYLES = {
    "hash": {
        "prefix": "# ",
        "extensions": [
            ".py", ".sh", ".bash", ".zsh", ".rb", ".pl", ".pm",
            ".r", ".R", ".yml", ".yaml", ".toml", ".ini", ".cfg",
            ".conf", ".cmake", ".makefile", ".dockerfile", ".tcl",
            ".coffee", ".jl", ".ex", ".exs", ".erl", ".hrl",
        ],
    },
    "slash": {
        "prefix": "// ",
        "extensions": [
            ".js", ".ts", ".jsx", ".tsx", ".java", ".go", ".rs",
            ".c", ".h", ".cpp", ".hpp", ".cc", ".cxx", ".cs",
            ".swift", ".kt", ".kts", ".scala", ".groovy", ".dart",
            ".proto", ".vala", ".ino", ".pde", ".m", ".mm",
        ],
    },
    "block": {
        "open": "/*",
        "line": " * ",
        "close": " */",
        "extensions": [".css", ".scss", ".sass", ".less", ".styl"],
    },
    "html": {
        "open": "<!--",
        "line": "  ",
        "close": "-->",
        "extensions": [".html", ".htm", ".xml", ".svg", ".vue", ".svelte", ".mdx"],
    },
    "dash": {
        "prefix": "-- ",
        "extensions": [".lua", ".sql", ".hs", ".lhs", ".cabal", ".ada", ".adb"],
    },
    "percent": {
        "prefix": "% ",
        "extensions": [".tex", ".sty", ".cls", ".bib"],
    },
    "semicolon": {
        "prefix": "; ",
        "extensions": [".lisp", ".cl", ".el", ".asm", ".s"],
    },
    "ml": {
        "open": "(*",
        "line": "   ",
        "close": " *)",
        "extensions": [".ml", ".mli", ".mll", ".mly"],
    },
    "rem": {
        "prefix": "REM ",
        "extensions": [".bat", ".cmd"],
    },
}

# Extension -> style name lookup (built at import time)
_EXT_TO_STYLE: Dict[str, str] = {}
for style_name, style_def in COMMENT_STYLES.items():
    for ext in style_def.get("extensions", []):
        _EXT_TO_STYLE[ext] = style_name


# ─── License Templates ───────────────────────────────────────────────────────

LICENSE_TEMPLATES = {
    "MIT": (
        "MIT License\n"
        "\n"
        "Copyright (c) {year} {author}\n"
        "\n"
        "Permission is hereby granted, free of charge, to any person obtaining a copy\n"
        'of this software and associated documentation files (the "Software"), to deal\n'
        "in the Software without restriction, including without limitation the rights\n"
        "to use, copy, modify, merge, publish, distribute, sublicense, and/or sell\n"
        "copies of the Software, and to permit persons to whom the Software is\n"
        "furnished to do so, subject to the following conditions:\n"
        "\n"
        "The above copyright notice and this permission notice shall be included in all\n"
        "copies or substantial portions of the Software.\n"
        "\n"
        'THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\n'
        "IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\n"
        "FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\n"
        "AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\n"
        "LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\n"
        "OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\n"
        "SOFTWARE."
    ),
    "Apache-2.0": (
        "Copyright {year} {author}\n"
        "\n"
        "Licensed under the Apache License, Version 2.0 (the \"License\");\n"
        "you may not use this file except in compliance with the License.\n"
        "You may obtain a copy of the License at\n"
        "\n"
        "    http://www.apache.org/licenses/LICENSE-2.0\n"
        "\n"
        "Unless required by applicable law or agreed to in writing, software\n"
        "distributed under the License is distributed on an \"AS IS\" BASIS,\n"
        "WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.\n"
        "See the License for the specific language governing permissions and\n"
        "limitations under the License.\n"
        "\n"
        "SPDX-License-Identifier: Apache-2.0"
    ),
    "GPL-3.0": (
        "Copyright (C) {year} {author}\n"
        "\n"
        "This program is free software: you can redistribute it and/or modify\n"
        "it under the terms of the GNU General Public License as published by\n"
        "the Free Software Foundation, either version 3 of the License, or\n"
        "(at your option) any later version.\n"
        "\n"
        "This program is distributed in the hope that it will be useful,\n"
        "but WITHOUT ANY WARRANTY; without even the implied warranty of\n"
        "MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the\n"
        "GNU General Public License for more details.\n"
        "\n"
        "You should have received a copy of the GNU General Public License\n"
        "along with this program. If not, see <https://www.gnu.org/licenses/>.\n"
        "\n"
        "SPDX-License-Identifier: GPL-3.0-or-later"
    ),
    "BSD-2-Clause": (
        "Copyright (c) {year}, {author}\n"
        "All rights reserved.\n"
        "\n"
        "Redistribution and use in source and binary forms, with or without\n"
        "modification, are permitted provided that the following conditions are met:\n"
        "\n"
        "1. Redistributions of source code must retain the above copyright notice, this\n"
        "   list of conditions and the following disclaimer.\n"
        "\n"
        "2. Redistributions in binary form must reproduce the above copyright notice,\n"
        "   this list of conditions and the following disclaimer in the documentation\n"
        "   and/or other materials provided with the distribution.\n"
        "\n"
        'THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"\n'
        "AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE\n"
        "IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE\n"
        "DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE\n"
        "FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL\n"
        "DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR\n"
        "SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER\n"
        "CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,\n"
        "OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE\n"
        "OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.\n"
        "\n"
        "SPDX-License-Identifier: BSD-2-Clause"
    ),
    "BSD-3-Clause": (
        "Copyright (c) {year}, {author}\n"
        "All rights reserved.\n"
        "\n"
        "Redistribution and use in source and binary forms, with or without\n"
        "modification, are permitted provided that the following conditions are met:\n"
        "\n"
        "1. Redistributions of source code must retain the above copyright notice, this\n"
        "   list of conditions and the following disclaimer.\n"
        "\n"
        "2. Redistributions in binary form must reproduce the above copyright notice,\n"
        "   this list of conditions and the following disclaimer in the documentation\n"
        "   and/or other materials provided with the distribution.\n"
        "\n"
        "3. Neither the name of the copyright holder nor the names of its contributors\n"
        "   may be used to endorse or promote products derived from this software\n"
        "   without specific prior written permission.\n"
        "\n"
        'THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"\n'
        "AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE\n"
        "IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE\n"
        "DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE\n"
        "FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL\n"
        "DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR\n"
        "SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER\n"
        "CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,\n"
        "OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE\n"
        "OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.\n"
        "\n"
        "SPDX-License-Identifier: BSD-3-Clause"
    ),
    "ISC": (
        "ISC License\n"
        "\n"
        "Copyright (c) {year} {author}\n"
        "\n"
        "Permission to use, copy, modify, and/or distribute this software for any\n"
        "purpose with or without fee is hereby granted, provided that the above\n"
        "copyright notice and this permission notice appear in all copies.\n"
        "\n"
        'THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH\n'
        "REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY\n"
        "AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT,\n"
        "INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM\n"
        "LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR\n"
        "OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR\n"
        "PERFORMANCE OF THIS SOFTWARE.\n"
        "\n"
        "SPDX-License-Identifier: ISC"
    ),
    "MPL-2.0": (
        "This Source Code Form is subject to the terms of the Mozilla Public\n"
        "License, v. 2.0. If a copy of the MPL was not distributed with this\n"
        "file, You can obtain one at https://mozilla.org/MPL/2.0/.\n"
        "\n"
        "Copyright (c) {year} {author}\n"
        "\n"
        "SPDX-License-Identifier: MPL-2.0"
    ),
    "LGPL-3.0": (
        "Copyright (C) {year} {author}\n"
        "\n"
        "This library is free software; you can redistribute it and/or\n"
        "modify it under the terms of the GNU Lesser General Public\n"
        "License as published by the Free Software Foundation; either\n"
        "version 3 of the License, or (at your option) any later version.\n"
        "\n"
        "This library is distributed in the hope that it will be useful,\n"
        "but WITHOUT ANY WARRANTY; without even the implied warranty of\n"
        "MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU\n"
        "Lesser General Public License for more details.\n"
        "\n"
        "You should have received a copy of the GNU Lesser General Public\n"
        "License along with this library; if not, see <https://www.gnu.org/licenses/>.\n"
        "\n"
        "SPDX-License-Identifier: LGPL-3.0-or-later"
    ),
}

# SPDX ID -> license name mapping
SPDX_TO_LICENSE = {
    "MIT": "MIT",
    "Apache-2.0": "Apache-2.0",
    "GPL-3.0": "GPL-3.0",
    "GPL-3.0-or-later": "GPL-3.0",
    "BSD-2-Clause": "BSD-2-Clause",
    "BSD-3-Clause": "BSD-3-Clause",
    "ISC": "ISC",
    "MPL-2.0": "MPL-2.0",
    "LGPL-3.0": "LGPL-3.0",
    "LGPL-3.0-or-later": "LGPL-3.0",
}


# ─── Header Formatting ──────────────────────────────────────────────────────

def format_header(text: str, style_name: str) -> str:
    """Wrap license text in the appropriate comment style."""
    style = COMMENT_STYLES[style_name]
    lines = text.rstrip("\n").split("\n")

    if "prefix" in style:
        # Single-line prefix style: # comment, // comment, etc.
        prefix = style["prefix"]
        commented = "\n".join(f"{prefix}{line}" if line.strip() else prefix.rstrip() for line in lines)
        return commented + "\n"
    else:
        # Block style: /* ... */ or <!-- ... --> or (* ... *)
        open_delim = style["open"]
        line_prefix = style["line"]
        close_delim = style["close"]

        result_lines = [open_delim]
        for line in lines:
            if line.strip():
                result_lines.append(f"{line_prefix}{line}")
            else:
                result_lines.append(line_prefix.rstrip())
        result_lines.append(close_delim)
        return "\n".join(result_lines) + "\n"


def detect_style(file_path: str, force_style: Optional[str] = None) -> Optional[str]:
    """Detect the comment style for a file based on extension."""
    if force_style:
        if force_style in COMMENT_STYLES:
            return force_style
        return None

    ext = Path(file_path).suffix.lower()

    # Special cases for files without extensions
    name = Path(file_path).name.lower()
    if name in ("makefile", "gnumakefile"):
        return "hash"
    if name in ("dockerfile", "containerfile"):
        return "hash"
    if name.endswith("rc"):  # .bashrc, .zshrc, etc.
        return "hash"

    return _EXT_TO_STYLE.get(ext)


def build_header(license_name: str, template: Optional[str], year: str, author: str) -> str:
    """Build the raw license header text."""
    if template:
        return template.replace("{year}", year).replace("{author}", author)

    # Check if it's a built-in license
    key = license_name
    if key in SPDX_TO_LICENSE:
        key = SPDX_TO_LICENSE[key]

    if key in LICENSE_TEMPLATES:
        return LICENSE_TEMPLATES[key].replace("{year}", year).replace("{author}", author)

    # Fallback: treat as custom text
    return license_name.replace("{year}", year).replace("{author}", author)


# ─── Header Detection ───────────────────────────────────────────────────────

# Patterns that indicate an existing license/copyright header
_LICENSE_PATTERNS = [
    re.compile(r"(?i)copyright"),
    re.compile(r"(?i)SPDX-License-Identifier"),
    re.compile(r"(?i)licensed under"),
    re.compile(r"(?i)permission is hereby granted"),
    re.compile(r"(?i)this source code form"),
    re.compile(r"(?i)all rights reserved"),
    re.compile(r"(?i)GNU (General Public|Lesser General Public) License"),
    re.compile(r"(?i)Apache License"),
    re.compile(r"(?i)MIT License"),
]


def has_license_header(content: str) -> bool:
    """Check if file content already contains a license header in the first 20 lines."""
    head = "\n".join(content.split("\n")[:20])
    return any(p.search(head) for p in _LICENSE_PATTERNS)


def strip_existing_header(content: str) -> str:
    """Remove an existing license header block from the top of the file."""
    lines = content.split("\n")
    # Skip shebang
    start = 0
    if lines and lines[0].startswith("#!"):
        start = 1

    # Skip blank lines after shebang
    while start < len(lines) and not lines[start].strip():
        start += 1

    # Find the end of the license block
    end = start
    in_block = False
    for i in range(start, min(start + 30, len(lines))):
        line = lines[i].strip()
        if not line:
            if in_block:
                end = i + 1
                break
            continue

        # Check for comment lines containing license indicators
        is_comment = False
        for prefix in ("#", "//", "/*", " *", "*/", "<!--", "-->", "-- ", "(*", " *)", "% ", "; ", "REM "):
            if line.startswith(prefix):
                is_comment = True
                break

        if is_comment and any(p.search(line) for p in _LICENSE_PATTERNS):
            in_block = True
            end = i + 1
        elif in_block and is_comment:
            end = i + 1
        elif in_block and not is_comment:
            break

    if end > start:
        # Also remove trailing blank line after header
        if end < len(lines) and not lines[end].strip():
            end += 1
        return "\n".join(lines[:start] + lines[end:])

    return content


# ─── File Discovery ──────────────────────────────────────────────────────────

def find_files(paths: List[str], extensions: List[str], skip_pattern: Optional[str] = None) -> List[str]:
    """Recursively find files matching the given extensions."""
    skip_re = re.compile(skip_pattern) if skip_pattern else None
    results = []

    # Normalize extensions
    ext_set = set()
    for ext in extensions:
        if not ext.startswith("."):
            ext = f".{ext}"
        ext_set.add(ext.lower())

    for path_str in paths:
        path = Path(path_str)
        if path.is_file():
            if not skip_re or not skip_re.search(str(path)):
                results.append(str(path))
        elif path.is_dir():
            for root, dirs, files in os.walk(path):
                # Skip hidden directories and common non-source dirs
                dirs[:] = [
                    d for d in dirs
                    if not d.startswith(".")
                    and d not in ("node_modules", "__pycache__", "venv", ".venv", "vendor", "dist", "build", ".git")
                ]
                for fname in files:
                    fpath = os.path.join(root, fname)
                    fext = Path(fname).suffix.lower()
                    if fext in ext_set:
                        if not skip_re or not skip_re.search(fpath):
                            results.append(fpath)

    return sorted(results)


# ─── Core Operations ─────────────────────────────────────────────────────────

class Stats:
    """Track processing statistics."""
    def __init__(self):
        self.processed = 0
        self.added = 0
        self.skipped = 0
        self.updated = 0
        self.errors = 0
        self.missing = 0  # for validate mode


def process_file(
    file_path: str,
    header_text: str,
    style_name: str,
    validate: bool = False,
    dry_run: bool = False,
    update: bool = False,
    stats: Optional[Stats] = None,
) -> bool:
    """Process a single file: add or validate its license header."""
    if stats is None:
        stats = Stats()

    stats.processed += 1

    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
    except (IOError, OSError) as e:
        print(f"  ✗ Error reading {file_path}: {e}", file=sys.stderr)
        stats.errors += 1
        return False

    if has_license_header(content):
        if validate:
            return True
        if update:
            content = strip_existing_header(content)
            new_content = format_header(header_text, style_name) + "\n" + content.lstrip("\n")
            stats.updated += 1
            action = "Updated"
        else:
            stats.skipped += 1
            return True
    else:
        if validate:
            print(f"  ✗ Missing header: {file_path}")
            stats.missing += 1
            return False
        new_content = format_header(header_text, style_name) + "\n" + content.lstrip("\n")
        stats.added += 1
        action = "Added"

    if dry_run:
        print(f"  [dry-run] {action} header: {file_path}")
        return True

    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"  ✓ {action} header: {file_path}")
        return True
    except (IOError, OSError) as e:
        print(f"  ✗ Error writing {file_path}: {e}", file=sys.stderr)
        stats.errors += 1
        return False


# ─── CLI ─────────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="license-header",
        description="Add, update, and validate license headers in source files.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  %(prog)s --license MIT --ext .py src/\n"
            "  %(prog)s --license Apache-2.0 --ext .js,.ts,.jsx,.tsx src/\n"
            "  %(prog)s --validate --license MIT --ext .py src/\n"
            "  %(prog)s --template 'Copyright (c) 2026 Acme Corp' --ext .py src/\n"
        ),
    )
    parser.add_argument("paths", nargs="*", default=["."], help="Files or directories to process (default: current dir)")
    parser.add_argument("--license", help="Built-in license: MIT, Apache-2.0, GPL-3.0, BSD-2-Clause, BSD-3-Clause, ISC, MPL-2.0, LGPL-3.0")
    parser.add_argument("--template", help="Custom header text (overrides --license). Supports {year} and {author} placeholders.")
    parser.add_argument("--ext", required=True, help="Comma-separated file extensions (e.g., .py,.js,.ts)")
    parser.add_argument("--comment-style", dest="comment_style", choices=list(COMMENT_STYLES.keys()), help="Force comment style")
    parser.add_argument("--validate", action="store_true", help="Check headers without modifying (exit 1 if missing)")
    parser.add_argument("--dry-run", action="store_true", dest="dry_run", help="Show what would change without writing")
    parser.add_argument("--update", action="store_true", help="Replace existing header if found")
    parser.add_argument("--skip-pattern", dest="skip_pattern", help="Regex pattern for paths to skip")
    parser.add_argument("--year", default=str(datetime.datetime.now().year), help="Copyright year (default: current year)")
    parser.add_argument("--author", default="the project authors", help="Copyright holder name")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.license and not args.template:
        parser.error("Either --license or --template is required")

    # Parse extensions
    extensions = [e.strip() for e in args.ext.split(",")]
    for ext in extensions:
        if not ext.startswith("."):
            print(f"Warning: Extension '{ext}' should start with a dot (e.g., '.{ext}')", file=sys.stderr)

    # Build header text
    header_text = build_header(
        args.license or "",
        args.template,
        args.year,
        args.author,
    )

    # Find files
    files = find_files(args.paths, extensions, args.skip_pattern)
    if not files:
        print("No matching files found.")
        sys.exit(0)

    mode = "Validating" if args.validate else ("Dry run" if args.dry_run else "Processing")
    print(f"\n🔧 license-header-injector v{__version__}")
    print(f"   Mode: {mode}")
    if args.license:
        print(f"   License: {args.license}")
    print(f"   Extensions: {', '.join(extensions)}")
    print(f"   Files found: {len(files)}")
    print()

    stats = Stats()
    for file_path in files:
        style = detect_style(file_path, args.comment_style)
        if not style:
            stats.errors += 1
            print(f"  ✗ Unknown comment style for: {file_path}", file=sys.stderr)
            continue
        process_file(file_path, header_text, style, args.validate, args.dry_run, args.update, stats)

    # Summary
    print(f"\n{'─' * 50}")
    print(f"  Files processed: {stats.processed}")
    if args.validate:
        print(f"  With headers:    {stats.processed - stats.missing}")
        print(f"  Missing headers: {stats.missing}")
    else:
        print(f"  Headers added:   {stats.added}")
        print(f"  Headers updated: {stats.updated}")
        print(f"  Already present: {stats.skipped}")
    if stats.errors:
        print(f"  Errors:          {stats.errors}")
    print()

    # Exit code for CI
    if args.validate and stats.missing > 0:
        sys.exit(1)
    if stats.errors > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
