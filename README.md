# ecotail

A tiny `tail -f` style log follower with optional regex filtering.

## Install

```bash
pip install .
```

## Usage

Follow a file:

```bash
ecotail app.log
```

Follow and only print matching lines:

```bash
ecotail app.log --grep "ERROR|WARN"
```

Start from the last N lines (best-effort):

```bash
ecotail app.log --last 200
```

## License

MIT (see LICENSE).
