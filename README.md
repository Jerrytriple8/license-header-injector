# 🔧 license-header-injector

A fast, zero-dependency CLI tool to automatically add, update, and validate license headers in source files.

Supports **20+ comment styles** across popular languages, **SPDX identifiers**, and works with pipes for seamless CI/CD integration.

## Features

- 🚀 **Fast** — Pure Python, zero dependencies, processes thousands of files in seconds
- 🎯 **Smart Detection** — Automatically selects the correct comment style per file extension
- 📝 **Multiple Formats** — Supports `//`, `#`, `/* */`, `<!-- -->`, `--`, `%`, `;`, and more
- 🔄 **Update Mode** — Replace existing license headers without duplicating
- ✅ **Validate Mode** — Check which files are missing headers (CI-friendly exit codes)
- 📋 **SPDX Support** — Built-in SPDX license identifier templates
- 🔌 **Pipe-Friendly** — Works with `find`, `xargs`, and shell pipelines

## Installation

```bash
# Clone and use directly
git clone https://github.com/Jerrytriple8/license-header-injector.git
cd license-header-injector
python3 license_header.py --help

# Or copy to your PATH
sudo cp license_header.py /usr/local/bin/license-header
```

No dependencies required — runs on Python 3.6+ with only the standard library.

## Quick Start

```bash
# Add MIT license header to all Python files in src/
python3 license_header.py --license MIT --ext .py src/

# Add Apache 2.0 header to JS/TS files
python3 license_header.py --license Apache-2.0 --ext .js,.ts,.jsx,.tsx src/

# Validate headers (exit code 1 if any file is missing a header)
python3 license_header.py --validate --license MIT --ext .py src/

# Use a custom header template
python3 license_header.py --template "Copyright (c) 2026 Acme Corp. All rights reserved." --ext .py src/

# Dry run — see what would change without modifying files
python3 license_header.py --license MIT --ext .py --dry-run src/
```

## Supported Comment Styles

| Extension(s)          | Style          | Example                    |
|-----------------------|----------------|----------------------------|
| `.py`, `.sh`, `.rb`   | `# ` prefix    | `# Copyright 2026 ...`     |
| `.js`, `.ts`, `.java` | `// ` prefix   | `// Copyright 2026 ...`    |
| `.c`, `.h`, `.cpp`    | `/* */` block  | `/* Copyright 2026 ... */` |
| `.html`, `.xml`       | `<!-- -->`     | `<!-- Copyright 2026 ...-->` |
| `.lua`                | `-- ` prefix   | `-- Copyright 2026 ...`    |
| `.sql`                | `-- ` prefix   | `-- Copyright 2026 ...`    |
| `.css`                | `/* */` block  | `/* Copyright 2026 ... */` |
| `.hs`                 | `-- ` prefix   | `-- Copyright 2026 ...`    |
| `.ml`, `.mli`         | `(* *)` block  | `(* Copyright 2026 ... *)` |
| `.lisp`               | `; ` prefix    | `; Copyright 2026 ...`     |
| `.tex`                | `% ` prefix    | `% Copyright 2026 ...`     |

Custom extensions can be mapped with `--comment-style`.

## Built-in Licenses

| License         | SPDX ID          |
|-----------------|------------------|
| MIT             | `MIT`            |
| Apache 2.0      | `Apache-2.0`     |
| GPL v3          | `GPL-3.0`        |
| BSD 2-Clause    | `BSD-2-Clause`   |
| BSD 3-Clause    | `BSD-3-Clause`   |
| ISC             | `ISC`            |
| MPL 2.0         | `MPL-2.0`        |
| LGPL v3         | `LGPL-3.0`       |

## CI/CD Integration

```yaml
# GitHub Actions example
- name: Check license headers
  run: |
    python3 license_header.py --validate --license MIT --ext .py,.js,.ts src/
```

The `--validate` flag exits with code 1 if any file is missing the expected header, making it perfect for CI gates.

## Full Usage

```
usage: license_header.py [-h] --license LICENSE [--template TEMPLATE]
                         [--ext EXT] [--comment-style STYLE]
                         [--validate] [--dry-run] [--update]
                         [--skip-pattern PATTERN] [--year YEAR]
                         [--author AUTHOR]
                         [paths ...]

positional arguments:
  paths                 Files or directories to process (default: current dir)

options:
  -h, --help            show this help message and exit
  --license LICENSE     Built-in license: MIT, Apache-2.0, GPL-3.0, BSD-2-Clause,
                        BSD-3-Clause, ISC, MPL-2.0, LGPL-3.0
  --template TEMPLATE   Custom header text (overrides --license)
  --ext EXT             Comma-separated file extensions to process (e.g., .py,.js)
  --comment-style STYLE Force comment style: slash, hash, block, html, dash, percent,
                        semicolon, ml
  --validate            Check headers without modifying (exit 1 if missing)
  --dry-run             Show what would change without writing
  --update              Replace existing header if found (default: skip)
  --skip-pattern PAT    Regex pattern for paths to skip
  --year YEAR           Copyright year (default: current year)
  --author AUTHOR       Copyright holder name (default: "the project authors")
```

## License

MIT License — see [LICENSE](LICENSE) for details.
