Check a saved L32 line for a valid preference and locator.

[![Checks](https://github.com/bde-labs/l32-rr-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/l32-rr-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![MIT](https://img.shields.io/badge/license-MIT-blue)

## Quickstart

Run directly with uvx:

```sh
uvx --from git+https://github.com/bde-labs/l32-rr-check l32-rr-check samples/clean.txt
```

Or install with `pipx install git+https://github.com/bde-labs/l32-rr-check` and run `l32-rr-check samples/clean.txt`. From a checkout, run:

```sh
python3 -B -m l32_rr_check samples/clean.txt
```

The sample prints:

```text
preference: 10
locator: 198.51.100.20
```

## What it checks

The file contains one line with an optional L32 type, a decimal preference from 0 to 65535, and four decimal locator octets from 0 to 255. The output normalizes leading zeros. Errors produce a fixed verdict and exit 1; usage and file errors exit 2.

## Scope and non-goals

The tool checks one saved line. It does not rank records, use an address parsing library, or query DNS. It does not parse full zone files.

## Contributing

Issues, fixtures, and pull requests are welcome. Run `bash check` before submitting changes.
