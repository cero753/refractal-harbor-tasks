# shipper

Small log shipper: rotates local log files by size and uploads them in chunks.

- `shipper/units.py` parses size strings (see `docs/SIZES.md`).
- `config/shipper.toml` holds the production limits.
- Tests: `cd /app && python -m unittest discover -s tests -v`
